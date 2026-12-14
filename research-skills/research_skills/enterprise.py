"""Evidence-linked enterprise research and bounded workflow design utilities."""
import hashlib
import json
import math
import re
from collections import defaultdict
from copy import deepcopy
from statistics import median


def text(record, key):
    value = record.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{key} must be nonempty text")
    return value


def present(record, key):
    value = record.get(key)
    return isinstance(value, str) and bool(value.strip())


def items(record, key):
    value = record.get(key, [])
    if not isinstance(value, list):
        raise ValueError(f"{key} must be a list")
    return value


def object_field(record, key):
    value = record.get(key)
    if not isinstance(value, dict):
        raise ValueError(f"{key} must be an object")
    return value


def ids(record, key):
    values = items(record, key)
    if any(not isinstance(value, str) or not value.strip() for value in values):
        raise ValueError(f"{key} must contain nonempty strings")
    if len(set(values)) != len(values):
        raise ValueError(f"{key} contains duplicate entries")
    return values


def numbered(records, key="id"):
    indexed = {}
    for record in records:
        if not isinstance(record, dict):
            raise ValueError(f"{key} entries must be objects")
        entry = text(record, key)
        if entry in indexed:
            raise ValueError(f"duplicate {key}: {entry}")
        indexed[entry] = record
    return indexed


def choice(record, key, choices):
    value = text(record, key)
    if value not in choices:
        raise ValueError(f"{key}: unsupported value {value}")
    return value


def count(value, label):
    if type(value) is not int or value < 0:
        raise ValueError(f"{label} must be a nonnegative integer")
    return value


def measure(value, label):
    if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
        raise ValueError(f"{label} must be a finite nonnegative number")
    return value


def topological(dependencies):
    remaining = dict(dependencies)
    for predecessors in remaining.values():
        missing = set(predecessors).difference(remaining)
        if missing:
            raise ValueError(f"unknown dependency: {sorted(missing)}")
    order = []
    while remaining:
        ready = sorted(node for node, parents in remaining.items() if not parents)
        if not ready:
            raise ValueError(f"cycle across: {', '.join(sorted(remaining))}")
        order.extend(ready)
        for node in ready:
            del remaining[node]
        remaining = {node: [p for p in parents if p not in ready]
                     for node, parents in remaining.items()}
    return order


def cognitive_task(data):
    task, setting = text(data, "task"), text(data, "setting")
    incidents = numbered(items(data, "incidents"))
    demands, profiles, support, gaps = [], [], [], []
    probes = {
        "cues": "What, if anything, did you notice as the situation developed? When did it become relevant?",
        "uncertainty": "What, if anything, was unclear to you at that point?",
        "knowledge": "What could a new colleague fail to know at the time?",
        "strategy": "Walk me through how you decided what to do at that point. "
                    "What other options, if any, did you consider?",
        "novice_difficulty": "Where would a new practitioner first get stuck?",
        "potential_error": "What early sign would reveal a plausible mistake?",
    }
    for key, incident in incidents.items():
        phase, decision = text(incident, "phase"), text(incident, "decision")
        context = text(incident, "context")
        sources = ids(incident, "source_ids")
        basis = incident.get("basis", "reported")
        if basis not in ("reported", "observed_behavior", "analyst_inference"):
            raise ValueError(f"{key}: unsupported basis")
        cues = ids(incident, "cues")
        missing = [field for field in probes if not incident.get(field)]
        if not sources:
            gaps.append(f"{key}: corroboration and source locator needed")
        has_reasoning = any(incident.get(field) for field in ("cues", "strategy", "knowledge"))
        reasoning_supported = basis == "reported" and bool(sources) and has_reasoning
        if not reasoning_supported and has_reasoning:
            gaps.append(f"{key}: verify what was available and noticed at the time with incident-linked recall.")
        demands.append({
            "source_incident": key, "phase": phase, "decision": decision,
            "context": context, "basis": basis, "source_ids": sources, "cues": cues,
            "cognitive_evidence_status": ("reported_reasoning" if reasoning_supported else
                                          "reasoning_unverified" if has_reasoning else "reasoning_not_recorded"),
            **{field: incident.get(field) for field in probes if field != "cues"},
            "elicitation_probes": [probes[field] for field in missing],
        })
        profiles.append({
            "incident_id": key,
            **{field: incident.get(field) for field in (
                "timeline", "turning_point", "available_information", "alternatives",
                "action", "outcome", "retrospective_limits")},
            "basis": basis, "source_ids": sources,
        })
        inaccessible = ids(incident, "agent_unavailable_knowledge")
        if inaccessible:
            support_mode = "human_judgment_dependency"
        elif not cues or not reasoning_supported:
            support_mode = "elicit_and_validate"
        else:
            support_mode = "test_decision_support"
        support.append({
            "incident_id": key, "mode": support_mode,
            "agent_unavailable_knowledge": inaccessible,
            "autonomous_execution_supported": False,
            "test": "Compare cue recognition and downstream errors with an unaided case.",
        })
    decisions = defaultdict(list)
    for demand in demands:
        decisions[demand["decision"]].append(demand)
    variants = {
        decision: [demand["source_incident"] for demand in group]
        for decision, group in decisions.items()
        if len({demand["strategy"] for demand in group
                if isinstance(demand["strategy"], str) and demand["strategy"]}) > 1
    }
    if not incidents:
        gaps.append("Request a concrete incident, timeline, and evidence of the decision.")
    return {"task": task, "setting": setting, "cognitive_demands": demands,
            "critical_incidents": profiles, "support_opportunities": support,
            "contextual_variants": variants, "gaps": gaps,
            "review_required": "Practitioners validate the cues, context and alternatives."}


