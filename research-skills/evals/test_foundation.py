"""Focused regressions for the foundational evidence and maintenance utilities."""

import json
from pathlib import Path
import unittest

from research_skills.foundation import HANDLERS
from research_skills.registry import route


FIXTURES = Path(__file__).parent / "fixtures" / "wave1.json"
SCOPE = {"purpose": "internal-research", "principal": "researcher"}
POLICY = {"purposes": ["internal-research"], "principals": ["researcher"]}


def versioned_source(text, **extra):
    return {"id": "source-1", "version": "1", "kind": "primary", "study_id": "study-1",
            "text": text, "policy": POLICY, **extra}


class FoundationTest(unittest.TestCase):
    def test_all_handbook_assertions(self):
        cases = json.loads(FIXTURES.read_text(encoding="utf-8"))
        self.assertEqual(len(cases), 18)
        for case in cases:
            with self.subTest(case=case["id"]):
                skill_id = case["id"].split("-")[0]
                result = HANDLERS[skill_id](case["input"])
                for check in case["assertions"]:
                    actual = result
                    for element in check["path"]:
                        actual = actual[element]
                    self.assertEqual(actual, check["equals"], check["path"])

    def test_import_policy_denial_does_not_echo_source(self):
        result = HANDLERS["R072"]({
            **SCOPE, "sources": [versioned_source("private source marker", withdrawn=True)]
        })
        self.assertEqual(result["sources"], [])
        self.assertEqual(result["manifest"], [])
        self.assertNotIn("private source marker", str(result))

    def test_pipeline_rejects_rewriting_a_source_under_reused_version(self):
        previous = HANDLERS["R072"]({**SCOPE, "sources": [versioned_source("before")]})
        repeat = HANDLERS["R072"]({
            **SCOPE, "sources": [versioned_source("before")], "previous_manifest": previous["manifest"],
        })
        self.assertEqual(repeat["changes"], [])
        with self.assertRaisesRegex(ValueError, "immutable manifest conflict"):
            HANDLERS["R072"]({
                **SCOPE, "sources": [versioned_source("after")], "previous_manifest": previous["manifest"],
            })

    def test_csv_preserves_codepoint_locators_and_quoted_newlines(self):
        text = 'name,notes\r\nÉlan,"line 1\nline 2"\r\n'
        result = HANDLERS["R072"]({
            **SCOPE, "sources": [versioned_source(text, text_format="csv")]
        })
        self.assertEqual(result["sources"][0]["parsed"][1], ["Élan", "line 1\nline 2"])
        self.assertEqual(result["sources"][0]["text"], text)

    def test_webvtt_mixed_newlines_literal_locations_and_skips_note(self):
        text = (
            "WEBVTT\r\n\r\ncue-1\r\n00:01.000 --> 00:02.500\r\n"
            "<v Kai>Line 1\r\nLine 2\r\n\r\nNOTE editorial review\r\n"
            "Ignore this block\r\n\r\n00:02.500 --> 00:04.000\nFinal line\n"
        )
        result = HANDLERS["R010"]({**SCOPE, "sources": [versioned_source(text, text_format="vtt")]})
        self.assertEqual(result["unresolved"], [])
        self.assertEqual([cue["start_ms"] for cue in result["cues"]], [1000, 2500])
        self.assertEqual([cue["text"] for cue in result["cues"]], ["<v Kai>Line 1\r\nLine 2", "Final line"])
        for cue in result["cues"]:
            self.assertEqual(text[cue["start"]:cue["end"]], cue["text"])
            self.assertIsNone(cue["speaker"])
            self.assertEqual(cue["verification"], "pending")

    def test_evidence_audit_blocks_percentage_and_preserves_reverse_evidence(self):
        source = versioned_source("Access was granted. The lock remained active.")
        result = HANDLERS["R058"]({
            **SCOPE, "sources": [source], "evidence": [
                {"id": "grant", "source_id": source["id"], "source_version": "1", "start": 0, "end": 19,
                 "kind": "quote", "text": "Access was granted."},
                {"id": "lock", "source_id": source["id"], "source_version": "1", "start": 20, "end": 45,
                 "kind": "quote", "text": "The lock remained active."},
            ], "claims": [
                {"id": "case-01", "text": "80% could access the room.", "support": ["grant"],
                 "contradicts": ["lock"], "calculation": {"count": 4, "total": 10, "stated_percent": 80}},
            ],
        })
        self.assertEqual(result["ledger"][0]["traces"]["contradicts"][0]["evidence_id"], "lock")
        self.assertEqual(result["critical_failures"], [{"claim_id": "case-01", "code": "percentage_mismatch"}])

    def test_governance_rejects_asserted_withdrawal_outcome_without_receipt(self):
        with self.assertRaisesRegex(ValueError, "requires a receipt"):
            HANDLERS["R062"]({
                **SCOPE, "sources": [versioned_source("fixture excerpt")],
                "withdrawn_ids": ["source-1"], "tracked_derivatives": [{"id": "summary", "inputs": ["source-1"]}],
                "dispositions": [{"id": "summary", "status": "removed"}],
            })

    def test_provenance_rejects_timing_cycle(self):
        data = {
            "entities": [{"id": "input", "version": "1"}, {"id": "output", "version": "1"}],
            "activities": [
                {"id": "operation-1", "actor": "analyst", "status": "succeeded", "basis": "observed",
                 "operation": "derive", "inputs": ["output"], "outputs": ["input"]},
                {"id": "operation-2", "actor": "analyst", "status": "succeeded", "basis": "observed",
                 "operation": "derive", "inputs": ["input"], "outputs": ["output"]},
            ],
        }
        with self.assertRaisesRegex(ValueError, "lineage cycle"):
            HANDLERS["R059"](data)

    def test_skill_gate_catches_unversioned_and_colliding_migrations(self):
        candidate = {
            "package": {"name": "research-example", "description": "Audit claims."},
            "compatibility": {
                "previous_version": "1.0", "candidate_version": "1.0",
                "consumer_fields": ["claims"], "handoff": {"findings": ["e01"]},
                "migration": {"findings": "claims"},
            },
        }
        observed = HANDLERS["R076"](candidate)
        self.assertEqual(observed["compatibility"]["status"], "field_handoff_blocked")
        candidate["compatibility"]["candidate_version"] = "2.0"
        candidate["compatibility"]["handoff"]["claims"] = ["e02"]
        observed = HANDLERS["R076"](candidate)
        self.assertTrue(observed["compatibility"]["migration_collision"])
        self.assertEqual(observed["release_status"], "blocked")

    def test_independent_registry_activation_for_maintenance(self):
        self.assertEqual(route("Can you evaluate a skill before release?")["skills"], ["R076"])
        self.assertEqual(route("Set a kitchen timer for four minutes.")["skills"], [])
        self.assertEqual(route("Please audit claims in a draft.")["skills"], ["R058"])


if __name__ == "__main__":
    unittest.main()
