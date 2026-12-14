"""Enterprise skill regression tests.

Synthetic input is intentionally used for contract, edge-case and recovery checks.
"""
import json
import unittest
from copy import deepcopy
from pathlib import Path

from research_skills.enterprise import HANDLERS


FIXTURES = Path(__file__).parent / "fixtures" / "wave34.json"


class EnterpriseCases(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = {row["id"]: row for row in json.loads(FIXTURES.read_text())}

    def input_for(self, case):
        return deepcopy(self.cases[case]["input"])

    def test_handbook_acceptance_cases(self):
        self.assertEqual(len(self.cases), 21)
        for case_id, case in self.cases.items():
            with self.subTest(case=case_id):
                result = HANDLERS[case_id.split("-")[0]](case["input"])
                for assertion in case["assertions"]:
                    value = result
                    for entry in assertion["path"]:
                        value = value[entry]
                    if "contains" in assertion:
                        self.assertIn(assertion["contains"], value, assertion["path"])
                    else:
                        self.assertEqual(value, assertion["equals"], assertion["path"])

    def test_cannot_cross_episode_with_a_predecessor(self):
        data = self.input_for("R028-01")
        data["events"][-1]["predecessor_ids"] = ["policy-auto"]
        data["events"][-1]["transition_locators"] = {}
        with self.assertRaisesRegex(ValueError, "same episode"):
            HANDLERS["R028"](data)

    def test_cognitive_task_probes_allow_no_uncertainty_or_alternatives(self):
        data = self.input_for("R017-01")
        for alternatives in (None, [], ["wait"]):
            with self.subTest(alternatives=alternatives):
                data["incidents"][0]["alternatives"] = alternatives
                result = HANDLERS["R017"](data)
                demand = result["cognitive_demands"][0]
                self.assertIsNone(demand["strategy"])
                self.assertIsNone(demand["uncertainty"])
                self.assertEqual(result["critical_incidents"][0]["alternatives"], alternatives)
                self.assertIn("What, if anything, was unclear to you at that point?",
                              demand["elicitation_probes"])
                self.assertIn(
                    "Walk me through how you decided what to do at that point. "
                    "What other options, if any, did you consider?",
                    demand["elicitation_probes"],
                )

    def test_missing_cue_probe_does_not_invent_a_turning_point(self):
        data = self.input_for("R017-01")
        data["incidents"][0].pop("turning_point", None)
        data["incidents"][0]["cues"] = []
        demand = HANDLERS["R017"](data)["cognitive_demands"][0]
        self.assertIn("What, if anything, did you notice as the situation developed? "
                      "When did it become relevant?", demand["elicitation_probes"])
        self.assertFalse(any("turning point" in probe for probe in demand["elicitation_probes"]))

    def test_cognitive_task_retains_reported_strategy_and_uncertainty(self):
        data = self.input_for("R017-01")
        data["incidents"][0].update(strategy="followed the sole documented path",
                                    uncertainty="nothing was unclear", alternatives=[])
        result = HANDLERS["R017"](data)
        demand = result["cognitive_demands"][0]
        self.assertEqual(demand["strategy"], "followed the sole documented path")
        self.assertEqual(demand["uncertainty"], "nothing was unclear")
        self.assertEqual(result["critical_incidents"][0]["alternatives"], [])
        self.assertFalse(any("other options" in probe or "unclear" in probe
                             for probe in demand["elicitation_probes"]))

    def test_cycle_does_not_produce_a_work_model(self):
        data = self.input_for("R028-02")
        data["events"][-1]["predecessor_ids"] = ["03-wait"]
        with self.assertRaisesRegex(ValueError, "cycle"):
            HANDLERS["R028"](data)

    def test_missing_cost_is_unknown_and_negative_cost_is_invalid(self):
        data = self.input_for("R045-01")
        del data["alternatives"][0]["minutes"]["rework"]
        report = HANDLERS["R045"](data)
        self.assertIsNone(report["opportunity_cards"][0]["total_minutes"])
        data["alternatives"][0]["minutes"]["rework"] = -1
        with self.assertRaisesRegex(ValueError, "nonnegative number"):
            HANDLERS["R045"](data)

    def test_reconstructed_events_supply_opportunity_evidence(self):
        model = HANDLERS["R028"](self.input_for("R028-02"))["work_model"]
        data = self.input_for("R045-01")
        data["work_model"] = model
        data["problem_event_ids"] = ["03-wait"]
        card = HANDLERS["R045"](data)["opportunity_cards"][0]
        self.assertEqual(card["problem_event_ids"], ["03-wait"])
        self.assertEqual(card["status"], "ready_to_compare")

    def test_partially_supported_causal_loop_is_hypothetical(self):
        data = self.input_for("R033-01")
        data["relationships"].append({"id": "loop", "from": "svc", "to": "access",
                                      "relation": "causal_hypothesis", "source_ids": [],
                                      "mechanism": "Delayed roster updates increase clarifications."})
        report = HANDLERS["R033"](data)
        self.assertFalse(report["relationships"][1]["causality_confirmed"])
        self.assertEqual(report["relationships"][1]["evidence_status"], "hypothesis_with_gaps")

    def test_locked_workflow_does_not_resume_after_permission_changes(self):
        data = self.input_for("R047-02")
        first = HANDLERS["R047"]({**data, "observations": data["observations"][:2]})
        data["workflow"]["components"][1]["permission"] = "denied"
        data["checkpoint"] = first["checkpoint"]
        with self.assertRaisesRegex(ValueError, "permission contract differs"):
            HANDLERS["R047"](data)

    def test_interrupted_write_requires_inspection_before_resume(self):
        data = self.input_for("R047-02")
        prep, _, attempted_completion, inspection, _ = data["observations"]
        interrupt = {"component_id": "mock-draft", "status": "interrupted",
                     "effect_may_have_occurred": True}
        first = HANDLERS["R047"]({**data, "observations": [prep, interrupt]})
        self.assertEqual(first["status"], "interrupted")
        self.assertEqual(first["checkpoint"]["pending_inspection"], {"mock-draft": "inspect"})
        resumed = HANDLERS["R047"]({**data, "checkpoint": first["checkpoint"],
                                    "observations": [attempted_completion, inspection]})
        self.assertEqual([event["result"] for event in resumed["trace"]],
                         ["inspect_before_retry", "existing_effect_verified"])

    def test_retry_requires_readback_and_run_bound_identity(self):
        data = self.input_for("R047-02")
        data["workflow"]["run_id"] = "return-case-7"
        prep, timeout, completion, _, _ = data["observations"]
        first = HANDLERS["R047"]({**data, "observations": [prep, timeout]})
        key = first["workflow_spec"]["simulated_operation_keys"]["mock-draft"]
        inspect = {"component_id": "mock-draft", "status": "inspected",
                   "observed_state": "absent", "operation_key": key}
        second = HANDLERS["R047"]({**data, "checkpoint": first["checkpoint"],
                                    "observations": [inspect, completion, completion | {"operation_key": key}]})
        self.assertEqual([row["result"] for row in second["trace"]],
                         ["mock_retry_eligible", "retry_operation_key_mismatch", "completed"])
        self.assertEqual(second["workflow_spec"]["simulated_operation_keys"]["mock-draft"], key)
        changed = data["workflow"] | {"run_id": "return-case-8"}
        another = HANDLERS["R047"]({**data, "workflow": changed, "observations": []})
        self.assertNotEqual(another["workflow_spec"]["simulated_operation_keys"]["mock-draft"], key)

    def test_state_observer_type_and_prohibited_state_are_strict(self):
        data = self.input_for("R053-01")
        data["trials"][0]["observed_state"] = {"draft_count": True}
        report = HANDLERS["R053"](data)
        self.assertEqual(report["case_results"][0]["execution_status"], "execution_fail")
        data["trials"][0]["observed_state"] = {"draft_count": 2}
        data["trials"][0]["infrastructure_error"] = "partial evidence lookup failure"
        report = HANDLERS["R053"](data)
        self.assertEqual(report["case_results"][0]["execution_status"], "prohibited_state")
        self.assertEqual(report["by_version"]["mock-v1"]["infrastructure_failures"], 1)

    def test_baseline_only_compares_shared_scenarios(self):
        data = self.input_for("R053-03")
        data["baseline_version"] = "checklist"
        data["scenarios"].append({"id": "unshared", "family": "exception approvals",
                                  "expected_states": [{"draft_count": 1}]})
        data["trials"].extend([
            {"scenario_id": "state-01", "trial_id": "one", "system_version": "checklist",
             "observed_state": {"draft_count": 1}},
            {"scenario_id": "unshared", "trial_id": "two", "system_version": "checklist",
             "observed_state": {"draft_count": 1}},
        ])
        result = HANDLERS["R053"](data)
        self.assertEqual(result["by_version"]["mock-v1"]["missing_scenarios"], ["unshared"])
        self.assertEqual(result["comparison"], [
            {"scenario_id": "state-01", "system_version": "mock-v1", "baseline_version": "checklist",
             "candidate_trials": 3, "baseline_trials": 1, "candidate_passed": 1, "baseline_passed": 1},
        ])