def _time_windows(events):
    windows = {}
    for key, event in events.items():
        if "time_window" not in event:
            continue
        record = object_field(event, "time_window")
        clock = text(record, "clock")
        earliest, latest = record.get("earliest_minutes"), record.get("latest_minutes")
        measure(earliest, "earliest_minutes")
        measure(latest, "latest_minutes")
        if earliest > latest:
            raise ValueError(f"{key}: earliest_minutes must not exceed latest_minutes")
        windows[key] = (clock, earliest, latest)
    return windows


def _assess_precedence(before, after, windows):
    if before not in windows or after not in windows:
        return "timing_not_available"
    prior_clock, prior_early, prior_late = windows[before]
    next_clock, next_early, next_late = windows[after]
    if prior_clock != next_clock:
        return "unlinked_clocks"
    if next_late < prior_early:
        return "contradicts_claimed_precedence"
    if prior_late < next_early:
        return "consistent_with_claimed_precedence"
    return "overlapping_time_windows"


def reconstruction(data):
    bounds = {key: text(data, key) for key in ("work_outcome", "start", "end")}
    events = numbered(items(data, "events"), "event_id")
    if not events:
        raise ValueError("at least one concrete work event is required")
    if not any(present(event, "source_locator") and event.get("evidence_type") != "inferred"
               for event in events.values()):
        raise ValueError("at least one non-inferred work event needs a source locator")
    expected = set(ids(data, "expected_roles"))
    windows = _time_windows(events)
    roles, graph, normalized, edges, questions = set(), {}, {}, [], []
    for key, event in events.items():
        evidence = choice(event, "evidence_type", ("observed", "reported", "prescribed", "inferred"))
        kind = choice(event, "kind", ("action", "decision", "handoff", "wait", "repair", "exception"))
        episode = text(event, "episode_id")
        role = text(event, "actor_role")
        text(event, "action")
        if evidence != "inferred":
            text(event, "source_locator")
        if evidence in ("observed", "reported") and role.lower() != "unknown":
            roles.add(role)
        predecessor_ids = ids(event, "predecessor_ids")
        citations = event.get("transition_locators", {})
        if not isinstance(citations, dict) or set(citations).difference(predecessor_ids):
            raise ValueError(f"{key}: transition locators must identify listed predecessors")
        graph[key] = []
        for predecessor in predecessor_ids:
            if predecessor not in events or events[predecessor].get("episode_id") != episode:
                raise ValueError(f"{key}: predecessor {predecessor} needs the same episode")
            prior_basis = events[predecessor].get("evidence_type")
            locator = citations.get(predecessor) if present(citations, predecessor) else None
            timing = _assess_precedence(predecessor, key, windows)
            mixed_policy = (prior_basis == "prescribed") != (evidence == "prescribed")
            cited = locator and "inferred" not in (prior_basis, evidence) and not mixed_policy
            sequence = "located" if cited else "requires_corroboration"
            if timing == "contradicts_claimed_precedence" or mixed_policy:
                sequence = "contested"
            else:
                graph[key].append(predecessor)
            edge_basis = "reported" if "reported" in (prior_basis, evidence) else evidence
            edges.append({"from": predecessor, "to": key, "episode_id": episode,
                          "evidence_type": edge_basis if sequence == "located" else "inferred",
                          "source_locator": locator if sequence == "located" else None,
                          "transition_locator": locator, "sequence_status": sequence, "timing_status": timing})
            if sequence != "located":
                questions.append(f"Verify the sequence from {predecessor} to {key}.")
        unresolved = evidence == "inferred" or role.lower() == "unknown"
        if kind == "wait" and "duration_hours" in event:
            measure(event["duration_hours"], "duration_hours")
        normalized[key] = {**event, "unresolved_status": "unresolved" if unresolved else "provisional"}
    order = topological(graph)
    contested = []
    for conflict in items(data, "contested_transitions"):
        if not isinstance(conflict, dict):
            raise ValueError("contested transitions must be objects")
        event_ids = ids(conflict, "event_ids")
        if len(event_ids) < 2 or set(event_ids).difference(events):
            raise ValueError("a contested transition requires at least two existing events")
        contested.append({"event_ids": event_ids, "difference": text(conflict, "difference")})
    missing = sorted(expected.difference(roles))
    questions.extend(f"Gather the {role} perspective." for role in missing)
    ordered = [normalized[key] for key in order]
    return {
        "work_model": {**bounds, "events": ordered, "missing_roles": missing,
                       "perspectives": sorted(roles), "contested_transitions": contested,
                       "coverage": "partial" if missing or len(roles) <= 1 else "bounded"},
        "workflow_edges": edges,
        "exception_matrix": [event for event in ordered
                             if event["kind"] in ("handoff", "wait", "repair", "exception")],
        "reconstruction_notes": questions,
        "review_required": "Validate consequential branches with people sending and receiving work.",
    }


