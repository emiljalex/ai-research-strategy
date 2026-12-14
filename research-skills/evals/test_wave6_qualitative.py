"""Method boundaries and evidence integrity for Wave 6."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path
import unittest

from research_skills.qualitative import HANDLERS
from tools.evaluate import same


ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "evals/fixtures/wave6.json"
WAVE = {case["id"]: case for case in json.loads(FIXTURE.read_text())}


def task(case_id):
    return deepcopy(WAVE[case_id]["input"])


class WaveSixQualitative(unittest.TestCase):
    def test_twelve_handbook_acceptance_cases(self):
        self.assertEqual(len(WAVE), 12)
        for ident, fixture in WAVE.items():
            with self.subTest(case=ident):
                output = HANDLERS[ident[:4]](task(ident))
                for assertion in fixture["assertions"]:
                    node = output
                    for key in assertion["path"]:
                        node = node[key]
                    self.assertTrue(same(node, assertion["equals"]), assertion)

    def test_participant_and_grader_materials_are_frozen_separately(self):
        manifest = ROOT / "evals/expansion/results/qualitative-frozen.sha256"
        for line in manifest.read_text().splitlines():
            expected, path = line.split(None, 1)
            self.assertEqual(hashlib.sha256((ROOT / path.strip()).read_bytes()).hexdigest(), expected)
        tasks = json.loads((ROOT / "evals/expansion/tasks/qualitative.json").read_text())
        rubrics = json.loads((ROOT / "evals/expansion/rubrics/qualitative.json").read_text())
        self.assertEqual(len(tasks), 16)
        self.assertEqual(len(rubrics), 16)
        for skill_id in HANDLERS:
            cases = [row for row in tasks if row["skill_id"] == skill_id]
            self.assertEqual({(row["level"], row["split"]) for row in cases},
                             {(1, "development"), (2, "development"), (3, "held-out"), (4, "held-out")})
        self.assertEqual({row["id"] for row in tasks}, {row["id"] for row in rubrics})
        self.assertTrue(all("checks" not in row and len(row["sources"]) >= 3 for row in tasks))

    def test_all_four_reject_unauthorized_evidence_before_deriving_output(self):
        for ident in ("R013-01", "R014-02", "R015-01", "R018-01"):
            with self.subTest(case=ident):
                data = task(ident)
                data["evidence"][-1]["policy"]["withdrawn"] = True
                data["evidence"][-1]["text"] = "Sensitive sentence omitted from diagnostic."
                with self.assertRaisesRegex(ValueError, "^evidence unavailable for requested use$"):
                    HANDLERS[ident[:4]](data)

    def test_shared_bundle_preserves_case_context_and_source_version(self):
        data = task("R013-01")
        row = data.pop("evidence")[0]
        evidence = {key: row[key] for key in ("case_id", "id", "text", "source_id", "context")}
        evidence.update(source_version="2", kind="quote", start=0, end=len(row["text"]))
        source = {"id": row["source_id"], "version": "2", "kind": "synthetic", "study_id": "S",
                  "text": row["text"], "policy": row["policy"]}
        data["bundle"] = {"schema_version": "1.0.0", "studies": [{"id": "S"}], "sources": [source],
                          "evidence": [evidence]}
        result = HANDLERS["R013"](data)
        link = result["coded_evidence"][0]["handoff"]["source_refs"][0]
        self.assertEqual((link["source_version"], link["case_id"]), ("2", "A"))
        self.assertEqual(link["locator"], {"start": 0, "end": len(source["text"])})
        evidence["text"] = "Replace source quote."
        with self.assertRaisesRegex(ValueError, "quotation mismatch"):
            HANDLERS["R013"](data)

    def test_coding_calibration_keeps_code_roles_and_zero_candidate_visible(self):
        data = task("R013-01")
        data["calibration"] = [{"evidence_id": "E1", "proposed_codes": ["ownership"], "reviewer_codes": ["authority"]},
                               {"evidence_id": "E2", "proposed_codes": [], "reviewer_codes": ["ownership"]}]
        output = HANDLERS["R013"](data)
        self.assertEqual(output["coding_review"]["calibration"][1]["proposed_only"], [])
        self.assertEqual(output["coding_review"]["by_code"]["ownership"]["reviewer_only"], 1)
        self.assertEqual(output["coding_review"]["by_code"]["ownership"]["proposed_only"], 1)
        data["codebook"]["approved"] = False
        output = HANDLERS["R013"](data)
        self.assertEqual(output["status"], "calibration_only")
        self.assertEqual(output["uncoded"][-1]["reason"], "codebook_unapproved_for_corpus")

    def test_historical_coding_cannot_reintroduce_evidence_outside_current_scope(self):
        data = task("R013-02")
        data["evidence"].pop(0)
        with self.assertRaisesRegex(ValueError, "outside the current authorized set"):
            HANDLERS["R013"](data)

    def test_context_omission_does_not_generate_coding_assignment(self):
        data = task("R013-01")
        del data["evidence"][0]["context"]
        output = HANDLERS["R013"](data)
        self.assertEqual([row["evidence_id"] for row in output["coded_evidence"]], ["E2"])
        self.assertEqual(output["uncoded"][0]["reason"], "context_missing")

    def test_theme_keeps_summaries_and_discards_unapproved_assistant_adoption(self):
        data = task("R014-02")
        data["evidence"][0]["account_access"] = "full"
        self.assertEqual(HANDLERS["R014"](data)["limited_account_ids"], ["T2", "T3"])
        data["memos"] = [{"origin": "assistant", "status": "adopted", "memo": "Preferred account.",
                          "version": "2", "evidence_ids": ["T1"]}]
        with self.assertRaisesRegex(ValueError, "researcher memo"):
            HANDLERS["R014"](data)

    def test_noncomparable_cell_cannot_change_conditioned_contrast(self):
        data = task("R015-03")
        data["dimensions"][0]["protocol"] = "observed_end"
        for cell in data["cells"]:
            cell["protocol"] = "observed_end"
        data["cells"][0]["protocol"] = "read_acknowledgement"
        report = HANDLERS["R015"](data)
        self.assertFalse(report["comparison_matrix"][0]["comparable"])
        findings = report["comparative_findings"][0]
        self.assertEqual(findings["conclusion"], "aggregate_contrast_disappears_within_condition")
        self.assertEqual(findings["exclusions"], [{"case_id": "T1", "reason": "unknown_noncomparable_or_outside_levels"}])
        for cell in data["cells"][1:3]:
            cell["protocol"] = "read_acknowledgement"
        findings = HANDLERS["R015"](data)["comparative_findings"][0]
        self.assertEqual(findings["strata"]["full"]["classification"], "insufficient_overlap")
        self.assertEqual(findings["conclusion"], "condition_not_resolved_with_available_cases")

    def test_comparison_cells_cannot_borrow_another_case_excerpt(self):
        data = task("R015-01")
        data["cells"][0]["evidence_ids"] = ["C2"]
        with self.assertRaisesRegex(ValueError, "different case"):
            HANDLERS["R015"](data)

    def test_known_contradiction_excludes_group_even_with_missing_condition(self):
        data = task("R018-01")
        data["episodes"][0]["dimensions"].pop("permission")
        data["groups"][1]["conditions"]["permission"] = "read-only"
        row = HANDLERS["R018"](data)["membership_matrix"][0]
        self.assertEqual(row["status"], "provisional")
        self.assertEqual(row["unresolved_groups"], [])

    def test_contextless_episode_cannot_establish_transition(self):
        data = task("R018-01")
        data["evidence"][1].pop("context")
        output = HANDLERS["R018"](data)
        self.assertFalse(output["membership_matrix"][1]["observed_context_available"])
        self.assertEqual(output["segmentation_validation"]["changing_cases"], [])

    def test_size_proxies_do_not_make_solution_behavioral(self):
        data = task("R018-03")
        data["dimensions"].append({"id": "seat_count", "kind": "observed", "proxy_for": "organization_size"})
        for group in data["groups"]:
            group["conditions"]["seat_count"] = 15
        for episode in data["episodes"]:
            episode["dimensions"]["seat_count"] = 15
        result = HANDLERS["R018"](data)
        self.assertEqual(result["segmentation_validation"]["incremental_utility"], "no_added_behavior_beyond_baseline")
        self.assertIsNone(result["population_shares"])

    def test_behavioral_validation_compares_responses_on_same_labeled_episodes(self):
        data = task("R018-01")
        data["dimensions"].append({"id": "organization_size", "kind": "observed"})
        data["baseline_dimension"] = "organization_size"
        direct, delegate = [row["design_response"] for row in data["groups"]]
        data["baseline_responses"] = {"small": direct, "large": delegate}
        for row, size in zip(data["episodes"], ["small", "large", "small"]):
            row["dimensions"]["organization_size"] = size
        data["validation_examples"] = [{"episode_id": ident, "expected_response": response}
                                       for ident, response in [("A1", direct), ("A2", delegate), ("B1", delegate)]]
        result = HANDLERS["R018"](data)["segmentation_validation"]["response_comparison"]
        self.assertEqual(result["episode_count"], 3)
        self.assertEqual(result["case_count"], 2)
        self.assertEqual(result["outcomes"]["grouping"], {"matched": 3, "differed": 0, "abstained": 0})
        self.assertEqual(result["outcomes"]["baseline"], {"matched": 2, "differed": 1, "abstained": 0})

    def test_narrative_carries_contextualized_counterpassage_for_researcher_review(self):
        data = task("R014-02")
        data["evidence"][1]["kind"] = "observation"
        section = HANDLERS["R014"](data)["narrative_draft"]["sections"][0]
        passage = section["passages"][1]
        self.assertEqual((passage["role"], passage["evidence_kind"], passage["access"]),
                         ("complicates", "observation", "limited"))
        self.assertEqual(passage["text"], data["evidence"][1]["text"])
