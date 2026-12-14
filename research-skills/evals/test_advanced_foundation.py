"""Exercise the four-level foundation fixtures through public skill entry points."""

from pathlib import Path
import unittest

from research_skills.migration import migrate_evidence
from research_skills.registry import read_json, skill


TASKS = Path(__file__).parent / "advanced" / "tasks" / "foundation.json"


class FoundationBenchmarks(unittest.TestCase):
    def test_supplied_runtime_projections(self):
        cases = [case for case in read_json(TASKS) if "runtime" in case]
        self.assertEqual(len(cases), 20)
        for case in cases:
            with self.subTest(case=case["id"]):
                run = case["runtime"]
                result = skill(case["skill_id"])(run["input"])
                for assertion in run["assertions"]:
                    value = result
                    for step in assertion["path"]:
                        value = value[step]
                    if "equals" in assertion:
                        self.assertEqual(value, assertion["equals"], assertion["path"])
                    else:
                        self.assertIn(assertion["contains"], value, assertion["path"])

    def test_structurally_valid_migration_can_change_the_consumer_readback(self):
        dataset = read_json(TASKS.parents[2] / "fixtures" / "legacy-evidence-handoff.json")
        dataset["evidence"].append(dataset["evidence"][0] | {"id": "e-02"})
        old_handoff = {"findings": dataset["findings"]}
        result = migrate_evidence(dataset, "compatibility-testing", "reviewer")
        changed = dataset | {"findings": [dataset["findings"][0] | {"support": ["e-02"]}]}
        changed_result = migrate_evidence(changed, "compatibility-testing", "reviewer")
        self.assertEqual(result["validated_counts"], changed_result["validated_counts"])
        cases = read_json(TASKS)
        maintenance = next(item["runtime"]["input"] for item in cases if item["id"] == "R076-L2")
        contract = maintenance["compatibility"] | {"handoff": old_handoff}
        for observed, expected in ((result, "field_handoff_pass"),
                                   (changed_result, "field_handoff_blocked")):
            with self.subTest(expected=expected):
                readback = {"claims": observed["bundle"]["claims"]}
                validated = skill("R076")(maintenance | {
                    "compatibility": contract | {"consumer_readback": readback},
                })
                self.assertEqual(validated["compatibility"]["status"], expected)


if __name__ == "__main__":
    unittest.main()
