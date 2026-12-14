"""Evidence-linked representations and decision checks for strategic UX."""

import csv
import io
import json
import re
from collections import Counter, defaultdict
from copy import deepcopy
from html import escape
from math import isfinite

from .enterprise import choice, ids, items, numbered, object_field, present, text, topological
from .evidence import can_use, validate_bundle


def _index(record, key):
    return numbered(items(record, key))


def _links(record, key, known, *, required=False):
    references = ids(record, key)
    unknown = set(references).difference(known)
    if unknown:
        raise ValueError(f"{key} references unknown IDs: {sorted(unknown)}")
    if required and not references:
        raise ValueError(f"{key} requires at least one reference")
    return references


def _optional_text(record, *fields):
    for field in fields:
        if record.get(field) is not None:
            text(record, field)


def _evidence(data):
    if not isinstance(data, dict):
        raise ValueError("strategic UX input must be an object")
    if "evidence_bundle" in data:
        if "evidence" in data:
            raise ValueError("choose canonical evidence_bundle or authorized locator records")
        bundle = object_field(data, "evidence_bundle")
        validate_bundle(bundle, data.get("purpose"), data.get("principal"))
        evidence = _index(bundle, "evidence")
        sources = {(row["id"], row["version"]): row for row in items(bundle, "sources")}
        return {
            key: {
                **record,
                "locator": f"{record['start']}:{record['end']}",
                "study_id": sources[(record["source_id"], record["source_version"])]["study_id"],
            }
            for key, record in evidence.items()
        }
    evidence = _index(data, "evidence")
    for record in evidence.values():
        # These rows are pre-authorized references. An attached policy may narrow their use.
        if record.get("withdrawn") is True or (
            "policy" in record and not can_use(record, data.get("purpose"), data.get("principal"))
        ):
            raise ValueError(f"evidence unavailable for requested use: {record['id']}")
        text(record, "source_id")
        text(record, "locator")
        _optional_text(record, "source_version", "study_id", "cohort_id", "kind", "scope")
        ids(record, "participant_ids")
    return evidence


def _locators(evidence, references):
    fields = ("id", "source_id", "source_version", "locator", "kind", "scope")
    return [{field: evidence[key][field] for field in fields if field in evidence[key]}
            for key in dict.fromkeys(references)]


def _evidence_roles(record, evidence):
    support = _links(record, "evidence_ids", evidence)
    counter = _links(record, "counterevidence_ids", evidence)
    if set(support).intersection(counter):
        raise ValueError(f"{record['id']} assigns evidence both supporting and challenging roles")
    return support, counter


def _operational_sources(evidence, support):
    return any(evidence[key].get("kind") not in {"workshop_hypothesis", "proposal", "interpretation"}
               for key in support)


def _csv(rows, fields):
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    for row in rows:
        values = {}
        for key in fields:
            value = row.get(key)
            if isinstance(value, (list, dict)):
                value = json.dumps(value, ensure_ascii=False, sort_keys=True)
            elif isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
                value = "'" + value  # Keep research labels inert when opened in spreadsheets.
            values[key] = value
        writer.writerow(values)
    return stream.getvalue()


def _current_record(record):
    if record.get("state", "current") != "current":
        raise ValueError(f"place future-state work in proposals: {record['id']}")


def _blueprint_diagram(nodes, edges):
    labels = {}
    lanes = defaultdict(list)
    for index, node in enumerate(nodes):
        identifier = f"n{index}"
        label = escape(" ".join(node["label"].split()), quote=True)
        labels[(node["kind"], node["id"])] = identifier
        lanes[node["lane"]].append(f'  {identifier}["{label}"]')
    lines = ["flowchart LR"]
    for lane, declarations in lanes.items():
        lines.extend([f' subgraph lane_{lane}["{lane.replace("_", " ").title()}"]', *declarations, " end"])
    lines.extend(f" {labels[tuple(edge['from'])]} --> {labels[tuple(edge['to'])]}" for edge in edges)
    return "\n".join(lines) + "\n"


