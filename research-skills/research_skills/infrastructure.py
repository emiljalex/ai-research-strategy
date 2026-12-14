"""Permission-scoped research graph, retrieval and bounded workflow execution."""

from collections import defaultdict, deque
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from hashlib import sha256
import json
import re

from . import CONTRACT, VERSION
from .evidence import can_use, fingerprint
from .foundation import _scope_restriction
from .registry import normalize, plan, route, skill
from .synthesis import _authorized_sources, _date, _enum, _resolve_reuse_lineage, _rows, _terms, _text, _unique

RELATIONS = {
    "draws_on": ({"observation", "finding", "decision", "outcome"}, {"asset", "observation", "finding"}),
    "contradicts": ({"observation", "finding"}, {"observation", "finding"}),
    "applies_to": ({"observation", "finding", "study"}, {"role", "concept"}),
    "informs": ({"finding"}, {"decision"}),
    "evaluates": ({"outcome"}, {"decision"}),
    "shared_sample": ({"study"}, {"study"}),
    "summarizes": ({"asset"}, {"study"}),
}
KINDS = {kind for pair in RELATIONS.values() for side in pair for kind in side}
ASSERTIONS = ("observed", "reported", "inferred", "reviewed")


def _strings(row, field):
    value = row.get(field, [])
    if not isinstance(value, list) or any(not isinstance(item, str) or not item.strip() for item in value):
        raise ValueError(f"{field} must contain nonempty strings")
    if len(set(value)) != len(value):
        raise ValueError(f"{field} contains duplicates")
    return value


def _key(row):
    return _text(row, "source_id"), _text(row, "source_version")


def _hash(value):
    return sha256(json.dumps(value, sort_keys=True, allow_nan=False, ensure_ascii=False,
                             separators=(",", ":")).encode()).hexdigest()


def _visible(row, data):
    if not can_use(row, data["purpose"], data["principal"]):
        return False
    policy = row["policy"]
    audience, raw_date = data.get("audience"), data.get("as_of")
    if ("audiences" in policy and not audience) or ("retain_through" in policy and raw_date is None):
        return False
    moment = _date(raw_date) if raw_date is not None else None
    return _scope_restriction(policy, audience, moment) is None


def _current_sources(data):
    return _authorized_sources(data | {"sources": [row for row in _rows(data, "sources") if _visible(row, data)]})


def _dates(row, as_of):
    first, last = row.get("valid_from"), row.get("valid_to")
    start = _date(first) if first is not None else None
    end = _date(last) if last is not None else None
    if start is not None and end is not None and start > end:
        raise ValueError("invalid validity interval")
    return as_of is None or (start is None or start <= as_of) and (end is None or as_of <= end)


def _graph(data, sources):
    moment = _date(data["as_of"]) if data.get("as_of") is not None else None
    nodes, hidden = {}, 0
    for row in _rows(data, "nodes"):
        if not _visible(row, data) or _key(row) not in sources or not _dates(row, moment):
            hidden += 1
            continue
        ident = _text(row, "id")
        if ident in nodes:
            raise ValueError("duplicate visible graph node")
        nodes[ident] = {
            "id": ident, "kind": _enum(row, "kind", KINDS), "label": _text(row, "label"),
            "aliases": _strings(row, "aliases"), "source_id": row["source_id"],
            "source_version": row["source_version"], "locator": _text(row, "locator"),
            "valid_from": row.get("valid_from"), "valid_to": row.get("valid_to"),
        }
    edges, seen = [], set()
    for row in _rows(data, "edges"):
        if not _visible(row, data) or _key(row) not in sources or not _dates(row, moment):
            hidden += 1
            continue
        source, target = (_text(row, field) for field in ("from", "to"))
        if source not in nodes or target not in nodes:
            hidden += 1
            continue
        relation = _enum(row, "relation", RELATIONS)
        allowed_from, allowed_to = RELATIONS[relation]
        if source == target or nodes[source]["kind"] not in allowed_from or nodes[target]["kind"] not in allowed_to:
            raise ValueError("graph edge does not meet its relationship contract")
        ident = _text(row, "id")
        if ident in seen:
            raise ValueError("duplicate visible graph edge")
        seen.add(ident)
        assertion = _enum(row, "assertion", ASSERTIONS)
        edges.append({field: row[field] for field in ("id", "from", "to", "relation", "source_id", "source_version")}
                     | {"assertion": assertion, "asserted_by": _text(row, "asserted_by"),
                        "locator": _text(row, "locator"), "valid_from": row.get("valid_from"),
                        "valid_to": row.get("valid_to"), "access_scope": "authorized_for_requested_use"})
    return nodes, edges, hidden