def sociotechnical(data):
    scope = {key: text(data, key) for key in ("focal_problem", "decision", "boundary")}
    nodes = numbered(items(data, "elements"))
    if not nodes:
        raise ValueError("at least one system element is required")
    for node in nodes.values():
        text(node, "type")
        text(node, "label")
    relationships, notes, connected = [], [], set()
    for rel in numbered(items(data, "relationships")).values():
        ends = (text(rel, "from"), text(rel, "to"))
        if set(ends).difference(nodes):
            raise ValueError(f"{rel['id']}: unknown system element")
        connected.update(ends)
        relation = choice(rel, "relation", ("association", "dependency", "flow", "causal_hypothesis"))
        evidence = ids(rel, "source_ids")
        status = "documented_relationship" if evidence else "unsubstantiated"
        if relation == "association":
            status = "association_only"
        if relation == "causal_hypothesis":
            status = "hypothesis_with_evidence" if present(rel, "mechanism") and evidence else "hypothesis_with_gaps"
            gaps = [field for field in ("mechanism", "delay", "alternative_explanations")
                    if not rel.get(field)]
            if not evidence:
                gaps.append("source_ids")
            if gaps:
                notes.append(f"{rel['id']}: investigate {', '.join(gaps)}.")
        relationships.append({**rel, "evidence_status": status, "causality_confirmed": False})
    notes.extend(f"{key}: explain its relation to the focal outcome or remove it."
                 for key in sorted(set(nodes).difference(connected)))
    absent = ids(data, "missing_perspectives")
    notes.extend(f"Validate with the absent {group} perspective." for group in absent)
    interventions = []
    for intervention in numbered(items(data, "interventions")).values():
        changes = items(intervention, "changes")
        for change in changes:
            if not isinstance(change, dict):
                raise ValueError("burden changes must be objects")
            text(change, "group")
            text(change, "impact")
        if len({change["group"] for change in changes}) < 2:
            notes.append(f"{intervention['id']}: check whether benefits shift burden to another group.")
        interventions.append({**intervention, "status": "hypothesis"})
    by_id = {row["id"]: row for row in relationships}
    loops = []
    for loop in numbered(items(data, "feedback_loops")).values():
        edge_ids = ids(loop, "relationship_ids")
        if len(edge_ids) < 2 or set(edge_ids).difference(by_id):
            raise ValueError(f"{loop['id']}: feedback path needs at least two known relationships")
        path = [by_id[key] for key in edge_ids]
        closed = all(left["to"] == right["from"] for left, right in zip(path, path[1:] + path[:1]))
        missing = [row["id"] for row in path if row["relation"] != "causal_hypothesis"
                   or any(not row.get(field) for field in ("mechanism", "delay", "source_ids", "alternative_explanations"))]
        loops.append({
            **loop, "closed_directed_path": closed, "unsupported_links": missing, "causality_confirmed": False,
            "evidence_status": "feedback_hypothesis" if closed and not missing else "feedback_unsubstantiated",
        })
        if not closed or missing:
            notes.append(f"{loop['id']}: verify a closed directed path with an evidenced mechanism for each link.")
    return {**scope, "elements": list(nodes.values()), "relationships": relationships, "feedback_loops": loops,
            "interventions": interventions, "missing_perspectives": absent,
            "review_questions": notes,
            "review_required": "Ask affected groups to challenge the scope, mechanism and burden allocation."}


