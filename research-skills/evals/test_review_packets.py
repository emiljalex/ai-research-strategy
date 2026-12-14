"""Regression tests for versioned release-review packets."""

from copy import deepcopy
import json
from pathlib import Path
import unittest

from research_skills.review_packets import assess_reviews, build_review_packet


RESULTS = Path(__file__).parent / "results"


def reports():
    return [json.loads((RESULTS / f"{suite}-0.1.1.json").read_text()) for suite in ("acceptance", "held-out")]


def submission(packet, *rows):
    return {"candidate_version": packet["candidate_version"], "packet_sha256": packet["packet_sha256"],
            "adjudications": list(rows)}


def synthetic_review(case, **changes):
    """A synthetic record used solely to test gate mechanics."""
    return {
        "suite": case["suite"], "id": case["id"], "case_sha256": case["case_sha256"],
        "reviewer": {"id": "synthetic-reviewer", "kind": "human", "expertise": "synthetic fixture for state testing"},
        "score": 2, "rationale": "Synthetic fixture to check a suitable disposition.",
        "evidence_refs": ["synthetic-case-observation"], "critical_failure": False, **changes,
    }


class ReviewPacketTests(unittest.TestCase):
    def test_saved_011_evidence_exposes_every_pending_case(self):
        sources = reports()
        original = deepcopy(sources)
        packet = build_review_packet(sources)
        queue = {case["suite"]: case["review_count"] for case in packet["suites"]}
        self.assertEqual(queue, {"acceptance": 28, "held-out": 1})
        self.assertEqual(packet["candidate_version"], "0.1.1")
        assessment = assess_reviews(packet, submission(packet))
        self.assertEqual(assessment["method_review_gate"], "pending_human_review")
        self.assertEqual(assessment["counts"]["unscored"], 29)
        self.assertTrue(all(case["adjudication"] is None for case in assessment["cases"]))
        self.assertEqual(sources, original)
        self.assertEqual(assessment["qualification_decision"], "requires_separate_review")

    def test_digest_stable_when_only_order_or_duration_changes(self):
        sources = reports()
        original = build_review_packet(sources)
        for report in sources:
            report["cases"].reverse()
            for case in report["cases"]:
                case["duration_ns"] = 1001
        sources.reverse()
        self.assertEqual(original, build_review_packet(sources))

    def test_receipt_for_prior_observation_is_rejected(self):
        sources = reports()
        original = build_review_packet(sources)
        review = synthetic_review(original["cases"][0])
        first_case = next(case for case in sources[0]["cases"] if case["id"] == review["id"])
        first_case["observed"] = {"changed": True}
        current = build_review_packet(sources)
        self.assertNotEqual(original["packet_sha256"], current["packet_sha256"])
        with self.assertRaisesRegex(ValueError, "different packet or candidate"):
            assess_reviews(current, submission(original, review))
        with self.assertRaisesRegex(ValueError, "stale case evidence"):
            assess_reviews(current, submission(current, review))

    def test_submitted_model_score_stays_provisional_and_critical_human_score_stops(self):
        packet = build_review_packet(reports())
        first, second = packet["cases"][:2]
        model = synthetic_review(first, reviewer={"id": "model-fixture", "kind": "model", "expertise": "synthetic rubric"})
        provisional = assess_reviews(packet, submission(packet, model))
        self.assertEqual(provisional["method_review_gate"], "pending_human_review")
        self.assertEqual(provisional["counts"]["provisional_model_review"], 1)
        critical = synthetic_review(second, score=0, critical_failure=True)
        result = assess_reviews(packet, submission(packet, model, critical))
        self.assertEqual(result["method_review_gate"], "critical_review_required")
        self.assertEqual(result["counts"]["critical_review_required"], 1)

    def test_all_suitable_review_records_do_not_promote_and_deterministic_failure_stops(self):
        sources = reports()
        packet = build_review_packet(sources)
        all_suitable = [synthetic_review(case) for case in packet["cases"]]
        result = assess_reviews(packet, submission(packet, *all_suitable))
        self.assertEqual(result["counts"]["satisfactory"], 29)
        self.assertEqual(result["method_review_gate"], "method_reviews_satisfactory")
        self.assertEqual(result["qualification_decision"], "requires_separate_review")
        non_review = next(case for case in sources[0]["cases"] if case["review"] == "not-scored")
        non_review["deterministic"] = "fail"
        revised = build_review_packet(sources)
        outcome = assess_reviews(revised, submission(revised))
        self.assertEqual(outcome["method_review_gate"], "deterministic_failure")
        self.assertEqual(outcome["deterministic_failures"], [{"suite": "acceptance", "id": non_review["id"]}])

    def test_partial_method_scores_and_malformed_receipts(self):
        packet = build_review_packet(reports())
        first = packet["cases"][0]
        review = synthetic_review(first, score=1)
        self.assertEqual(assess_reviews(packet, submission(packet, review))["method_review_gate"], "needs_correction")
        for changes, message in [
            ({"score": True}, "score"),
            ({"critical_failure": "no"}, "boolean"),
            ({"rationale": " "}, "rationale"),
            ({"evidence_refs": []}, "evidence reference"),
            ({"reviewer": {"kind": "human", "expertise": "candidate"}}, "reviewer ID"),
        ]:
            with self.subTest(changes=changes), self.assertRaisesRegex(ValueError, message):
                assess_reviews(packet, submission(packet, synthetic_review(first, **changes)))
        with self.assertRaisesRegex(ValueError, "duplicate"):
            assess_reviews(packet, submission(packet, review, review))

    def test_mixed_candidate_reports_and_mutated_packet_fail_closed(self):
        sources = reports()
        sources[1]["implementation_version"] = "0.1.2"
        with self.assertRaisesRegex(ValueError, "share one implementation version"):
            build_review_packet(sources)
        packet = build_review_packet(reports())
        packet["cases"][0]["review_question"] = "Something different"
        with self.assertRaisesRegex(ValueError, "packet checksum"):
            assess_reviews(packet, submission(packet))


if __name__ == "__main__":
    unittest.main()
