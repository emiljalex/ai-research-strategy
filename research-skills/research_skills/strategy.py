"""Decision-linked research design, evidence mapping, and methods challenge."""

from collections import defaultdict, deque
from datetime import date
from fractions import Fraction

from .enterprise import choice, count, ids, items, measure, numbered, present, text
from .evidence import can_use


INFERENCES = ("description", "explanation", "estimation", "comparison", "causal-effect")
METHODS = {
    "interviews": ("Explore experiences and possible mechanisms",
                   "Purposive variation and information depth",
                   "Semistructured guide with rival explanations",
                   "Compare accounts across cases; examine disconfirmations"),
    "field-observation": ("Describe observed work and context",
                          "Variation across accessible roles, events and shifts",
                          "Contextual observation guide with timing and exceptions",
                          "Trace observed sequences and record inaccessible intervals"),
    "survey": ("Estimate a defined measure over a sampled population",
               "Sampling-frame coverage, target precision, and nonresponse",
               "Cognitively pretested instrument with a specified time window",
               "Estimate uncertainty and report sensitivity to nonresponse"),
    "behavioral-analysis": ("Analyze measured behavior in an instrumented frame",
                            "Event coverage, linked units, denominator and missingness",
                            "Versioned event schema and validation extract",
                            "Check denominator, eligibility, and instrumentation before comparisons"),
    "experiment": ("Estimate an effect under a stated assignment and analysis plan",
                   "Prospective power, assignment unit, interference, and attrition",
                   "Assignment protocol, predeclared outcome, and stopping rules",
                   "Analyze by assigned unit with uncertainty and missingness checks"),
    "quasi-experiment": ("Estimate an effect conditional on identifying assumptions",
                         "Comparison overlap, pre-period support, and selection",
                         "Identification protocol with assignment mechanism and sensitivity analyses",
                         "Probe identifying assumptions and competing concurrent changes"),
}


def _object(record, key):
    value = record.get(key, {})
    if not isinstance(value, dict):
        raise ValueError(f"{key} must be an object")
    return value


def _status(record, flag):
    if flag in record and type(record[flag]) is not bool:
        raise ValueError(f"{flag} must be boolean")


def _date(value):
    if (not isinstance(value, str) or len(value) != 10
            or date.fromisoformat(value).isoformat() != value):
        raise ValueError("dates must use YYYY-MM-DD")
    return value


def _sequence_step(question, suffix, method, name, dependency, integration, role, status):
    return {"id": f"{question['id']}:{suffix}", "method": method, "milestone": name,
            "depends_on": dependency, "population": question["population"],
            "recruitment_or_source": question.get("recruitment_or_source", "to confirm"),
            "integration": integration, "owner_role": role, "status": status}


def _choose_method(inference, feasible, access, question):
    preferences = {
        "description": ("field-observation", "interviews", "behavioral-analysis", "survey"),
        "explanation": ("field-observation", "interviews", "behavioral-analysis"),
        "estimation": ("survey", "behavioral-analysis"),
        "comparison": ("behavioral-analysis", "survey", "field-observation", "interviews"),
        "causal-effect": ("experiment", "quasi-experiment"),
    }
    eligible = set(feasible)
    if access.get("representative_frame") is not True:
        eligible.discard("survey")
    if access.get("validated_denominator") is not True and inference == "estimation":
        eligible.discard("behavioral-analysis")
    if access.get("assignment_authorized") is not True:
        eligible.discard("experiment")
    if not present(question, "identification_strategy"):
        eligible.discard("quasi-experiment")
    return next((method for method in preferences[inference] if method in eligible), None)


def _instrument_trace(constructs):
    output = []
    used = set()
    for key, row in constructs.items():
        evidence = ids(row, "evidence_ids")
        for item_id, item in numbered(items(row, "items")).items():
            if item_id in used:
                raise ValueError(f"duplicate survey item ID {item_id}")
            used.add(item_id)
            output.append({"item_id": item_id, "item": text(item, "text"), "construct_id": key,
                           "evidence_ids": evidence, "status": "candidate" if evidence else "untraced"})
    return output


