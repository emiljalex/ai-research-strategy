import hashlib
import json
from pathlib import Path
import re
import shutil
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from rc03_skills import synchronize_skills


def const_data(js, name):
    return json.loads(re.search(rf"^const {name} = (.+);$", js, re.MULTILINE)[1])


class SkillsPublicationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        source = ROOT / "site" / "rc03"
        order = json.loads((source / "scripts.json").read_text(encoding="utf-8"))
        cls.javascript = "".join((source / name).read_text(encoding="utf-8") for name in order)
        cls.manifest_path = ROOT / "research-skills" / "catalog" / "website-integration.json"
        cls.published = json.loads(cls.manifest_path.read_bytes())
        cls.result = synchronize_skills(cls.javascript, cls.manifest_path)

    def test_published_inventory_and_asset_provenance(self):
        library = const_data(self.result, "LIB")
        atlas = const_data(self.result, "ATLAS_SKILLS")
        by_id = {row[0]: row for row in atlas}
        self.assertEqual(len(by_id), 76)
        self.assertEqual(len(library["skills"]), 36)
        self.assertEqual(sum(row[3] == "Specification" for row in atlas), 40)
        self.assertEqual(library["digest"], hashlib.sha256(self.manifest_path.read_bytes()).hexdigest())
        for skill in self.published["skills"]:
            key = skill["id"]
            with self.subTest(skill=key):
                self.assertEqual(by_id[key][1], skill["name"])
                availability = "Downloadable prototype" if skill["implemented"] else "Specification"
                self.assertEqual(by_id[key][3], availability)
                self.assertEqual(by_id[key][8], skill["related"])
                self.assertEqual(library["details"][key]["specification"], f"/assets/rc03/skills/{key}.md")
                if skill["implemented"]:
                    self.assertEqual(library["skills"][key]["source"], skill["source_url"])
                    self.assertEqual(library["skills"][key]["download"], skill["download"])
                    self.assertEqual(library["skills"][key]["platforms"], skill["platforms"])
                else:
                    self.assertNotIn(key, library["skills"])

    def test_preserves_app_and_removes_legacy_distribution(self):
        self.assertNotIn("data:application/zip;base64", self.result)
        self.assertNotIn("github.com/emiljalex/ai-research-skills", self.result)
        self.assertNotIn("Download the complete library", self.result)
        self.assertIn("href=\"${p.download.url}\"", self.result)
        self.assertIn("href=\"${p.example}\"", self.result)
        self.assertIn("Execution unverified", self.result)
        self.assertNotIn("Runtime validation is pending", self.result)
        self.assertNotIn("In development", self.result)
        self.assertEqual(const_data(self.result, "TD"), const_data(self.javascript, "TD"))
        self.assertEqual(const_data(self.result, "RDM_EXAMPLE"), const_data(self.javascript, "RDM_EXAMPLE"))

    def test_website_serves_all_clean_specifications(self):
        with tempfile.TemporaryDirectory() as folder:
            assets = Path(folder)
            synchronize_skills(self.javascript, self.manifest_path, assets=assets)
            files = list((assets / "skills").glob("*.md"))
            self.assertEqual(len(files), 76)
            source = self.manifest_path.parents[1] / "specifications" / "individual"
            for published in files:
                with self.subTest(skill=published.stem):
                    self.assertEqual(published.read_bytes(), (source / published.name).read_bytes())
                    copy = published.read_text(encoding="utf-8")
                    self.assertIn(f"{published.stem} · Specification", copy)
                    self.assertNotRegex(copy, r"(?i)specification draft|proposed specification")

    def test_manifest_rejects_changed_package_checksum_and_url(self):
        for field, wrong in (("sha256", "0" * 64), ("url", "https://example.com/skill.zip")):
            with self.subTest(field=field), tempfile.TemporaryDirectory() as folder:
                modified = json.loads(self.manifest_path.read_bytes())
                modified["skills"][0]["download"][field] = wrong
                path = Path(folder) / self.manifest_path.name
                path.write_text(json.dumps(modified), encoding="utf-8")
                shutil.copyfile(self.manifest_path.with_name("distribution.json"),
                                path.with_name("distribution.json"))
                with self.assertRaisesRegex(ValueError, "disagrees for R001"):
                    synchronize_skills(self.javascript, path)
