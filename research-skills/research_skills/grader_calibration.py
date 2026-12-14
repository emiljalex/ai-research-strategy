"""Compare recorded language grades with independent expert judgments for R053."""

from collections import Counter, defaultdict
from hashlib import sha256
from unicodedata import normalize

from .enterprise import choice, count, ids, items, numbered, object_field, text


def _answer_key(record):
    return (text(record, "scenario_id"), text(record, "scenario_version"), text(record, "answer_id"))


def _rating(record, allow_abstention=False):
    verdicts = ("acceptable", "unacceptable", "abstain") if allow_abstention else ("acceptable", "unacceptable")
    verdict = choice(record, "verdict", verdicts)
    severity = choice(record, "severity", ("none", "material", "critical"))
    if (verdict == "unacceptable") != (severity != "none"):
        raise ValueError("only an unacceptable verdict carries a failure severity")
    return {"verdict": verdict, "severity": severity}


def _scenarios(data):
    scenarios = numbered(items(data, "scenarios"))
    if not scenarios:
        raise ValueError("at least one calibration scenario is needed")
    answers = {}
    artifact_refs = set()
    for scenario_id, scenario in scenarios.items():
        version, reference = text(scenario, "version"), text(scenario, "reference")
        records = numbered(items(scenario, "answers"))
        if not records:
            raise ValueError(f"scenario {scenario_id} has no declared answers")
        for answer_id, record in records.items():
            artifact_ref = text(record, "artifact_ref")
            if artifact_ref in artifact_refs:
                raise ValueError(f"duplicate answer artifact reference {artifact_ref}")
            artifact_refs.add(artifact_ref)
            content = text(record, "text")
            normalized = " ".join(normalize("NFKC", content).casefold().split())
            answers[scenario_id, version, answer_id] = {
                "artifact_ref": artifact_ref, "reference": reference,
                "answer_sha256": sha256(content.encode()).hexdigest(),
                "reference_sha256": sha256(reference.encode()).hexdigest(),
                "normalized_text": normalized,
                "probe": choice(record, "probe", ("acceptable_alternative", "polished_factual_error", "boundary")),
            }
    return scenarios, answers


def _reviewers(data):
    reviewers = numbered(items(data, "reviewers"))
    names = set()
    for reviewer in reviewers.values():
        name = " ".join(text(reviewer, "name").split()).casefold()
        if name in names:
            raise ValueError("each declared reviewer must have a distinct name")
        names.add(name)
        choice(reviewer, "role", ("domain_expert",))
    return reviewers


def _assessments(data, answers, reviewers, rubric_version, grader_version):
    expert, adjudicated, graded = defaultdict(dict), {}, {}
    refs = set()
    for field in ("expert_assessments", "adjudications", "grader_assessments"):
        for record in items(data, field):
            if not isinstance(record, dict):
                raise ValueError(f"{field} must contain objects")
            key = _answer_key(record)
            if key not in answers:
                raise ValueError(f"{field} references an unknown scenario version or answer")
            target = answers[key]
            binding = {
                "answer_sha256": target["answer_sha256"],
                "reference_sha256": target["reference_sha256"],
                "rubric_version": rubric_version,
            }
            for field_name, expected in binding.items():
                if record.get(field_name) != expected:
                    raise ValueError(f"{field} has stale or missing {field_name}")
            ref = text(record, "assessment_ref")
            if ref in refs:
                raise ValueError("assessment records must have distinct references")
            refs.add(ref)
            is_grade = field == "grader_assessments"
            assessment = {"assessment_ref": ref, **binding, **_rating(record, allow_abstention=is_grade)}
            if is_grade:
                if text(record, "grader_version") != grader_version or key in graded:
                    raise ValueError("grader assessment version mismatch or duplicate answer grade")
                graded[key] = assessment
                continue
            reviewer = text(record, "reviewer_id")
            if reviewer not in reviewers:
                raise ValueError("assessment references an undeclared expert reviewer")
            assessment = {**assessment, "reviewer_id": reviewer, "reason": text(record, "reason")}
            if field == "expert_assessments":
                if reviewer in expert[key] or len(expert[key]) == 2:
                    raise ValueError("each answer may have two distinct primary expert assessments")
                expert[key][reviewer] = assessment
            else:
                reconciles = ids(record, "reconciles")
                if key in adjudicated or len(reconciles) != 2:
                    raise ValueError("one adjudication must reference two distinct primary assessment records")
                adjudicated[key] = {**assessment, "reconciles": reconciles}
    return expert, adjudicated, graded