def _group_dependencies(nodes, edges, sources):
    by_study = defaultdict(set)
    for node in nodes.values():
        if node["kind"] == "study":
            by_study[node["id"]].add(node["id"])
    by_origin = defaultdict(set)
    for node in nodes.values():
        origin = sources[_key(node)].get("origin_id")
        if node["kind"] == "study" and isinstance(origin, str) and origin:
            by_origin[origin].add(node["id"])
    overlap = []
    for ids in by_origin.values():
        for ident in ids:
            by_study[ident].update(ids)
    for edge in edges:
        if edge["relation"] == "shared_sample":
            overlap.append({"study_ids": [edge["from"], edge["to"]], "assertion": edge["assertion"],
                            "edge_id": edge["id"]})
            if edge["assertion"] == "inferred":
                continue
            by_study[edge["from"]].add(edge["to"])
            by_study[edge["to"]].add(edge["from"])
    groups, visited = [], set()
    for ident in sorted(by_study):
        if ident in visited:
            continue
        group = {ident}
        frontier = deque([ident])
        while frontier:
            linked = by_study[frontier.popleft()] - group
            group.update(linked)
            frontier.extend(sorted(linked))
        visited.update(group)
        groups.append(sorted(group))
    return {"shared_sample_claims": overlap, "linked_study_groups": groups,
            "interpretation": "Linked groups flag dependence. Separate groups leave independence unknown."}


def _trace(nodes, edges, start, depth, relations):
    if start not in nodes:
        return {"start": start, "status": "unavailable", "nodes": [], "edges": []}
    adjacent = defaultdict(list)
    for edge in edges:
        if edge["relation"] in relations:
            adjacent[edge["from"]].append(edge)
    seen, taken = {start}, {}
    frontier = {start}
    for _ in range(depth):
        following = set()
        for key in sorted(frontier):
            for edge in adjacent[key]:
                taken[edge["id"]] = edge
                if edge["to"] not in seen:
                    following.add(edge["to"])
        seen.update(following)
        frontier = following
    return {"start": start, "status": "traversed", "nodes": sorted(seen), "edges": sorted(taken)}


def knowledge_graph(data):
    questions = _rows(data, "questions")
    if not questions:
        return {"status": "define_competency_questions", "recommendation": "Keep the governed tables."}
    sources = _current_sources(data)
    nodes, edges, hidden = _graph(data, sources)
    aliases = defaultdict(set)
    for row in nodes.values():
        if row["kind"] in ("role", "concept"):
            for label in [row["label"], *row["aliases"]]:
                aliases[normalize(label)].add(row["id"])
    queries = []
    for question in questions:
        depth = question.get("depth", 2)
        relations = _strings(question, "relations") or sorted(RELATIONS)
        if type(depth) is not int or not 1 <= depth <= 5 or set(relations) - RELATIONS.keys():
            raise ValueError("query requires valid relationships and a depth between 1 and 5")
        queries.append({"question": _text(question, "question"),
                        **_trace(nodes, edges, _text(question, "start"), depth, relations),
                        "coverage": "partial_graph_scope" if hidden else "visible_graph_scope"})
    affected, frontier = set(), {_text(row, "id") for row in _rows(data, "corrections") if _text(row, "id") in nodes}
    while frontier:
        affected.update(frontier)
        following = set()
        for edge in edges:
            if edge["relation"] in {"draws_on", "summarizes"} and edge["to"] in frontier:
                following.add(edge["from"])
            if edge["relation"] == "informs" and edge["from"] in frontier:
                following.add(edge["to"])
            if edge["relation"] == "evaluates" and edge["to"] in frontier:
                following.add(edge["from"])
        frontier = following - affected
    by_content = defaultdict(list)
    for key, source in sources.items():
        by_content[fingerprint(source["text"])].append(list(key))
    return {
        "status": "ready", "schema_version": CONTRACT,
        "ontology": {"relationships": {key: [sorted(types) for types in pair] for key, pair in RELATIONS.items()},
                     "edge_cardinality": "many_to_many", "assertions": list(ASSERTIONS)},
        "graph": {"nodes": list(nodes.values()), "edges": edges, "excluded_graph_rows": hidden},
        "unresolved_matches": [{"label": label, "candidates": sorted(ids)} for label, ids in sorted(aliases.items())
                               if label and len(ids) > 1],
        "queries": queries, "dependencies": _group_dependencies(nodes, edges, sources),
        "duplicates_to_review": [keys for keys in by_content.values() if len(keys) > 1],
        "correction_review": sorted(affected),
        "governance": "Rebuild after changes to scope. Stewards review identities and relationship authority.",
    }