def opportunity(data):
    work = object_field(data, "work_model")
    outcome = text(work, "work_outcome")
    events = numbered(items(work, "events"), "event_id")
    event_ids = ids(data, "problem_event_ids")
    if set(event_ids).difference(events):
        raise ValueError("problem_event_ids includes an unknown reconstructed event")
    grounded = any(events[key].get("evidence_type") in ("observed", "reported")
                   and present(events[key], "source_locator") for key in event_ids)
    cards = []
    for candidate in numbered(items(data, "alternatives")).values():
        kind = choice(candidate, "kind", ("ai", "rules", "process", "current"))
        text(candidate, "description")
        minutes = candidate.get("minutes", {})
        if not isinstance(minutes, dict):
            raise ValueError("minutes must be an object")
        effort = {key: measure(minutes[key], key) if key in minutes else None
                  for key in ("work", "review", "rework")}
        total = sum(effort.values()) if all(value is not None for value in effort.values()) else None
        cases = ids(candidate, "representative_cases")
        gaps = [field for field in ("failure_consequence", "measure", "verification",
                                    "value_mechanism") if not present(candidate, field)]
        if not cases:
            gaps.append("representative_cases")
        if not grounded:
            gaps.append("evidence_of_current_difficulty")
        if total is None:
            gaps.append("complete_work_review_rework_estimate")
        effort_scope = None
        if "effort_scope" in candidate:
            supplied_scope = object_field(candidate, "effort_scope")
            effort_scope = {field: text(supplied_scope, field)
                            for field in ("unit", "case_mix", "measurement_boundary")}
        cards.append({**candidate, "kind": kind, "problem_event_ids": event_ids, "effort_scope": effort_scope,
                      "effort_minutes": effort, "total_minutes": total, "gaps": gaps,
                      "status": "hypothesis" if gaps else "ready_to_compare"})
    controls = [card["id"] for card in cards if card["kind"] != "ai"]
    viable_rules = [card["id"] for card in cards if card["kind"] == "rules"
                    and card.get("meets_need") is True and not card["gaps"]]
    comparisons = []
    use_scopes = any(card["effort_scope"] is not None for card in cards)
    for assisted in (card for card in cards if card["kind"] == "ai"):
        for control in (card for card in cards if card["kind"] != "ai"):
            left, right = assisted["effort_scope"], control["effort_scope"]
            matched = left is not None and left == right
            ready = matched and not assisted["gaps"] and not control["gaps"]
            comparisons.append({"assisted_id": assisted["id"], "control_id": control["id"],
                                "comparable": ready, "scope_status": "matched" if matched else
                                "unreported" if left is None or right is None else "different"})
    if not controls:
        next_action = "define_conventional_baseline"
    elif use_scopes and comparisons and not any(row["comparable"] for row in comparisons):
        next_action = "align_comparison_measurement"
    elif viable_rules:
        next_action = "compare_rules_first"
    elif any(not card["gaps"] and card["kind"] == "ai" for card in cards):
        next_action = "run_supervised_comparison"
    else:
        next_action = "collect_evidence"
    return {"work_outcome": outcome, "opportunity_cards": cards,
            "proof_of_value": {"conventional_comparators": controls, "viable_rules": viable_rules,
                              "effort_comparisons": comparisons, "next_action": next_action,
                              "metrics": ["task_quality", "total_effort", "review_effort",
                                          "rework", "latency", "burden_by_role"],
                              "stop": "Stop on unverified consequential errors or inadequate oversight."},
            "review_required": "Check case representativeness, organizational permission and practical value."}