def method_design(data):
    """Choose a scoped design and list the exact dependencies of stronger claims."""
    decision = text(data, "decision")
    access = _object(data, "access")
    for flag in ("representative_frame", "validated_denominator", "assignment_authorized",
                 "ethics_approved", "unfamiliar_construct", "observational_access"):
        _status(access, flag)
    available = ids(data, "available_methods")
    if unknown := set(available).difference(METHODS):
        raise ValueError(f"unsupported methods: {sorted(unknown)}")
    observation_denied = "field-observation" in available and access.get("observational_access") is False
    if observation_denied:
        available = [method for method in available if method != "field-observation"]
    unavailable = set(ids(access, "unavailable_methods"))
    available = [method for method in available if method not in unavailable]
    constructs = numbered(items(data, "constructs"))
    item_trace = _instrument_trace(constructs)
    designs, sequence, contracts = [], [], []
    questions = numbered(items(data, "questions"))
    for ident, question in questions.items():
        inquiry = text(question, "text")
        unit, population = question.get("unit"), question.get("population")
        inference = question.get("inference")
        if inference is not None and inference not in INFERENCES:
            raise ValueError(f"unsupported inference: {inference}")
        if not all(isinstance(value, str) and value.strip() for value in (unit, population, inference)):
            designs.append({"question_id": ident, "question": inquiry, "status": "clarify",
                            "preferred_method": None, "dependencies": ["confirm inference, unit and population"]})
            continue

        missing_context = ids(access, "missing_context").copy()
        if observation_denied and inference in {"description", "explanation"} and not missing_context:
            missing_context.append("direct observation unavailable; design can capture reported work")
        for flag in ("outcome_compatible", "cross_unit_interference"):
            _status(question, flag)
        preferred = _choose_method(inference, available, access, question)
        fallback = (next((method for method in ("field-observation", "interviews", "behavioral-analysis")
                          if method in available), None) if preferred is None else None)
        selected = preferred or fallback
        dependencies = list(ids(question, "dependencies"))
        if access.get("ethics_approved") is not True:
            dependencies.append("confirm permissions, consent and participant burden before collection")
        if inference == "estimation" and preferred is None:
            dependencies.append("establish measurement and a defined sampling frame or validated event denominator")
        design_gates = []
        if inference == "causal-effect":
            if preferred is None:
                dependencies.append("secure a feasible comparison and justify causal identification")
            if not present(question, "target"):
                design_gates.append("specify intervention, comparator, outcome and time horizon")
            if not present(question, "assignment_unit") and preferred == "experiment":
                design_gates.append("specify assignment unit and cross-unit interference")
            if question.get("cross_unit_interference") is True:
                design_gates.append("address cross-unit interference in assignment and analysis")
        if inference in {"causal-effect", "comparison", "estimation"} and question.get("outcome_compatible") is False:
            design_gates.append("reconcile incompatible outcome definitions and missingness before fielding")
        dependencies.extend(design_gates)
        if missing_context:
            dependencies.append("review limits imposed by missing context")
        mixed = preferred == "survey" and (access.get("unfamiliar_construct") is True or bool(constructs))
        discovery = next((method for method in ("interviews", "field-observation") if method in available), None)
        if mixed and not discovery and (not item_trace or any(row["status"] == "untraced" for row in item_trace)):
            dependencies.append("obtain qualitative construct evidence before drafting measurement")
        hard_pause = access.get("ethics_approved") is not True or bool(design_gates)
        stage_status = "proposed-after-confirmation" if hard_pause else "planned"
        if selected:
            aim, sampling, instrument, analysis = METHODS[selected]
            if mixed:
                sequence.extend([
                    _sequence_step(question, "constructs", discovery, "derive and review constructs",
                                   [], "build items from located qualitative evidence", "qualitative lead",
                                   stage_status if discovery else "verify-existing-evidence"),
                    _sequence_step(question, "pretest", "survey", "cognitive pretest and revise items",
                                   [f"{ident}:constructs"], "check interpretation across affected groups",
                                   "survey researcher", stage_status),
                ])
            sequence.append(_sequence_step(
                question, "fielding", selected, "collect or inspect evidence",
                [f"{ident}:pretest"] if mixed else [], "joint display of convergence and disagreement" if mixed
                else "trace permitted conclusions to collected evidence", "research lead",
                "proposed-after-confirmation" if mixed or hard_pause else stage_status,
            ))
            design = {"aim": aim, "sampling_logic": sampling, "instrument": instrument, "analysis": analysis}
        else:
            design = {}
        permitted = ("conditional-design-only" if not selected or hard_pause else
                     "bounded-context-only" if preferred is None or missing_context else
                     "within-declared-design")
        blocked = []
        if inference in {"estimation", "causal-effect"} and (not preferred or hard_pause or missing_context):
            blocked.append("population-estimate" if inference == "estimation" else "causal-effect")
        if inference == "comparison" and design_gates:
            blocked.append("cross-group-comparison")
        if missing_context:
            blocked.append("generalization-to-unobserved-contexts")
        contracts.append({
            "question_id": ident, "target": question.get("target") or inquiry, "inference": inference,
            "unit": unit, "population": population, "claim_scope": permitted, "prohibited_claims": blocked,
            "known_threats": missing_context + ids(question, "threats"),
            "assumptions": ids(question, "assumptions"), "planned_comparisons": items(question, "comparisons"),
            "integration_rule": ("Check fit by construct, population and timing; retain disagreements and "
                                 "noncomparable cells before making combined claims" if mixed else None),
            "revision_triggers": dependencies,
        })
        rejected = [{"method": option, "reason": _rejection(option, inference, access)}
                    for option in available if option != selected][:2]
        designs.append({"question_id": ident, "question": inquiry, "preferred_method": selected,
                        "status": "conditional" if permitted != "within-declared-design" else "candidate",
                        "unit": unit, "rejected_alternatives": rejected, "dependencies": dependencies,
                        "fielding_gate": "qualified researcher review", "item_trace": item_trace if mixed else [],
                        **design})
    return {"method_design": designs, "study_sequence": sequence, "inference_contract": contracts,
            "decision": decision, "design_status": "draft" if questions else "clarify-questions"}