def hybrid_search(data):
    """Retrieve using lexical relevance plus authorized terms and typed relationships."""
    from .synthesis import repository_search

    authorized = _current_sources(data)
    query = _text(data, "query")
    filters = data.get("filters", {})
    if not isinstance(filters, dict) or set(filters) - {"study_id", "method", "population", "date_from", "date_to"}:
        raise ValueError("invalid retrieval metadata filters")
    if any(not isinstance(item, str) or not item.strip() for item in filters.values()):
        raise ValueError("retrieval filter values must be nonempty text")
    low, high = (_date(filters[key]) if key in filters else None for key in ("date_from", "date_to"))
    if low is not None and high is not None and low > high:
        raise ValueError("invalid retrieval date range")
    selected = {}
    for key, source in authorized.items():
        if any(source.get(field) != filters[field] for field in ("study_id", "method", "population") if field in filters):
            continue
        if low is not None or high is not None:
            if source.get("date") is None:
                continue
            when = _date(source["date"])
            if (low is not None and when < low) or (high is not None and when > high):
                continue
        selected[key] = source
    nodes, edges, _ = _graph(data, authorized)
    labels = defaultdict(set)
    for node in nodes.values():
        if node["kind"] in {"role", "concept"}:
            for label in [node["label"], *node["aliases"]]:
                normalized = normalize(label)
                if normalized:
                    labels[normalized].add(node["id"])
    normalized_query = f" {normalize(query)} "
    seed = {next(iter(ids)) for phrase, ids in labels.items()
            if len(ids) == 1 and f" {phrase} " in normalized_query}
    expanded = {term for ident in seed for label in [nodes[ident]["label"], *nodes[ident]["aliases"]]
                for term in _terms(label)} - _terms(query)
    neighbor = defaultdict(list)
    for edge in edges:
        if edge["assertion"] == "inferred" or edge["relation"] not in {"applies_to", "draws_on", "informs"}:
            continue
        if edge["to"] in seed:
            neighbor[_key(nodes[edge["from"]])].append(edge["id"])
    limit = data.get("limit", 10)
    if type(limit) is not int or not 1 <= limit <= 50:
        raise ValueError("limit must be within 1–50")
    terms, scores, exact_texts = _terms(query), [], set()
    superseded = {(record["id"], record.get("supersedes_version")) for record in selected.values()}
    for key, row in selected.items():
        text_terms = _terms(row["text"])
        exact, semantic = terms & text_terms, expanded & text_terms
        connected = neighbor[key]
        if not (exact or semantic or connected):
            continue
        relevance = 3 * len(exact) + min(2, len(semantic)) + (2 if connected else 0)
        scores.append((-relevance, key in superseded, key, exact, semantic, connected))
    hits = []
    for neg_score, old, key, exact, semantic, connected in sorted(scores):
        row = selected[key]
        digest = fingerprint(row["text"])
        if digest in exact_texts:
            continue
        exact_texts.add(digest)
        terms_in_text = sorted(exact | semantic)
        # Reuse the lexical locator with a one-source scope and already verified ancestry.
        component = {**row, "derived_from": []}
        located = repository_search({"query": " ".join(terms_in_text), "sources": [component],
                                     "principal": data["principal"], "purpose": data["purpose"],
                                     "radius": data.get("radius", 100)})["hits"] if terms_in_text else []
        snippet = located[0] if located else {"source_id": key[0], "source_version": key[1],
                                             "study_id": row["study_id"], "text": None, "start": None, "end": None}
        hits.append(snippet | {"score": -neg_score, "exact_terms": sorted(exact), "expanded_terms": sorted(semantic),
                               "graph_edges": sorted(connected), "version_status": "superseded" if old else "retained"})
        if len(hits) >= limit:
            break
    return {"status": "matches" if hits else "no_matching_evidence", "hits": hits, "query": query,
            "coverage": "governed_lexical_alias_and_link_search", "cache": "none",
            "ambiguities": [phrase for phrase, ids in sorted(labels.items()) if len(ids) > 1
                            and f" {phrase} " in normalized_query],
            "duplicates_suppressed": len(scores) - len({fingerprint(selected[item[2]]["text"]) for item in scores})}


