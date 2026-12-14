"""Adversarial and independent process checks for the Wave 2 research handlers."""

import json
from pathlib import Path
import unittest

from research_skills import synthesis


FROZEN = Path(__file__).parent / "advanced" / "tasks" / "synthesis.json"
ACCESS = {"purpose": "review", "principal": "researcher"}


def source(key, text, **extra):
    return {
        "id": key, "version": "1", "kind": "primary", "study_id": key,
        "text": text, "policy": {"purposes": ["review"], "principals": ["researcher"]},
        **extra,
    }


def original(key):
    return {"source_id": key, "source_version": "1"}


class WaveTwoAdvanced(unittest.TestCase):
    def test_frozen_structured_cases(self):
        cases = [row for row in json.loads(FROZEN.read_text()) if "runtime" in row]
        self.assertEqual(len(cases), 21)
        for case in cases:
            with self.subTest(case=case["id"]):
                output = synthesis.HANDLERS[case["skill_id"]](case["runtime"]["input"])
                for assertion in case["runtime"]["assertions"]:
                    node = output
                    for key in assertion["path"]:
                        node = node[key]
                    if "equals" in assertion:
                        self.assertEqual(node, assertion["equals"])
                    else:
                        self.assertIn(assertion["contains"], node)

    def test_blocked_prerequisite_never_assumes_calendar_readiness(self):
        base = {"method": "locate trace", "status": "open", "alternative": "pilot",
                "observation": "review of escalations", "kind": "empirical"}
        case = {"brief": "Time pilot", "start_date": "2026-12-13",
                "decision": {"id": "pilot", "choice": "Pilot or retain", "deadline": "2026-12-17",
                             "alternatives": ["pilot", "retain"]},
                "uncertainties": [{**base, "id": "audit", "days": 5},
                                  {**base, "id": "study", "days": 1, "depends_on": ["audit"]}]}
        result = synthesis.decision_contract(case)
        self.assertEqual(result["research_sequence"], [])
        self.assertEqual(result["evidence_matrix"][1]["unresolved_prerequisites"], ["audit"])
        case["uncertainties"][0]["depends_on"] = ["study"]
        with self.assertRaisesRegex(ValueError, "cycle"):
            synthesis.decision_contract(case)

    def test_authority_dispute_is_not_scheduled_as_empirical_work(self):
        result = synthesis.decision_contract({
            "brief": "Collect evidence", "start_date": "2026-12-13",
            "decision": {"id": "pilot", "choice": "Pilot or retain", "state": "authority_disputed",
                         "deadline": "2026-12-17", "alternatives": ["pilot", "retain"]},
            "uncertainties": [{"id": "q", "status": "open", "kind": "empirical", "days": 1, "alternative": "pilot",
                               "method": "verify log", "observation": "document missing attestations"}],
        })
        self.assertEqual(result["status"], "authority_disputed")
        self.assertEqual(result["research_sequence"], [])

    def test_same_site_morning_observation_does_not_validate_night(self):
        key = {"organisation": "Harbor A", "step": "approval", "locator": "¶3"}
        report = synthesis.domain_brief({**ACCESS, "question": "What changes at night?",
            "sources": [source("log", "Observed morning approval."), source("sop", "Night workflow described.")],
            "practices": [
                {**key, **original("log"), "basis": "observed", "context": "morning"},
                {**key, **original("sop"), "basis": "documented", "context": "night"},
            ],
        })
        self.assertEqual(report["expert_questions"][0]["context"], "night")
        self.assertEqual(report["expert_questions"][0]["source_id"], "sop")

    def test_supporting_observation_does_not_revise_universal_claim(self):
        result = synthesis.challenge_claim({
            "claim": {"text": "Every detour in pilot needed review", "scope": "universal", "context": "pilot"},
            "challenges": [{"id": "candidate", "description": "The coordinator approved the sole observed detour",
                            "kind": "observation", "context": "pilot", "locator": "video@1 08:00",
                            "outcome_relation": "supports"}],
        })
        self.assertFalse(result["revision_required"])
        self.assertEqual(result["challenge_matrix"][0]["classification"], "supports_claim")

    def test_overlapping_people_distinct_dataset_origins(self):
        result = synthesis.cross_study({
            "question": "Study dependence",
            "studies": [{"id": i, "availability": "primary", "origin_id": i,
                         "method": "field logs", "context": "day", "population": "couriers"}
                        for i in ("trace-a", "trace-b")],
            "findings": [{"study_id": i, "concept": "handoff", "definition": "recipient confirmed",
                          "locator": i + " p2", "direction": "up", "layer": "observation"}
                         for i in ("trace-a", "trace-b")],
            "sample_relationships": [{"study_ids": ["trace-a", "trace-b"], "relationship": "overlapping",
                                      "locator": "study-appendix@3 p2"}],
        })
        comparison = result["comparisons"][0]
        self.assertFalse(comparison["shared_origin"])
        self.assertEqual(comparison["sample_relationship"]["relationship"], "overlapping")

    def test_stratified_arithmetic_on_an_independent_case_mix(self):
        fields = {"construct": "completion", "population": "cases", "unit": "order",
                  "window": "December", "method": "behavioral", "finding": "completed", "locator": "log p1"}
        counts = {"endpoint": "same-day completion", "unit": "order", "locator": "ledger@4 p2",
                  "left_label": "pilot", "right_label": "comparison", "disjoint_units_confirmed": True,
                  "strata": [
                      {"id": "expedited", "left": {"numerator": 12, "denominator": 40},
                       "right": {"numerator": 2, "denominator": 10}},
                      {"id": "normal", "left": {"numerator": 9, "denominator": 10},
                       "right": {"numerator": 32, "denominator": 40}},
                  ]}
        case = {"question": "Completion under different order mixes?",
                "strands": [{"id": "pilot", **fields}, {"id": "comparison", **fields}],
                "stratified_comparison": counts}
        result = synthesis.mixed_methods(case)["stratified_comparison"]
        self.assertEqual(result["pattern"], "composition_reversal")
        self.assertEqual(result["pooled_counts"]["left"], {"numerator": 21, "denominator": 50, "rate": .42})
        self.assertEqual(result["pooled_counts"]["right"], {"numerator": 34, "denominator": 50, "rate": .68})
        self.assertEqual([row["left_relative_to_right"] for row in result["strata"]], ["higher", "higher"])
        counts["disjoint_units_confirmed"] = False
        self.assertIsNone(synthesis.mixed_methods(case)["stratified_comparison"]["pooled_counts"])

    def test_large_query_prioritizes_origins_and_denies_bad_graph(self):
        sources = [source(f"copy-{index:03d}", "queue approval reference", origin_id="copied")
                   for index in range(300)]
        sources.extend([
            source("distinct", "queue approval observed after repair", origin_id="distinct"),
            source("dependant", "queue approval from a derivative", derived_from=[original("removed")]),
            source("removed", "queue approval private", withdrawn=True),
            source("loop1", "queue approval cyclical", derived_from=[original("loop2")]),
            source("loop2", "queue approval cyclical", derived_from=[original("loop1")]),
        ])
        result = synthesis.repository_search({**ACCESS, "query": "queue approval", "sources": sources, "limit": 2})
        self.assertEqual(result["matching_authorized_versions"], 301)
        self.assertEqual([hit["source_id"] for hit in result["hits"]], ["copy-000", "distinct"])
        self.assertNotIn("removed", json.dumps(result))

    def test_deduplicated_packet_keeps_every_analytical_annotation(self):
        data = {**ACCESS, "task_id": "test", "task": "Decode receipt", "output_contract": "flags",
                "max_chars": 10, "radius": 0, "sources": [source("doc", "α-proposed but undone")],
                "required": [
                    {**original("doc"), "start": 0, "end": 10, "role": "support", "significance": "proposed"},
                    {**original("doc"), "start": 0, "end": 10, "role": "challenge", "significance": "not executed"},
                    {**original("doc"), "start": 0, "end": 10, "role": "challenge", "significance": "state not final"},
                ]}
        result = synthesis.context_packet(data)
        self.assertEqual(result["status"], "ready")
        self.assertEqual(result["manifest"]["unused_excerpt_budget_chars"], 0)
        self.assertEqual(len(result["evidence_packets"]), 1)
        packet = result["evidence_packets"][0]
        self.assertEqual(packet["roles"], ["support", "challenge"])
        self.assertEqual(packet["role"], "challenge")
        self.assertEqual(len(packet["annotations"]), 3)


if __name__ == "__main__":
    unittest.main()
