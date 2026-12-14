"""Prepare version-bound method review packets from saved evaluation evidence."""

from hashlib import sha256
import json


PACKET_SCHEMA = "1.0.0"
SUITES = {"acceptance", "held-out"}


def _digest(value):
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return sha256(payload.encode("utf-8")).hexdigest()


def _object(value, label):
    if not isinstance(value, dict):
        raise ValueError(f"{label} must be an object")
    return value


def _text(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} must be nonempty text")
    return value


def _records(value, label):
    if not isinstance(value, list) or any(not isinstance(row, dict) for row in value):
        raise ValueError(f"{label} must be an array of objects")
    return value


def _identity(row):
    return (_text(row.get("suite"), "suite"), _text(row.get("id"), "case ID"))


def _case_record(case, suite, candidate_version, context):
    case_id = _text(case.get("id"), "case ID")
    review = case.get("review")
    status = case.get("deterministic")
    if review not in ("pending", "not-scored") or status not in ("pass", "fail", "review-only"):
        raise ValueError(f"unrecognized evaluation status for {case_id}")
    if review == "pending":
        _text(case.get("review_question"), "review question")
    elif case.get("review_question"):
        raise ValueError(f"review question without pending status for {case_id}")
    if status != "review-only" and "observed" not in case:
        raise ValueError(f"missing observed result for {case_id}")
    return {
        "suite": suite, "id": case_id, "candidate_version": candidate_version,
        "run_context": context, "skill_id": case.get("skill_id"),
        "description": case.get("description"), "handbook_criterion": case.get("handbook_criterion"),
        "review": review, "review_question": case.get("review_question"),
        "deterministic": status, "failures": case.get("failures", []), "observed": case.get("observed"),
    }


def build_review_packet(reports):
    """Bind concrete observations, case identities and candidate version for adjudication."""
    sources = {}
    for report in _records(reports, "evaluation reports"):
        suite = _text(report.get("suite"), "report suite")
        if suite not in SUITES or suite in sources:
            raise ValueError(f"unexpected or duplicate evaluation suite {suite!r}")
        sources[suite] = report
    if set(sources) != SUITES:
        raise ValueError("acceptance and held-out reports are both required")
    versions = {_text(report.get("implementation_version"), "implementation version") for report in sources.values()}
    if len(versions) != 1:
        raise ValueError("reports must share one implementation version")
    candidate = versions.pop()
    suites, queue = [], []
    for suite, report in sorted(sources.items()):
        context = {key: report.get(key) for key in ("host", "python", "model")}
        cases = [
            _case_record(case, suite, candidate, context)
            for case in _records(report.get("cases"), f"{suite} cases")
        ]
        if not cases or len({case["id"] for case in cases}) != len(cases):
            raise ValueError(f"{suite} must contain nonempty, unique case IDs")
        cases.sort(key=lambda case: case["id"])
        suites.append({
            "suite": suite, "case_count": len(cases), "run_context": context,
            "review_count": sum(case["review"] == "pending" for case in cases),
            "deterministic_failure_ids": [case["id"] for case in cases if case["deterministic"] == "fail"],
            "observations_sha256": _digest(cases),
        })
        queue.extend({**case, "case_sha256": _digest(case)} for case in cases if case["review"] == "pending")
    # Round-trip so callers can retain or edit their input reports independently of the packet.
    packet = json.loads(json.dumps({
        "packet_schema": PACKET_SCHEMA, "candidate_version": candidate, "suites": suites, "cases": queue,
    }, ensure_ascii=False, allow_nan=False))
    return {**packet, "packet_sha256": _digest(packet)}


def assess_reviews(packet, data):
    """Validate submitted assessments without changing the source artifacts."""
    _object(packet, "review packet")
    _object(data, "review submission")
    checksum = packet.get("packet_sha256")
    candidate = _text(packet.get("candidate_version"), "packet candidate version")
    if packet.get("packet_schema") != PACKET_SCHEMA or checksum != _digest({
        key: value for key, value in packet.items() if key != "packet_sha256"
    }):
        raise ValueError("review packet checksum or schema differs")
    if data.get("candidate_version") != candidate or data.get("packet_sha256") != checksum:
        raise ValueError("review submission belongs to a different packet or candidate")
    queue = {}
    for case in _records(packet.get("cases"), "review packet cases"):
        key = _identity(case)
        if key in queue:
            raise ValueError("duplicate case in review packet")
        queue[key] = case

    submitted = {}
    for row in _records(data.get("adjudications"), "adjudications"):
        key = _identity(row)
        if key not in queue or key in submitted:
            raise ValueError(f"unexpected or duplicate adjudication for {key[0]}/{key[1]}")
        if row.get("case_sha256") != queue[key]["case_sha256"]:
            raise ValueError(f"stale case evidence for {key[0]}/{key[1]}")
        reviewer = _object(row.get("reviewer"), "reviewer")
        reviewer_id = _text(reviewer.get("id"), "reviewer ID")
        expertise = _text(reviewer.get("expertise"), "reviewer expertise")
        kind = reviewer.get("kind")
        if kind not in ("human", "model"):
            raise ValueError("reviewer kind must be human or model")
        score = row.get("score")
        critical = row.get("critical_failure")
        if type(score) is not int or score not in (0, 1, 2) or type(critical) is not bool:
            raise ValueError("review requires a score of 0, 1, or 2 and a boolean critical_failure")
        evidence = row.get("evidence_refs")
        if not isinstance(evidence, list) or not evidence:
            raise ValueError("review requires an evidence reference")
        reference_list = [_text(item, "evidence reference") for item in evidence]
        rationale = _text(row.get("rationale"), "review rationale")
        submitted[key] = {
            "reviewer": {"id": reviewer_id, "kind": kind, "expertise": expertise},
            "score": score, "rationale": rationale,
            "critical_failure": critical, "evidence_refs": reference_list,
        }

    results = []
    for key, case in queue.items():
        item = submitted.get(key)
        if item is None:
            status = "unscored"
        elif item["critical_failure"]:
            status = "critical_review_required"
        elif item["reviewer"]["kind"] == "model":
            status = "provisional_model_review"
        elif item["score"] < 2:
            status = "needs_correction"
        else:
            status = "satisfactory"
        results.append({
            "suite": key[0], "id": key[1], "case_sha256": case["case_sha256"],
            "status": status, "adjudication": item,
        })

    failed = [
        {"suite": item["suite"], "id": case_id}
        for item in packet["suites"] for case_id in item["deterministic_failure_ids"]
    ]
    statuses = [row["status"] for row in results]
    if "critical_review_required" in statuses:
        gate = "critical_review_required"
    elif failed:
        gate = "deterministic_failure"
    elif "needs_correction" in statuses:
        gate = "needs_correction"
    elif "unscored" in statuses or "provisional_model_review" in statuses:
        gate = "pending_human_review"
    elif not results:
        gate = "no_method_reviews_requested"
    else:
        gate = "method_reviews_satisfactory"
    return {
        "candidate_version": candidate, "packet_sha256": checksum,
        "method_review_gate": gate, "qualification_decision": "requires_separate_review",
        "deterministic_failures": failed,
        "counts": {status: statuses.count(status) for status in (
            "unscored", "provisional_model_review", "needs_correction", "critical_review_required", "satisfactory"
        )},
        "cases": results,
    }