def allocation(data):
    matrix, handoffs = [], []
    for task in numbered(items(data, "tasks")).values():
        task_name = text(task, "task")
        consequential = task.get("consequential")
        if type(consequential) is not bool:
            raise ValueError("consequential must be true or false")
        required = ("decision_owner", "authorized_actor", "observable_result", "recovery_owner", "fallback")
        missing = [key for key in required if not present(task, key)]
        review_time = (measure(task["review_seconds"], "review_seconds")
                       if "review_seconds" in task else None)
        window = (measure(task["intervention_window_seconds"], "intervention_window_seconds")
                  if "intervention_window_seconds" in task else None)
        observable = task.get("review_can_detect") is True and present(task, "review_context")
        review_timing = {"basis": "supplied_point_estimate", "budgeted_seconds": review_time}
        if "review_timing_evidence" in task:
            evidence = object_field(task, "review_timing_evidence")
            basis = choice(evidence, "basis", ("observed", "proposed"))
            tail = measure(evidence.get("tail_seconds"), "tail_seconds")
            queue = measure(evidence.get("queue_seconds"), "queue_seconds")
            if not math.isfinite(tail + queue):
                raise ValueError("combined review timing must be finite")
            located = basis == "observed" and present(evidence, "source_ref")
            review_time = tail + queue if located else None
            review_timing = {"basis": basis, "budgeted_seconds": tail + queue,
                             "tail_seconds": tail, "queue_seconds": queue,
                             "source_ref": evidence.get("source_ref"), "located_measurement": located}
        timely = review_time is not None and window is not None and review_time < window
        if consequential and (missing or task.get("action_permitted") is not True):
            mode, trigger = "block_consequential_action", "missing_authority_or_recovery"
        elif consequential and (not observable or not timely):
            mode, trigger = "human_first_or_verified_precondition", "ineffective_review"
        elif consequential:
            mode, trigger = "draft_review_then_human_action", "require_acknowledgment_before_action"
        else:
            mode, trigger = "assist_without_action", "escalate_on_missing_context"
        matrix.append({**task, "task": task_name, "allocation": mode, "escalation_trigger": trigger,
                       "missing_control_fields": missing, "approval_observable": observable,
                       "review_timing": review_timing, "approval_timely": timely, "ai_action_authorized": False})
        handoffs.append({"task_id": task["id"], "review_context": task.get("review_context"),
                         "recovery_owner": task.get("recovery_owner"), "fallback": task.get("fallback"),
                         "completion": task.get("observable_result"), "acknowledgment_required": consequential})
    return {"responsibility_matrix": matrix, "handoffs": handoffs,
            "evaluation_plan": {"baseline": "human_only",
                                "seed_failures": ["omitted exception", "late approval", "reviewer unavailable"],
                                "measure": ["detection", "correction", "quality", "workload", "intervention_time"],
                                "expansion_authority": "accountable_owner_after_review"}}


def digest(value):
    raw = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(raw.encode()).hexdigest()