def service_blueprint(data):
    """Trace current dependencies and recovery while isolating proposed changes."""
    evidence = _evidence(data)
    journey = object_field(data, "journey")
    for field in ("actor", "scenario", "outcome", "boundary"):
        text(journey, field)
    steps = _index(data, "steps")
    dependencies = _index(data, "dependencies")
    if not steps:
        raise ValueError("steps must contain a journey touchpoint")
    parents = {}
    register = []
    questions = []
    for key, row in dependencies.items():
        _current_record(row)
        lane = choice(row, "lane", {"backstage", "support", "system", "information_exchange"})
        text(row, "action")
        status = choice(row, "status", {"observed", "reported", "hypothesis"})
        support, counter = _evidence_roles(row, evidence)
        if status == "observed" and not _operational_sources(evidence, support):
            raise ValueError(f"observed dependency lacks evidence: {key}")
        parents[key] = _links(row, "prerequisites", dependencies)
        _optional_text(row, "owner_role", "handoff_condition", "constraints", "metric")
        owner_status = row.get("owner_status", "unverified" if row.get("owner_role") else "unassigned")
        if owner_status not in ("confirmed", "unverified", "disputed", "unassigned"):
            raise ValueError(f"invalid owner status: {key}")
        if owner_status == "confirmed" and (not row.get("owner_role") or not _operational_sources(evidence, support)
                                             or status == "hypothesis" or counter):
            raise ValueError(f"confirmed owner lacks evidence: {key}")
        gap = owner_status != "confirmed"
        if gap:
            questions.append({"dependency_id": key, "question": "Who accepts this handoff and owns recovery in this scenario?"})
        register.append({**row, "lane": lane, "owner_status": owner_status,
                         "owner_role": row.get("owner_role"), "ownership_gap": gap,
                         "evidence_locators": _locators(evidence, support + counter)})
    ordered = topological(parents)
    required_by = defaultdict(list)
    step_inputs = {}
    scoped_steps = []
    for key, step in steps.items():
        _current_record(step)
        for field in ("user_action", "visible_action", "channel"):
            text(step, field)
        support, counter = _evidence_roles(step, evidence)
        step_inputs[key] = _links(step, "dependency_ids", dependencies)
        inherited = set(step_inputs[key])
        for dependency in reversed(ordered):
            if dependency in inherited:
                inherited.update(parents[dependency])
        for dependency in ordered:
            if dependency in inherited:
                required_by[dependency].append(key)
        _optional_text(step, "perceived_state", "operational_state")
        mismatch = bool(step.get("perceived_state") and step.get("operational_state")
                        and step["perceived_state"] != step["operational_state"])
        scoped_steps.append({**step, "evidence_locators": _locators(evidence, support + counter),
                             "evidence_status": "evidence_linked" if support else "gap",
                             "state_mismatch_to_verify": mismatch})
    for row in register:
        row["affected_step_ids"] = required_by.get(row["id"], [])
    children = defaultdict(list)
    for child, prerequisites in parents.items():
        for parent in prerequisites:
            children[parent].append(child)
    failures = []
    for key, failure in _index(data, "failures").items():
        _current_record(failure)
        start = text(failure, "dependency_id")
        if start not in dependencies:
            raise ValueError(f"failure references unknown dependency: {start}")
        text(failure, "symptom")
        support, counter = _evidence_roles(failure, evidence)
        status = choice(failure, "status", {"observed", "reported", "hypothesis"})
        if status == "observed" and not _operational_sources(evidence, support):
            raise ValueError(f"observed failure lacks evidence: {key}")
        _optional_text(failure, "recovery", "recovery_owner", "recovery_condition")
        paths = {start: [start]}
        for dependency in ordered:
            if dependency not in paths:
                continue
            for child in children[dependency]:
                candidate = paths[dependency] + [child]
                if child not in paths or len(candidate) < len(paths[child]):
                    paths[child] = candidate
        traces = {}
        for step in required_by.get(start, []):
            viable = (paths[parent] for parent in step_inputs[step] if parent in paths)
            traces[step] = min(viable, key=lambda path: (len(path), path))
        if not failure.get("recovery"):
            questions.append({"failure_id": key, "question": "Which recovery action is permitted and who can perform it?"})
        context_ids = [reference for route in traces.values() for dependency in route
                       for reference in _links(dependencies[dependency], "evidence_ids", evidence)]
        failures.append({**failure, "propagation_paths": traces,
                         "path_status": "candidate_propagation", "evidence_locators": _locators(evidence, support + counter + context_ids),
                         "recovery_status": "proposed_or_reported" if failure.get("recovery") else "gap"})
    proposals = list(_index(data, "proposals").values())
    for proposal in proposals:
        text(proposal, "change")
        _links(proposal, "step_ids", steps)
        _links(proposal, "dependency_ids", dependencies)
        ids(proposal, "agreements_needed")
        _optional_text(proposal, "pilot_boundary", "success_measure", "owner_role", "assumptions")
    proposal_rows = [{**row, "state": "proposed"} for row in proposals]
    lane_rows = [{"kind": "dependency", "id": row["id"], "lane": row["lane"], "label": row["action"]} for row in register]
    lane_rows += [{"kind": "step", "id": key, "lane": "visible", "label": row["visible_action"]} for key, row in steps.items()]
    diagram_edges = [{"from": ["dependency", parent], "to": ["dependency", child]}
                     for child, need in parents.items() for parent in need]
    diagram_edges += [{"from": ["dependency", parent], "to": ["step", step]}
                      for step, need in step_inputs.items() for parent in need]
    return {
        "service_blueprint": {"state": "current", "journey": deepcopy(journey), "steps": scoped_steps,
                              "dependencies": register, "failures": failures},
        "dependency_register": register,
        "editable_diagram": {"nodes": lane_rows, "edges": diagram_edges},
        "change_proposal": {"state": "proposed", "changes": proposal_rows, "review_questions": questions},
        "exports": {"service_blueprint.mmd": _blueprint_diagram(lane_rows, diagram_edges),
                    "dependency_register.csv": _csv(register, ("id", "lane", "action", "prerequisites", "handoff_condition",
                                                              "owner_role", "owner_status", "constraints", "affected_step_ids"))},
    }