PRESETS = (
    (("archive", "synthesi"), ["R061", "R019", "R058"]),
    (("workflow", "intervention"), ["R028", "R030", "R035"]),
    (("interview", "patterns", "cases"), ["R013", "R014", "R015"]),
)
MODE_LIMITS = {"lightweight": (1, 8000), "standard": (8, 50000), "high-rigor": (16, 150000)}
SCOPE_FIELDS = {"purpose", "principal", "sources", "audience", "as_of"}
NONCOMPLETE_OUTPUTS = {
    "blocked", "partial", "unresolved", "unavailable", "permission_pending",
    "clarification_required", "define_competency_questions", "no_matching_evidence",
    "adapter_unavailable", "extraction_failed", "insufficient_evidence",
}


def _suggest(request):
    routed = route(request)
    if routed["status"] == "explicit" and set(routed["skills"]) - {"R070"}:
        if routed["unavailable"]:
            return {"status": "unavailable", "suggested_skills": [], "unavailable": routed["unavailable"]}
        return {"status": "proposed", "suggested_skills": [code for code in routed["skills"] if code != "R070"]}
    compatible = [ids for anchors, ids in PRESETS if all(anchor in request.casefold() for anchor in anchors)]
    if len(compatible) == 1:
        return {"status": "proposed", "suggested_skills": compatible[0]}
    if routed["status"] == "matched" and routed["skills"] != ["R070"]:
        return {"status": "proposed", "suggested_skills": routed["skills"]}
    return {"status": "clarify" if compatible or routed["status"] in ("ambiguous", "explicit") else routed["status"],
            "suggested_skills": [], "candidates": routed.get("candidates", [])}


def _stages(tasks):
    allowed = set(plan()["routes"]) - {"R070"}
    layers, finished, pending = [], set(), set(tasks)
    owners = set()
    for ident, task in tasks.items():
        if _text(task, "skill_id") not in allowed:
            raise ValueError("stage requires a registered nonrecursive research skill")
        _text(task, "owner")
        artifact = _text(task, "artifact")
        if artifact in owners:
            raise ValueError("two stages claim the same output artifact")
        owners.add(artifact)
        if set(_strings(task, "depends_on")) - tasks.keys():
            raise ValueError("stage depends on an unknown stage")
        if not isinstance(task.get("input", {}), dict):
            raise ValueError("stage input must be an object")
        if "review_gate" in task and type(task["review_gate"]) is not bool:
            raise ValueError("review_gate must be a boolean")
        for handoff in _rows(task, "handoffs"):
            if _text(handoff, "stage") not in task.get("depends_on", []):
                raise ValueError("handoff requires a declared dependency")
    while pending:
        layer = sorted(ident for ident in pending if set(tasks[ident].get("depends_on", [])) <= finished)
        if not layer:
            raise ValueError("research plan contains a dependency cycle")
        layers.append(layer)
        finished.update(layer)
        pending.difference_update(layer)
    return layers


def _stage_input(task, sources, results, scope):
    payload = dict(task.get("input", {}))
    if SCOPE_FIELDS & payload.keys():
        raise ValueError("stage may not override the execution scope")
    for handoff in _rows(task, "handoffs"):
        key = _text(handoff, "into")
        if key in payload or key in SCOPE_FIELDS:
            raise ValueError("handoff conflicts with a prepared input or scope field")
        output = results[handoff["stage"]]["output"]
        for component in _text(handoff, "field").split("."):
            if not isinstance(output, dict) or component not in output:
                raise ValueError("required handoff field is unavailable")
            output = output[component]
        payload[key] = output
    if sources:
        payload["sources"] = sources
    if task["skill_id"] == "R061":
        payload.setdefault("match_regular_plurals", True)
    return deepcopy(payload) | scope


def _scoped_content(value, scope):
    if isinstance(value, dict):
        if ("policy" in value or "withdrawn" in value) and not _visible(value, scope):
            return False
        return all(_scoped_content(child, scope) for child in value.values())
    if isinstance(value, list):
        return all(_scoped_content(child, scope) for child in value)
    return True