def _rejection(method, inference, access):
    if method == "survey" and access.get("representative_frame") is not True:
        return "Sampling frame and response strategy need review for population estimation"
    if method == "experiment" and access.get("assignment_authorized") is not True:
        return "Prospective assignment is not authorized"
    if method in {"field-observation", "interviews"} and inference in {"causal-effect", "estimation"}:
        return "Useful for context or measurement development; insufficient for the requested inference on its own"
    return "Secondary to the selected design for this inference and access profile"


ASSUMPTION_TYPES = ("fact", "preference", "prediction", "causal", "value", "constraint", "definition",
                    "commitment", "disagreement", "feasibility")
EVIDENCE_STATES = ("documented", "partial", "unverified", "contested", "disconfirmed")
ACTIONS = {
    "fact": "verify documentation", "constraint": "verify rule and decision authority",
    "preference": "test observed choices across affected groups", "prediction": "run a bounded forecast check",
    "causal": "test a discriminating comparison", "value": "seek an accountable value decision",
    "definition": "establish an operational definition", "commitment": "confirm accountable owner",
    "disagreement": "retain rival positions and convene adjudication", "feasibility": "run a reversible feasibility test",
}


def _canonical(assumptions, ident):
    seen = {ident}
    root = ident
    while alias := assumptions[root].get("equivalent_to"):
        if not isinstance(alias, str) or alias not in assumptions or alias in seen:
            raise ValueError(f"invalid equivalent_to chain at {ident}")
        seen.add(alias)
        root = alias
    return root


def _reachable(start, dependencies):
    checked = set()
    stack = list(dependencies[start])
    while stack:
        item = stack.pop()
        if item in checked:
            continue
        checked.add(item)
        stack.extend(dependencies[item])
    return checked


def excavate_assumptions(data):
    """Retain source variants and identify actual circular prerequisites."""
    decision = data.get("decision")
    if decision is not None:
        text(data, "decision")
    rows = numbered(items(data, "assumptions"))
    roots = {ident: _canonical(rows, ident) for ident in rows}
    combined = {}
    dependencies = defaultdict(set)
    for ident, row in rows.items():
        assertion, claim_type = choice(row, "assertion", ("direct", "inferred")), choice(row, "type", ASSUMPTION_TYPES)
        evidence_state = choice({"state": row.get("evidence_status", "unverified")}, "state", EVIDENCE_STATES)
        consequence = choice({"level": row.get("consequence", "unspecified")}, "level",
                             ("high", "medium", "low", "unspecified"))
        reversibility = choice({"state": row.get("reversibility", "unknown")}, "state",
                               ("reversible", "irreversible", "unknown"))
        evidence_ids = ids(row, "evidence_ids")
        source = {"id": ident, "source_id": text(row, "source_id"), "locator": text(row, "locator"),
                  "assertion": assertion, "statement": text(row, "statement"), "origin_id": row.get("origin_id")}
        if source["origin_id"] is not None:
            text(row, "origin_id")
        key = roots[ident]
        if claim_type != rows[key]["type"]:
            raise ValueError(f"equivalent claims {ident} and {key} have different types")
        target = combined.setdefault(key, {"id": key, "type": claim_type, "sources": [], "decision": decision,
                                          "evidence_ids": set(), "evidence_states": set(), "roots": set()})
        deps = ids(row, "depends_on")
        if missing := set(deps).difference(roots):
            raise ValueError(f"unknown assumption dependencies: {sorted(missing)}")
        dependencies[key].update(roots[dep] for dep in deps)
        source["evidence_status"] = evidence_state
        target["sources"].append(source)
        target["evidence_states"].add(evidence_state)
        target["evidence_ids"].update(evidence_ids)
        if source["origin_id"]:
            target["roots"].add(source["origin_id"])
        if key == ident:
            target.update(statement=source["statement"], assertion=assertion, locator=source["locator"],
                          evidence_status=evidence_state, consequence=consequence, reversibility=reversibility,
                          owner=row.get("owner"), disconfirmation=row.get("disconfirmation"),
                          uncertainty_rationale=row.get("uncertainty_rationale"))
    downstream = defaultdict(list)
    cyclic = set()
    for ident in combined:
        for dependency in dependencies[ident]:
            downstream[dependency].append(ident)
        if ident in _reachable(ident, dependencies):
            cyclic.add(ident)
    register, queue = [], []
    for ident, record in combined.items():
        evidence_states = record.pop("evidence_states")
        origins = sorted(record.pop("roots"))
        if "contested" in evidence_states or "disconfirmed" in evidence_states and len(evidence_states) > 1:
            record["evidence_status"] = "contested"
        record["evidence_ids"] = sorted(record["evidence_ids"])
        record["known_origin_ids"] = origins
        record["known_origin_count"] = len(origins)
        record["unknown_origin_reports"] = sum(row["origin_id"] is None for row in record["sources"])
        if record["type"] == "constraint":
            record["disposition"] = ("documented-constraint" if record["evidence_status"] == "documented"
                                     and record["evidence_ids"] else "authority-unresolved")
        elif record["type"] in {"value", "preference"}:
            record["disposition"] = "stakeholder-position"
        else:
            record["disposition"] = "proposition-for-review"
        record["requires_reconstruction_review"] = any(row["assertion"] == "inferred" for row in record["sources"])
        register.append(record)
        if decision and (record["evidence_status"] != "documented" or record["requires_reconstruction_review"]):
            high_impact = record["consequence"] == "high" or record["reversibility"] == "irreversible"
            queue.append({
                "assumption_id": ident, "priority": "decision-critical" if high_impact or ident in cyclic
                or len(downstream[ident]) > 1 else "review" if record["consequence"] != "low" else "defer",
                "next_check": ACTIONS[record["type"]], "owner": record["owner"],
                "disconfirmation": record["disconfirmation"],
                "dependent_assumptions": sorted(downstream[ident]), "decision_effect": rows[ident].get("decision_effect"),
                "resource_needs": rows[ident].get("resource_needs"),
            })
    priority_order = {"decision-critical": 0, "review": 1, "defer": 2}
    queue.sort(key=lambda row: (priority_order[row["priority"]], row["assumption_id"]))
    edges = [{"prerequisite": dependency, "dependent": ident} for ident in combined
             for dependency in sorted(dependencies[ident])]
    return {"assumption_register": register,
            "assumption_dependencies": {"links": edges, "cycle_members": sorted(cyclic),
                                        "shared_prerequisites": sorted(key for key, children in downstream.items()
                                                                       if len(children) > 1)},
            "validation_backlog": queue, "status": "review" if decision else "provisional-no-decision"}


