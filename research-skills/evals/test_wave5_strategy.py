"""Domain regressions for research strategy, search and methods challenge."""

from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import json
import unittest

from research_skills.strategy import HANDLERS
from tools.evaluate import same


ROOT = Path(__file__).resolve().parents[1]


def read(relative):
    return json.loads((ROOT / relative).read_text())


HANDBOOK = {row["id"]: row for row in read("evals/fixtures/wave5-and-r063.json")}


class ResearchDesignTest(unittest.TestCase):
    def test_handbook_cases(self):
        for ident, case in HANDBOOK.items():
            with self.subTest(case=ident):
                output = HANDLERS[ident.split("-")[0]](deepcopy(case["input"]))
                for assertion in case["assertions"]:
                    actual = output
                    for key in assertion["path"]:
                        actual = actual[key]
                    self.assertTrue(same(actual, assertion["equals"]), (assertion, actual))

    def test_declared_outcome_incompatibility_blocks_effect_and_independent_assignment(self):
        decision = HANDBOOK["R002-03"]["input"]["decision"]
        data = {
            "decision": decision, "available_methods": ["experiment", "behavioral-analysis"],
            "access": {"ethics_approved": True, "assignment_authorized": True},
            "questions": [{"id": "q", "text": "Does safety routing reduce completion time?",
                           "population": "dispatch workers", "unit": "event", "inference": "causal-effect",
                           "assignment_unit": "shift", "target": "causal effect of routing within sites",
                           "outcome_compatible": False, "cross_unit_interference": True}],
        }
        result = HANDLERS["R002"](data)
        self.assertIn("causal-effect", result["inference_contract"][0]["prohibited_claims"])
        self.assertEqual(result["study_sequence"][0]["status"], "proposed-after-confirmation")
        self.assertTrue(any("interference" in item
                            for item in result["method_design"][0]["dependencies"]))

    def test_unavailable_observation_keeps_workflow_scope_bounded(self):
        data = deepcopy(HANDBOOK["R002-03"]["input"])
        data["available_methods"].append("interviews")
        data["access"] = {"observational_access": False, "ethics_approved": True}
        result = HANDLERS["R002"](data)
        self.assertEqual(result["method_design"][0]["preferred_method"], "interviews")
        self.assertEqual(result["inference_contract"][0]["claim_scope"], "bounded-context-only")

    def test_missing_inference_calls_for_clarification_prior_to_method(self):
        data = deepcopy(HANDBOOK["R002-01"]["input"])
        data["questions"][0].pop("inference")
        result = HANDLERS["R002"](data)
        self.assertEqual(result["method_design"][0]["status"], "clarify")
        self.assertFalse(result["study_sequence"])


class ResearchStrategyTest(unittest.TestCase):
    def test_cycle_distinguishes_circular_nodes_from_blocked_successors(self):
        data = deepcopy(HANDBOOK["R003-01"]["input"])
        data["assumptions"][0]["depends_on"] = ["resolution"]
        outcome = HANDLERS["R003"](data)
        self.assertEqual(outcome["assumption_dependencies"]["cycle_members"], ["preference", "resolution"])
        self.assertIn({"prerequisite": "substitution", "dependent": "cost"},
                      outcome["assumption_dependencies"]["links"])

    def test_inferred_motivations_remain_reviewable_and_no_decision_leaves_queue_empty(self):
        source = deepcopy(HANDBOOK["R003-01"]["input"]["assumptions"])
        result = HANDLERS["R003"]({"assumptions": source})
        self.assertEqual(result["status"], "provisional-no-decision")
        self.assertIsNone(result["assumption_register"][0]["decision"])
        self.assertTrue(result["assumption_register"][2]["requires_reconstruction_review"])
        self.assertFalse(result["validation_backlog"])

    def test_withheld_ancestor_keeps_derivative_out_of_analysis_and_response(self):
        data = deepcopy(HANDBOOK["R004-02"]["input"])
        data["reports"][0]["policy"]["withdrawn"] = True
        data["reports"][1]["derived_from"] = [data["reports"][0]["id"]]
        data["reports"][2]["derived_from"] = [data["reports"][1]["id"]]
        result = HANDLERS["R004"](data)
        self.assertEqual(result["knowledge_map"][0]["report_relationships"], {"Y": ["field-report"]})
        self.assertEqual(result["retrieval_coverage"]["withheld_record_count"], 3)
        self.assertNotIn('"brief"', json.dumps(result))
        self.assertNotIn('"summary"', json.dumps(result))

    def test_old_relevant_source_with_no_material_change_gate_is_considered(self):
        data = deepcopy(HANDBOOK["R004-03"]["input"])
        data["questions"][0].pop("change_date")
        data["reports"][0]["population"] = "frontline"
        result = HANDLERS["R004"](data)
        self.assertEqual(result["knowledge_map"][0]["latest_relevant_collection_date"], "2021-09-15")
        self.assertEqual(result["knowledge_map"][0]["status"], "direct-evidence")