def evaluate_grader_calibration(data):
    """Return descriptive agreement and a review gate without authenticating claims of expertise."""
    if not isinstance(data, dict) or data.get("schema_version") != "2":
        raise ValueError("grader calibration expects schema_version 2 with assessment evidence bindings")
    protocol = text(data, "protocol_id")
    origin = choice(data, "evidence_origin", ("synthetic", "planned", "observed"))
    rubric = text(data, "rubric_version")
    grader_version = text(data, "grader_version")
    thresholds = object_field(data, "thresholds")
    minimum_answers = count(thresholds.get("min_resolved_answers"), "min_resolved_answers")
    minimum_agreement = count(thresholds.get("min_agreement_basis_points"), "min_agreement_basis_points")
    if minimum_answers < 1 or not 1 <= minimum_agreement <= 10000:
        raise ValueError("calibration thresholds must require at least one answer and 1 to 10000 agreement basis points")
    scenarios, answers = _scenarios(data)
    reviewers = _reviewers(data)
    experts, adjudications, graded = _assessments(data, answers, reviewers, rubric, grader_version)
    totals, by_scenario = Counter(), defaultdict(Counter)
    distinct_alternatives = defaultdict(set)
    blockers, records = set(), []
    for key, answer in answers.items():
        normalized_text = answer.pop("normalized_text")
        reviews = list(experts[key].values())
        adjudication = adjudications.get(key)
        reference, reference_basis = None, "expert_assessments_missing"
        if len(reviews) == 2:
            totals["paired_expert_answers"] += 1
            if _rating(reviews[0]) == _rating(reviews[1]):
                if adjudication:
                    raise ValueError("adjudication requires a disagreement between the primary reviewers")
                totals["expert_pair_exact_matches"] += 1
                reference, reference_basis = _rating(reviews[0]), "expert_consensus"
            else:
                totals["expert_disagreements"] += 1
                reference_basis = "expert_adjudication_pending"
                if adjudication:
                    by_ref = {review["assessment_ref"] for review in reviews}
                    if adjudication["reviewer_id"] in experts[key] or set(adjudication["reconciles"]) != by_ref:
                        raise ValueError("adjudication requires a third reviewer and both primary assessment references")
                    reference, reference_basis = _rating(adjudication), "expert_adjudicated"
        if reference is None:
            blockers.add(reference_basis)
        else:
            totals["resolved_expert_answers"] += 1
            if answer["probe"] == "acceptable_alternative" and reference["verdict"] == "acceptable":
                distinct_alternatives[key[0]].add(normalized_text)
            if answer["probe"] == "polished_factual_error" and reference["verdict"] == "unacceptable":
                by_scenario[key[0]]["verified_polished_errors"] += 1
        grade = graded.get(key)
        exact = None
        if not grade or grade["verdict"] == "abstain":
            blockers.add("grader_coverage_incomplete")
            totals["grader_abstentions" if grade else "missing_grades"] += 1
        elif reference is not None:
            totals["compared_answers"] += 1
            exact = _rating(grade) == reference
            totals["exact_agreements"] += exact
            totals["verdict_agreements"] += grade["verdict"] == reference["verdict"]
            if reference["severity"] == "critical" and grade["severity"] != "critical":
                if grade["verdict"] == "acceptable":
                    totals["critical_false_accepts"] += 1
                    blockers.add("critical_false_accept")
                else:
                    totals["critical_severity_downgrades"] += 1
                    blockers.add("critical_severity_downgrade")
        records.append({
            "scenario_id": key[0], "scenario_version": key[1], "answer_id": key[2],
            **answer, "expert_assessments": reviews, "adjudication": adjudication,
            "reference_rating": reference, "reference_basis": reference_basis,
            "grader_assessment": grade, "exact_agreement": exact,
        })
    coverage = [{
        "scenario_id": scenario_id, "scenario_version": scenario["version"],
        "verified_alternatives": len(distinct_alternatives[scenario_id]),
        "verified_polished_errors": by_scenario[scenario_id]["verified_polished_errors"],
    } for scenario_id, scenario in scenarios.items()]
    if any(row["verified_alternatives"] < 2 or row["verified_polished_errors"] < 1 for row in coverage):
        blockers.add("alternative_or_factual_error_coverage_missing")
    paired = totals["compared_answers"]
    if paired < minimum_answers:
        blockers.add("too_few_resolved_comparisons")
    if not paired or totals["exact_agreements"] * 10000 < minimum_agreement * paired:
        blockers.add("agreement_below_threshold")
    technical_gate = "blocked" if blockers else "passed"
    if origin != "observed":
        blockers.add("evidence_not_observed")
    counts = {
        field: totals[field] for field in (
            "paired_expert_answers", "expert_pair_exact_matches", "expert_disagreements", "resolved_expert_answers",
            "compared_answers", "exact_agreements", "verdict_agreements", "missing_grades", "grader_abstentions",
            "critical_false_accepts", "critical_severity_downgrades",
        )
    }
    return {
        "schema_version": "2", "protocol_id": protocol, "evidence_origin": origin,
        "rubric_version": rubric, "grader_version": grader_version,
        "thresholds": {"min_resolved_answers": minimum_answers, "min_agreement_basis_points": minimum_agreement},
        "declared_answers": len(answers), "counts": counts, "scenario_coverage": coverage, "per_answer": records,
        "exact_agreement_fraction": [totals["exact_agreements"], paired] if paired else None,
        "technical_gate": technical_gate, "comparative_use": "blocked" if blockers else "owner_review_required",
        "blockers": sorted(blockers), "reviewers": list(reviewers.values()),
        "evidence_limit": "Reviewer identity, independence, assessment records, coverage and origin require owner verification.",
    }