def _findability_report(data):
    trial_map = _index(data, "findability")
    criteria = _index(data, "findability_criteria")
    audiences = defaultdict(lambda: {"attempts": 0, "successes": 0, "failed_paths": Counter()})
    repeated = set()
    for row in trial_map.values():
        key = (text(row, "task_id"), text(row, "audience"))
        observed = (*key, text(row, "participant_id"))
        if observed in repeated:
            raise ValueError("one findability attempt per participant, task, audience")
        repeated.add(observed)
        result = choice(row, "result", {"success", "failure", "abandoned"})
        path = items(row, "path")
        if any(not isinstance(step, str) or not step.strip() for step in path):
            raise ValueError("findability paths must be ordered text steps")
        stats = audiences[key]
        stats["attempts"] += 1
        stats["successes"] += result == "success"
        if result != "success":
            stats["failed_paths"][(result, tuple(path))] += 1
    limits = {}
    for row in criteria.values():
        key = (text(row, "task_id"), text(row, "audience"))
        rate, minimum = row.get("min_rate"), row.get("min_attempts")
        if (key in limits or type(rate) not in (int, float) or not 0 <= rate <= 1
                or type(minimum) is not int or minimum < 1):
            raise ValueError("findability criteria must be unique with valid rate and positive minimum")
        text(row, "agreement_ref")
        limits[key] = row
    results = []
    for task_id, audience in sorted(set(audiences) | set(limits)):
        key = (task_id, audience)
        stats = audiences[key]
        n, k = stats["attempts"], stats["successes"]
        rate = k / n if n else None
        limit = limits.get(key)
        if limit is None:
            status = "criteria_missing"
        elif n < limit["min_attempts"]:
            status = "coverage_insufficient"
        else:
            status = "meets_local_criteria" if rate >= limit["min_rate"] else "below_local_criteria"
        results.append({"task_id": task_id, "audience": audience, "attempts": n, "successes": k, "rate": rate,
                        "status": status, "local_criteria": limit,
                        "failed_paths": [{"result": outcome, "path": list(path), "count": count}
                                         for (outcome, path), count in sorted(stats["failed_paths"].items())]})
    return {"by_audience_task": results,
            "status": "meets_recorded_local_criteria" if results and all(r["status"] == "meets_local_criteria" for r in results)
            else "provisional_or_below_criteria"}


