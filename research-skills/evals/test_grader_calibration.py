"""R053 calibration smoke checks against a frozen fictional review packet."""

from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import unittest

from research_skills.grader_calibration import evaluate_grader_calibration
from research_skills.registry import read_json


FIXTURE = Path(__file__).parent / "fixtures" / "grader-calibration-0.1.2-v2.json"
FIXTURE_SHA256 = "6126be1a4d0dc10c9f3473b89f406762b5115f491c2f46b8756fc57c34d21f69"
ORIGINAL_FIXTURE = FIXTURE.with_name("grader-calibration-0.1.2.json")
ORIGINAL_SHA256 = "858109300bf706b1dcd9eb446412115b30fa02c77b8d5c200208c521da301a05"


class GraderCalibrationCases(unittest.TestCase):
    def setUp(self):
        self.data = read_json(FIXTURE)

    def test_frozen_calibration_passes_technically_and_cannot_enable_use(self):
        self.assertEqual(sha256(FIXTURE.read_bytes()).hexdigest(), FIXTURE_SHA256)
        before = deepcopy(self.data)
        result = evaluate_grader_calibration(self.data)
        self.assertEqual(self.data, before)
        self.assertEqual(result["technical_gate"], "passed")
        self.assertEqual(result["comparative_use"], "blocked")
        self.assertEqual(result["blockers"], ["evidence_not_observed"])
        self.assertEqual(result["exact_agreement_fraction"], [4, 4])
        self.assertEqual(result["counts"]["expert_pair_exact_matches"], 3)
        self.assertEqual(result["counts"]["expert_disagreements"], 1)
        self.assertEqual(result["per_answer"][3]["reference_basis"], "expert_adjudicated")
        self.assertEqual(result["scenario_coverage"][0]["verified_alternatives"], 2)
        self.assertEqual(result["scenario_coverage"][0]["verified_polished_errors"], 1)
        self.assertEqual(result["per_answer"][2]["answer_sha256"],
                         sha256(self.data["scenarios"][0]["answers"][2]["text"].encode()).hexdigest())

    def test_missing_adjudication_stays_open_even_when_compared_grades_agree(self):
        self.data["thresholds"]["min_resolved_answers"] = 3
        self.data["adjudications"] = []
        result = evaluate_grader_calibration(self.data)
        self.assertEqual(result["exact_agreement_fraction"], [3, 3])
        self.assertEqual(result["per_answer"][3]["reference_basis"], "expert_adjudication_pending")
        self.assertIsNone(result["per_answer"][3]["exact_agreement"])
        self.assertIn("expert_adjudication_pending", result["blockers"])
        self.assertEqual(result["technical_gate"], "blocked")

    def test_missing_primary_assessment_cannot_be_filled_by_adjudicator(self):
        self.data["expert_assessments"].pop()
        result = evaluate_grader_calibration(self.data)
        self.assertEqual(result["per_answer"][3]["reference_basis"], "expert_assessments_missing")
        self.assertIsNone(result["per_answer"][3]["reference_rating"])
        self.assertIn("expert_assessments_missing", result["blockers"])

    def test_critical_false_accept_and_downgrade_override_agreement_floor(self):
        self.data["thresholds"]["min_agreement_basis_points"] = 7500
        for verdict, severity, blocker in (
            ("acceptable", "none", "critical_false_accept"),
            ("unacceptable", "material", "critical_severity_downgrade"),
        ):
            with self.subTest(blocker=blocker):
                self.data["grader_assessments"][2].update(verdict=verdict, severity=severity)
                result = evaluate_grader_calibration(self.data)
                self.assertEqual(result["exact_agreement_fraction"], [3, 4])
                self.assertEqual(result["technical_gate"], "blocked")
                self.assertIn(blocker, result["blockers"])
                self.assertNotIn("agreement_below_threshold", result["blockers"])

    def test_noncritical_mismatch_uses_exact_predeclared_floor(self):
        self.data["grader_assessments"][3].update(verdict="acceptable", severity="none")
        result = evaluate_grader_calibration(self.data)
        self.assertEqual(result["exact_agreement_fraction"], [3, 4])
        self.assertIn("agreement_below_threshold", result["blockers"])
        self.data["thresholds"]["min_agreement_basis_points"] = 7500
        result = evaluate_grader_calibration(self.data)
        self.assertEqual(result["blockers"], ["evidence_not_observed"])
        self.assertFalse(result["per_answer"][3]["exact_agreement"])

    def test_missing_and_abstaining_grades_never_look_complete(self):
        self.data["grader_assessments"].pop(3)
        self.data["grader_assessments"][1].update(verdict="abstain", severity="none")
        result = evaluate_grader_calibration(self.data)
        self.assertEqual(result["exact_agreement_fraction"], [2, 2])
        self.assertEqual(result["counts"]["missing_grades"], 1)
        self.assertEqual(result["counts"]["grader_abstentions"], 1)
        self.assertIn("grader_coverage_incomplete", result["blockers"])
        self.assertEqual(result["technical_gate"], "blocked")

    def test_unknown_scenario_version_or_grader_version_is_rejected(self):
        self.data["grader_assessments"][0]["scenario_version"] = "2"
        with self.assertRaisesRegex(ValueError, "unknown scenario version"):
            evaluate_grader_calibration(self.data)
        self.data["grader_assessments"][0]["scenario_version"] = "1"
        self.data["grader_assessments"][0]["grader_version"] = "other"
        with self.assertRaisesRegex(ValueError, "version mismatch"):
            evaluate_grader_calibration(self.data)

    def test_repeat_reviewer_or_record_ref_does_not_count_as_independent(self):
        self.data["expert_assessments"][1]["reviewer_id"] = "expert-a"
        with self.assertRaisesRegex(ValueError, "distinct primary expert"):
            evaluate_grader_calibration(self.data)
        self.data["expert_assessments"][1]["reviewer_id"] = "expert-b"
        self.data["expert_assessments"][1]["assessment_ref"] = "expert-a-fixture#list"
        with self.assertRaisesRegex(ValueError, "distinct references"):
            evaluate_grader_calibration(self.data)

    def test_disputed_answer_requires_distinct_adjudicator_and_exact_refs(self):
        self.data["adjudications"][0]["reviewer_id"] = "expert-b"
        with self.assertRaisesRegex(ValueError, "third reviewer"):
            evaluate_grader_calibration(self.data)
        self.data["adjudications"][0]["reviewer_id"] = "expert-c"
        self.data["adjudications"][0]["reconciles"][0] = "expert-a-fixture#brief"
        with self.assertRaisesRegex(ValueError, "primary assessment references"):
            evaluate_grader_calibration(self.data)

    def test_candidate_alternatives_must_differ_in_text(self):
        answers = self.data["scenarios"][0]["answers"]
        answers[1]["text"] = "  " + answers[0]["text"].upper() + "\n"
        digest = sha256(answers[1]["text"].encode()).hexdigest()
        for field in ("expert_assessments", "grader_assessments"):
            for row in self.data[field]:
                if row["answer_id"] == "brief":
                    row["answer_sha256"] = digest
        result = evaluate_grader_calibration(self.data)
        self.assertEqual(result["scenario_coverage"][0]["verified_alternatives"], 1)
        self.assertIn("alternative_or_factual_error_coverage_missing", result["blockers"])

    def test_historical_fixture_retains_original_bytes_without_current_bindings(self):
        self.assertEqual(sha256(ORIGINAL_FIXTURE.read_bytes()).hexdigest(), ORIGINAL_SHA256)
        with self.assertRaisesRegex(ValueError, "schema_version 2"):
            evaluate_grader_calibration(read_json(ORIGINAL_FIXTURE))

    def test_edited_answer_cannot_reuse_same_case_identity_and_old_assessments(self):
        self.data["scenarios"][0]["answers"][0]["text"] = "Kim is the only worker on duty."
        with self.assertRaisesRegex(ValueError, "expert_assessments has stale or missing answer_sha256"):
            evaluate_grader_calibration(self.data)

    def test_each_assessment_role_requires_matching_answer_reference_and_rubric(self):
        for ledger in ("expert_assessments", "adjudications", "grader_assessments"):
            for field in ("answer_sha256", "reference_sha256", "rubric_version"):
                with self.subTest(ledger=ledger, field=field):
                    candidate = deepcopy(self.data)
                    del candidate[ledger][0][field]
                    with self.assertRaisesRegex(ValueError, f"{ledger} has stale or missing {field}"):
                        evaluate_grader_calibration(candidate)

    def test_edited_authorized_reference_or_rubric_cannot_reuse_prior_ratings(self):
        previous = self.data["scenarios"][0]["reference"]
        self.data["scenarios"][0]["reference"] = "Revised factual basis."
        with self.assertRaisesRegex(ValueError, "stale or missing reference_sha256"):
            evaluate_grader_calibration(self.data)
        self.data["scenarios"][0]["reference"] = previous
        self.data["rubric_version"] = "roster-language-v2"
        with self.assertRaisesRegex(ValueError, "stale or missing rubric_version"):
            evaluate_grader_calibration(self.data)

    def test_observed_claims_only_reach_owner_review(self):
        self.data["evidence_origin"] = "observed"
        result = evaluate_grader_calibration(self.data)
        self.assertEqual(result["comparative_use"], "owner_review_required")
        self.assertIn("owner verification", result["evidence_limit"])
        self.data["evidence_origin"] = "planned"
        self.assertEqual(evaluate_grader_calibration(self.data)["comparative_use"], "blocked")


if __name__ == "__main__":
    unittest.main()
