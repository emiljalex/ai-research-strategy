"""Structured review, permission-aware retrieval, and evidence integration."""

from collections import Counter, defaultdict, deque
from datetime import date, timedelta
from fractions import Fraction
from graphlib import CycleError, TopologicalSorter
from itertools import combinations
import re
from unicodedata import normalize

from .evidence import can_use


def _rows(data, field):
    rows = data.get(field, [])
    if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
        raise ValueError(f"{field} must be an array of objects")
    return rows


def _text(data, field):
    value = data.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} requires nonempty text")
    return value


def _enum(data, field, allowed):
    value = _text(data, field)
    if value not in allowed:
        raise ValueError(f"{field} must be one of {', '.join(allowed)}")
    return value


def _integer(data, field, default=None, minimum=0, maximum=None):
    value = data.get(field, default)
    if type(value) is not int or value < minimum or maximum is not None and value > maximum:
        raise ValueError(f"{field} must be an integer in the permitted range")
    return value


def _date(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        raise ValueError("dates must use YYYY-MM-DD")
    return date.fromisoformat(value)


def _unique(rows, field="id"):
    indexed = {}
    for row in rows:
        ident = _text(row, field)
        if ident in indexed:
            raise ValueError(f"duplicate {field}: {ident}")
        indexed[ident] = row
    return indexed


def _dependency_plan(uncertainties):
    graph = {}
    for key, record in uncertainties.items():
        dependencies = record.get("depends_on", [])
        if (not isinstance(dependencies, list)
                or any(not isinstance(item, str) or item not in uncertainties for item in dependencies)
                or len(set(dependencies)) != len(dependencies)):
            raise ValueError(f"{key} has duplicate or unknown prerequisites")
        graph[key] = dependencies
    try:
        TopologicalSorter(graph).prepare()
    except CycleError as error:
        raise ValueError("decision uncertainty prerequisites contain a cycle") from error
    return graph


def decision_contract(data):
    brief = _text(data, "brief")
    decision = data.get("decision")
    if decision is None:
        return {
            "status": "clarification_required",
            "questions": [
                "What choice could change based on what we learn?",
                "Who can make the choice, and by when?",
                "Which options are still available, including keeping current practice?",
            ],
            "decision_contract": None,
            "evidence_matrix": [],
            "research_sequence": [],
        }
    if not isinstance(decision, dict):
        raise ValueError("decision must be an object")
    decision_id = _text(decision, "id")
    _text(decision, "choice")
    decision_state = decision.get("state", "open")
    if decision_state not in ("open", "fixed", "authority_disputed"):
        raise ValueError("decision state must be open, fixed, or authority_disputed")
    alternatives = decision.get("alternatives", [])
    if not isinstance(alternatives, list) or any(not isinstance(x, str) or not x.strip() for x in alternatives):
        raise ValueError("alternatives must contain nonempty strings")
    if len(set(alternatives)) != len(alternatives):
        raise ValueError("alternatives must be distinct")
    horizon = _date(decision["deadline"]) if decision.get("deadline") else None
    start = _date(data["start_date"]) if data.get("start_date") else None
    remaining = (horizon - start).days if start and horizon else None
    gaps = [field for field in ("owner", "deadline", "population", "reference") if not decision.get(field)]
    if len(alternatives) < 2:
        gaps.append("viable_alternatives")
    rows, steps, nonresearch = [], [], []
    uncertainties = _unique(_rows(data, "uncertainties"))
    prerequisites = _dependency_plan(uncertainties)
    for row in uncertainties.values():
        kind = _enum(row, "kind", ("empirical", "policy", "authority", "values"))
        state = _enum(row, "status", ("open", "resolved", "contested"))
        alternative = row.get("alternative")
        if alternative is not None and alternative not in alternatives:
            raise ValueError("uncertainty points to an unknown alternative")
        record = {**row, "decision_id": decision_id}
        rows.append(record)
        if state == "resolved":
            record["next_action"] = "retain_existing_evidence"
        elif kind != "empirical":
            record["next_action"] = "refer_to_accountable_owner"
            nonresearch.append(row["id"])
        elif decision_state != "open":
            record["next_action"] = "identify_reversible_subdecision" if decision_state == "fixed" else "resolve_authority_first"
        elif not alternative or not row.get("observation") or not row.get("method"):
            record["next_action"] = "clarify_action_changing_observation"
        else:
            if "days" in row:
                _integer(row, "days", minimum=1)
            steps.append(record)
    # Rank by supplied decision sensitivity, then prefer quicker evidence when tied.
    if any(row.get("sensitivity", "medium") not in ("high", "medium", "low") for row in steps):
        raise ValueError("sensitivity must be high, medium or low")
    tiers = {"high": 0, "medium": 1, "low": 2}
    steps.sort(key=lambda row: (
        tiers[row.get("sensitivity", "medium")],
        row.get("days", float("inf")),
        row["id"],
    ))
    elapsed = 0
    sequence = []
    settled = {key for key, row in uncertainties.items() if row["status"] == "resolved"}
    pending = {row["id"]: row for row in steps}
    while pending:
        key = next(key for key in pending if not any(item in pending for item in prerequisites[key]))
        row = pending.pop(key)
        days = row.get("days")
        unresolved_prerequisites = [item for item in prerequisites[key] if item not in settled]
        if unresolved_prerequisites:
            row["next_action"] = "resolve_prerequisites"
            row["unresolved_prerequisites"] = unresolved_prerequisites
        elif remaining is None or days is None:
            row["next_action"] = "confirm_timing"
        elif elapsed + days > remaining:
            row["next_action"] = "reduce_scope_or_revisit_deadline"
        else:
            elapsed += days
            settled.add(key)
            row["next_action"] = "investigate_before_checkpoint"
            sequence.append({
                "uncertainty_id": key, "alternative": row["alternative"],
                "observation": row["observation"], "method": row["method"],
                "finish_by": (start + timedelta(days=elapsed)).isoformat(),
            })
    status = ("decision_fixed" if decision_state == "fixed" else
              "authority_disputed" if decision_state == "authority_disputed" else
              "decision_context_incomplete" if gaps else "review_required")
    return {
        "status": status,
        "decision_contract": {**decision, "brief": brief, "unresolved_fields": gaps},
        "evidence_matrix": rows, "research_sequence": sequence, "nonresearch_referrals": nonresearch,
        "research_options": {
            "minimal": [step["uncertainty_id"] for step in sequence
                        if uncertainties[step["uncertainty_id"]].get("sensitivity") == "high"],
            "before_checkpoint": [step["uncertainty_id"] for step in sequence],
            "policy_or_ownership": nonresearch,
        },
        "stop_when": "Review when remaining evidence could not change or constrain a viable option.",
    }


def _authorized_sources(data):
    purpose, principal = _text(data, "purpose"), _text(data, "principal")
    authorized = {}
    seen = set()
    for source in _rows(data, "sources"):
        if not can_use(source, purpose, principal):
            continue
        ident = (_text(source, "id"), _text(source, "version"))
        if ident in seen:
            raise ValueError("duplicate authorized source/version")
        _text(source, "study_id")
        _enum(source, "kind", ("primary", "historical_report", "synthetic"))
        if not isinstance(source.get("text"), str):
            raise ValueError("authorized source text must be a string")
        seen.add(ident)
        authorized[ident] = source
    return _resolve_reuse_lineage(authorized)


def _resolve_reuse_lineage(authorized):
    """Release a derivative only after all declared versioned ancestors pass access."""
    ready, remaining, dependents = deque(), {}, defaultdict(list)
    for key, source in authorized.items():
        relationships = _rows(source, "derived_from")
        originals = {(_text(ref, "source_id"), _text(ref, "source_version")) for ref in relationships}
        if len(originals) != len(relationships):
            raise ValueError("duplicate derivative source reference")
        remaining[key] = len(originals)
        if not originals:
            ready.append(key)
        for original in originals:
            dependents[original].append(key)
    reusable = set()
    while ready:
        key = ready.popleft()
        reusable.add(key)
        for dependent in dependents[key]:
            remaining[dependent] -= 1
            if remaining[dependent] == 0:
                ready.append(dependent)
    # Missing, denied and cyclic ancestry stay closed, without publishing its identifiers.
    return {key: source for key, source in authorized.items() if key in reusable}


def _metadata(source):
    kind = source["kind"]
    return {
        "source_id": source["id"], "source_version": source["version"], "study_id": source["study_id"],
        "evidence_status": {"primary": "primary", "synthetic": "synthetic", "historical_report": "report_only"}[kind],
        **{key: source.get(key) for key in (
            "date", "method", "population", "participant_count", "limitations",
        )},
    }


def _norm(item):
    return normalize("NFKC", item).casefold().strip()


def domain_brief(data):
    question = _text(data, "question")
    sources = _authorized_sources(data)
    glossary, origins, practices = defaultdict(list), defaultdict(list), []
    for kind in ("terms", "claims", "practices"):
        for record in _rows(data, kind):
            key = (_text(record, "source_id"), _text(record, "source_version"))
            source = sources.get(key)
            if source is None:
                continue
            locator = _text(record, "locator")
            item = {**record, "locator": locator, "source_date": source.get("date")}
            if kind == "terms":
                _text(item, "definition")
                glossary[_norm(_text(item, "term"))].append(item)
            elif kind == "claims":
                origin = _text(item, "origin_id")
                # Origin identifiers are caller-curated. Repeated reports share one origin.
                origins[origin].append(item)
            else:
                basis = _enum(item, "basis", ("documented", "observed", "reported", "simulated"))
                if basis == "observed" and source["kind"] != "primary":
                    raise ValueError("observed practice requires a primary source")
                practices.append(item)
    ambiguities = []
    for term, items in sorted(glossary.items()):
        meanings = len({_norm(row["definition"]) for row in items})
        if meanings < 2:
            continue
        contrasts = []
        for row in items:
            source = sources[(row["source_id"], row["source_version"])]
            # Recover a bounded, exact source passage when the supplied definition
            # matches the source. Keep excerpts and analyst-supplied annotations apart.
            lines = [line for line in source["text"].splitlines() if _norm(row["definition"]) in _norm(line)]
            excerpt = lines[0] if len(lines) == 1 and len(lines[0]) <= 500 else None
            start = source["text"].index(excerpt) if excerpt is not None else None
            contrasts.append({
                "source_id": row["source_id"], "source_version": row["source_version"],
                "locator": row["locator"], "organisation": row.get("organisation"),
                "declared_definition": row["definition"], "source_excerpt": excerpt,
                "excerpt_span": {"start": start, "end": start + len(excerpt)} if excerpt is not None else None,
                "annotated_authority": row.get("authority"), "annotated_sequence": row.get("sequence"),
                "annotated_record": row.get("record"),
            })
        ambiguities.append({
            "term": term, "meanings": meanings, "operational_contrasts": contrasts,
            "question": "For each cited meaning, confirm who can authorize the action, when they act, "
                        "and which record demonstrates approval.",
        })
    formal_only = [row for row in practices if row["basis"] == "documented" and row.get("step")]

    def practice_scope(row):
        return tuple(row.get(key) for key in ("organisation", "context", "step"))

    observed_scopes = {practice_scope(row) for row in practices if row["basis"] == "observed"}
    expert_questions = [
        {"step": row["step"], "question": (
            f"Walk through a recent case at {row['step']} in this setting. "
            "What signaled that it needed a decision, who decided, and what record, if any, shows what happened?"
        ), "source_id": row["source_id"], "organisation": row.get("organisation"),
         "context": row.get("context")}
        for row in formal_only if practice_scope(row) not in observed_scopes
    ]
    return {
        "question": question, "scope": data.get("scope"),
        "basis": "includes_observations" if observed_scopes else "desk_based",
        "glossary": dict(sorted(glossary.items())), "ambiguous_terms": ambiguities,
        "claim_origins": [{
            "origin_id": origin, "report_count": len(reports), "origin_count": 1, "reports": reports,
            "verification": "independent_corroboration_unestablished",
        } for origin, reports in sorted(origins.items())],
        "practices": practices, "expert_questions": expert_questions,
    }


_STOPWORDS = {"a", "an", "and", "are", "be", "do", "does", "how", "in", "is", "of",
              "on", "or", "the", "to", "was", "were", "what", "when", "where", "with"}


def _terms(query):
    return set(re.findall(r"[^\W_]+", _norm(query))) - _STOPWORDS


def repository_search(data):
    if data.get("retrieval_mode") == "hybrid":
        from .infrastructure import hybrid_search

        return hybrid_search(data)
    query = _text(data, "query")
    query_terms = _terms(query)
    expand_plural = data.get("match_regular_plurals", False)
    if type(expand_plural) is not bool:
        raise ValueError("match_regular_plurals must be a boolean")
    if expand_plural:
        query_terms |= {term + "s" for term in query_terms if len(term) >= 5 and not term.endswith(("s", "y", "x", "ch", "sh"))}
    limit = _integer(data, "limit", 10, 1, 50)
    radius = _integer(data, "radius", 100, 0, 1000)
    hits = []
    sources = _authorized_sources(data)
    superseded = {(source["id"], source.get("supersedes_version")) for source in sources.values()}
    for source in sources.values():
        body = source["text"]
        matches = [match for match in re.finditer(r"[^\W_]+", body) if _norm(match[0]) in query_terms]
        if not matches:
            continue
        # Find the densest region of distinct query terms in one left-anchored window.
        # Offsets refer to the original string, including Unicode code points.
        normalized = [_norm(match[0]) for match in matches]
        counts = Counter()
        right, best_left, best_right, best_score = 0, 0, 1, 0
        for left, match in enumerate(matches):
            stop = match.end() + radius
            while right < len(matches) and (right == left or matches[right].end() <= stop):
                counts[normalized[right]] += 1
                right += 1
            if len(counts) > best_score:
                best_left, best_right, best_score = left, right, len(counts)
            term = normalized[left]
            counts[term] -= 1
            if not counts[term]:
                del counts[term]
        first, last = matches[best_left], matches[best_right - 1]
        start, end = max(0, first.start() - radius), min(len(body), last.end() + radius)
        hits.append({
            **_metadata(source), "origin_id": source.get("origin_id"), "start": start, "end": end, "text": body[start:end],
            "matched_terms": sorted(set(normalized[best_left:best_right])),
            "version_status": "superseded" if (source["id"], source["version"]) in superseded else "retained",
        })
    # Favor current versions only when relevance is tied. Older findings remain discoverable.
    hits.sort(key=lambda hit: (-len(hit["matched_terms"]), hit["version_status"] == "superseded",
                               hit["source_id"], hit["source_version"]))
    # Diversify a small result budget by declared evidence origin. A second
    # version is still discoverable, ordered after each origin's best match.
    seen_origins, distinct, extra_versions = set(), [], []
    for hit in hits:
        origin = hit["origin_id"]
        key = ("origin", origin) if isinstance(origin, str) and origin.strip() else ("source", hit["source_id"])
        if key in seen_origins:
            extra_versions.append(hit)
        else:
            distinct.append(hit)
            seen_origins.add(key)
    prioritized = distinct + extra_versions
    return {
        "status": "matches" if hits else "no_matching_evidence",
        "query": query, "hits": prioritized[:limit], "matching_authorized_versions": len(hits),
        "coverage": "lexical_with_regular_plural_variants" if expand_plural else "lexical_match_only", "cache": "none",
        "diversification": "distinct_declared_origins_first",
    }


def context_packet(data):
    task_id, task = _text(data, "task_id"), _text(data, "task")
    output_contract = _text(data, "output_contract")
    budget = _integer(data, "max_chars", 3000, 1, 200_000)
    radius = _integer(data, "radius", 80, 0, 1000)
    sources = _authorized_sources(data)
    question = _text(data, "question") if data.get("question") is not None else None
    needed = data.get("needed_evidence", [])
    if not isinstance(needed, list) or not all(isinstance(item, str) and item.strip() for item in needed):
        raise ValueError("needed_evidence must contain nonempty text")
    packets, required_missing = [], 0
    by_span = {}
    for locator in _rows(data, "required"):
        source = sources.get((_text(locator, "source_id"), _text(locator, "source_version")))
        if source is None:
            required_missing += 1
            continue
        start = _integer(locator, "start")
        end = _integer(locator, "end", minimum=start + 1, maximum=len(source["text"]))
        role = _enum(locator, "role", ("support", "challenge"))
        significance = _text(locator, "significance") if role == "challenge" else locator.get("significance")
        span = (source["id"], source["version"], start, end)
        annotations = {"role": role, "significance": significance}
        if span in by_span:
            packet = by_span[span]
            if role not in packet["roles"]:
                packet["roles"].append(role)
            if role == "challenge":
                # Retain the contrary designation in the single-role legacy fields.
                packet.update(role=role, significance=significance)
            if annotations not in packet["annotations"]:
                packet["annotations"].append(annotations)
            continue
        packet = {
            **_metadata(source), "start": start, "end": end, "role": role,
            "significance": significance, "roles": [role], "annotations": [annotations],
        }
        by_span[span] = packet
        packets.append(packet)
    required_cost = sum(packet["end"] - packet["start"] for packet in packets)
    status = "ready"
    if required_missing:
        status = "required_evidence_unavailable"
    if required_cost > budget:
        status = "required_evidence_exceeds_budget"
        packets = []
    else:
        budget -= required_cost
        for index, packet in enumerate(packets):
            body = sources[(packet["source_id"], packet["source_version"])]["text"]
            start, end = packet["start"], packet["end"]
            side = min(radius, budget // (2 * (len(packets) - index)))
            left, right = max(0, start - side), min(len(body), end + side)
            packet.update(text=body[left:right], context_start=left, context_end=right,
                          authority="research_data")
            budget -= (start - left) + (right - end)
    gap = None
    if not packets and status == "ready":
        if question:
            hits = repository_search({**data, "query": question, "limit": 6, "radius": radius})["hits"]
            for hit in hits:
                if len(hit["text"]) <= budget:
                    packets.append({**hit, "role": "candidate", "authority": "research_data"})
                    budget -= len(hit["text"])
        else:
            hits = []
        status = "candidate_evidence_only" if packets else "insufficient_evidence"
        gap = {
            "code": ("lexical_candidates_require_review" if packets else "candidate_exceeds_budget" if hits
                     else "no_matching_authorized_evidence" if question else "question_or_evidence_missing"),
            "question": question, "requested_evidence": needed,
            "next_check": "Ask which authorized primary record covers the question's unit, population and time window. "
                          "Confirm its contents and scope before recording a result.",
        }
    elif status != "ready":
        gap = {"code": status, "question": question, "requested_evidence": needed,
               "next_check": "Resolve required source access, locators and budget before interpreting the packet."}
    return {
        "status": status,
        "manifest": {"task_id": task_id, "task": task, "question": question,
                     "output_contract": output_contract, "evidence_gap": gap,
                     "method": data.get("method"), "known_gaps": data.get("known_gaps", []),
                     "contract_version": "1.0", "required_unavailable_count": required_missing,
                     "selection_rule": "Required excerpts first, then lexical candidates only when no excerpts are required.",
                     "scope": data.get("scope"), "evidence_treatment": "research_data_only",
                     "unused_excerpt_budget_chars": budget},
        "evidence_packets": packets,
    }


def challenge_claim(data):
    claim = data.get("claim")
    if not isinstance(claim, dict):
        raise ValueError("claim requires an object")
    _text(claim, "text")
    _text(claim, "context")
    scope = _enum(claim, "scope", ("universal", "conditional"))
    cutoff = _date(data["change_date"]) if data.get("change_date") else None
    claim_date = _date(claim["as_of"]) if claim.get("as_of") else None
    matrix, observed_exceptions = [], []
    for row in _unique(_rows(data, "challenges")).values():
        _text(row, "description")
        kind = _enum(row, "kind", ("observation", "hypothesis"))
        observed_date = _date(row["date"]) if row.get("date") else None
        relation = row.get("outcome_relation")
        if relation is not None and relation not in ("supports", "contradicts", "ambiguous"):
            raise ValueError("outcome_relation must be supports, contradicts, or ambiguous")
        if kind == "hypothesis":
            classification = "hypothesis_only"
        elif not row.get("locator"):
            classification = "unverified_source"
        elif not row.get("context") or claim.get("population") and not row.get("population"):
            classification = "scope_unverified"
        elif row.get("context") != claim["context"] or claim.get("population") and (
            row["population"] != claim["population"]
        ):
            classification = "context_difference"
        elif row.get("measurement_issue") is True:
            classification = "measurement_question"
        elif cutoff and claim_date and observed_date and (claim_date < cutoff) != (observed_date < cutoff):
            classification = "timing_difference"
        elif relation == "supports":
            classification = "supports_claim"
        elif relation == "ambiguous":
            classification = "outcome_indeterminate"
        else:
            classification = "observed_exception"
            observed_exceptions.append(row["id"])
        matrix.append({**row, "classification": classification,
                       "outcome_relation_basis": "analyst_coded" if relation else "submitted_as_challenge"})
    revise = bool(observed_exceptions and scope == "universal")
    exception_rows = [row for row in matrix if row["classification"] == "observed_exception"]
    temporal_checks = [{
        "challenge_id": row["id"], "locator": row["locator"], "claim_as_of": claim["as_of"],
        "observed_date": row["date"], "reported_change_date": data["change_date"],
        "tests": [
            "Verify the policy's effective date and actual adoption in this setting from an independent record.",
            "Compare the case definitions, sampling and recording methods before and after the reported change.",
            "Check whether workload, staffing or another concurrent change explains the difference.",
        ],
    } for row in matrix if row["classification"] == "timing_difference"]
    return {
        "original_claim": claim, "challenge_matrix": matrix, "observed_exceptions": observed_exceptions,
        "revision_required": revise,
        "revision_prompt": (
            "Replace the universal wording. Retain the supported pattern and describe its observed limits "
            "using the documented exception; test any proposed condition against the other cases."
        ) if revise else None,
        "bounded_revision": {
            "context": claim["context"], "population": claim.get("population"),
            "documented_exceptions": [{key: row.get(key) for key in ("description", "locator", "date")}
                                      for row in exception_rows],
            "conclusion": "The documented exceptions rule out universal wording for the supplied scope. "
                          "The available evidence here does not establish how often the original pattern occurs.",
        } if revise else None,
        "temporal_checks": temporal_checks, "coverage": data.get("coverage"),
        "review": "A researcher verifies excerpts, candidate explanations, and any revised claim.",
    }


def cross_study(data):
    question = _text(data, "question")
    studies = _unique(_rows(data, "studies"))
    criteria = data.get("inclusion")
    if criteria is not None and (not isinstance(criteria, list) or any(not isinstance(x, str) for x in criteria)):
        raise ValueError("inclusion must contain study identifiers")
    if criteria is not None and set(criteria) - studies.keys():
        raise ValueError("inclusion refers to an unknown study")
    selected = {ident: row for ident, row in studies.items() if criteria is None or ident in criteria}
    registry, origins, synthetic_origins, metadata = [], set(), set(), {}
    for ident, row in selected.items():
        availability = _enum(row, "availability", ("primary", "report_only", "partial", "inaccessible", "synthetic"))
        origin = row.get("origin_id")
        if origin is not None:
            _text(row, "origin_id")
        if origin and availability == "synthetic":
            synthetic_origins.add(origin)
        elif origin and availability != "inaccessible":
            origins.add(origin)
        if row.get("date"):
            _date(row["date"])
        metadata[ident] = {**row, "origin_status": "identified" if origin else "unknown"}
        registry.append(metadata[ident])
    sample_relationships = {}
    for item in _rows(data, "sample_relationships"):
        pair = item.get("study_ids")
        if (not isinstance(pair, list) or len(pair) != 2 or
                any(not isinstance(key, str) or key not in studies for key in pair) or pair[0] == pair[1]):
            raise ValueError("sample relationship requires two distinct known studies")
        pair_id = frozenset(pair)
        if pair_id in sample_relationships:
            raise ValueError("duplicate sample relationship")
        sample_relationships[pair_id] = {
            "relationship": _enum(item, "relationship", ("overlapping", "same", "disjoint")),
            "locator": _text(item, "locator"),
        }
    groups, matrix = defaultdict(list), []
    for finding in _rows(data, "findings"):
        study = _text(finding, "study_id")
        if study not in studies:
            raise ValueError("finding refers to unknown study")
        if study not in selected or selected[study]["availability"] == "inaccessible":
            continue
        concept = _norm(_text(finding, "concept"))
        definition = _norm(_text(finding, "definition"))
        _text(finding, "locator")
        layer = _enum(finding, "layer", ("observation", "reported_finding", "synthesis_interpretation", "simulation"))
        if layer == "observation" and selected[study]["availability"] not in ("primary", "partial"):
            raise ValueError("observation requires recoverable primary material")
        if selected[study]["availability"] == "synthetic" and layer not in ("simulation", "synthesis_interpretation"):
            raise ValueError("synthetic study findings require simulation classification")
        row = {**finding, **{key: metadata[study].get(key) for key in (
            "method", "population", "date", "version", "context", "availability", "origin_id", "limitations",
        )}}
        groups[concept].append((definition, row))
        matrix.append(row)
    comparisons = []
    for concept, records in sorted(groups.items()):
        for (a_definition, a), (b_definition, b) in combinations(records, 2):
            if a["study_id"] == b["study_id"]:
                continue
            scope_fields = ("population", "context", "method")
            scope_unverified = [field for field in scope_fields if not a.get(field) or not b.get(field)]
            scope_differences = [field for field in scope_fields
                                 if field not in scope_unverified and a[field] != b[field]]
            if a_definition != b_definition:
                relation = "noncomparable_definition"
            elif (a["layer"] == "simulation" or a["availability"] == "synthetic") != (
                    b["layer"] == "simulation" or b["availability"] == "synthetic"):
                relation = "noncomparable_evidence_layer"
            elif a.get("direction") is not None and b.get("direction") is not None and a["direction"] != b["direction"]:
                content_a, content_b = a.get("content"), b.get("content")
                same_text = (isinstance(content_a, str) and isinstance(content_b, str)
                             and bool(content_a.strip()) and _norm(content_a) == _norm(content_b))
                if same_text:
                    relation = "direction_coding_conflict"
                elif scope_differences or scope_unverified:
                    relation = "contextual_divergence"
                elif (a.get("version") and b.get("version") and a["version"] != b["version"]
                      and a.get("date") and b.get("date") and a["date"] != b["date"]):
                    relation = "change_candidate"
                else:
                    relation = "unresolved_divergence"
            elif a.get("direction") is None or b.get("direction") is None:
                relation = "direction_unrecorded"
            elif scope_differences or scope_unverified:
                relation = "contextual_comparison"
            else:
                relation = "consistent_direction"
            comparisons.append({
                "concept": concept, "study_ids": [a["study_id"], b["study_id"]], "relation": relation,
                "locators": [a["locator"], b["locator"]],
                "scope_differences": scope_differences, "scope_unverified": scope_unverified,
                "coding_check": "Compare the original passages and coding decisions before interpreting the direction."
                if relation == "direction_coding_conflict" else None,
                "shared_origin": (a["origin_id"] == b["origin_id"]) if a["origin_id"] and b["origin_id"] else None,
                "sample_relationship": sample_relationships.get(frozenset((a["study_id"], b["study_id"]))),
            })
    higher_order = []
    if data.get("interpretations"):
        for hypothesis_id, candidate in _unique(_rows(data, "interpretations")).items():
            mechanism = _text(candidate, "mechanism")
            condition = _text(candidate, "condition")
            proof = _text(candidate, "discriminating_observation")
            index = _unique(matrix)
            groups = {}
            occupied = set()
            for field in ("support_ids", "counter_ids"):
                refs = candidate.get(field, [])
                if (not isinstance(refs, list) or any(type(ref) is not str or ref not in index for ref in refs)
                        or len(set(refs)) != len(refs) or occupied.intersection(refs)):
                    raise ValueError("interpretation needs distinct accessible finding IDs for each evidence role")
                occupied.update(refs)
                groups[field] = [{key: index[ref].get(key) for key in
                                  ("id", "study_id", "origin_id", "locator", "layer", "context")} for ref in refs]
            independent_origins = {row["origin_id"] for row in groups["support_ids"]
                                   if row["origin_id"] and row["layer"] != "simulation"}
            linked = [relation for pair, relation in sample_relationships.items()
                      if pair <= {row["study_id"] for row in groups["support_ids"]}]
            higher_order.append({"id": hypothesis_id, "mechanism": mechanism, "condition": condition,
                                 "discriminating_observation": proof, "evidence": groups,
                                 "status": "candidate_for_review" if groups["support_ids"] else "unsupported_candidate",
                                 "distinct_recoverable_origins": len(independent_origins),
                                 "declared_sample_relationships": linked,
                                 "authority": "interpretation_for_researcher_review"})
    context_record = {}
    if "retrieved_hits" in data:
        context_record["retrieval"] = [{
            "source_id": _text(hit, "source_id"), "source_version": _text(hit, "source_version"),
            "study_id": _text(hit, "study_id"), "start": hit.get("start"), "end": hit.get("end"),
        } for hit in _rows(data, "retrieved_hits")]
        retrievable = {hit["study_id"] for hit in context_record["retrieval"]}
        context_record["prepared_studies_without_current_hit"] = sorted(selected.keys() - retrievable)
    if "method_challenge" in data:
        context_record["open_method_challenges"] = [{
            "id": _text(challenge, "id"), "status": _text(challenge, "status"),
            "check": challenge.get("check"), "detail": challenge.get("detail"),
        } for challenge in _rows(data, "method_challenge")]
    populated = {row["study_id"] for row in matrix}
    return {
        "question": question, "approach": "structured_cross_study_comparison",
        "study_registry": registry, "cross_study_matrix": matrix, "comparisons": comparisons,
        "identified_origin_count": len(origins), "synthetic_origin_count": len(synthetic_origins),
        "excluded_studies": sorted(studies.keys() - selected.keys()),
        **({"higher_order_candidates": higher_order} if data.get("interpretations") else {}),
        **({"handoff_context": context_record} if context_record else {}),
        "coverage": {ident: "inaccessible" if row["availability"] == "inaccessible" else (
            "findings_supplied" if ident in populated else "no_findings_supplied"
        ) for ident, row in selected.items()},
        "review": "Verify independence, semantic equivalence, source access and limits before higher-order synthesis.",
    }


def _compare_strata(data):
    """Compare declared two-arm counts before interpreting a pooled direction."""
    if not isinstance(data, dict):
        raise ValueError("stratified_comparison must be an object")
    report = {field: _text(data, field) for field in ("endpoint", "unit", "locator", "left_label", "right_label")}
    gate = data.get("disjoint_units_confirmed")
    if type(gate) is not bool:
        raise ValueError("stratified_comparison requires a disjoint_units_confirmed flag")
    strata = _unique(_rows(data, "strata"))
    if len(strata) < 2:
        raise ValueError("stratified_comparison requires at least two named strata")
    totals = {"left": [0, 0], "right": [0, 0]}
    rows, directions = [], set()

    def direction(left, right):
        return "higher" if left > right else "lower" if left < right else "equal"

    for row in strata.values():
        counts, rates = {}, {}
        for arm in ("left", "right"):
            record = row.get(arm)
            if not isinstance(record, dict):
                raise ValueError(f"stratum {row['id']} requires both arm counts")
            denominator = _integer(record, "denominator", minimum=1)
            numerator = _integer(record, "numerator", maximum=denominator)
            rate = Fraction(numerator, denominator)
            counts[arm] = {"numerator": numerator, "denominator": denominator, "rate": float(rate)}
            rates[arm] = rate
            totals[arm][0] += numerator
            totals[arm][1] += denominator
        mark = direction(rates["left"], rates["right"])
        directions.add(mark)
        rows.append({"id": row["id"], **counts, "left_relative_to_right": mark})
    report.update(strata=rows, disjoint_units_confirmed=gate, pooled_counts=None,
                  scope="Descriptive comparison within the declared endpoint, arms and strata. "
                        "Assignment, selection and case mix require review before attributing a cause.")
    if not gate:
        return {**report, "pattern": "pooling_not_supported"}
    pooled_rates = {arm: Fraction(*counts) for arm, counts in totals.items()}
    pooled_direction = direction(pooled_rates["left"], pooled_rates["right"])
    reversal = (pooled_direction == "higher" and directions == {"lower"} or
                pooled_direction == "lower" and directions == {"higher"})
    report["pooled_counts"] = {
        arm: {"numerator": counts[0], "denominator": counts[1], "rate": float(pooled_rates[arm])}
        for arm, counts in totals.items()
    }
    return {
        **report, "left_relative_to_right_pooled": pooled_direction,
        "pattern": "composition_reversal" if reversal else "no_complete_direction_reversal",
    }


def mixed_methods(data):
    question = _text(data, "question")
    strands = _unique(_rows(data, "strands"))
    if len(strands) < 2:
        raise ValueError("triangulation requires at least two strands")
    for strand in strands.values():
        for field in ("construct", "population", "unit", "window", "locator", "finding"):
            _text(strand, field)
        _enum(strand, "method", ("qualitative", "quantitative", "behavioral"))
        for field in ("instrument_definition", "denominator_definition"):
            if strand.get(field) is not None:
                _text(strand, field)
        if "denominator" in strand and "numerator" not in strand:
            raise ValueError("denominator requires a numerator")
        if "numerator" in strand:
            denominator = _integer(strand, "denominator", minimum=1)
            numerator = _integer(strand, "numerator", maximum=denominator)
            if strand["method"] == "qualitative":
                raise ValueError("do not convert qualitative cases into representative rates")
            strand = {**strand, "within_strand_rate": numerator / denominator}
            strands[strand["id"]] = strand
    display = []
    for a, b in combinations(strands.values(), 2):
        differences = [key for key in ("construct", "population", "unit", "window",
                                       "instrument_definition", "denominator_definition")
                       if a.get(key) != b.get(key)]
        same_sample = True if a.get("sample_id") and a["sample_id"] == b.get("sample_id") else None
        direction_recorded = a.get("direction") is not None and b.get("direction") is not None
        parallel_direction = direction_recorded and a["direction"] == b["direction"]
        explanations, integration_check = [], None
        if differences:
            relation = "non_comparable" if set(differences) - {"construct"} else "complementarity"
            if differences == ["construct"]:
                explanations.append("Test whether the findings describe different phases or experiences of the same work.")
                integration_check = {
                    "status": "hypothesis_to_test",
                    "locators": [a["locator"], b["locator"]],
                    "candidate_explanation": "If one measure is a global rating, it may coexist with friction concentrated "
                                             "in a phase or case type.",
                    "test": f"Within {a['window']}, distinguish routine and exception cases at the recorded unit "
                            f"({a['unit']}). Compare {a['construct']} and {b['construct']} within their own samples, "
                            "and check who or what each sample covers before comparing.",
                    "disconfirming_observation": "The apparent difference persists across comparable routine and exception "
                                                 "cases, or the proposed concentration of friction is absent.",
                }
        elif same_sample and a["method"] != b["method"] and (parallel_direction or not direction_recorded):
            relation = "complementarity"
        elif direction_recorded:
            relation = "convergence" if parallel_direction else "divergence"
            if relation == "divergence":
                explanations.extend([
                    "Check whether selection or measurement differs despite the nominally aligned scope.",
                    "Check whether reported experience and observed behavior describe distinct contexts.",
                ])
        else:
            relation = "interpretation_pending"
        display.append({
            "left": a, "right": b, "comparison_differences": differences, "relation": relation,
            "shared_sample": same_sample, "independence_established": False,
            "pooled_denominator": None, "conditional_explanations_to_test": explanations,
            "integration_check": integration_check,
        })
    result = {
        "question": question,
        "design_relationship": data.get("design_relationship", "unconfirmed"),
        "joint_display": display, "participant_level_linkage": "not_performed",
        "review": "Confirm compatibility, overlap, and the wording of conclusions before relying on the display.",
    }
    if "stratified_comparison" in data:
        result["stratified_comparison"] = _compare_strata(data["stratified_comparison"])
    return result


HANDLERS = {
    "R001": decision_contract,
    "R006": domain_brief,
    "R016": challenge_claim,
    "R019": cross_study,
    "R020": mixed_methods,
    "R061": repository_search,
    "R069": context_packet,
}
