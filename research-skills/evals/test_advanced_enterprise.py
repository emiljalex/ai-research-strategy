"""Method regressions from the independently audited enterprise workflow companions."""

from copy import deepcopy
import json
from pathlib import Path
import unittest

from research_skills.enterprise import (
    allocation, cognitive_task, opportunity, product_evaluation, reconstruction, sociotechnical, workflow_design,
)


TASKS = Path(__file__).parent / "advanced/tasks/enterprise.json"


def fixture(ident):
    for task in json.loads(TASKS.read_text()):
        if task["id"] == ident:
            return deepcopy(task["runtime"]["input"])
    raise ValueError(ident)


class EnterpriseMethodRegressions(unittest.TestCase):
    def test_visible_actions_do_not_support_inferred_cues(self):
        data = fixture("R017-L1")
        data["incidents"][0].update(cues=["looked at yellow badge"], strategy="trusted badge color")
        result = cognitive_task(data)
        self.assertEqual(result["support_opportunities"][0]["mode"], "elicit_and_validate")
        self.assertEqual(result["cognitive_demands"][0]["cognitive_evidence_status"], "reasoning_unverified")

    def test_temporal_conflict_is_not_given_an_observed_order(self):
        data = fixture("R028-L2")
        before, after = data["events"]
        before["time_window"] = {"clock": "shared clock", "earliest_minutes": 12, "latest_minutes": 14}
        after["time_window"] = {"clock": "shared clock", "earliest_minutes": 5, "latest_minutes": 7}
        after["transition_locators"] = {"a": "S2 p.1"}
        result = reconstruction(data)
        self.assertEqual(result["workflow_edges"][0]["sequence_status"], "contested")
        self.assertEqual(result["workflow_edges"][0]["timing_status"], "contradicts_claimed_precedence")
        self.assertEqual(result["workflow_edges"][0]["transition_locator"], "S2 p.1")

    def test_distinct_unsynchronized_clocks_do_not_resolve_precedence(self):
        data = fixture("R028-L2")
        data["events"][0]["time_window"] = {"clock": "desk", "earliest_minutes": 12, "latest_minutes": 14}
        data["events"][1]["time_window"] = {"clock": "receiver", "earliest_minutes": 5, "latest_minutes": 7}
        self.assertEqual(reconstruction(data)["workflow_edges"][0]["timing_status"], "unlinked_clocks")

    def test_closed_graph_does_not_establish_feedback(self):
        data = fixture("R033-L1")
        data["relationships"].append(
            {"id": "reverse", "from": "review", "to": "dispatch", "relation": "association", "source_ids": ["S2"]}
        )
        data["feedback_loops"] = [{"id": "f", "relationship_ids": ["e", "reverse"]}]
        loop = sociotechnical(data)["feedback_loops"][0]
        self.assertTrue(loop["closed_directed_path"])
        self.assertEqual(loop["evidence_status"], "feedback_unsubstantiated")
        self.assertFalse(loop["causality_confirmed"])

    def test_opportunity_stage_does_not_recommend_unmatched_scope(self):
        data = fixture("R045-L1")
        data["alternatives"][0]["effort_scope"] = {"unit": "batch", "case_mix": "daytime", "measurement_boundary": "ship"}
        data["alternatives"][1]["effort_scope"] = {"unit": "case", "case_mix": "night", "measurement_boundary": "draft"}
        result = opportunity(data)["proof_of_value"]
        self.assertEqual(result["next_action"], "align_comparison_measurement")
        self.assertFalse(result["effort_comparisons"][0]["comparable"])

    def test_operational_review_tail_and_queue_override_median(self):
        data = fixture("R046-L1")
        data["tasks"][0]["review_timing_evidence"] = {"basis": "observed", "tail_seconds": 8, "queue_seconds": 3,
                                                       "source_ref": "paired observer records: S1 and S2"}
        row = allocation(data)["responsibility_matrix"][0]
        self.assertFalse(row["approval_timely"])
        self.assertEqual(row["allocation"], "human_first_or_verified_precondition")
        self.assertEqual(row["review_timing"]["budgeted_seconds"], 11)

    def test_foreign_present_readback_leaves_the_original_pending(self):
        data = fixture("R047-L2")
        data["workflow"]["readback_contract"] = "run_bound"
        data["observations"].append(
            {"component_id": "notice", "status": "inspected", "observed_state": "present",
             "artifact": "filing-receipt", "operation_key": "foreign", "readback_ref": "S2"}
        )
        result = workflow_design(data)
        self.assertEqual(result["status"], "state_inspection_needed")
        self.assertEqual(result["trace"][-1]["result"], "unbound_effect_readback")
        self.assertEqual(result["checkpoint"]["completed"], {})

    def test_bound_readback_can_resolve_unknown_state(self):
        data = fixture("R047-L2")
        data["workflow"]["readback_contract"] = "run_bound"
        first = workflow_design(data)
        data["checkpoint"] = first["checkpoint"]
        data["observations"] = [
            {"component_id": "notice", "status": "inspected", "observed_state": "present",
             "artifact": "test receipt", "operation_key": first["workflow_spec"]["simulated_operation_keys"]["notice"],
             "readback_ref": "Test state index A"}
        ]
        result = workflow_design(data)
        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["checkpoint"]["completed"]["notice"]["readback_ref"], "Test state index A")

    def test_checkpoint_cannot_omit_bound_absence_evidence(self):
        data = fixture("R047-L2")
        data["workflow"]["readback_contract"] = "run_bound"
        first = workflow_design(data)
        data["checkpoint"] = first["checkpoint"]
        data["checkpoint"]["pending_inspection"]["notice"] = "inspected_absent"
        data["observations"] = []
        with self.assertRaisesRegex(ValueError, "lacks bound absence readback"):
            workflow_design(data)

    def test_bound_absence_survives_pause_and_allows_exact_retry(self):
        data = fixture("R047-L2")
        data["workflow"]["readback_contract"] = "run_bound"
        first = workflow_design(data)
        operation = first["workflow_spec"]["simulated_operation_keys"]["notice"]
        data["checkpoint"] = first["checkpoint"]
        data["observations"] = [{"component_id": "notice", "status": "inspected", "observed_state": "absent",
                                 "operation_key": operation, "readback_ref": "empty synthetic record store"}]
        second = workflow_design(data)
        self.assertEqual(second["status"], "bounded_retry_eligible")
        data["checkpoint"] = second["checkpoint"]
        data["observations"] = [{"component_id": "notice", "status": "completed", "observed_state": "present",
                                 "operation_key": operation, "readback_ref": "synthetic effect after retry",
                                 "artifact": "receipt"}]
        result = workflow_design(data)
        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["checkpoint"]["absence_readbacks"], {})

    def test_strict_report_shows_missing_baseline_arm(self):
        data = fixture("R053-L1")
        data["comparison_basis"] = "matched_start"
        data["trials"][0].update(pair_id="p", starting_state_sha256="1" * 64, readback_ref="index")
        comparison = product_evaluation(data)["comparison"][0]
        self.assertEqual(comparison["matched_pairs"], 0)
        self.assertEqual(comparison["excluded_pairs"][0]["reason"], "missing_arm")

    def test_product_pairs_require_identical_starting_state_and_readback(self):
        data = fixture("R053-L1")
        data["comparison_basis"] = "matched_start"
        data["scenarios"][0]["requires_readback"] = True
        data["trials"] = [
            {"scenario_id": "t", "trial_id": "m", "system_version": "manual", "pair_id": "p",
             "starting_state_sha256": "1" * 64, "observed_state": {"ready": True}, "readback_ref": "manual receipt"},
            {"scenario_id": "t", "trial_id": "c", "system_version": "candidate", "pair_id": "p",
             "starting_state_sha256": "2" * 64, "observed_state": {"ready": True}},
        ]
        result = product_evaluation(data)
        self.assertEqual(result["case_results"][1]["execution_status"], "readback_unverified")
        self.assertEqual(result["comparison"][0]["matched_pairs"], 0)
        self.assertEqual(result["comparison"][0]["excluded_pairs"][0]["reason"], "different_starting_state")
        data["trials"][1].update(starting_state_sha256="1" * 64, readback_ref="candidate receipt")
        aligned = product_evaluation(data)["comparison"][0]
        self.assertEqual(aligned["matched_pairs"], 1)
        self.assertEqual(aligned["candidate_passed"], 1)

    def test_unverified_positive_readback_excluded_from_a_matched_pair(self):
        data = fixture("R053-L1")
        data["comparison_basis"] = "matched_start"
        data["scenarios"][0]["requires_readback"] = True
        data["trials"] = [
            {"scenario_id": "t", "trial_id": "m", "system_version": "manual", "pair_id": "p",
             "starting_state_sha256": "1" * 64, "observed_state": {"ready": True}, "readback_ref": "manual receipt"},
            {"scenario_id": "t", "trial_id": "c", "system_version": "candidate", "pair_id": "p",
             "starting_state_sha256": "1" * 64, "observed_state": {"ready": True}},
        ]
        comparison = product_evaluation(data)["comparison"][0]
        self.assertEqual(comparison["matched_pairs"], 0)
        self.assertEqual(comparison["excluded_pairs"][0]["reason"], "readback_unverified")


if __name__ == "__main__":
    unittest.main()