def _authorized(data, key):
    purpose, principal = text(data, "purpose"), text(data, "principal")
    candidates = items(data, key)
    allowed = numbered(row for row in candidates if can_use(row, purpose, principal))
    remaining = {ident: ids(row, "derived_from") for ident, row in allowed.items()}
    dependents = defaultdict(list)
    for ident, parents in remaining.items():
        for parent in parents:
            dependents[parent].append(ident)
    unmet = {ident: len(parents) for ident, parents in remaining.items()}
    queue = deque(ident for ident, number in unmet.items() if not number)
    ready = set()
    while queue:
        ident = queue.popleft()
        ready.add(ident)
        for child in dependents[ident]:
            unmet[child] -= 1
            if not unmet[child]:
                queue.append(child)
    return {ident: row for ident, row in allowed.items() if ident in ready}, len(candidates) - len(ready)


def _family(value):
    return " ".join(value.casefold().split())


def _report_fit(report, question):
    mismatches, unknowns = [], []
    for dimension in ("population", "setting"):
        if not present(report, dimension):
            unknowns.append(dimension)
        elif _family(report[dimension]) != _family(question[dimension]):
            mismatches.append(dimension)
    collected = report.get("date")
    boundary = question.get("change_date")
    if collected is None:
        unknowns.append("collection-date")
    elif boundary and _date(collected) < _date(boundary):
        mismatches.append("known-context-change")
    else:
        _date(collected)
    if not present(report, "study_id"):
        unknowns.append("study-origin")
    return mismatches, unknowns


GAP_ACTIONS = {
    "access": ("Confirm authorized retrieval with the relevant archive steward",
               "Archive steward", "Search relevant collections within approved scope or document their exclusion"),
    "metadata": ("Repair missing collection or study metadata", "Study owner",
                 "Restore metadata with an original document or traceable owner explanation"),
    "recency": ("Check whether the documented change invalidates the prior finding", "Researcher",
                "Compare the conditions before and after the identified change"),
    "coverage": ("Seek evidence for the missing population or setting", "Researcher",
                 "Locate or collect evidence in the target population and setting"),
    "interpretation": ("Compare rival findings and their methods under equivalent conditions", "Researcher",
                       "Preserve disagreement or explain it with located evidence"),
    "collection": ("Search complementary terminology and scope targeted collection if still needed",
                   "Research lead", "Review bounded retrieval and test the remaining knowledge gap"),
}
GAP_ORDER = ("access", "metadata", "interpretation", "recency", "coverage", "collection")