def ontology_design(data):
    """Preserve semantic identity and measure audience-specific navigation performance."""
    evidence = _evidence(data)
    concepts = _index(data, "concepts")
    if not concepts:
        raise ValueError("provide a concept or content inventory")
    label_index = defaultdict(set)
    catalog = []
    for key, row in concepts.items():
        for field in ("preferred_label", "definition", "entity_type", "language"):
            text(row, field)
        lifecycle = row.get("lifecycle_status", "draft")
        if lifecycle not in ("draft", "active", "retired"):
            raise ValueError(f"invalid lifecycle: {key}")
        alternatives = ids(row, "alternative_labels")
        _optional_text(row, "owner", "scope_note")
        support, counter = _evidence_roles(row, evidence)
        equivalences = {label.casefold().strip() for label in [row["preferred_label"], *alternatives]}
        for label in equivalences:
            label_index[(row["language"], label)].add(key)
        catalog.append({**row, "lifecycle_status": lifecycle, "stable_link": f"concept:{key}",
                        "evidence_locators": _locators(evidence, support + counter)})
    relations, review = [], []
    broader = {key: [] for key in concepts}
    found = set()
    for row in _index(data, "relationships").values():
        source, target = text(row, "from"), text(row, "to")
        if source not in concepts or target not in concepts or source == target:
            raise ValueError("concept relationship must link different known concepts")
        relation = choice(row, "relation", {"broader", "narrower", "related", "close_match", "exact_match", "domain"})
        if relation == "narrower":
            source, target, relation = target, source, "broader"
        if relation in ("related", "close_match", "exact_match"):
            source, target = sorted((source, target))
        triple = (source, target, relation)
        if triple in found:
            raise ValueError(f"duplicate concept relationship {triple}")
        found.add(triple)
        support, counter = _evidence_roles(row, evidence)
        if relation == "domain":
            text(row, "relationship_definition")
            text(row, "reasoning_use")
        if relation == "broader":
            broader[source].append(target)
        # Matching labels are never accepted as equivalence evidence.
        status = "asserted"
        if relation == "exact_match" and (
            not support or counter or not present(row, "review_owner") or not present(row, "review_decision_ref")
            or not present(row, "scope_alignment")
            or concepts[source]["entity_type"] != concepts[target]["entity_type"]
        ):
            status = "owner_review_required"
            review.append(row["id"])
        relations.append({**row, "from": source, "to": target, "relation": relation, "status": status})
    ancestors = {}
    for key in topological(broader):
        ancestors[key] = set(broader[key]).union(*(ancestors[parent] for parent in broader[key]))
    for row in relations:
        source, target = row["from"], row["to"]
        if row["relation"] in ("related", "exact_match") and (target in ancestors[source] or source in ancestors[target]):
            raise ValueError(f"{row['relation']} conflicts with broader/narrower: {row['id']}")
    navigation = []
    for row in _index(data, "navigation").values():
        text(row, "audience")
        path = items(row, "path")
        if not path or any(not isinstance(step, str) or not step.strip() for step in path):
            raise ValueError("navigation placement requires a path")
        _links(row, "concept_ids", concepts, required=True)
        navigation.append(row)
    migrations = list(_index(data, "migrations").values())
    aliases = {key: key for key in concepts}
    for row in migrations:
        previous, target = text(row, "old_ref"), text(row, "concept_id")
        if target not in concepts or (previous in aliases and aliases[previous] != target):
            raise ValueError("migration cannot reassign an existing identifier to another concept")
        change = choice(row, "change", {"rename", "retain_retired", "split_review", "merge_review"})
        if change == "rename":
            text(row, "old_label")
        elif concepts[target].get("lifecycle_status") != "retired":
            raise ValueError("structural migrations must resolve history to a retained retired concept")
        if change in ("split_review", "merge_review"):
            candidates = _links(row, "candidate_ids", concepts, required=True)
            if target in candidates:
                raise ValueError("migration candidates must differ from the retained historical concept")
        aliases[previous] = target
    report = _findability_report(data)
    report["label_collisions"] = [{"language": language, "label": label, "concept_ids": sorted(members)}
                                  for (language, label), members in sorted(label_index.items()) if len(members) > 1]
    report["relationships_for_owner_review"] = review
    report["unowned_concepts"] = [row["id"] for row in catalog if not row.get("owner")]
    if review or report["unowned_concepts"]:
        report["governance_status"] = "owner_review_required"
    report["recommended_representation"] = (
        "ontology_candidate" if any(row["relation"] == "domain" for row in relations) else
        "concept_scheme" if relations else "controlled_vocabulary"
    )
    return {"concept_catalog": catalog, "relationship_table": relations, "navigation_proposal": navigation,
            "historical_resolution": aliases, "migration_register": migrations, "validation_report": report,
            "exports": {"concept_catalog.csv": _csv(catalog, ("id", "preferred_label", "alternative_labels", "definition",
                                                            "scope_note", "entity_type", "language", "owner", "lifecycle_status",
                                                            "evidence_ids", "stable_link"))}}


def _dependence_groups(evidence, references):
    """Collapse connected overlap; a source or study boundary alone proves no independence."""
    representatives = {key: key for key in references}

    def root(key):
        while key != representatives[key]:
            key = representatives[key]
        return key

    seen = {}
    for key in references:
        row = evidence[key]
        signals = [("source", row["source_id"])]
        signals.extend((field, row[field]) for field in ("study_id", "cohort_id") if row.get(field))
        signals.extend(("participant", participant) for participant in row.get("participant_ids", []))
        for signal in signals:
            if signal in seen:
                representatives[root(key)] = root(seen[signal])
            seen[signal] = key
    groups = defaultdict(list)
    for key in references:
        groups[root(key)].append(key)
    return [{"evidence_ids": members,
             "cohort_ids": sorted({evidence[key]["cohort_id"] for key in members if evidence[key].get("cohort_id")}),
             "source_ids": sorted({evidence[key]["source_id"] for key in members}),
             "study_ids": sorted({evidence[key]["study_id"] for key in members if evidence[key].get("study_id")})}
            for members in groups.values()]


def _outcome(record):
    outcome = object_field(record, "outcome")
    for field in ("id", "statement", "owner"):
        text(outcome, field)
    choice(outcome, "kind", {"user", "product", "business", "delivery_milestone"})
    _optional_text(outcome, "time_horizon", "measure", "decision")
    return outcome


