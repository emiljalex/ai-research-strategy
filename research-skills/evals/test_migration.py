"""Exercise migration against the actual versioned evidence consumer."""

from pathlib import Path
import unittest

from research_skills.evidence import validate_bundle
from research_skills.migration import LEGACY, migrate_evidence
from research_skills.registry import read_json


FIXTURE = Path(__file__).parent / "fixtures" / "legacy-evidence-handoff.json"
PURPOSE = "compatibility-testing"


class MigrationTest(unittest.TestCase):
    def test_migrated_bundle_passes_existing_consumer(self):
        original = read_json(FIXTURE)
        with self.assertRaisesRegex(ValueError, "expected evidence schema"):
            validate_bundle(original, PURPOSE, "reviewer")
        report = migrate_evidence(original, PURPOSE, "reviewer")
        self.assertEqual(report["previous_version"], LEGACY)
        self.assertEqual(report["validated_counts"], {"studies": 1, "sources": 1, "sessions": 0,
                                                       "evidence": 1, "claims": 1})
        self.assertIn("findings", original)
        self.assertNotIn("findings", report["bundle"])
        self.assertEqual(report["bundle"]["claims"], original["findings"])

    def test_required_fields_do_not_mask_illegitimate_evidence(self):
        legacy = read_json(FIXTURE)
        legacy["findings"][0]["support"] = ["unknown-evidence"]
        with self.assertRaisesRegex(ValueError, "unresolved identifiers"):
            migrate_evidence(legacy, PURPOSE, "reviewer")
        legacy["findings"][0]["support"] = ["e-01"]
        legacy["evidence"][0]["text"] = "Ten dispatchers"
        with self.assertRaisesRegex(ValueError, "quotation mismatch"):
            migrate_evidence(legacy, PURPOSE, "reviewer")

    def test_conflicting_fields_and_unauthorized_reuse_fail(self):
        legacy = read_json(FIXTURE)
        legacy["claims"] = []
        with self.assertRaisesRegex(ValueError, "unambiguous legacy"):
            migrate_evidence(legacy, PURPOSE, "reviewer")
        del legacy["claims"]
        with self.assertRaisesRegex(ValueError, "source unavailable"):
            migrate_evidence(legacy, PURPOSE, "another-principal")


if __name__ == "__main__":
    unittest.main()