def map_knowledge_gaps(data):
    coverage = _object(data, "coverage")
    _status(coverage, "complete")
    locations = ids(coverage, "inaccessible_locations")
    searched = ids(coverage, "searched_locations")
    reports, withheld_count = _authorized(data, "reports")
    coverage_limited = bool(locations or withheld_count or coverage.get("complete") is not True or not searched)
    questions = numbered(items(data, "questions"))
    by_question = defaultdict(list)
    for key, report in reports.items():
        for question_id in ids(report, "question_ids"):
            if question_id not in questions:
                raise ValueError(f"unknown question reference: {question_id}")
            by_question[question_id].append((key, report))
    knowledge, gaps, agenda = [], [], []
    for key, question in questions.items():
        decision = text(question, "decision")
        for name in ("text", "population", "setting"):
            text(question, name)
        if question.get("change_date") is not None:
            _date(question["change_date"])
        fit_rows, origins, dated, stances, gap_types = [], defaultdict(list), [], set(), set()
        for ident, report in by_question[key]:
            mismatch, unknown = _report_fit(report, question)
            fit = "indirect" if mismatch else "insufficient-metadata" if unknown else "direct"
            stance = choice({"stance": report.get("stance", "descriptive")}, "stance",
                            ("supports", "challenges", "descriptive"))
            fit_rows.append({"report_id": ident, "relevance": fit, "mismatches": mismatch,
                             "metadata_unknown": unknown, "stance": stance, "date": report.get("date"),
                             "locator": report.get("locator")})
            if present(report, "study_id"):
                origins[report["study_id"]].append(ident)
            if fit == "direct":
                dated.append(report["date"])
                stances.add(stance)
            if set(mismatch).intersection({"population", "setting"}):
                gap_types.add("coverage")
            if "known-context-change" in mismatch:
                gap_types.add("recency")
            if unknown:
                gap_types.add("metadata")
        conflict = {"supports", "challenges"} <= stances
        if conflict:
            gap_types.add("interpretation")
        if coverage_limited:
            gap_types.add("access")
        if not fit_rows and not coverage_limited:
            gap_types.add("collection")
        status = ("unresolved-conflict" if conflict else "direct-evidence" if dated else "indirect-or-incomplete"
                  if fit_rows else "retrieval-incomplete" if coverage_limited else "no-matches-in-reviewed-scope")
        ordered = [name for name in GAP_ORDER if name in gap_types]
        assessment = {"question_id": key, "question": question["text"], "decision": decision, "status": status,
                      "population": question["population"], "setting": question["setting"], "evidence": fit_rows,
                      "independent_study_count": len(origins), "report_relationships": dict(origins),
                      "latest_relevant_collection_date": max(dated, default=None), "contradiction": conflict,
                      "access_limitations": locations, "gap_types": ordered,
                      "confidence_rationale": _coverage_rationale(status),
                      "next_action": GAP_ACTIONS[ordered[0]][0] if ordered else "Review fit before decision"}
        knowledge.append(assessment)
        prerequisite = []
        for priority, kind in enumerate(ordered, 1):
            action, owner, trigger = GAP_ACTIONS[kind]
            gap_id = f"{key}:{kind}"
            gaps.append({"id": gap_id, "question_id": key, "type": kind, "decision": decision,
                         "decision_consequence": question.get("gap_consequence") or _coverage_rationale(status)})
            agenda.append({"gap_id": gap_id, "priority": priority,
                           "decision": decision, "action": action, "owner": owner,
                           "depends_on": prerequisite.copy(), "review_trigger": trigger})
            if kind in {"access", "metadata"}:
                prerequisite.append(gap_id)
    return {"knowledge_map": knowledge, "gap_register": gaps, "learning_agenda": agenda,
            "retrieval_coverage": {"searched_locations": searched, "inaccessible_locations": locations,
                                   "limited": coverage_limited, "withheld_record_count": withheld_count}}


def _coverage_rationale(status):
    return {
        "unresolved-conflict": "Directly relevant evidence points in different directions; inspect methods and context",
        "direct-evidence": "Located records match declared dimensions; evidence quality requires researcher review",
        "indirect-or-incomplete": "Available material needs contextual or metadata review before transfer",
        "retrieval-incomplete": "The accessible search cannot establish organizational absence",
        "no-matches-in-reviewed-scope": "No matches in the declared scope; the wider organization remains unassessed",
    }[status]


SOURCE_TYPES = ("empirical-study", "standard", "methods-guidance", "company-documentation", "opinion",
                "secondary-summary")
APPRAISAL_PROMPTS = {
    "empirical-study": "Check sampling, measurement and design against the claim",
    "standard": "Check issuer, normative scope and version",
    "methods-guidance": "Check methodological purpose, assumptions and intended contexts",
    "company-documentation": "Check product, version, source interests and whether use is observed",
    "opinion": "Check argument and provenance; use as perspective",
    "secondary-summary": "Trace each important finding to its original underlying evidence",
}
REVIEW_TYPES = ("rapid-scan", "scoping-review", "systematic-review")


def _search_runs(data):
    eligible = set()
    search_log = []
    for run in items(data, "search_log"):
        system = text(run, "system")
        _status(run, "complete")
        search_log.append({"system": system, "query": text(run, "query"), "date": _date(run.get("date")),
                           "limits": ids(run, "limits"), "complete": run.get("complete") is True,
                           "platform": run.get("platform"), "limits_rationale": run.get("limits_rationale"),
                           "retrieved": run.get("retrieved")})
        if run.get("retrieved") is not None:
            count(run["retrieved"], "retrieved")
        if run.get("complete") is True:
            eligible.add(system)
    return search_log, eligible