def opportunity_space(data):
    """Track outcome hypotheses, overlap, alternatives and investigation readiness."""
    evidence = _evidence(data)
    outcome = _outcome(data)
    opportunities = _index(data, "opportunities")
    solutions, assumptions, tests = (_index(data, field) for field in ("solutions", "assumptions", "tests"))
    if set(opportunities).intersection(solutions):
        raise ValueError("opportunity and solution IDs must be distinct")
    catalog, parents, dependencies = [], {}, {}
    for key, row in opportunities.items():
        for field in ("actor", "need_statement", "context", "outcome_hypothesis"):
            text(row, field)
        support, counter = _evidence_roles(row, evidence)
        parents[key] = _links(row, "parent_ids", opportunities)
        dependencies[key] = _links(row, "dependency_ids", opportunities)
        _optional_text(row, "coverage", "confidence_rationale", "consequence", "tractability", "reach_estimate",
                       "reach_denominator", "reach_basis", "unresolved_questions")
        flags = []
        if not support:
            flags.append("needs_evidence")
        elif all(evidence[ref].get("kind") == "feature_request" for ref in support):
            flags.append("feature_requests_do_not_establish_need")
        groups = _dependence_groups(evidence, support)
        if row.get("reach_estimate") and not (row.get("reach_denominator") and row.get("reach_basis") and support):
            flags.append("unsubstantiated_reach")
        retained = {k: v for k, v in row.items() if k != "reach_estimate" or "unsubstantiated_reach" not in flags}
        status = "unsubstantiated" if any(f != "unsubstantiated_reach" for f in flags) else "evidence_linked"
        if counter and status == "evidence_linked":
            status = "contested"
        catalog.append({**retained, "outcome_id": outcome["id"], "claim_status": status,
                        "outcome_link_status": "hypothesis", "known_dependence_groups": groups,
                        "independence_established": False, "review_flags": flags,
                        "source_links": _locators(evidence, support + counter)})
    topological(parents)
    order = topological(dependencies)
    solution_rows, tests_by_assumption, candidates = [], defaultdict(list), defaultdict(list)
    for key, solution in solutions.items():
        text(solution, "idea")
        need_ids = _links(solution, "opportunity_ids", opportunities)
        assumption_ids = _links(solution, "assumption_ids", assumptions)
        _links(solution, "evidence_ids", evidence)
        for need in need_ids:
            candidates[need].append(key)
        solution_rows.append({**solution, "type": "solution", "status": "candidate" if need_ids and assumption_ids else "unmapped"})
    for assumption in assumptions.values():
        text(assumption, "statement")
        _optional_text(assumption, "owner")
        choice(assumption, "kind", {"desirability", "feasibility", "adoption", "organizational", "outcome_mechanism"})
    for key, test in tests.items():
        for field in ("method", "disconfirming_result", "expected_learning"):
            text(test, field)
        _optional_text(test, "owner")
        for assumption in _links(test, "assumption_ids", assumptions, required=True):
            tests_by_assumption[assumption].append(key)
    selected = _links(data, "selected_opportunity_ids", opportunities)
    comparison = []
    for record in catalog:
        key = record["id"]
        alternatives = candidates[key]
        required = sorted({assumption for solution in alternatives for assumption in solutions[solution].get("assumption_ids", [])})
        missing = [a for a in required if not tests_by_assumption[a] or not present(assumptions[a], "owner")]
        flags = []
        if record["claim_status"] == "unsubstantiated":
            flags.append("corroborate_user_need")
        if len(alternatives) < 2:
            flags.append("develop_alternatives")
        if missing or any(not ids(solutions[solution], "assumption_ids") for solution in alternatives):
            flags.append("own_and_test_material_assumptions")
        if outcome["kind"] == "delivery_milestone":
            flags.append("confirm_target_outcome_before_prioritizing")
        comparison.append({"opportunity_id": key, "selected_for_investigation": key in selected,
                           "alternative_solution_ids": alternatives, "assumption_ids": required, "untested_or_unowned_ids": missing,
                           "test_ids": sorted({test for a in required for test in tests_by_assumption[a]}),
                           "comparison_inputs": {field: record.get(field) for field in ("coverage", "consequence", "tractability",
                                             "reach_estimate", "confidence_rationale", "claim_status")},
                           "investigation_gaps": flags})
    return {"opportunity_catalog": catalog, "opportunity_map": {"outcome": deepcopy(outcome), "opportunities": list(opportunities),
            "solutions": solution_rows, "assumptions": list(assumptions.values()), "tests": list(tests.values()),
            "parent_relationships": parents, "prerequisite_relationships": dependencies},
            "prioritization_memo": {"basis": "researcher_comparison", "proposed_selection": selected,
                                    "comparison": comparison, "prerequisite_order": order},
            "exports": {"opportunity_catalog.csv": _csv(catalog, ("id", "actor", "need_statement", "context", "evidence_ids",
                                                    "counterevidence_ids", "coverage", "confidence_rationale", "outcome_id",
                                                    "dependency_ids", "unresolved_questions"))}}


