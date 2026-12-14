"""Verify withdrawal receipts against real but disposable synthetic files."""

from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from research_skills.registry import skill
from research_skills.withdrawal import _file_state, verify_withdrawal


class WithdrawalTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.store = self.base / "stores" / "research"
        for directory in ("exports", "indexes", "summaries"):
            (self.store / directory).mkdir(parents=True)
        self.policy = {"purposes": ["withdrawal_review"], "principals": ["test-owner"]}
        self.clauses = {
            "purpose": "withdrawal_review", "principal": "test-owner",
            "source_ids": ["source-withdrawn", "source-retained"],
            "withdrawn_ids": ["source-withdrawn"],
            "scopes": [{"id": "research-store", "directory": "stores/research", "policy": self.policy}],
            "tracked_derivatives": [
                self.derivative("export", "exports/export.json", ["source-withdrawn"]),
                self.derivative("index", "indexes/search.json", ["export", "source-retained"]),
                self.derivative("summary", "summaries/summary.md", ["index"]),
            ],
            "dispositions": [
                {"id": "export", "status": "removed", "receipt": "R-001"},
                {"id": "index", "status": "rederived", "receipt": "R-002"},
                {"id": "summary", "status": "removed", "receipt": "R-003"},
            ],
        }

    def derivative(self, identifier, file, inputs):
        return {
            "id": identifier, "file": file, "inputs": inputs, "scope_id": "research-store",
            "policy": deepcopy(self.policy),
        }

    def set_digest(self, data, present):
        payload = json.dumps(present).encode()
        (self.store / "indexes" / "search.json").write_bytes(payload)
        data["dispositions"][1]["sha256"] = sha256(payload).hexdigest()

    def test_real_exports_index_and_summary_after_source_withdrawal(self):
        withdrawn = {"id": "source-withdrawn", "version": "1", "study_id": "synthetic-a",
                     "kind": "primary", "text": "Purple crates are delayed.", "policy": self.policy}
        retained = {"id": "source-retained", "version": "1", "study_id": "synthetic-b",
                    "kind": "primary", "text": "Green crates arrive early.", "policy": self.policy}
        active_sources = [withdrawn, retained]
        query = {"query": "Purple crates",
                 "purpose": self.clauses["purpose"], "principal": self.clauses["principal"]}
        initial = skill("R061")({**query, "sources": active_sources})
        self.assertIn("source-withdrawn", [row["source_id"] for row in initial["hits"]])
        original_export, original_summary = self.store / "exports/export.json", self.store / "summaries/summary.md"
        original_export.write_text(json.dumps(initial["hits"]))
        original_summary.write_text("Purple crates study excerpt")
        withdrawn["withdrawn"] = True
        rerun = skill("R061")({**query, "sources": active_sources})
        self.assertNotIn("source-withdrawn", [row["source_id"] for row in rerun["hits"]])
        self.set_digest(self.clauses, rerun["hits"])

        before = verify_withdrawal(self.clauses, self.base)
        observed = {row["id"]: row for row in before["affected"]}
        self.assertEqual(observed["export"]["assessment"], "receipt_contradicted")
        self.assertEqual(observed["summary"]["assessment"], "receipt_contradicted")
        self.assertEqual(observed["index"]["local_observation"], "digest_matches")
        self.assertTrue(original_export.exists())
        self.assertTrue(original_summary.exists())

        # The test fixture owner executes these synthetic actions. The verifier only observes.
        original_export.unlink()
        original_summary.unlink()
        after = verify_withdrawal(self.clauses, self.base)
        self.assertEqual(after["status"], "local_checks_pass")
        self.assertEqual(after["closure"], "owner_review_required")
        self.assertEqual([row["id"] for row in after["affected"]], ["export", "index", "summary"])
        self.assertEqual(json.loads((self.store / "indexes/search.json").read_text()), rerun["hits"])

    def test_stale_digest_and_unlisted_snapshot_block_local_checks(self):
        self.set_digest(self.clauses, [])
        (self.store / "indexes/search.json").write_text("stale bytes")
        (self.store / "backups").mkdir()
        (self.store / "backups/unlisted-private-name").write_text("unread synthetic content")
        result = verify_withdrawal(self.clauses, self.base)
        self.assertEqual(result["inventory"][0]["unlisted_files"], 1)
        self.assertEqual(result["affected"][1]["local_observation"], "digest_mismatch")
        self.assertEqual(result["status"], "review_required")
        self.assertNotIn("unlisted-private-name", json.dumps(result))
        self.assertNotIn("unread synthetic content", json.dumps(result))

    def test_denied_derivative_is_never_read_and_denied_scope_is_never_opened(self):
        self.set_digest(self.clauses, ["withheld artifact"])
        self.clauses["tracked_derivatives"][1]["policy"]["principals"] = ["other-owner"]
        with patch("research_skills.withdrawal._file_state", wraps=_file_state) as probe:
            result = verify_withdrawal(self.clauses, self.base)
        self.assertNotIn(("indexes", "search.json"), [call.args[1] for call in probe.call_args_list])
        self.assertEqual(result["affected"][1]["local_observation"], "authorization_missing")
        self.assertEqual(result["status"], "review_required")

        self.clauses["scopes"][0]["policy"] = {
            "purposes": ["withdrawal_review"], "principals": ["other-owner"],
        }
        with patch("research_skills.withdrawal._directory", side_effect=AssertionError("denied directory opened")):
            result = verify_withdrawal(self.clauses, self.base)
        self.assertEqual(result["inventory"], [{"id": "research-store", "state": "authorization_missing"}])

    def test_links_and_missing_scope_are_uninspectable(self):
        self.set_digest(self.clauses, [])
        outside = self.base / "outside-snapshot"
        outside.write_text("outside scope")
        (self.store / "exports/export.json").symlink_to(outside)
        result = verify_withdrawal(self.clauses, self.base)
        self.assertEqual(result["affected"][0]["local_observation"], "uninspectable")
        self.assertEqual(result["inventory"][0]["uninspected_entries"], 1)
        self.clauses["scopes"][0]["directory"] = "absent-store"
        result = verify_withdrawal(self.clauses, self.base)
        self.assertEqual(result["inventory"][0]["state"], "uninspectable")
        self.assertEqual(result["affected"][0]["assessment"], "unresolved")
        self.assertEqual(outside.read_text(), "outside scope")

    def test_cyclic_lineage_blocks_inspection(self):
        self.set_digest(self.clauses, [])
        self.clauses["tracked_derivatives"][0]["inputs"].append("summary")
        with patch("research_skills.withdrawal._directory", side_effect=AssertionError("cyclic scope opened")):
            with self.assertRaisesRegex(ValueError, "dependency cycle"):
                verify_withdrawal(self.clauses, self.base)

    def test_invalid_locator_lineage_and_receipt_fail_before_directory_reads(self):
        self.set_digest(self.clauses, [])
        for locator in ("../outside", "/private/file", "C:/outside", "dir//file", "x\\..\\file"):
            candidate = deepcopy(self.clauses)
            candidate["tracked_derivatives"][0]["file"] = locator
            with self.subTest(locator=locator), self.assertRaisesRegex(ValueError, "relative paths"):
                verify_withdrawal(candidate, self.base)
        invalid = deepcopy(self.clauses)
        invalid["tracked_derivatives"][0]["inputs"] = ["untracked-source"]
        with self.assertRaisesRegex(ValueError, "undeclared dependency"):
            verify_withdrawal(invalid, self.base)
        self.clauses["dispositions"][1]["sha256"] = "unknown"
        with patch("research_skills.withdrawal._directory", side_effect=AssertionError("read before validation")):
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                verify_withdrawal(self.clauses, self.base)


if __name__ == "__main__":
    unittest.main()