class SecondaryResearchTest(unittest.TestCase):
    def test_dated_eligibility_revision_requires_rescreen_and_preserves_exclusion(self):
        data = deepcopy(HANDBOOK["R007-02"]["input"])
        data["protocol"]["revisions"] = [{"date": "2026-11-30", "reason": "Eligibility expansion",
                                          "change": "Include a second domain"}]
        data["sources"][1]["rescreened"] = True
        data["sources"][1]["eligibility"] = "exclude"
        data["sources"][1]["exclusion_reason"] = "No observed empirical outcome"
        result = HANDLERS["R007"](data)
        self.assertEqual(result["evidence_table"][0]["screening"], "needs-rescreen")
        self.assertEqual(result["evidence_table"][1]["exclusion_reason"], "No observed empirical outcome")
        self.assertEqual(result["evidence_synthesis"]["topics"], [])
        self.assertEqual(result["review_protocol"]["revisions"][0]["date"], "2026-11-30")

    def test_systematic_label_requires_declared_screening_and_appraisal(self):
        data = deepcopy(HANDBOOK["R007-02"]["input"])
        data["protocol"].update(review_type="systematic-review", systematic_design_reviewed=True)
        result = HANDLERS["R007"](data)
        self.assertEqual(result["review_protocol"]["reported_type"], "bounded-evidence-review")
        self.assertTrue(any("appraisal" in limit for limit in result["evidence_synthesis"]["limitations"]))

    def test_count_distinct_origins_without_asserting_replication(self):
        data = deepcopy(HANDBOOK["R007-02"]["input"])
        study = deepcopy(data["sources"][0])
        study.update(id="independent-baseline", origin_id="W", population="managers")
        study["findings"][0]["stance"] = "challenges"
        data["sources"].append(study)
        result = HANDLERS["R007"](data)["evidence_synthesis"]["topics"][0]
        self.assertEqual(result["status"], "mixed-evidence")
        self.assertEqual(result["empirical_origin_count"], 2)
        self.assertNotIn("replication_count", result)

    def test_verified_link_that_resolves_to_different_title_is_held(self):
        data = deepcopy(HANDBOOK["R007-02"]["input"])
        data["sources"][0]["reference_check"] = {"expected_title": "Service catalog audit",
                                                 "resolved_title": "An audit of plant beds"}
        result = HANDLERS["R007"](data)
        self.assertEqual(result["evidence_table"][0]["screening"], "reference-mismatch")
        self.assertFalse(result["evidence_table"][0]["findings"])


class MethodologicalChallengeTest(unittest.TestCase):
    def test_recomputes_reported_rate_with_explicit_tolerance(self):
        data = deepcopy(HANDBOOK["R063-02"]["input"])
        data["claims"][0]["rates"] = [
            {"id": "reported", "numerator": 24, "denominator": 30, "reported_rate": 0.6,
             "absolute_tolerance": 0.01, "evidence_ids": ["table#1"]},
            {"id": "rounding", "numerator": 10, "denominator": 30, "reported_rate": 0.33,
             "absolute_tolerance": 0.005, "evidence_ids": ["table#2"]},
        ]
        result = HANDLERS["R063"](data)
        self.assertIn("rate:time:reported", result["review_memo"]["credible_threats"])
        self.assertNotIn("rate:time:rounding", result["review_memo"]["unresolved_challenges"])
        self.assertFalse(result["review_memo"]["confirmed_errors"])

    def test_comparison_mismatch_is_distinguished_from_an_adjudicated_error(self):
        data = deepcopy(HANDBOOK["R063-02"]["input"])
        data["claims"][0]["comparison"] = {
            "before": {"population": "calls", "eligibility": "all", "measurement": "completion"},
            "after": {"population": "calls", "eligibility": "resolved only", "measurement": "first response"},
        }
        outcome = HANDLERS["R063"](data)
        self.assertFalse(outcome["review_memo"]["confirmed_errors"])
        self.assertIn("scope:time", outcome["review_memo"]["credible_threats"])
        self.assertNotEqual(outcome["review_memo"]["coverage"]["independence"], "demonstrated")
        data["adjudications"] = [{"challenge_id": "scope:time", "status": "repaired",
                                  "rationale": "Rechecked original analysis, confirmed wrong units",
                                  "corrective_action": "Recomputed with initial eligibility",
                                  "verification": "Independent aggregation reconciles totals",
                                  "finding_confirmed": True}]
        repaired = HANDLERS["R063"](data)
        self.assertEqual(repaired["review_memo"]["confirmed_errors"], ["scope:time"])
        self.assertNotIn("scope:time", repaired["review_memo"]["unresolved_challenges"])
        self.assertIn("causal:time", repaired["review_memo"]["unresolved_challenges"])
        self.assertEqual(repaired["adversarial_cases"][0]["kind"], "denominator")

    def test_confirmed_error_must_be_an_evidence_led_finding(self):
        data = deepcopy(HANDBOOK["R063-01"]["input"])
        data["challenges"][0]["evidence_ids"] = ["stance#p2"]
        data["adjudications"] = [{"challenge_id": "reliability", "status": "accepted",
                                  "rationale": "Editor confirmed the issue should be recorded",
                                  "finding_confirmed": True}]
        outcome = HANDLERS["R063"](data)
        self.assertEqual(outcome["challenge_ledger"][0]["status"], "criteria-mismatch")
        self.assertFalse(outcome["review_memo"]["confirmed_errors"])


class BenchmarkFreezeTest(unittest.TestCase):
    def test_blinded_expansion_rubrics_and_tasks_integrity(self):
        path = ROOT / "evals/expansion/results/strategy-freeze.sha256"
        for line in path.read_text().splitlines():
            digest, relative = line.split()
            self.assertEqual(sha256((ROOT / relative).read_bytes()).hexdigest(), digest)
        cases = read("evals/expansion/tasks/strategy.json")
        rubrics = read("evals/expansion/rubrics/strategy.json")
        self.assertEqual(len(cases), 20)
        self.assertEqual({row["id"] for row in cases}, {row["id"] for row in rubrics})
        self.assertEqual(sum(row["split"] == "held-out" for row in cases), 10)
        for row in cases:
            self.assertNotIn("checks", row)
            self.assertGreaterEqual(len(row["sources"]), 2)