def intervention_design(data):
    """Expose decision dependencies, burden transfer and reversible learning gates."""
    evidence = _evidence(data)
    outcome = _outcome(data)
    groups = ids(data, "affected_groups")
    if not groups:
        raise ValueError("identify the affected groups")
    mechanisms = _index(data, "mechanisms")
    options, pilots = _index(data, "options"), _index(data, "pilots")
    if not options:
        raise ValueError("provide options to compare, including existing practice when relevant")
    mechanism_rows = {}
    for key, row in mechanisms.items():
        for field in ("hypothesis", "context", "alternative_explanation"):
            text(row, field)
        support, counter = _evidence_roles(row, evidence)
        mechanism_rows[key] = {**row, "status": "contested" if counter else "candidate" if support else "unsubstantiated",
                               "source_links": _locators(evidence, support + counter)}
    option_rows, parents, pilot_map = {}, {}, {}
    for key, row in options.items():
        level = choice(row, "level", {"unchanged", "information", "interface", "coordination", "ownership", "policy", "incentives"})
        text(row, "change")
        choice(row, "reversibility", {"reversible", "partially_reversible", "difficult_to_reverse"})
        _links(row, "target_groups", groups, required=True)
        targets = _links(row, "mechanism_ids", mechanisms)
        parents[key] = _links(row, "depends_on", options)
        support, counter = _evidence_roles(row, evidence)
        _optional_text(row, "owner_role", "expected_outcome", "uncertainty")
        effort = row.get("complexity", "unknown")
        if effort not in ("low", "medium", "high", "unknown"):
            raise ValueError("complexity must be low, medium, high or unknown")
        prerequisites = list(_index(row, "prerequisites").values())
        unmet = []
        for prereq in prerequisites:
            text(prereq, "requirement")
            status = choice(prereq, "status", {"confirmed", "unknown", "blocked"})
            known = _links(prereq, "evidence_ids", evidence)
            if status != "confirmed" or not known or not present(prereq, "owner_role"):
                unmet.append(prereq["id"])
        effects = _index(row, "effects")
        for impact in effects.values():
            if text(impact, "group") not in groups:
                raise ValueError("effect references an unknown affected group")
            text(impact, "effect")
            choice(impact, "direction", {"benefit", "burden", "uncertain"})
            _links(impact, "evidence_ids", evidence)
            _optional_text(impact, "missing_evidence")
        option_rows[key] = {**row, "level": level, "complexity": effort,
                            "mechanism_ids": targets, "effects": list(effects.values()), "unmet_prerequisite_ids": unmet,
                            "source_links": _locators(evidence, support + counter),
                            "possible_burden_shift": {i["direction"] for i in effects.values()} >= {"benefit", "burden"},
                            "unexamined_groups": sorted(set(groups).difference(i["group"] for i in effects.values())),
                            "burden_evidence_gaps": [{"group": impact["group"],
                                                      "question": impact.get("missing_evidence") or "Measure burden for this group across relevant shifts."}
                                                     for impact in effects.values()
                                                     if impact["direction"] in ("burden", "uncertain")]}
    for pilot in pilots.values():
        option = text(pilot, "option_id")
        if option not in options or option in pilot_map:
            raise ValueError("provide at most one pilot protocol per known option")
        missing_fields = [field for field in ("scope", "comparison", "elapsed_window", "review_point", "stop_condition",
                          "disconfirming_result", "next_learning_step", "rollback_owner", "fidelity_check", "safeguards")
                          if not present(pilot, field)]
        measurements = _index(pilot, "measures")
        measure_kinds, burden_monitored = set(), set()
        for row in measurements.values():
            measure_kinds.add(choice(row, "kind", {"leading", "outcome", "burden"}))
            text(row, "indicator")
            group = text(row, "group")
            if group not in groups:
                raise ValueError("pilot measure references an unknown affected group")
            if row["kind"] == "burden":
                burden_monitored.add(group)
        missing_fields.extend(sorted({"leading", "outcome"}.difference(measure_kinds)))
        for impact in option_rows[option]["effects"]:
            if impact["direction"] in ("burden", "uncertain") and impact["group"] not in burden_monitored:
                missing_fields.append(f"burden_measure:{impact['group']}")
        pilot_map[option] = {**pilot, "open_requirements": sorted(set(missing_fields)),
                             "status": "incomplete" if missing_fields else "protocol_for_review"}
    ordered = topological(parents)
    proposed = _links(data, "proposed_option_ids", options)
    for key in ordered:
        option = option_rows[key]
        blockers = [parent for parent in parents[key] if option_rows[parent]["status"] != "candidate_for_pilot_review"]
        gaps = []
        if blockers or option["unmet_prerequisite_ids"]:
            gaps.append("test_prerequisites_before_rollout")
        if not all(mechanism_rows[m]["status"] == "candidate" for m in option["mechanism_ids"]) or not option["mechanism_ids"]:
            gaps.append("investigate_mechanism_in_context")
        if not present(option, "owner_role"):
            gaps.append("confirm_operational_owner")
        if option["unexamined_groups"]:
            gaps.append("review_unexamined_affected_groups")
        if key not in pilot_map or pilot_map[key]["open_requirements"]:
            gaps.append("complete_feasible_pilot_protocol")
        option.update(status="learning_only" if gaps else "candidate_for_pilot_review", decision_gaps=gaps,
                      blocked_by_option_ids=blockers)
    levels = sorted({row["level"] for row in option_rows.values()})
    return {"outcome": deepcopy(outcome), "mechanisms": list(mechanism_rows.values()), "intervention_options": list(option_rows.values()),
            "comparison_brief": {"levels_considered": levels, "sequence": ordered, "proposed_option_ids": proposed,
                                 "criteria_gaps": [label for condition, label in (
                                     (len(levels) < 2, "compare_distinct_intervention_levels"),
                                     (not any(o["complexity"] == "low" or o["level"] == "unchanged" for o in option_rows.values()),
                                      "compare_a_low_complexity_or_unchanged_option")) if condition]},
            "pilot_protocols": list(pilot_map.values()),
            "exports": {"intervention_options.csv": _csv(option_rows.values(), ("id", "change", "level", "target_groups",
                                               "mechanism_ids", "evidence_ids", "assumptions", "prerequisites", "owner_role",
                                               "cost_categories", "effects", "reversibility", "expected_outcome", "uncertainty"))}}


