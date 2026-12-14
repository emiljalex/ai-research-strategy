"""Handbook projections and failure-mode regressions for strategic UX."""

from copy import deepcopy
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from research_skills.registry import route
from research_skills.strategic_ux import HANDLERS
from tools.evaluate import evaluate


ROOT = Path(__file__).resolve().parents[1]
CASE_PATH = ROOT / "evals/fixtures/wave7.json"
CASES = {row["id"]: row for row in json.loads(CASE_PATH.read_text(encoding="utf-8"))}


def sample(ident):
    return deepcopy(CASES[ident]["input"])


class StrategicUXTests(unittest.TestCase):
    def test_all_handbook_cases(self):
        self.assertEqual(set(CASES), {f"{skill}-{number:02}" for skill in HANDLERS for number in range(1, 4)})
        with patch("tools.evaluate.skill", side_effect=HANDLERS.__getitem__):
            for ident, case in CASES.items():
                with self.subTest(ident=ident):
                    outcome = evaluate(case, ident.split("-")[0])
                    self.assertEqual(outcome["deterministic"], "pass", outcome["failures"])

    def test_permission_denial_and_canonical_source_scope(self):
        data = sample("R030-01")
        ids = {row["id"] for row in data.pop("evidence")}
        data["evidence_bundle"] = {
            "schema_version": "1.0.0",
            "studies": [{"id": "study"}],
            "sources": [{"id": "src", "version": "v1", "study_id": "study", "kind": "synthetic", "text": "Synthetic",
                         "policy": {"purposes": ["research"], "principals": ["reviewer"]}}],
            "sessions": [],
            "evidence": [{"id": key, "kind": "quote", "source_id": "src", "source_version": "v1", "start": 0,
                          "end": 9, "text": "Synthetic"} for key in ids],
            "claims": [],
        }
        data.update(purpose="research", principal="other")
        with self.assertRaisesRegex(ValueError, "source unavailable"):
            HANDLERS["R030"](data)
        data["principal"] = "reviewer"
        result = HANDLERS["R030"](data)
        locators = result["service_blueprint"]["steps"][0]["evidence_locators"]
        self.assertEqual(locators[0]["source_version"], "v1")
        self.assertNotIn("Synthetic", str(result))

    def test_workshop_notes_cannot_confirm_operational_ownership(self):
        data = sample("R030-02")
        data["dependencies"][1].update(owner_status="confirmed", status="reported")
        with self.assertRaisesRegex(ValueError, "confirmed owner lacks evidence"):
            HANDLERS["R030"](data)

    def test_cycle_and_proposal_rejected_in_current_lanes(self):
        data = sample("R030-01")
        data["dependencies"][0]["prerequisites"] = ["issue"]
        with self.assertRaisesRegex(ValueError, "cycle"):
            HANDLERS["R030"](data)
        data = sample("R030-01")
        data["steps"][0]["state"] = "proposed"
        with self.assertRaisesRegex(ValueError, "place future-state work"):
            HANDLERS["R030"](data)

    def test_diagram_keeps_properties_out_of_mermaid_syntax(self):
        data = sample("R030-01")
        data["steps"][0]["visible_action"] = 'Displays "accepted" <portal>'
        result = HANDLERS["R030"](data)
        self.assertEqual(result["exports"]["service_blueprint.mmd"].count("subgraph lane_"), 4)
        self.assertIn("&quot;accepted&quot; &lt;portal&gt;", result["exports"]["service_blueprint.mmd"])

    def test_navigation_and_distinct_concepts_survive_migration(self):
        data = sample("R031-02")
        data["migrations"][0].update(old_ref="plant", concept_id="species")
        with self.assertRaisesRegex(ValueError, "cannot reassign"):
            HANDLERS["R031"](data)
        data = sample("R031-02")
        data["concepts"][0]["lifecycle_status"] = "retired"
        row = data["migrations"][0]
        row.update(change="split_review", candidate_ids=["asset", "workplace"])
        report = HANDLERS["R031"](data)
        self.assertEqual(report["historical_resolution"]["historical-factory"], "plant")
        self.assertEqual(report["migration_register"][0]["candidate_ids"], ["asset", "workplace"])

    def test_missing_audience_and_criteria_cannot_pass_findability(self):
        data = sample("R031-03")
        data["findability"] = data["findability"][:2]
        report = HANDLERS["R031"](data)["validation_report"]
        self.assertEqual(report["by_audience_task"][0]["status"], "coverage_insufficient")
        self.assertIsNone(report["by_audience_task"][0]["rate"])
        self.assertNotEqual(report["status"], "meets_recorded_local_criteria")
        data.pop("findability_criteria")
        report = HANDLERS["R031"](data)["validation_report"]
        self.assertEqual(report["by_audience_task"][0]["status"], "criteria_missing")

    def test_face_valid_equivalence_requires_owner_decision_and_scope(self):
        data = sample("R031-01")
        data["concepts"][1]["entity_type"] = "site"
        mapping = data["relationships"][2]
        mapping.update(review_owner="Steward", scope_alignment="Same scope checked")
        self.assertEqual(HANDLERS["R031"](data)["relationship_table"][2]["status"], "owner_review_required")
        mapping["review_decision_ref"] = "steward-record#decision"
        self.assertEqual(HANDLERS["R031"](data)["relationship_table"][2]["status"], "asserted")

    def test_features_and_mention_counts_do_not_become_reach(self):
        data = sample("R034-01")
        data["opportunities"][0].update(evidence_ids=["E5"], reach_estimate="52 users")
        record = HANDLERS["R034"](data)["opportunity_catalog"][0]
        self.assertEqual(record["claim_status"], "unsubstantiated")
        self.assertIn("feature_requests_do_not_establish_need", record["review_flags"])
        self.assertNotIn("reach_estimate", record)
        self.assertIn("unsubstantiated_reach", record["review_flags"])

    def test_milestone_suspends_prioritization(self):
        data = sample("R034-03")
        data["outcome"]["kind"] = "delivery_milestone"
        report = HANDLERS["R034"](data)["prioritization_memo"]
        self.assertIn("confirm_target_outcome_before_prioritizing", report["comparison"][0]["investigation_gaps"])

    def test_missing_burden_measure_and_unverified_dependencies_keep_options_provisional(self):
        data = sample("R035-03")
        data["pilots"][0]["measures"].pop()
        report = HANDLERS["R035"](data)
        self.assertEqual(report["intervention_options"][0]["status"], "learning_only")
        self.assertEqual(report["intervention_options"][1]["blocked_by_option_ids"], ["I1"])
        self.assertIn("burden_measure:Reviewers", report["pilot_protocols"][0]["open_requirements"])

    def test_incomparable_savings_withheld_and_modeled_amounts_remain_conditional(self):
        data = sample("R038-01")
        metric = data["arguments"][0]["commercial_metric"]
        data["evidence"][0].update(kind="commercial_measure", scope="different sites")
        self.assertNotIn("value", HANDLERS["R038"](data)["strategy_argument"][0]["commercial_metric"])
        metric.update(basis="modeled", formula="conditional uptake times margin", owner="Product finance",
                      horizon="two terms", assumptions="unchanged basket mix and uptake")
        result = HANDLERS["R038"](data)["strategy_argument"][0]
        self.assertEqual(result["commercial_metric"]["status"], "conditional_scenario")
        self.assertNotIn("9%", result["expected_outcome"])

    def test_switching_conditions_must_challenge_selected_option(self):
        data = sample("R038-03")
        data["scenarios"][0]["argument_ids"] = ["A1"]
        result = HANDLERS["R038"](data)["decision_brief"]
        self.assertIn("test_an_assumption_that_could_change_choice", result["review_gaps"])
        data["arguments"][0]["segment"] = "All contractors"
        with self.assertRaisesRegex(ValueError, "cannot broaden"):
            HANDLERS["R038"](data)

    def test_no_mutations_to_input(self):
        for skill, handler in HANDLERS.items():
            with self.subTest(skill=skill):
                original = sample(f"{skill}-01")
                inputs = deepcopy(original)
                handler(inputs)
                self.assertEqual(inputs, original)

    def test_specific_intent_routes_and_adjacent_requests_remain_separate(self):
        examples = {
            "R030": ("Create a service blueprint for emergency accreditation.", "Map one worker's actual decision process."),
            "R031": ("Design information architecture for permit documents.", "Rename three visible menu labels as supplied."),
            "R034": ("Map the opportunity space to reduce wait time.", "List the proposed features from today's stakeholder meeting."),
            "R035": ("Compare intervention mechanisms for absenteeism.", "Make a diagram of the current workflow."),
            "R038": ("Build a strategy decision brief for the operations board.", "Summarize the transcripts and their unresolved differences."),
        }
        for code, (positive, negative) in examples.items():
            with self.subTest(skill=code):
                self.assertEqual(route(positive)["skills"], [code])
                self.assertNotIn(code, route(negative).get("skills", []))

    def test_ownership_dispute_survives_blueprint_to_intervention_handoff(self):
        current = HANDLERS["R030"](sample("R030-02"))
        unresolved = current["dependency_register"][1]
        option_input = sample("R035-03")
        context = sample("R030-02")["evidence"]
        option_input["evidence"].extend(row for row in context if row["id"] == "E3")
        option_input["options"][0]["prerequisites"] = [{
            "id": unresolved["id"], "requirement": unresolved["action"],
            "status": "unknown" if unresolved["ownership_gap"] else "confirmed",
            "evidence_ids": [row["id"] for row in unresolved["evidence_locators"]],
        }]
        candidate = HANDLERS["R035"](option_input)["intervention_options"][0]
        self.assertEqual(candidate["unmet_prerequisite_ids"], ["verify"])
        self.assertEqual(candidate["status"], "learning_only")


if __name__ == "__main__":
    unittest.main()