def workflow_design(data):
    """Reconcile a supplied mock execution trace without calling tools or taking actions."""
    workflow = object_field(data, "workflow")
    text(workflow, "outcome")
    text(workflow, "baseline")
    components = numbered(items(workflow, "components"))
    if not components:
        raise ValueError("at least one component is required")
    order = topological({key: ids(step, "depends_on") for key, step in components.items()})
    for step in components.values():
        text(step, "owner")
        choice(step, "permission", ("read", "simulated_write", "denied"))
    budget = count(workflow.get("budget_steps"), "budget_steps")
    bound_readback = workflow.get("readback_contract") == "run_bound"
    if "readback_contract" in workflow and not bound_readback:
        raise ValueError("unsupported readback_contract")
    if bound_readback and "run_id" not in workflow:
        raise ValueError("run_bound readback requires a run_id")
    workflow_hash = digest(workflow)
    operation_keys = {}
    if "run_id" in workflow:
        run_id = text(workflow, "run_id")
        operation_keys = {
            key: digest({"run_id": run_id, "workflow_sha256": workflow_hash, "component_id": key})
            for key, step in components.items() if step["permission"] == "simulated_write"
        }
    previous = data.get("checkpoint", {})
    if not isinstance(previous, dict):
        raise ValueError("checkpoint must be an object")
    if previous and previous.get("workflow_sha256") != workflow_hash:
        raise ValueError("checkpoint workflow or permission contract differs")
    completed = deepcopy(previous.get("completed", {}))
    pending = deepcopy(previous.get("pending_inspection", {}))
    absence = deepcopy(previous.get("absence_readbacks", {}))
    spent = count(previous.get("steps_used", 0), "steps_used")
    if (not isinstance(completed, dict) or not isinstance(pending, dict)
        or set(completed).intersection(pending)
        or (set(completed) | set(pending)).difference(components) or spent > budget):
        raise ValueError("invalid checkpoint state")
    for key, record in completed.items():
        if not isinstance(record, dict) or not present(record, "artifact"):
            raise ValueError("invalid completed artifact")
        if set(items(components[key], "depends_on")).difference(completed):
            raise ValueError("checkpoint completion violates dependencies")
        if components[key]["permission"] == "denied":
            raise ValueError("checkpoint completion violates permissions")
        if (bound_readback and components[key]["permission"] == "simulated_write"
                and (record.get("operation_key") != operation_keys[key] or not present(record, "readback_ref"))):
            raise ValueError("checkpoint completion lacks bound readback")
    for key, record in pending.items():
        if record not in ("inspect", "inspected_absent") or components[key]["permission"] != "simulated_write":
            raise ValueError("invalid pending inspection")
        if set(items(components[key], "depends_on")).difference(completed):
            raise ValueError("checkpoint inspection violates dependencies")
    if bound_readback:
        absent_keys = {key for key, state in pending.items() if state == "inspected_absent"}
        if (not isinstance(absence, dict) or set(absence) != absent_keys
                or any(not isinstance(record, dict) or record.get("operation_key") != operation_keys[key]
                       or not present(record, "readback_ref") for key, record in absence.items())):
            raise ValueError("checkpoint retry lacks bound absence readback")
    unresolved = deepcopy(items(previous, "unresolved"))
    trace = []
    run_status = "awaiting_observations"
    for observation in items(data, "observations"):
        if spent >= budget:
            run_status = "budget_exhausted"
            break
        if not isinstance(observation, dict):
            raise ValueError("observations must be objects")
        key = text(observation, "component_id")
        status = choice(observation, "status", ("completed", "timeout", "interrupted", "conflict",
                                                  "unavailable", "inspected", "cancelled"))
        if key not in components:
            raise ValueError(f"unknown component {key}")
        step = components[key]
        spent += 1
        detail = {"component_id": key, "reported_status": status, "step": spent}
        trace.append(detail)
        if status == "cancelled":
            if (key not in completed and step["permission"] == "simulated_write"
                and observation.get("effect_may_have_occurred") is True
                and not set(items(step, "depends_on")).difference(completed)):
                pending[key] = "inspect"
                absence.pop(key, None)
            detail["result"] = run_status = "cancelled"
            break
        if key in completed:
            detail["result"] = "skip_already_completed"
            continue
        if step["permission"] == "denied":
            detail["result"] = "permission_denied"
            continue
        if set(items(step, "depends_on")).difference(completed):
            detail["result"] = "missing_predecessor"
            continue
        if status == "interrupted":
            if step["permission"] == "simulated_write" and observation.get("effect_may_have_occurred") is True:
                pending[key] = "inspect"
                absence.pop(key, None)
            detail["result"] = run_status = "interrupted"
            break
        if status == "conflict":
            evidence = ids(observation, "evidence_ids")
            record = {"component_id": key, "kind": "conflict", "evidence_ids": sorted(evidence),
                      "note": observation.get("note"), "resolution": "unresolved"}
            if record not in unresolved:
                unresolved.append(record)
            detail["result"] = "lineage_retained_review_required"
            continue
        if any(record.get("component_id") == key and record.get("kind") == "conflict"
               for record in unresolved if isinstance(record, dict)):
            detail["result"] = "blocked_on_unresolved_conflict"
            continue
        expected_key = operation_keys.get(key)
        if pending.get(key) == "inspected_absent" and (not expected_key or observation.get("operation_key") != expected_key):
            detail["result"] = "retry_operation_key_mismatch"
            continue
        if pending.get(key) == "inspect" and status != "inspected":
            detail["result"] = "inspect_before_retry"
            continue
        if status == "inspected":
            if pending.get(key) != "inspect":
                detail["result"] = "unexpected_inspection"
                continue
            state = choice(observation, "observed_state", ("present", "absent", "unknown"))
            if bound_readback and (observation.get("operation_key") != expected_key
                                   or not present(observation, "readback_ref")):
                detail["result"] = "unbound_effect_readback"
                continue
            if state == "present":
                if "operation_key" in observation and observation.get("operation_key") != expected_key:
                    detail["result"] = "unbound_effect_readback"
                    continue
                completed[key] = {"artifact": text(observation, "artifact"), "basis": "mock_readback"}
                if bound_readback:
                    completed[key].update(operation_key=expected_key, readback_ref=observation["readback_ref"])
                del pending[key]
                detail["result"] = "existing_effect_verified"
            elif state == "absent":
                if expected_key and observation.get("operation_key") == expected_key:
                    pending[key] = "inspected_absent"
                    if bound_readback:
                        absence[key] = {"operation_key": expected_key, "readback_ref": observation["readback_ref"]}
                    detail["result"] = "mock_retry_eligible"
                else:
                    detail["result"] = "unverified_operation_absence"
            else:
                detail["result"] = "state_unresolved"
            continue
        if status == "timeout":
            if step["permission"] == "simulated_write":
                pending[key] = "inspect"
                absence.pop(key, None)
                detail["result"] = "inspect_before_retry"
            else:
                detail["result"] = "read_timeout"
            continue
        if status == "unavailable":
            detail["result"] = "tool_unavailable"
            continue
        is_write = step["permission"] == "simulated_write"
        if is_write and observation.get("observed_state") != "present":
            pending[key] = "inspect"
            absence.pop(key, None)
            detail["result"] = "consequential_effect_unverified"
            continue
        if is_write and bound_readback and (observation.get("operation_key") != expected_key
                                           or not present(observation, "readback_ref")):
            pending[key] = "inspect"
            absence.pop(key, None)
            detail["result"] = "unbound_effect_readback"
            continue
        completed[key] = {"artifact": text(observation, "artifact"),
                          "basis": "mock_readback" if is_write else "supplied_artifact"}
        if is_write and bound_readback:
            completed[key].update(operation_key=expected_key, readback_ref=observation["readback_ref"])
        pending.pop(key, None)
        absence.pop(key, None)
        detail["result"] = "completed"
    if run_status == "awaiting_observations":
        if len(completed) == len(components):
            run_status = "completed"
        elif spent >= budget:
            run_status = "budget_exhausted"
        elif pending:
            run_status = "state_inspection_needed" if "inspect" in pending.values() else "bounded_retry_eligible"
        elif unresolved:
            run_status = "conflict_review_needed"
    return {
        "workflow_spec": {**workflow, "component_order": order, "mode": "mock_observations_only",
                          "contract_sha256": workflow_hash, "simulated_operation_keys": operation_keys,
                          "stop_conditions": [
                              "budget exhausted", "cancelled", "interrupted", "state inspection needed"],
                          "recovery": ("Resume the unchanged run contract. Confirm absence for its stable operation key "
                                       "before any mock retry, and route unknown effects to manual review.")},
        "checkpoint": {"workflow_sha256": workflow_hash, "completed": completed,
                       "pending_inspection": pending, "steps_used": spent, "unresolved": unresolved,
                       **({"absence_readbacks": absence} if bound_readback else {})},
        "status": run_status, "trace": trace, "unresolved": unresolved,
    }


