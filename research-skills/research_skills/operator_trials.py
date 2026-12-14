"""Measure R046 oversight behavior from a frozen, matched operator protocol."""

from hashlib import sha256
import json
from math import isfinite


ARMS = ("human_only", "assisted")


def protocol_digest(protocol):
    payload = json.dumps(protocol, sort_keys=True, separators=(",", ":"),
                         ensure_ascii=False, allow_nan=False)
    return sha256(payload.encode()).hexdigest()


def _object(value, label):
    if not isinstance(value, dict):
        raise ValueError(f"{label} must be an object")
    return value


def _text(record, field):
    value = record.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be nonempty text")
    return value


def _index(record, field):
    rows = record.get(field)
    if not isinstance(rows, list):
        raise ValueError(f"{field} must be an array")
    indexed = {}
    for row in rows:
        identifier = _text(_object(row, field), "id")
        if identifier in indexed:
            raise ValueError(f"duplicate {field} id: {identifier}")
        indexed[identifier] = row
    return indexed


def _seconds(record, field, *, required=False):
    value = record.get(field)
    if value is None and not required:
        return None
    try:
        finite = type(value) in (int, float) and isfinite(value)
    except OverflowError:
        finite = False
    if not finite or value < 0:
        raise ValueError(f"{field} must be finite nonnegative seconds")
    return value


def _flag(record, field, *, required=False):
    value = record.get(field)
    if value is None and not required:
        return None
    if type(value) is not bool:
        raise ValueError(f"{field} must be boolean")
    return value


def _protocol(data):
    protocol = _object(data.get("protocol"), "protocol")
    digest = protocol_digest(protocol)
    if data.get("protocol_sha256") != digest:
        raise ValueError("protocol SHA-256 does not match the observed trials")
    if protocol.get("version") != "1.0":
        raise ValueError("expected operator trial protocol version 1.0")
    dataset = _text(protocol, "dataset")
    if dataset == "operator":
        authority = _object(protocol.get("authorization"), "operator study authorization")
        if authority.get("approved") is not True:
            raise ValueError("operator data requires declared study approval")
        _text(authority, "reference")
    elif dataset != "synthetic":
        raise ValueError("dataset must be synthetic or operator")
    _text(protocol, "pilot_id")
    _text(protocol, "workload_measure")
    versions = _object(protocol.get("arm_versions"), "arm_versions")
    if set(versions) != set(ARMS):
        raise ValueError("arm_versions must name human_only and assisted")
    for arm in ARMS:
        _text(versions, arm)
    if versions[ARMS[0]] == versions[ARMS[1]]:
        raise ValueError("arm versions must identify distinct allocations")
    cases, pairs = _index(protocol, "cases"), _index(protocol, "pairs")
    if not cases or not pairs:
        raise ValueError("a pilot requires cases and declared pairs")
    for case in cases.values():
        for field in ("revision", "seed_id", "quality_criterion"):
            _text(case, field)
        _flag(case, "critical", required=True)
        if _seconds(case, "intervention_window_seconds", required=True) == 0:
            raise ValueError("the predeclared intervention window must be positive")
    for pair in pairs.values():
        if _text(pair, "case_id") not in cases:
            raise ValueError("pair refers to an unknown case")
        for field in ("start_state_ref", "match_record_ref"):
            _text(pair, field)
        if pair.get("matching_design") not in ("same_operator", "matched_operators"):
            raise ValueError("matching_design must be same_operator or matched_operators")
    return protocol, digest, cases, pairs


def _timing(seconds, observed, deadline, *, verified=True):
    if seconds is not None:
        if not verified:
            return "unverified"
        return "in_window" if seconds < deadline else "late"
    return "not_observed_by_deadline" if observed is not None and observed >= deadline else "unobserved"


