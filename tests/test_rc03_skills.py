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
        self.assertEqual(sum(row[3] == "Specified" for row in atlas), 40)
        self.assertEqual(library["digest"], hashlib.sha256(self.manifest_path.read_bytes()).hexdigest())
        for skill in self.published["skills"]:
            key = skill["id"]
            with self.subTest(skill=key):
                self.assertEqual(by_id[key][1], skill["name"])
                self.assertEqual(by_id[key][3], skill["maturity"])
                self.assertEqual(by_id[key][8], skill["related"])
                self.assertEqual(library["details"][key]["specification"], skill["specification_url"])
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
        self.assertIn("Hosted execution unverified", self.result)
        self.assertEqual(const_data(self.result, "TD"), const_data(self.javascript, "TD"))
        self.assertEqual(const_data(self.result, "RDM_EXAMPLE"), const_data(self.javascript, "RDM_EXAMPLE"))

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