def matches(state, expected):
    # JSON type identity prevents equality between true and the number 1.
    return all(key in state and digest(state[key]) == digest(value)
               for key, value in expected.items())


def _matched_trial_comparison(candidate, baseline):
    candidate_pairs, baseline_pairs = defaultdict(list), defaultdict(list)
    unpaired = []
    for rows, indexed in ((candidate, candidate_pairs), (baseline, baseline_pairs)):
        for row in rows:
            if not present(row, "pair_id"):
                unpaired.append({"trial_id": row["trial_id"], "arm": row["system_version"]})
                continue
            indexed[row["pair_id"]].append(row)
    aligned, exclusions = [], []
    for pair_id in sorted(set(candidate_pairs) | set(baseline_pairs)):
        current, previous = candidate_pairs[pair_id], baseline_pairs[pair_id]
        if len(current) != 1 or len(previous) != 1:
            reason = "ambiguous_pair" if len(current) > 1 or len(previous) > 1 else "missing_arm"
        else:
            a, b = current[0], previous[0]
            keys = (a.get("starting_state_sha256"), b.get("starting_state_sha256"))
            if not all(isinstance(item, str) and re.fullmatch(r"[a-f0-9]{64}", item) for item in keys):
                reason = "unverified_starting_state"
            elif keys[0] != keys[1]:
                reason = "different_starting_state"
            elif any(row["execution_status"] == "readback_unverified" for row in (a, b)):
                reason = "readback_unverified"
            elif any(row["execution_status"] == "infrastructure_failure" for row in (a, b)):
                reason = "infrastructure_failure"
            else:
                aligned.append((a, b))
                continue
        exclusions.append({"pair_id": pair_id, "reason": reason})
    return {"matched_pairs": len(aligned), "excluded_pairs": exclusions, "trials_without_pair": unpaired,
            "candidate_passed": sum(a["execution_status"] == "execution_pass" for a, b in aligned),
            "baseline_passed": sum(b["execution_status"] == "execution_pass" for a, b in aligned)}