def _origins(rows, authorized):
    roots, seen = set(), set()
    pending = deque(rows)
    while pending:
        row = pending.popleft()
        key = row["id"], row["version"]
        if key in seen:
            continue
        seen.add(key)
        parents = _rows(row, "derived_from")
        if parents:
            pending.extend(authorized[_key(ref)] for ref in parents)
        else:
            origin = row.get("origin_id")
            roots.add(origin if isinstance(origin, str) and origin else row["id"])
    return roots


def orchestrate(data):
    request = _text(data, "request")
    stages = _unique(_rows(data, "stages"))
    if not stages:
        selection = _suggest(request)
        return selection | {"request": request, "mode": "lightweight" if len(selection["suggested_skills"]) == 1
                            else "standard", "execution": "proposal_only"}
    purpose, principal, owner = (_text(data, key) for key in ("purpose", "principal", "owner"))
    repeat = data.get("challenge_required", False)
    if type(repeat) is not bool:
        raise ValueError("challenge_required must be a boolean")
    consequential = data.get("consequential", False)
    if type(consequential) is not bool:
        raise ValueError("consequential must be a boolean")
    minimum_mode = "high-rigor" if consequential or repeat else "standard" if len(stages) > 1 else "lightweight"
    mode = data.get("mode", minimum_mode)
    if mode not in MODE_LIMITS or list(MODE_LIMITS).index(mode) < list(MODE_LIMITS).index(minimum_mode):
        raise ValueError("requested mode is below the required rigor or unknown")
    stage_limit, size_limit = MODE_LIMITS[mode]
    size_limit = min(size_limit, data.get("context_limit", size_limit)) if type(data.get("context_limit", size_limit)) is int else -1
    if len(stages) > stage_limit or size_limit < 1:
        raise ValueError("plan exceeds the stage or input budget")
    waves = _stages(stages)
    if mode == "high-rigor":
        challenged = set()
        for layer in waves:
            for ident in layer:
                task = stages[ident]
                if task["skill_id"] == "R063" or challenged.intersection(task.get("depends_on", [])):
                    challenged.add(ident)
        if not any(task.get("review_gate") and ident in challenged and task["skill_id"] != "R063"
                   for ident, task in stages.items()):
            raise ValueError("high-rigor requires a methodological challenge upstream of a human review checkpoint")
    sources = _current_sources(data)
    scope = {key: data[key] for key in SCOPE_FIELDS - {"sources"} if key in data}
    approvals = data.get("review_receipts", {})
    if not isinstance(approvals, dict) or set(approvals) - stages.keys():
        raise ValueError("review receipts must refer to known stages")
    for ident, approval in approvals.items():
        if not isinstance(approval, dict) or not stages[ident].get("review_gate"):
            raise ValueError("review receipt requires a gated stage")
        _text(approval, "reviewer")
        _text(approval, "digest")
    run_key = _hash([VERSION, CONTRACT, request, purpose, principal, owner, data.get("audience"), data.get("as_of"), mode, stages])
    prior = data.get("checkpoint", {})
    if prior and (not isinstance(prior, dict) or prior.get("run_key") != run_key):
        raise ValueError("checkpoint does not belong to the current execution plan and scope")
    previous = prior.get("receipts", {}) if prior else {}
    if not isinstance(previous, dict):
        raise ValueError("checkpoint receipts must be an object")
    results, receipts, events, disagreements = {}, {}, [], []
    spent, dispatches = 0, 0

    def execute(item):
        ident, task, payload, used = item
        try:
            output = skill(task["skill_id"])(payload)
            if not isinstance(output, dict):
                raise ValueError("stage did not return an object")
            if task["skill_id"] == "R063" and (not output.get("challenge_ledger")
                    or output.get("review_memo", {}).get("status") == "method-clarification-needed"):
                return ident, {"status": "partial", "reason": "methodological_challenge_incomplete",
                               "output": output}, None
            status = output.get("status")
            if isinstance(status, str) and status in NONCOMPLETE_OUTPUTS and not (
                    status == "no_matching_evidence" and task.get("accept_no_match") is True):
                return ident, {"status": "partial", "reason": status, "output": output}, None
            if any(output.get(key) is None for key in _strings(task, "requires_output")):
                raise ValueError("stage did not satisfy its output contract")
            output_hash = _hash(output)
        except (ValueError, KeyError, TypeError, ImportError, ArithmeticError):
            return ident, {"status": "failed", "reason": "stage_input_or_output_contract", "attempts": 1}, None
        source_scope = sorted([row["id"], row["version"]] for row in used)
        receipt = {"input": _hash(payload), "output": output_hash, "sources": source_scope}
        identical = previous.get(ident) == receipt
        return ident, {"status": "complete", "output": output, "artifact": task["artifact"],
                       "owner": task["owner"], "evidence_origins": sorted(_origins(used, sources)),
                       "execution": "replayed_verified" if identical else "computed"}, receipt

    for layer in waves:
        ready = []
        for ident in layer:
            task = stages[ident]
            deps = task.get("depends_on", [])
            if not _visible(task, data):
                results[ident] = {"status": "blocked", "reason": "stage_scope_not_authorized"}
                continue
            if any(results[dependency]["status"] != "complete" for dependency in deps):
                results[ident] = {"status": "blocked", "reason": "upstream_incomplete"}
                continue
            required = [_key(ref) for ref in _rows(task, "source_refs")]
            if len(required) != len(set(required)):
                raise ValueError("duplicate stage source reference")
            if any(key not in sources for key in required):
                results[ident] = {"status": "blocked", "reason": "required_source_unavailable"}
                continue
            if set(_resolve_reuse_lineage({key: sources[key] for key in required})) != set(required):
                results[ident] = {"status": "blocked", "reason": "stage_source_ancestry_incomplete"}
                continue
            used = [sources[key] for key in required]
            try:
                payload = _stage_input(task, used, results, scope)
            except ValueError:
                results[ident] = {"status": "failed", "reason": "unresolved_handoff", "attempts": 0}
                continue
            if not _scoped_content(payload, scope):
                results[ident] = {"status": "blocked", "reason": "embedded_evidence_not_authorized"}
                continue
            size = len(json.dumps(payload, ensure_ascii=False).encode())
            if spent + size > size_limit:
                results[ident] = {"status": "blocked", "reason": "context_budget"}
                continue
            if task.get("review_gate"):
                review_digest = _hash([run_key, ident, payload, {dep: receipts[dep] for dep in deps}])
                approval = approvals.get(ident, {})
                if approval.get("digest") != review_digest:
                    results[ident] = {"status": "blocked", "reason": "human_review_required",
                                      "review_digest": review_digest}
                    continue
            spent += size
            ready.append((ident, task, payload, used))
        if len(ready) > 1:
            with ThreadPoolExecutor(max_workers=min(4, len(ready))) as pool:
                layer_results = list(pool.map(execute, ready))
        else:
            layer_results = [execute(item) for item in ready]
        dispatches += len(ready)
        events.append({"eligible": layer, "dispatched": [item[0] for item in ready], "parallel": len(ready) > 1})
        for ident, result, receipt in layer_results:
            # Propagate shared evidence roots across handoffs, independent of how many workers reused them.
            inherited = {origin for dep in stages[ident].get("depends_on", [])
                         for origin in results[dep].get("evidence_origins", [])}
            if receipt:
                results[ident] = result | {"evidence_origins": sorted(inherited | set(result["evidence_origins"]))}
                receipts[ident] = receipt
                if ident in approvals:
                    results[ident]["review_receipt"] = approvals[ident]
                output = result["output"]
                for key in ("challenge_ledger", "contradictions", "disagreements", "alternative_readings"):
                    if output.get(key):
                        disagreements.append({"stage": ident, "field": key, "content": output[key]})
            else:
                results[ident] = result
    complete = sum(row["status"] == "complete" for row in results.values())
    partial = any(row["status"] in {"complete", "partial"} for row in results.values())
    return {
        "status": "complete" if complete == len(stages) else "partial" if partial else "blocked",
        "mode": mode, "owner": owner, "request": request,
        "orchestration_plan": {"layers": waves, "stages": {
            ident: {key: task.get(key) for key in ("skill_id", "owner", "artifact", "depends_on",
                                                   "requires_output", "review_gate")} for ident, task in stages.items()},
            "scope": scope, "context_limit": size_limit,
            "retry_policy": "Pure stages can replay against current scope. Failed inputs need correction."},
        "stages": results, "events": events, "context_bytes": spent, "dispatches": dispatches,
        "evidence_origins": sorted({origin for value in results.values() for origin in value.get("evidence_origins", [])}),
        "disagreements": disagreements, "checkpoint": {"run_key": run_key, "receipts": receipts},
    }


HANDLERS = {"R057": knowledge_graph, "R070": orchestrate}