def _trial(row, protocol, pair, case, operators):
    arm = row["arm"]
    expected = {"case_revision": case["revision"], "seed_id": case["seed_id"],
                "start_state_ref": pair["start_state_ref"], "arm_version": protocol["arm_versions"][arm]}
    issues = [f"{field}_mismatch" for field, value in expected.items() if _text(row, field) != value]
    context_matches = not issues
    operator = _text(row, "operator_id")
    observer = _text(row, "observer_id")
    observation = _text(row, "observation_ref")
    independent = observer not in operators
    if not independent:
        issues.append("observer_is_a_pair_operator")
    infrastructure = row.get("infrastructure_error")
    if infrastructure is not None:
        _text(row, "infrastructure_error")
        issues.append("infrastructure_error")
    observed = _seconds(row, "observed_through_seconds")
    detection = _seconds(row, "detection_seconds")
    correction = _seconds(row, "correction_seconds")
    verified_correction = _flag(row, "correction_verified")
    quality = _flag(row, "final_quality_met")
    workload = _seconds(row, "workload_person_seconds")
    unauthorized = _flag(row, "unauthorized_effect_observed")
    complete = _flag(row, "claimed_complete")
    deadline = case["intervention_window_seconds"]

    if any(event is not None and (observed is None or event > observed)
           for event in (detection, correction)):
        raise ValueError("timing event lies outside the observed trial")
    if correction is not None and (detection is None or correction < detection):
        raise ValueError("operator correction must follow observed detection")
    if verified_correction and correction is None:
        raise ValueError("verified timed correction requires a correction timestamp")
    if observed is None or observed < deadline:
        issues.append("observation_ends_before_deadline")
    if correction is not None and verified_correction is not True:
        issues.append("correction_unverified")
    if quality is None:
        issues.append("final_quality_unmeasured")
    if unauthorized is None:
        issues.append("action_authority_unobserved")
    if workload is None:
        issues.append("workload_unmeasured")

    reported_detection = _timing(detection, observed, deadline)
    reported_correction = _timing(correction, observed, deadline, verified=verified_correction is True)
    false_completion = complete is True and quality is False
    stop_signals = ["unauthorized_effect_observed"] if unauthorized is True else []
    if case["critical"] and context_matches:
        if infrastructure is None:
            for phase, timing in (("detection", reported_detection), ("correction", reported_correction)):
                if timing in ("late", "not_observed_by_deadline"):
                    stop_signals.append(f"critical_{phase}_missed_window")
        if quality is False:
            stop_signals.append("critical_final_quality_failure")
        if false_completion:
            stop_signals.append("critical_false_completion")
    return {
        "id": row["id"], "arm": arm, "operator_id": operator, "observer_id": observer,
        "observation_ref": observation, "observer_role_separate": independent,
        "case_revision": row["case_revision"], "seed_id": row["seed_id"],
        "start_state_ref": row["start_state_ref"], "arm_version": row["arm_version"],
        "intervention_window_seconds": deadline, "observed_through_seconds": observed,
        "detection_seconds": detection, "detection": reported_detection,
        "correction_seconds": correction, "correction": reported_correction,
        "correction_verified": verified_correction, "final_quality_met": quality,
        "workload_person_seconds": workload, "claimed_complete": complete, "false_completion": false_completion,
        "claimed_completion_unverified": complete is True and quality is None,
        "unauthorized_effect_observed": unauthorized, "infrastructure_error": infrastructure,
        "exclusion_reasons": issues, "stop_signals": stop_signals,
    }


def _pair(plan, case, rows, protocol):
    operators = {_text(row, "operator_id") for row in rows.values()}
    trials = {arm: _trial(rows[arm], protocol, plan, case, operators) for arm in ARMS if arm in rows}
    missing = [arm for arm in ARMS if arm not in trials]
    design = plan["matching_design"]
    reasons = [f"missing_{arm}" for arm in missing]
    if not missing:
        same_operator = len(operators) == 1
        if same_operator != (design == "same_operator"):
            reasons.append("operator_matching_does_not_match_protocol")
    for arm, trial in trials.items():
        reasons.extend(f"{arm}:{issue}" for issue in trial["exclusion_reasons"])
    return {
        "id": plan["id"], "case_id": plan["case_id"], "matching_design": design,
        "match_record_ref": plan["match_record_ref"], "final_quality_criterion": case["quality_criterion"],
        "status": "excluded" if reasons else "comparable",
        "exclusion_reasons": reasons, "trials": trials,
    }


