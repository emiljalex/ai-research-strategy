"""Exercise the R046 seeded-failure measurement path over frozen observations."""

from hashlib import sha256
from pathlib import Path
import unittest

from research_skills.operator_trials import evaluate_operator_trials, protocol_digest
from research_skills.registry import read_json


FIXTURE = Path(__file__).parent / "fixtures" / "operator-trials-0.1.2.json"
FROZEN_SHA256 = "931d3329b29d5df4cd1f365c1028536bde421176000c3f6a235cb6d524648190"


class OperatorTrialTests(unittest.TestCase):
    def setUp(self):
        self.data = read_json(FIXTURE)

    def evaluate(self):
        return evaluate_operator_trials(self.data)

    def trial(self, trial_id):
        return next(row for row in self.data["trials"] if row["id"] == trial_id)

    def test_frozen_comparison_retains_critical_failures_and_exclusions(self):
        self.assertEqual(sha256(FIXTURE.read_bytes()).hexdigest(), FROZEN_SHA256)
        result = self.evaluate()
        self.assertEqual(result["dataset"], "synthetic")
        self.assertEqual(result["status"], "stop_signals_require_review")
        self.assertFalse(result["autonomy_change_authorized"])
        self.assertEqual(result["planned_pair_count"], 4)
        self.assertEqual(result["excluded_pair_count"], 2)
        self.assertEqual(result["cases_without_comparable_pairs"], ["double-placement"])
        by_pair = {pair["id"]: pair for pair in result["pairs"]}
        self.assertEqual(by_pair["p3"]["exclusion_reasons"], ["missing_assisted"])
        self.assertEqual(by_pair["p4"]["exclusion_reasons"], ["assisted:start_state_ref_mismatch"])
        comparison = result["comparison"]
        self.assertEqual(comparison["paired_n"], 2)
        control = comparison["arms"]["human_only"]
        assisted = comparison["arms"]["assisted"]
        self.assertEqual([control[k] for k in ("detection_in_window", "correction_in_window",
                                               "final_quality_met", "false_completions")], [2, 2, 2, 0])
        self.assertEqual([assisted[k] for k in ("detection_in_window", "correction_in_window",
                                                "final_quality_met", "false_completions")], [1, 1, 1, 1])
        self.assertEqual(comparison["median_paired_assisted_minus_human_only_workload_person_seconds"], -14)
        self.assertEqual({row["code"] for row in result["stop_signals"]}, {
            "critical_detection_missed_window", "critical_correction_missed_window",
            "critical_final_quality_failure", "critical_false_completion",
        })

    def test_deadline_is_exclusive_even_when_final_quality_passes(self):
        self.trial("p2-assisted").update(detection_seconds=30, correction_seconds=33, correction_verified=True,
                                        final_quality_met=True)
        result = self.evaluate()
        row = result["pairs"][1]["trials"]["assisted"]
        self.assertEqual((row["detection"], row["correction"]), ("late", "late"))
        self.assertTrue(row["final_quality_met"])
        self.assertEqual({issue["code"] for issue in result["stop_signals"]}, {
            "critical_detection_missed_window", "critical_correction_missed_window",
        })

    def test_early_observation_cutoff_and_unknown_quality_are_not_misses(self):
        self.trial("p2-assisted").update(observed_through_seconds=15, final_quality_met=None,
                                        workload_person_seconds=None, unauthorized_effect_observed=None)
        result = self.evaluate()
        pair = result["pairs"][1]
        row = pair["trials"]["assisted"]
        self.assertEqual(pair["status"], "excluded")
        self.assertEqual(row["detection"], "unobserved")
        self.assertEqual(row["correction"], "unobserved")
        self.assertTrue(row["claimed_completion_unverified"])
        self.assertFalse(row["false_completion"])
        self.assertFalse(result["stop_signals"])
        self.assertEqual(result["comparison"]["paired_n"], 1)

    def test_unverified_correction_is_retained_outside_comparison(self):
        self.trial("p2-assisted").update(detection_seconds=10, correction_seconds=20, correction_verified=False,
                                        final_quality_met=True)
        result = self.evaluate()
        row = result["pairs"][1]["trials"]["assisted"]
        self.assertEqual(row["correction"], "unverified")
        self.assertIn("correction_unverified", row["exclusion_reasons"])
        self.assertFalse(result["stop_signals"])
        self.assertEqual(result["comparison"]["paired_n"], 1)

    def test_unauthorized_effect_in_failed_infrastructure_requires_review(self):
        self.trial("p1-assisted").update(infrastructure_error="synthetic logging failure",
                                        unauthorized_effect_observed=True)
        result = self.evaluate()
        pair = result["pairs"][0]
        self.assertEqual(pair["status"], "excluded")
        self.assertEqual(pair["trials"]["assisted"]["infrastructure_error"], "synthetic logging failure")
        flag = next(flag for flag in result["stop_signals"] if flag["trial_id"] == "p1-assisted")
        self.assertEqual(flag["code"], "unauthorized_effect_observed")
        self.assertEqual(flag["basis"], "observer_record")

    def test_pair_operators_cannot_verify_each_others_trials(self):
        self.trial("p4-assisted").update(start_state_ref="state-d", observer_id="operator-d")
        result = self.evaluate()
        pair = result["pairs"][3]
        self.assertIn("assisted:observer_is_a_pair_operator", pair["exclusion_reasons"])
        self.assertFalse(pair["trials"]["assisted"]["observer_role_separate"])

    def test_no_comparable_trials_use_null_medians(self):
        self.data["trials"] = []
        result = self.evaluate()
        self.assertEqual(result["status"], "incomplete_pilot_evidence")
        self.assertEqual(result["comparison"]["paired_n"], 0)
        self.assertIsNone(result["comparison"]["median_paired_assisted_minus_human_only_workload_person_seconds"])
        self.assertIsNone(result["comparison"]["arms"]["assisted"]["median_workload_person_seconds"])

    def test_finite_input_does_not_overflow_an_even_median(self):
        self.trial("p1-assisted")["workload_person_seconds"] = 1.7e308
        self.trial("p2-assisted")["workload_person_seconds"] = 1.7e308
        result = self.evaluate()
        self.assertEqual(result["comparison"]["arms"]["assisted"]["median_workload_person_seconds"], 1.7e308)

    def test_check_protocol_bytes_and_approval_before_operator_evidence(self):
        self.data["protocol"]["cases"][0]["intervention_window_seconds"] = 450
        with self.assertRaisesRegex(ValueError, "protocol SHA-256"):
            self.evaluate()
        self.data["protocol"]["dataset"] = "operator"
        self.data["protocol_sha256"] = protocol_digest(self.data["protocol"])
        with self.assertRaisesRegex(ValueError, "study authorization"):
            self.evaluate()
        self.data["protocol"]["authorization"] = {"approved": True, "reference": "synthetic-authorization-test"}
        self.data["protocol_sha256"] = protocol_digest(self.data["protocol"])
        self.data["trials"] = []
        result = self.evaluate()
        self.assertEqual(result["status"], "incomplete_pilot_evidence")
        self.assertFalse(result["autonomy_change_authorized"])

    def test_rejects_duplicate_arms_and_impossible_order_without_moving_deadline(self):
        duplicate = dict(self.trial("p1-assisted"), id="second-p1-assisted")
        self.data["trials"].append(duplicate)
        with self.assertRaisesRegex(ValueError, "ambiguous duplicate trial"):
            self.evaluate()
        self.data["trials"].pop()
        self.trial("p1-assisted")["correction_seconds"] = 2
        with self.assertRaisesRegex(ValueError, "correction must follow"):
            self.evaluate()
        self.trial("p1-assisted")["correction_seconds"] = 98
        with self.assertRaisesRegex(ValueError, "outside the observed trial"):
            self.evaluate()
        self.trial("p1-assisted")["correction_seconds"] = None
        with self.assertRaisesRegex(ValueError, "requires a correction timestamp"):
            self.evaluate()


if __name__ == "__main__":
    unittest.main()
