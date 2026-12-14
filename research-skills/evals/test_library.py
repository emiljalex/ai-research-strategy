"""Regression coverage for cross-skill source and packaging boundaries."""

from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from research_skills.evidence import can_use, fingerprint, validate_bundle
from research_skills.imports import import_manifest
from research_skills.registry import plan, route, skill


class LibraryTest(unittest.TestCase):
    def setup_bundle(self):
        return {
            "schema_version": "1.0.0",
            "studies": [{"id": "study"}],
            "sessions": [{"id": "visit", "study_id": "study"}],
            "sources": [{
                "id": "s", "version": "1", "study_id": "study", "kind": "synthetic",
                "text": "🧾 Écart précis", "sha256": fingerprint("🧾 Écart précis"),
                "policy": {"purposes": ["analysis"], "principals": ["pilot"]},
            }],
            "evidence": [{
                "id": "e", "source_id": "s", "source_version": "1",
                "start": 2, "end": 7, "kind": "quote", "text": "Écart", "session_id": "visit",
            }],
            "claims": [{"id": "c", "text": "A discrepancy was mentioned.", "support": ["e"], "contradicts": []}],
        }

    def test_bundle_offsets_and_references(self):
        bundle = self.setup_bundle()
        self.assertEqual(validate_bundle(bundle, "analysis", "pilot")["claims"], 1)
        bundle["evidence"][0]["text"] = "Ecart"
        with self.assertRaisesRegex(ValueError, "quotation mismatch"):
            validate_bundle(bundle, "analysis", "pilot")
        bundle["evidence"][0]["text"] = "Écart"
        bundle["evidence"][0]["source_version"] = "2"
        with self.assertRaisesRegex(ValueError, "unresolved source version"):
            validate_bundle(bundle, "analysis", "pilot")

    def test_access_withdrawal_and_malformed_policy(self):
        bundle = self.setup_bundle()
        source = bundle["sources"][0]
        self.assertFalse(can_use(source, "marketing", "pilot"))
        self.assertFalse(can_use({"policy": {"purposes": "analysis", "principals": ["pilot"]}}, "analysis", "pilot"))
        source["withdrawn"] = True
        with self.assertRaisesRegex(ValueError, "source unavailable"):
            validate_bundle(bundle, "analysis", "pilot")

    def test_source_version_changes_have_links_and_hashes(self):
        bundle = self.setup_bundle()
        second = deepcopy(bundle["sources"][0])
        second.update(version="2", supersedes_version="1", text="corrected", sha256=fingerprint("corrected"))
        bundle["sources"].append(second)
        self.assertEqual(validate_bundle(bundle, "analysis", "pilot")["sources"], 2)
        bundle["sources"][0]["supersedes_version"] = "2"
        with self.assertRaisesRegex(ValueError, "invalid version lineage"):
            validate_bundle(bundle, "analysis", "pilot")

    def test_registry_all_positive_and_scope_negatives(self):
        for code, phrases in plan()["routes"].items():
            for phrase in phrases:
                with self.subTest(code=code, phrase=phrase):
                    self.assertEqual(route(f"Please {phrase}.")["skills"], [code])
            self.assertTrue(callable(skill(code)))
        self.assertEqual(route("Summarize this restaurant menu.")["status"], "no-match")
        self.assertEqual(route("Run R008")["status"], "unavailable")

    def test_denied_file_is_never_opened(self):
        with TemporaryDirectory() as base:
            denied = {"id": "denied", "version": "1", "file": "../outside.txt", "study_id": "study",
                      "kind": "synthetic", "policy": {"purposes": ["other"], "principals": ["pilot"]}}
            with patch.object(Path, "open", side_effect=AssertionError("must not read")):
                output = import_manifest({"entries": [denied], "purpose": "analysis", "principal": "pilot"},
                                         Path(base))
            self.assertEqual(output["sources"], [])
            self.assertEqual(output["exceptions"][0]["reason"], "not_authorized")

    def test_archive_importers_preserve_order_locators_and_formula_cache(self):
        with TemporaryDirectory() as base:
            base = Path(base)
            contents = {
                "word.docx": {"word/document.xml": "<document><p><t>Test 🧾</t><tab/><t>text</t></p></document>"},
                "deck.pptx": {
                    "ppt/presentation.xml": '<presentation xmlns:r="urn:r"><sldId r:id="r9"/><sldId r:id="r1"/></presentation>',
                    "ppt/_rels/presentation.xml.rels": '<Relationships><Relationship Id="r9" Target="/ppt/slides/slide4.xml"/><Relationship Id="r1" Target="slides/slide1.xml"/></Relationships>',
                    "ppt/slides/slide1.xml": "<slide><p><t>Second</t></p></slide>",
                    "ppt/slides/slide4.xml": "<slide><p><t>First</t></p></slide>",
                },
                "book.xlsx": {
                    "xl/workbook.xml": '<workbook xmlns:r="urn:r"><sheet name="Summary" r:id="summary"/></workbook>',
                    "xl/_rels/workbook.xml.rels": '<Relationships><Relationship Id="summary" Target="/xl/worksheets/sheet3.xml"/></Relationships>',
                    "xl/worksheets/sheet3.xml": '<worksheet><c r="A1" t="s"><v>0</v></c><c r="B1"><f>1+2</f><v>3</v></c></worksheet>',
                    "xl/sharedStrings.xml": "<sst><si><t>Summary</t></si></sst>",
                },
            }
            for file, parts in contents.items():
                with ZipFile(base / file, "w") as archive:
                    for name, xml in parts.items():
                        archive.writestr(name, xml)
            entries = [{"id": name, "version": "1", "file": name, "study_id": "study",
                        "kind": "synthetic", "policy": {"purposes": ["analysis"], "principals": ["pilot"]}}
                       for name in contents]
            output = import_manifest({"entries": entries, "purpose": "analysis", "principal": "pilot"}, base)
            self.assertEqual(output["exceptions"], [])
            result = {row["id"]: row for row in output["sources"]}
            self.assertEqual(result["word.docx"]["text"], "Test 🧾\ttext")
            self.assertEqual(result["deck.pptx"]["text"], "First\nSecond")
            self.assertIn("formula =1+2 | cached value: 3", result["book.xlsx"]["text"])
            self.assertEqual(result["book.xlsx"]["original_locators"][1]["original"], "worksheet Summary cell B1")
            for source in result.values():
                self.assertEqual(source["sha256"], fingerprint(source["text"]))
                self.assertEqual(len(source["original_sha256"]), 64)

    def test_import_rejects_symlink_and_parent_escape(self):
        with TemporaryDirectory() as base:
            base = Path(base)
            entry = {"id": "s", "version": "1", "study_id": "study",
                     "kind": "synthetic", "policy": {"purposes": ["analysis"], "principals": ["pilot"]}}
            manifest = {"entries": [entry], "purpose": "analysis", "principal": "pilot"}
            (base / "link.txt").symlink_to("/tmp/unrelated-source.txt")
            for path in ("link.txt", "../unrelated-source.txt"):
                with self.subTest(path=path), self.assertRaisesRegex(ValueError, "path|directory"):
                    entry["file"] = path
                    import_manifest(manifest, base)


if __name__ == "__main__":
    unittest.main()