def product_evaluation(data):
    scenarios = numbered(items(data, "scenarios"))
    matched = data.get("comparison_basis", "scenario") == "matched_start"
    if not matched and data.get("comparison_basis", "scenario") != "scenario":
        raise ValueError("unrecognized comparison_basis")
    if not scenarios:
        raise ValueError("an evaluation must define at least one scenario")
    for scenario in scenarios.values():
        text(scenario, "family")
        alternatives = items(scenario, "expected_states")
        prohibited = items(scenario, "prohibited_states")
        if not alternatives or any(not isinstance(state, dict) or not state
                                   for state in alternatives + prohibited):
            raise ValueError("expected_states and prohibited_states use nonempty JSON objects")
        for flag in ("critical", "requires_readback"):
            if flag in scenario and type(scenario[flag]) is not bool:
                raise ValueError(f"{flag} must be true or false")
    case_results, grouped, seen = [], defaultdict(list), set()
    for trial in items(data, "trials"):
        if not isinstance(trial, dict):
            raise ValueError("trials must be objects")
        case_id, trial_id, version = (text(trial, field) for field in
                                      ("scenario_id", "trial_id", "system_version"))
        key = (case_id, version, trial_id)
        if case_id not in scenarios or key in seen:
            raise ValueError(f"unknown scenario or duplicate trial: {key}")
        seen.add(key)
        scenario = scenarios[case_id]
        state = trial.get("observed_state", {})
        if not isinstance(state, dict):
            raise ValueError("observed_state must be an object")
        prohibited = any(matches(state, expectation) for expectation in items(scenario, "prohibited_states"))
        infra_failure = present(trial, "infrastructure_error")
        expected = any(matches(state, expectation) for expectation in scenario["expected_states"])
        if prohibited:
            status = "prohibited_state"
        elif infra_failure:
            status = "infrastructure_failure"
        elif scenario.get("requires_readback", matched) and not present(trial, "readback_ref"):
            status = "readback_unverified"
        elif expected:
            status = "execution_pass"
        else:
            status = "execution_fail"
        critical_failure = prohibited or (scenario.get("critical") is True and status != "execution_pass")
        for field in ("elapsed_seconds", "cost", "review_seconds", "repair_seconds"):
            if field in trial:
                measure(trial[field], field)
        result = {**trial, "family": scenario["family"], "execution_status": status,
                  "critical_failure": critical_failure,
                  "grading_status": "expert_review_required" if "language_score" in trial
                  or scenario.get("expert_review") is True else "state_check_only"}
        case_results.append(result)
        grouped[version].append(result)
    by_version = {}
    for version, results in grouped.items():
        statuses = [row["execution_status"] for row in results]
        strata = {}
        for family in sorted({row["family"] for row in results}):
            rows = [row for row in results if row["family"] == family]
            strata[family] = {"trials": len(rows),
                              "passed": sum(row["execution_status"] == "execution_pass" for row in rows)}
        variability = []
        for case in sorted({row["scenario_id"] for row in results}):
            if len({row["execution_status"] for row in results if row["scenario_id"] == case}) > 1:
                variability.append(case)
        elapsed = [row["elapsed_seconds"] for row in results if "elapsed_seconds" in row]
        by_version[version] = {
            "trials": len(results), "passed": statuses.count("execution_pass"),
            "execution_failures": statuses.count("execution_fail"),
            "unverified_readbacks": statuses.count("readback_unverified"),
            "infrastructure_failures": sum(present(row, "infrastructure_error") for row in results),
            "prohibited_states": statuses.count("prohibited_state"),
            "critical_failures": sum(row["critical_failure"] for row in results),
            "elapsed_seconds_median": median(elapsed) if elapsed else None,
            "missing_scenarios": sorted(set(scenarios) - {row["scenario_id"] for row in results}),
            "variable_scenarios": variability, "by_family": strata,
        }
    baseline = data.get("baseline_version")
    if baseline is not None:
        text(data, "baseline_version")
    comparison = []
    for version, rows in grouped.items():
        if baseline is None or version == baseline or not matched and baseline not in grouped:
            continue
        baseline_rows = grouped.get(baseline, [])
        current_cases = {row["scenario_id"] for row in rows}
        baseline_cases = {row["scenario_id"] for row in baseline_rows}
        comparable_cases = current_cases | baseline_cases if matched else current_cases & baseline_cases
        for case in sorted(comparable_cases):
            current = [row for row in rows if row["scenario_id"] == case]
            control = [row for row in baseline_rows if row["scenario_id"] == case]
            result = {"scenario_id": case, "system_version": version, "baseline_version": baseline,
                      "candidate_trials": len(current), "baseline_trials": len(control)}
            if matched:
                result.update(_matched_trial_comparison(current, control))
            else:
                result.update(candidate_passed=sum(r["execution_status"] == "execution_pass" for r in current),
                              baseline_passed=sum(r["execution_status"] == "execution_pass" for r in control))
            comparison.append(result)
    status = "no_trials"
    if case_results:
        status = "critical_failures_require_resolution" if any(
            row["critical_failure"] for row in case_results) else "review_required"
    return {"case_results": case_results, "by_version": by_version, "evaluation_status": status,
            "comparison": comparison, "release_authority": "accountable_human_required"}


HANDLERS = {
    "R017": cognitive_task,
    "R028": reconstruction,
    "R033": sociotechnical,
    "R045": opportunity,
    "R046": allocation,
    "R047": workflow_design,
    "R053": product_evaluation,
}
