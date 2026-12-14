"""Exercise the local archive-to-decision handoff on scoped synthetic bytes."""

from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from research_skills.archive_pilot import run_archive_pilot
from research_skills.imports import _read_source
from research_skills.registry import read_json


BASE = Path(__file__).parents[1] / "demonstrations/historical-archive/inputs"


class ArchivePilotTests(unittest.TestCase):
    def fixture(self):
        return read_json(BASE / "pilot-manifest.json")

    def test_fixture_retains_authorized_challenges_and_process_lineage(self):
        data = self.fixture()
        with patch("research_skills.imports._read_source", wraps=_read_source) as reads:
            result = run_archive_pilot(data, BASE)
        self.assertEqual(reads.call_count, 4)
        self.assertEqual(result["coverage"]["policy_outcomes"], {"allowed_for_declared_scope": 4, "denied": 1})
        self.assertEqual(result["integrity"]["counts"]["evidence"], 2)
        self.assertTrue(result["duplicate_groups"])
        handoff = result["reviewer_handoff"]
        self.assertEqual(handoff["disposition"]["status"], "method_review_required")
        self.assertEqual(handoff["disposition"]["decision"], "pending")
        self.assertEqual({row["role"] for row in handoff["context"]["evidence_packets"]}, {"support", "challenge"})
        ledger = handoff["claim_audit"]["ledger"][0]
        self.assertEqual(ledger["evidence_ceiling"], "report_only")
        self.assertEqual(ledger["traces"]["contradicts"][0]["original_locators"][0]["original"], "decoded text")
        self.assertTrue(all(row["original_locators"] for row in handoff["context"]["evidence_packets"]))
        self.assertIn("handoff", result["process_provenance"]["trace"]["affected"])
        self.assertNotIn("restricted", str(result))
        self.assertEqual(result, run_archive_pilot(data, BASE))

    def test_real_archive_type_requires_separate_declarations_before_reading(self):
        data = self.fixture()
        data["dataset_class"] = "approved_archive"
        with patch("research_skills.imports._read_source", side_effect=AssertionError("read before authority")):
            with self.assertRaisesRegex(ValueError, "authorization_ref"):
                run_archive_pilot(data, BASE)
            data["authorization_ref"] = "synthetic contract check only"
            with self.assertRaisesRegex(ValueError, "reviewer"):
                run_archive_pilot(data, BASE)
            data["reviewer"] = "fixture reviewer"
            data["reviewer_kind"] = "model"
            del data["entries"][0]["expected_original_sha256"]
            with self.assertRaisesRegex(ValueError, "expected_original_sha256"):
                run_archive_pilot(data, BASE)

    def test_changed_bytes_do_not_reach_extraction_or_audit_as_evidence(self):
        data = self.fixture()
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for entry in data["entries"][:-1]:
                copyfile(BASE / entry["file"], root / entry["file"])
            (root / "archive-report.md").write_text("Altered without a new version.")
            result = run_archive_pilot(data, root)
        self.assertEqual(result["coverage"]["import_exceptions"], [
            {"id": "report", "version": "1", "reason": "source_bytes_changed"},
        ])
        self.assertEqual(result["reviewer_handoff"]["disposition"]["status"], "blocked_evidence_integrity")
        self.assertNotIn("Altered without a new version.", str(result))

    def test_unverified_quote_blocks_the_claim_but_retains_pending_decision(self):
        data = self.fixture()
        data["segments"][0]["text"] = "A plausible but unsupported quotation."
        result = run_archive_pilot(data, BASE)
        self.assertEqual(result["integrity"]["status"], "blocked_critical_claim_issue")
        self.assertEqual(result["coverage"]["segment_exceptions"][0]["reason"], "quote_mismatch")
        self.assertEqual(result["reviewer_handoff"]["disposition"]["decision"], "pending")

    def test_path_replacement_at_open_does_not_read_unlisted_bytes(self):
        data = self.fixture()
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for entry in data["entries"][:-1]:
                copyfile(BASE / entry["file"], root / entry["file"])
            (root / "not-in-manifest.txt").write_text("unlisted fixture bytes")

            def replace_before_open(base, parts, path, require_scoped_reads):
                if parts[-1] == "archive-report.md":
                    path.unlink()
                    path.symlink_to(root / "not-in-manifest.txt")
                return _read_source(base, parts, path, require_scoped_reads)

            with patch("research_skills.imports._read_source", side_effect=replace_before_open):
                result = run_archive_pilot(data, root)
        self.assertEqual(result["coverage"]["import_exceptions"][0]["reason"], "extraction_failed")
        self.assertEqual(result["reviewer_handoff"]["disposition"]["status"], "blocked_evidence_integrity")
        self.assertNotIn("unlisted fixture bytes", str(result))

    def test_archive_inherits_restrictions_before_opening_derivative(self):
        data = self.fixture()
        data["entries"][1]["derived_from"] = [{"source_id": "restricted", "source_version": "1"}]
        with patch("research_skills.imports._read_source", wraps=_read_source) as reads:
            output = run_archive_pilot(data, BASE)
        self.assertNotIn(("archive-copy.txt",), [item.args[1] for item in reads.call_args_list])
        self.assertEqual(output["coverage"]["inherited_lineage_exclusions"], 1)
        self.assertNotIn("deck-copy", str(output["reviewer_handoff"]))

    def test_archive_passes_audience_and_retention_to_governance(self):
        data = self.fixture()
        data.update(audience="pilot participant", as_of="2026-12-13")
        for entry in data["entries"]:
            entry["policy"]["audiences"] = ["pilot participant"]
        data["entries"][0]["policy"]["retain_through"] = "2026-12-12"
        data["entries"][1]["policy"]["audiences"] = ["another audience"]
        with patch("research_skills.imports._read_source", wraps=_read_source) as reads:
            result = run_archive_pilot(data, BASE)
        self.assertEqual(reads.call_count, 2)
        self.assertEqual(result["coverage"]["policy_outcomes"]["denied"], 3)

    def test_missing_decision_owner_keeps_handoff_incomplete(self):
        data = self.fixture()
        del data["decision"]["decision"]["owner"]
        result = run_archive_pilot(data, BASE)
        self.assertEqual(result["reviewer_handoff"]["disposition"]["status"], "review_incomplete_decision_context")

    def test_missing_challenge_locator_prevents_ready_handoff(self):
        data = self.fixture()
        data["required"][1]["source_version"] = "not-in-archive"
        result = run_archive_pilot(data, BASE)
        self.assertEqual(result["reviewer_handoff"]["context"]["status"], "required_evidence_unavailable")
        self.assertEqual(result["reviewer_handoff"]["disposition"]["status"], "review_incomplete_evidence")


if __name__ == "__main__":
    unittest.main()