_FINANCIAL_TERM = re.compile(r"\b(?:savings?|revenue|profit|ROI|financial returns?|cost (?:reductions?|saving)|sales uplift)\b", re.I)
_NUMBER = re.compile(r"(?:[$€£]\s*\d|\d[\d.,]*\s*(?:%|percent\b|basis points\b|(?:thousand|million|billion)\b)|\b\d[\d.,]*\b)", re.I)


def _commercial_metric(row, evidence, required_scope):
    name = text(row, "name")
    unit = text(row, "unit")
    scope = text(row, "scope")
    kind = choice(row, "basis", {"observed", "modeled"})
    value = row.get("value")
    if type(value) not in (int, float) or (type(value) is float and not isfinite(value)):
        raise ValueError("commercial_metric value must be finite")
    sources = _links(row, "evidence_ids", evidence)
    if kind == "observed":
        valid = bool(sources) and scope == required_scope and all(
            evidence[key].get("kind") == "commercial_measure" and evidence[key].get("scope") == scope for key in sources)
    else:
        valid = all(present(row, field) for field in ("formula", "assumptions", "horizon", "owner"))
    if valid:
        return {**row, "name": name, "unit": unit,
                "status": "conditional_scenario" if kind == "modeled" else "observed_within_scope"}
    return {"name": name, "unit": unit, "scope": scope, "status": "amount_withheld_for_review"}