def _screen(source, eligibility_changed):
    access = choice(source, "access", ("unverified", "abstract", "full-text"))
    _status(source, "reference_verified")
    if access == "unverified" or source.get("reference_verified") is not True or not present(source, "reference"):
        return "unverified"
    if source.get("reference_check") is not None:
        check = _object(source, "reference_check")
        if _family(text(check, "expected_title")) != _family(text(check, "resolved_title")):
            return "reference-mismatch"
    eligible = choice({"state": source.get("eligibility", "pending")}, "state", ("include", "exclude", "pending"))
    if eligibility_changed and source.get("rescreened") is not True:
        return "needs-rescreen"
    if eligible == "exclude":
        text(source, "exclusion_reason")
        return "excluded"
    if eligible != "include":
        return "pending-screen"
    if access == "abstract":
        return "abstract-only"
    if not present(source, "locator"):
        return "missing-passage"
    return "included"


def secondary_review(data):
    """Audit declared searches and screen evidence before generating scoped topic summaries."""
    protocol = _object(data, "protocol")
    for name in ("question", "decision"):
        text(protocol, name)
    label = choice(protocol, "review_type", REVIEW_TYPES)
    inclusion, exclusion = ids(protocol, "inclusion"), ids(protocol, "exclusion")
    systems = ids(protocol, "planned_systems")
    search_log, searched = _search_runs(data)
    limitations = ids(protocol, "unavailable_systems").copy()
    if not systems:
        limitations.append("planned search systems not declared")
    limitations.extend(f"planned system incomplete: {system}" for system in systems if system not in searched)
    if not present(protocol, "synthesis"):
        limitations.append("planned synthesis not declared")
    revisions = []
    for change in items(protocol, "revisions"):
        revisions.append({"date": _date(change.get("date")), "change": text(change, "change"),
                          "reason": text(change, "reason"), "affects_eligibility":
                          change.get("affects_eligibility") is not False})
    rev_screen = any(change["affects_eligibility"] for change in revisions)
    evidence_table, topics, counts = [], defaultdict(list), defaultdict(int)
    sources, withheld = _authorized(data, "sources")
    if withheld:
        limitations.append("some candidate records are unavailable for this purpose")
    for ident, source in sources.items():
        source_type = choice(source, "type", SOURCE_TYPES)
        status = _screen(source, rev_screen)
        origin = source.get("origin_id")
        if origin is not None:
            origin = text(source, "origin_id")
        counts[status] += 1
        if status == "included" and not (inclusion or exclusion):
            counts[status] -= 1
            status = "provisional-no-eligibility-rules"
            counts[status] += 1
        row = {"id": ident, "type": source_type, "screening": status, "origin_id": origin,
               "reference": source.get("reference") if status not in {"unverified", "reference-mismatch"} else None,
               "locator": source.get("locator") if status == "included" else None,
               "appraisal_prompt": APPRAISAL_PROMPTS[source_type], "exclusion_reason":
               source.get("exclusion_reason") if status == "excluded" else None,
               "appraisal_status": "passage-inspected" if status == "included" else "limited",
               "population": source.get("population") if status == "included" else None,
               "method": source.get("method") if status == "included" else None,
               "context": source.get("context") if status == "included" else None,
               "limitations": ids(source, "limitations") if status == "included" else [],
               "funding": source.get("funding") if status == "included" else None,
               "relevance": source.get("relevance") if status == "included" else None,
               "methodological_strength": source.get("methodological_strength") if status == "included" else None,
               "findings": []}
        if status == "included":
            for finding in items(source, "findings"):
                topic = text(finding, "topic")
                stance = choice(finding, "stance", ("supports", "challenges", "context"))
                locator = finding.get("locator", row["locator"])
                if not isinstance(locator, str) or not locator.strip():
                    raise ValueError("finding locator must be nonempty text")
                extract = {"source_id": ident, "origin_id": origin, "stance": stance, "locator": locator,
                           "text": text(finding, "text"), "population": row["population"], "context": row["context"],
                           "basis": "empirical" if source_type == "empirical-study" and origin else "context"}
                row["findings"].append({"topic": topic, **extract})
                topics[topic].append(extract)
        evidence_table.append(row)
    if not inclusion and not exclusion:
        limitations.append("eligibility rules are provisional")
    if any(counts[state] for state in ("unverified", "reference-mismatch", "abstract-only", "missing-passage",
                                      "needs-rescreen", "pending-screen", "provisional-no-eligibility-rules")):
        limitations.append("verification, passage access or screening remains incomplete")
    if label == "systematic-review":
        if protocol.get("systematic_design_reviewed") is not True:
            limitations.append("systematic review design has not been adjudicated")
        if not present(protocol, "screening_plan") or not present(protocol, "appraisal_plan"):
            limitations.append("screening and source-specific appraisal plans must be recorded")
    reported_type = "bounded-evidence-review" if label != "rapid-scan" and limitations else label
    summaries = []
    for topic, extracts in topics.items():
        supporting, challenging = set(), set()
        by_study = defaultdict(list)
        for extract in extracts:
            origin = extract["origin_id"]
            if origin:
                by_study[origin].append(extract["source_id"])
            if extract["basis"] == "empirical":
                if extract["stance"] == "supports":
                    supporting.add(origin)
                if extract["stance"] == "challenges":
                    challenging.add(origin)
        summaries.append({"topic": topic, "extracts": extracts,
                          "supporting_origins": sorted(supporting), "challenging_origins": sorted(challenging),
                          "origin_report_relationships": {origin: sorted(set(reports))
                                                          for origin, reports in by_study.items()},
                          "empirical_origin_count": len(supporting | challenging),
                          "status": ("mixed-evidence" if supporting and challenging else "scoped-evidence"
                                     if supporting or challenging else "context-only"),
                          "interpretive_gate": "Compare population, method and outcomes before combining claims"})
    return {"review_protocol": {"question": protocol["question"], "decision": protocol["decision"],
                                "requested_type": label, "reported_type": reported_type, "inclusion": inclusion,
                                "exclusion": exclusion, "planned_systems": systems, "revisions": revisions,
                                "screening_plan": protocol.get("screening_plan"),
                                "appraisal_plan": protocol.get("appraisal_plan"),
                                "synthesis": protocol.get("synthesis"), "population": protocol.get("population")},
            "search_log": search_log, "evidence_table": evidence_table,
            "evidence_synthesis": {"topics": summaries, "limitations": limitations,
                                   "selection_counts": dict(counts), "withheld": withheld}}