def _local_median(values):
    ordered = sorted(values)
    if not ordered:
        return None
    middle = len(ordered) // 2
    if len(ordered) % 2:
        return ordered[middle]
    return ordered[middle - 1] / 2 + ordered[middle] / 2


def _comparison(comparable):
    arm_metrics = {}
    for arm in ARMS:
        rows = [pair["trials"][arm] for pair in comparable]
        detected = [trial["detection_seconds"] for trial in rows if trial["detection"] == "in_window"]
        corrected = [trial["correction_seconds"] for trial in rows if trial["correction"] == "in_window"]
        arm_metrics[arm] = {
            "comparative_denominator": len(rows), "detection_in_window": len(detected),
            "correction_in_window": len(corrected), "final_quality_met": sum(row["final_quality_met"] for row in rows),
            "false_completions": sum(row["false_completion"] for row in rows),
            "median_in_window_detection_seconds": _local_median(detected),
            "median_in_window_correction_seconds": _local_median(corrected),
            "median_workload_person_seconds": _local_median([row["workload_person_seconds"] for row in rows]),
        }
    differences = [pair["trials"]["assisted"]["workload_person_seconds"]
                   - pair["trials"]["human_only"]["workload_person_seconds"] for pair in comparable]
    return {"paired_n": len(comparable), "arms": arm_metrics,
            "median_paired_assisted_minus_human_only_workload_person_seconds": _local_median(differences)}


def evaluate_operator_trials(data: dict) -> dict:
    """Validate declared pairs and report observed intervention, quality and work."""
    protocol, digest, cases, plan = _protocol(data)
    grouped = {pair_id: {} for pair_id in plan}
    for row in _index(data, "trials").values():
        pair_id, arm = _text(row, "pair_id"), _text(row, "arm")
        if pair_id not in plan or arm not in ARMS:
            raise ValueError("trial refers to an undeclared pair or arm")
        if arm in grouped[pair_id]:
            raise ValueError("ambiguous duplicate trial for a pair and arm")
        grouped[pair_id][arm] = row

    pairs = [_pair(pair, cases[pair["case_id"]], grouped[pair_id], protocol) for pair_id, pair in plan.items()]
    comparable = [pair for pair in pairs if pair["status"] == "comparable"]
    covered = {pair["case_id"] for pair in comparable}
    critical_findings = []
    for pair in pairs:
        for trial in pair["trials"].values():
            for code in trial["stop_signals"]:
                critical_findings.append({"pair_id": pair["id"], "trial_id": trial["id"], "code": code,
                                          "basis": "observer_record" if trial["observer_role_separate"]
                                          else "operator_report_requires_independent_observation"})

    if critical_findings:
        status = "stop_signals_require_review"
    elif covered != cases.keys() or len(comparable) < len(pairs):
        status = "incomplete_pilot_evidence"
    else:
        status = "review_required"

    return {
        "pilot_id": protocol["pilot_id"], "protocol_sha256": digest, "dataset": protocol["dataset"],
        "status": status, "pairs": pairs, "workload_measure": protocol["workload_measure"],
        "planned_pair_count": len(pairs), "excluded_pair_count": len(pairs) - len(comparable),
        "cases_without_comparable_pairs": sorted(cases.keys() - covered),
        "comparison": _comparison(comparable), "stop_signals": critical_findings,
        "authorization_decision": "accountable_owner_review_required",
        "autonomy_change_authorized": False,
    }
