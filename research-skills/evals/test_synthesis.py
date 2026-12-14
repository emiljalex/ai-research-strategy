"""Focused regressions for Wave 2 decision and evidence boundaries."""

import json
from pathlib import Path
import unittest

from research_skills import synthesis


ACCESS = {"purpose": "study", "principal": "analyst"}


def source(identifier, text, **record):
    return {
        "id": identifier, "study_id": "s", "version": "1", "kind": "primary", "text": text,
        "policy": {"principals": ["analyst"], "purposes": ["study"]}, **record,
    }


class SynthesisRegression(unittest.TestCase):
    def test_context_preserves_unanswered_question_and_names_evidence_needed(self):
        packet = synthesis.context_packet({
            **ACCESS, "task_id": "t", "task": "Compare queue routing",
            "output_contract": "A scoped evidence matrix",
            "question": "What warranty reimbursements were paid?",
            "needed_evidence": ["A reimbursement ledger covering actual payments"],
            "sources": [source("queue", "Queue routed for routine cases.")],
        })
        self.assertEqual(packet["manifest"]["question"], "What warranty reimbursements were paid?")
        gap = packet["manifest"]["evidence_gap"]
        self.assertEqual(gap["code"], "no_matching_authorized_evidence")
        self.assertEqual(gap["requested_evidence"], ["A reimbursement ledger covering actual payments"])
        self.assertEqual(packet["evidence_packets"], [])

    def test_identical_text_with_disagreeing_direction_does_not_establish_change(self):
        old = Path(__file__).parent / "fixtures" / "r019-03-original.json"
        result = synthesis.cross_study(json.loads(old.read_text())["input"])
        self.assertEqual(result["comparisons"][0]["relation"], "direction_coding_conflict")
        self.assertEqual(result["comparisons"][0]["locators"], ["before p. 4", "after p. 4"])

    def test_dates_and_versions_do_not_override_cross_study_scope(self):
        cases = json.loads((Path(__file__).parent / "fixtures" / "wave2.json").read_text())
        data = next(case["input"] for case in cases if case["id"] == "R019-03")
        baseline = synthesis.cross_study(data)["comparisons"][0]
        self.assertEqual(baseline["relation"], "change_candidate")
        data["studies"][1].update(population="equipment installers",
                                 method="support ticket count", context="daytime vendor intake")
        scoped = synthesis.cross_study(data)["comparisons"][0]
        self.assertEqual(scoped["relation"], "contextual_divergence")
        self.assertEqual(scoped["scope_differences"], ["population", "context", "method"])
        data["studies"][1].pop("population")
        unknown = synthesis.cross_study(data)["comparisons"][0]
        self.assertIn("population", unknown["scope_unverified"])
        self.assertNotEqual(unknown["relation"], "change_candidate")

    def test_mixed_method_hypothesis_has_disconfirming_check_and_preserves_units(self):
        common = {"population": "staff", "window": "Q2", "unit": "individual"}
        result = synthesis.mixed_methods({"question": "Could perceived ease coexist with recovery?",
            "strands": [
                {**common, "id": "a", "construct": "perceived ease", "method": "quantitative",
                 "finding": "18 of 20 rated it easy", "locator": "survey", "direction": "positive",
                 "numerator": 18, "denominator": 20},
                {**common, "id": "b", "construct": "observable recovery", "method": "behavioral",
                 "finding": "Recordings show retries", "locator": "recordings", "direction": "negative"},
            ]})
        pair = result["joint_display"][0]
        check = pair["integration_check"]
        self.assertEqual(check["status"], "hypothesis_to_test")
        self.assertEqual(check["locators"], ["survey", "recordings"])
        self.assertIn("disconfirming_observation", check)
        self.assertIn("exception", check["test"])
        self.assertIsNone(pair["pooled_denominator"])

    def test_domain_contrast_preserves_versioned_source_context(self):
        alpha = source("alpha", "Clearance means sign-off before closure.")
        beta = source("beta", "Clearance means site access approved by property security.")
        brief = synthesis.domain_brief({**ACCESS, "question": "Who can authorize clearance?",
            "sources": [alpha, beta], "terms": [
                {"source_id": "alpha", "source_version": "1", "locator": "p. 1",
                 "term": "clearance", "definition": "sign-off before closure"},
                {"source_id": "beta", "source_version": "1", "locator": "p. 2",
                 "term": "clearance", "definition": "site access"},
            ]})
        row = brief["ambiguous_terms"][0]["operational_contrasts"][1]
        span = row["excerpt_span"]
        self.assertEqual(row["source_excerpt"], beta["text"][span["start"]:span["end"]])
        self.assertIn("property security", row["source_excerpt"])
        self.assertIsNone(row["annotated_record"])

    def test_negative_case_emits_bounded_revision_or_timing_checks(self):
        cases = json.loads((Path(__file__).parent / "fixtures" / "wave2.json").read_text())
        cases = {case["id"]: case["input"] for case in cases if case["id"].startswith("R016")}
        same_scope = synthesis.challenge_claim(cases["R016-01"])
        revision = same_scope["bounded_revision"]
        self.assertEqual(revision["context"], "overnight dispatch")
        self.assertEqual(revision["documented_exceptions"][0]["locator"],
                         cases["R016-01"]["challenges"][0]["locator"])
        timing_case = cases["R016-02"]
        check = synthesis.challenge_claim(timing_case)["temporal_checks"][0]
        self.assertEqual(check["reported_change_date"], "2025-05-01")
        self.assertEqual(len(check["tests"]), 3)
        timing_case["challenges"][0]["context"] = "day shift"
        unaligned = synthesis.challenge_claim(timing_case)
        self.assertEqual(unaligned["challenge_matrix"][0]["classification"], "context_difference")
        self.assertEqual(unaligned["temporal_checks"], [])

    def test_versioned_lexical_snippet_roundtrips_unicode(self):
        body = "😀 Repair started after two false starts. The CAFÉ terminal handled evening repairs."
        result = synthesis.repository_search({**ACCESS, "query": "café terminal", "radius": 14,
                                              "sources": [source("case", body)]})["hits"][0]
        self.assertEqual(result["text"], body[result["start"]:result["end"]])
        self.assertIn("CAFÉ terminal", result["text"])
        self.assertEqual(result["matched_terms"], ["café", "terminal"])

    def test_source_metadata_kept_out_of_denied_retrieval(self):
        gone = source("restricted", "classified", withdrawn=True, participant_count=19)
        result = synthesis.repository_search({**ACCESS, "query": "classified", "sources": [gone]})
        self.assertEqual(result["matching_authorized_versions"], 0)
        self.assertNotIn("restricted", str(result))

    def test_overlap_does_not_manufacture_independence(self):
        common = {"construct": "repair cost", "unit": "per visit", "window": "Q2",
                  "population": "clients", "finding": "cost fell", "locator": "table 4",
                  "direction": "positive"}
        a = {**common, "id": "a", "sample_id": "survey-export", "method": "quantitative"}
        b = {**common, "id": "b", "sample_id": "tracking-export", "method": "behavioral"}
        pair = synthesis.mixed_methods({"question": "Is cost improving?", "strands": [a, b]})[
            "joint_display"][0]
        self.assertIsNone(pair["shared_sample"])
        self.assertFalse(pair["independence_established"])

    def test_reject_invalid_counts(self):
        common = {"construct": "issue resolution", "unit": "cases", "window": "week 1",
                  "population": "dispatch", "finding": "completed", "locator": "report row 5",
                  "method": "quantitative"}
        a = {**common, "id": "a", "numerator": 13, "denominator": 10}
        b = {**common, "id": "b", "numerator": 2, "denominator": 3}
        with self.assertRaises(ValueError):
            synthesis.mixed_methods({"question": "Was dispatch dependable?", "strands": [a, b]})

    def test_required_challenge_never_silently_dropped_under_budget_pressure(self):
        body = "Pass by day. Failure by night."
        result = synthesis.context_packet({
            **ACCESS, "task_id": "s", "task": "Compare", "output_contract": "memo", "max_chars": 8,
            "sources": [source("case", body)],
            "required": [
                {"source_id": "case", "source_version": "1", "start": 0, "end": 4, "role": "support"},
                {"source_id": "case", "source_version": "1", "start": 13, "end": 20, "role": "challenge",
                 "significance": "Tests transfer across shifts"},
            ],
        })
        self.assertEqual(result["status"], "required_evidence_exceeds_budget")
        self.assertEqual(result["evidence_packets"], [])

    def test_unknown_population_does_not_disprove_a_scoped_claim(self):
        decision = synthesis.challenge_claim({
            "claim": {"text": "All dispatched nurses page after triage.", "context": "night",
                      "population": "nurses", "scope": "universal"},
            "challenges": [{"id": "X", "kind": "observation", "context": "night",
                            "locator": "p. 2", "description": "The worker did not page."}],
        })
        self.assertEqual(decision["challenge_matrix"][0]["classification"], "scope_unverified")
        self.assertFalse(decision["revision_required"])

    def test_synthetic_scenario_remains_separate_from_empirical_directions(self):
        result = synthesis.cross_study({
            "question": "Does the queue work?",
            "studies": [
                {"id": "A", "origin_id": "orig", "availability": "primary"},
                {"id": "B", "origin_id": "scenario", "availability": "synthetic"},
            ],
            "findings": [
                {"study_id": "A", "concept": "reachability", "definition": "correct destination",
                 "layer": "observation", "locator": "excerpt 1", "direction": "yes"},
                {"study_id": "B", "concept": "reachability", "definition": "correct destination",
                 "layer": "simulation", "locator": "sim 13", "direction": "no"},
            ],
        })
        self.assertEqual(result["comparisons"][0]["relation"], "noncomparable_evidence_layer")
        self.assertEqual(result["identified_origin_count"], 1)
        self.assertEqual(result["synthetic_origin_count"], 1)


if __name__ == "__main__":
    unittest.main()