REVIEW_KINDS = ("interrater-gate", "sampling", "measurement", "interpretation", "denominator", "causal",
                "counterexample", "provenance", "coverage", "style", "integration", "leading-instrument")
VALID_REVIEW_STAGES = {"framing", "sampling", "instruments", "collection", "processing", "analysis",
                       "synthesis", "communication"}
WEAK_CAUSAL_DESIGNS = {"cross-sectional", "one-group-posttest", "purposive-interviews",
                       "uncontrolled-before-after", "unknown"}


def _finding(ident, target, status, kind, detail, evidence, consequence=None, check=None,
             alternatives=(), adjudication=None):
    materiality = ("preference" if status == "preference" else "decision-relevant" if consequence
                   else "materiality-unresolved")
    return {"id": ident, "claim_id": target, "status": status, "kind": kind, "detail": detail,
            "evidence_ids": evidence, "decision_consequence": consequence, "materiality": materiality,
            "proposed_check": check, "alternatives": list(alternatives), "adjudication": adjudication,
            "researcher_response": None, "corrective_action": None, "verification_result": None,
            "remaining_disagreement": None}


def _denominator_threat(key, claim, evidence, consequence):
    if claim.get("comparison") is None:
        return None
    comparison = _object(claim, "comparison")
    before, after = _object(comparison, "before"), _object(comparison, "after")
    fields = ("population", "eligibility", "measurement")
    differences = [field for field in fields if present(before, field) and present(after, field)
                   and _family(before[field]) != _family(after[field])]
    unknowns = [field for field in fields if not present(before, field) or not present(after, field)]
    if differences:
        return _finding(f"scope:{key}", key, "credible-threat" if evidence else "unresolved-question",
                        "denominator", f"Reported comparison changes: {', '.join(differences)}",
                        evidence, consequence or "The reported change can combine a real shift with changed scope",
                        "Recalculate with common eligibility, measurement and outcome definitions; show exclusions")
    if unknowns:
        return _finding(f"scope:{key}", key, "unresolved-question", "denominator",
                        f"Comparison definitions missing: {', '.join(unknowns)}", evidence, consequence,
                        "Recover definitions and confirm comparable coverage before estimating change")
    return None


def _rate_threat(key, rate_id, rate, consequence):
    evidence = ids(rate, "evidence_ids")
    numerator = count(rate.get("numerator"), "numerator")
    denominator = count(rate.get("denominator"), "denominator")
    reported = measure(rate.get("reported_rate"), "reported_rate")
    tolerance = measure(rate.get("absolute_tolerance", 0), "absolute_tolerance")
    if denominator == 0 or numerator > denominator or reported > 1:
        description = "The supplied proportion uses invalid event counts or a value outside 0 to 1"
    elif abs(Fraction(numerator, denominator) - Fraction(str(reported))) > Fraction(str(tolerance)):
        description = f"The reported proportion {reported} differs from {numerator}/{denominator} beyond tolerance"
    else:
        return None
    return _finding(f"rate:{key}:{rate_id}", key, "credible-threat" if evidence else "unresolved-question",
                    "denominator", description, evidence,
                    consequence or "The displayed result can distort the decision",
                    "Recompute from located records after confirming a common eligible event population")


def _apply_adjudication(row, review):
    stage = choice(review, "status", ("accepted", "rejected", "repaired", "disputed"))
    row.update(adjudication=stage, researcher_response=text(review, "rationale"),
               corrective_action=review.get("corrective_action"), verification_result=review.get("verification"),
               remaining_disagreement=review.get("remaining_disagreement"))
    if stage == "repaired":
        text(review, "corrective_action")
        text(review, "verification")


