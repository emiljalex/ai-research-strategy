"""Check the separation of frozen stimuli, guidance, and evaluator answers."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

from advanced_eval import comparable_prompt, load_cases, load_rubrics


class BenchmarkProtocolTests(unittest.TestCase):
    def test_native_prompt_omits_post_run_criteria_and_assertions(self):
        specimen = {"id": "R000-L4", "task": "Compare workflows.", "sources": [{"id": "s", "text": "Source text."}],
                    "method_prompt": "Compare units before trends.", "grading": "covert gold finding",
                    "runtime": {"input": {}, "assertions": [{"equals": "covert expected value"}]}}
        for arm in "ABCDIR":
            with self.subTest(arm=arm):
                slug = None if arm in "AB" else "rs-000-test"
                prompt = comparable_prompt(specimen, arm, slug)
                self.assertIn("Source text.", prompt)
                self.assertNotIn("covert gold", prompt)
                self.assertNotIn("covert expected", prompt)
                self.assertEqual("Compare units before trends." in prompt, arm == "B")
                self.assertEqual("rs-000-test/SKILL.md" in prompt, slug is not None)

    def test_all_benchmark_tasks_have_separate_rubrics_and_distinct_stimuli(self):
        cases, rubrics = load_cases(), load_rubrics()
        self.assertEqual(len(cases), 80)
        self.assertEqual(set(cases), set(rubrics))
        self.assertEqual(len({row["task"] for row in cases.values()}), 80)
        self.assertEqual(sum(row["split"] == "held-out" for row in cases.values()), 40)
        self.assertTrue(all(row["checks"] for row in rubrics.values()))


if __name__ == "__main__":
    unittest.main()