def strategy_translation(data):
    """Review a scoped strategic argument and return observable switching conditions."""
    evidence = _evidence(data)
    decision = object_field(data, "decision")
    text(decision, "question")
    _optional_text(decision, "owner", "user_outcome", "business_outcome", "constraint", "value_judgment")
    findings, options, arguments = (_index(data, field) for field in ("findings", "options", "arguments"))
    scope, rationale, impacts_by_segment = {}, [], defaultdict(list)
    for key, finding in findings.items():
        for field in ("supported_claim", "scope", "limitations", "segment"):
            text(finding, field)
        support, counter = _evidence_roles(finding, evidence)
        scope[key] = {**finding, "source_links": _locators(evidence, support + counter),
                      "status": "hypothesis" if not support else "contested" if counter else "scoped_finding"}
    for option in options.values():
        text(option, "choice")
        choice(option, "reversibility", {"reversible", "partially_reversible", "difficult_to_reverse"})
        _optional_text(option, "risk", "requirements", "value_tradeoff", "comparison_rationale")
    for row in arguments.values():
        option, finding = text(row, "option_id"), text(row, "finding_id")
        if option not in options or finding not in scope:
            raise ValueError("argument must connect a known finding to a known option")
        for field in ("implication", "connecting_assumption", "alternative_explanation", "expected_outcome", "uncertainty"):
            text(row, field)
        direction = choice(row, "direction", {"improves", "worsens", "uncertain", "unchanged"})
        source = scope[finding]
        segment = row.get("segment", source["segment"])
        if segment != source["segment"]:
            raise ValueError("argument segment cannot broaden the finding; make transfer an explicit assumption")
        clean = deepcopy(row)
        if "commercial_metric" in row:
            clean["commercial_metric"] = _commercial_metric(object_field(row, "commercial_metric"), evidence, source["scope"])
        withheld_text = []
        for field in ("implication", "expected_outcome"):
            if _FINANCIAL_TERM.search(row[field]) and _NUMBER.search(row[field]):
                # Free text cannot bind a number, unit and scope reliably. Keep verified values in the structured metric.
                clean[field] = "Commercial effect remains a hypothesis pending a verified or modeled estimate."
                withheld_text.append(field)
        clean.update(segment=segment, finding=source, commercial_text_withheld=withheld_text)
        rationale.append(clean)
        impacts_by_segment[option].append({"segment": segment, "direction": direction, "argument_id": row["id"]})
    nominated = data.get("proposed_option_id")
    if nominated is not None and (not isinstance(nominated, str) or nominated not in options):
        raise ValueError("proposed_option_id must be a known option")
    switch_conditions = []
    for row in _index(data, "scenarios").values():
        target = text(row, "switch_to_option_id")
        if target not in options or target == nominated:
            raise ValueError("scenario must switch to a distinct known option")
        for field in ("condition", "observable_signal", "assumption_owner"):
            text(row, field)
        _links(row, "argument_ids", arguments, required=True)
        switch_conditions.append(row)
    selected_rows = [r for r in rationale if r["option_id"] == nominated]
    option_comparison = [{"option_id": option, "scoped_argument_ids": [r["id"] for r in rationale if r["option_id"] == option],
                          "rationale": row.get("comparison_rationale"), "reversibility": row["reversibility"]}
                         for option, row in options.items()]
    gaps = []
    if nominated is None:
        gaps.append("resolve_proposed_choice")
    if not decision.get("owner") or not decision.get("constraint"):
        gaps.append("confirm_decision_owner_and_constraints")
    if len(options) < 2:
        gaps.append("develop_credible_alternative")
    if any(not row["scoped_argument_ids"] and not row["rationale"] for row in option_comparison):
        gaps.append("substantiate_comparison_of_alternatives")
    if nominated and not any(row["finding"]["source_links"] and row["finding"]["status"] != "hypothesis" for row in selected_rows):
        gaps.append("link_proposed_option_to_supporting_evidence")
    if nominated and not any(nominated in {arguments[arg]["option_id"] for arg in row["argument_ids"]} for row in switch_conditions):
        gaps.append("test_an_assumption_that_could_change_choice")
    tradeoffs = []
    for option, impacts in impacts_by_segment.items():
        canonical = defaultdict(set)
        for impact in impacts:
            canonical[impact["segment"]].add(impact["direction"])
        improvement = sorted(k for k, v in canonical.items() if "improves" in v)
        harm = sorted(k for k, v in canonical.items() if "worsens" in v)
        if improvement and harm:
            tradeoffs.append({"option_id": option, "improves_segments": improvement, "worsens_segments": harm})
    followthrough = data.get("followthrough", {})
    if not isinstance(followthrough, dict):
        raise ValueError("followthrough must be an object")
    if followthrough.get("selected_option") is not None:
        if not isinstance(followthrough["selected_option"], str) or followthrough["selected_option"] not in options:
            raise ValueError("followthrough selection must refer to a known option")
        for field in ("owner", "review_point", "decision_record"):
            text(followthrough, field)
    return {"strategy_argument": rationale,
            "decision_brief": {"decision": deepcopy(decision), "options": list(options.values()), "proposed_option_id": nominated,
                               "review_status": "provisional" if gaps else "ready_for_decision_owner_review",
                               "review_gaps": gaps, "segment_effects": dict(impacts_by_segment), "distributional_tradeoffs": tradeoffs,
                               "conditions_that_change_choice": switch_conditions, "option_comparison": option_comparison},
            "decision_followthrough": {**deepcopy(followthrough), "selected_option": followthrough.get("selected_option"),
                                       "status": "recorded_by_caller" if followthrough.get("selected_option") else "awaiting_owner"},
            "exports": {"strategy_argument.csv": _csv(rationale, ("id", "finding_id", "finding", "implication", "connecting_assumption",
                                                   "alternative_explanation", "option_id", "expected_outcome", "uncertainty", "segment"))}}


HANDLERS = {
    "R030": service_blueprint,
    "R031": ontology_design,
    "R034": opportunity_space,
    "R035": intervention_design,
    "R038": strategy_translation,
}