def methodological_review(data):
    """Challenge claims using method-specific criteria and record adjudication."""
    decision = text(data, "decision")
    stance = data.get("methodological_stance")
    if stance is not None:
        text(data, "methodological_stance")
    coverage = _object(data, "coverage")
    stages = ids(coverage, "reviewed_stages")
    if invalid := set(stages).difference(VALID_REVIEW_STAGES):
        raise ValueError(f"unknown review stages: {sorted(invalid)}")
    coverage_gaps = ids(coverage, "inaccessible_sources")
    shared = ids(coverage, "shared_dependencies")
    claims = numbered(items(data, "claims"))
    challenges = numbered(items(data, "challenges"))
    ledger = []
    types = INFERENCES + ("recommendation",)
    for ident, claim in claims.items():
        text(claim, "text")
        inference = choice(claim, "inference", types)
        design = claim.get("design", "unknown")
        if "design" in claim:
            text(claim, "design")
        evidence = ids(claim, "evidence_ids")
        consequence = claim.get("decision_consequence")
        if inference == "causal-effect" and design in WEAK_CAUSAL_DESIGNS:
            confounders = ids(claim, "confounders")
            gated = ("Use a justified comparison with temporal ordering and comparable measurement"
                     if claim.get("causal_comparison_authorized") is True else
                     "Narrow wording to observed association and seek approval for a justified comparison")
            ledger.append(_finding(f"causal:{ident}", ident,
                                   "credible-threat" if evidence else "unresolved-question", "causal",
                                   "The supplied design leaves temporal ordering or rival causal explanations unresolved",
                                   evidence, consequence or "Effect attribution is insufficient for the proposed decision",
                                   gated, confounders or ["selection", "preexisting differences", "concurrent changes"]))
        if discrepancy := _denominator_threat(ident, claim, evidence, consequence):
            ledger.append(discrepancy)
        for rate_id, rate in numbered(items(claim, "rates")).items():
            if rate_discrepancy := _rate_threat(ident, rate_id, rate, consequence):
                ledger.append(rate_discrepancy)

    for ident, challenge in challenges.items():
        target, evidence = challenge.get("claim_id"), ids(challenge, "evidence_ids")
        if target and target not in claims:
            raise ValueError(f"unknown claim reference: {target}")
        detail, kind = text(challenge, "detail"), choice(challenge, "kind", REVIEW_KINDS)
        consequence, check = challenge.get("decision_consequence"), challenge.get("check")
        if kind == "style":
            status = "preference"
        elif kind == "interrater-gate" and stance == "reflexive-thematic-analysis":
            status, consequence = "criteria-mismatch", None
            check = ("Review reflexivity, analytic development, and fit between themes, "
                     "located evidence and the interpretive stance")
        elif not stance and kind in {"interrater-gate", "interpretation"}:
            status, check = "unresolved-question", "Clarify the methodological stance and analytic purpose"
        elif evidence and consequence and check:
            status = "credible-threat"
        else:
            status = "unresolved-question"
        ledger.append(_finding(ident, target, status, kind, detail, evidence, consequence, check,
                               ids(challenge, "alternatives")))

    recorded = numbered(ledger)
    for ident, review in numbered(items(data, "adjudications"), "challenge_id").items():
        if ident not in recorded:
            raise ValueError(f"unknown challenge during adjudication: {ident}")
        row = recorded[ident]
        _apply_adjudication(row, review)
        if review.get("finding_confirmed") is True and review["status"] in {"accepted", "repaired"} and (
                row["evidence_ids"] and row["status"] in {"credible-threat", "unresolved-question"}):
            row["status"] = "confirmed-error"

    material = {"confirmed-error", "credible-threat", "unresolved-question"}
    active = [row for row in ledger if row["status"] in material and row["adjudication"] not in {"repaired",
                                                                                                "rejected"}]
    claim_ids = {row["claim_id"] for row in active}
    review_scope = {"stages": stages, "inaccessible_sources": coverage_gaps, "shared_dependencies": shared,
                    "independence": "shared-dependencies-disclosed" if shared else "not-demonstrated"}
    return {"review_memo": {"decision": decision, "methodological_stance": stance, "coverage": review_scope,
                            "status": "method-clarification-needed" if not stance else "researcher-review",
                            "confirmed_errors": [row["id"] for row in ledger if row["status"] == "confirmed-error"],
                            "credible_threats": [row["id"] for row in active if row["status"] == "credible-threat"],
                            "alternative_explanations": {row["id"]: row["alternatives"] for row in ledger
                                                         if row["alternatives"]},
                            "proposed_checks": {row["id"]: row["proposed_check"] for row in active
                                                if row["proposed_check"]},
                            "unresolved_challenges": [row["id"] for row in active],
                            "claim_dispositions": {ident: "check-needed" if ident in claim_ids
                                                   else "no-material-challenge-in-reviewed-scope" for ident in claims}},
            "challenge_ledger": ledger,
            "adversarial_cases": [{"kind": row["kind"], "claim_id": row["claim_id"],
                                   "failure": row["detail"], "regression_check": row["proposed_check"]}
                                  for row in ledger if row["status"] == "confirmed-error"]}


HANDLERS = {
    "R002": method_design,
    "R003": excavate_assumptions,
    "R004": map_knowledge_gaps,
    "R007": secondary_review,
    "R063": methodological_review,
}
