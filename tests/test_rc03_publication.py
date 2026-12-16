"""Check the production overlay and compatibility with permanent routes."""

from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from xml.etree import ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from build import render
from public_copy import audit_public_copy
from rc03_site import APPROVED_SOURCE_SHA256, ROUTES, SITEMAP_NS
from rollout import ROUTE


class Rc03PublicationTest(unittest.TestCase):
    def test_production_receipt_and_preserved_routes(self):
        with TemporaryDirectory() as directory:
            dist = Path(directory)
            self.assertEqual(render(dist, ROOT, production=True), 276)
            site = (dist / "index.html").read_text()
            self.assertIn('content="https://airesearchstrategy.com/"', site)
            self.assertNotIn("noindex", site)
            self.assertNotIn("Assemblies study", site)
            self.assertIn("https://static.cloudflareinsights.com/beacon.min.js/", site)
            self.assertNotIn("script-src &apos;self&apos; &apos;unsafe-inline&apos;", site)
            manifest = ROOT / "research-skills/catalog/website-integration.json"
            data = json.loads((dist / "assets/rc03/release.json").read_text())
            self.assertEqual(data["approved_source_sha256"], APPROVED_SOURCE_SHA256)
            self.assertEqual(data["skills_manifest_sha256"], sha256(manifest.read_bytes()).hexdigest())
            self.assertTrue(data["production"])

            sitemap = ET.parse(dist / "sitemap.xml")
            indexed = {record.text for record in sitemap.iter(f"{{{SITEMAP_NS}}}loc")}
            for path, (route, _, _) in ROUTES.items():
                text = (dist / path.lstrip("/") / "index.html").read_text()
                self.assertIn(f'data-route="{route}"', text)
                self.assertIn(f"https://airesearchstrategy.com{path}", indexed)
            for route in ("tools/chatgpt", "tools/compare", ROUTE.strip("/")):
                self.assertTrue((dist / route / "index.html").is_file(), route)
            self.assertEqual(len(list((dist / "data/comparisons").glob("*.csv"))), 30)
            for workbook in ("worked-example.xlsx", "research-data-starter-kit.xlsx"):
                with ZipFile(dist / "assets/rc03" / workbook) as package:
                    self.assertIsNone(package.testzip())

    def test_public_copy_audit_checks_assembled_surfaces(self):
        with TemporaryDirectory() as directory:
            dist = Path(directory)
            (dist / "index.html").write_text(
                '<title>A research method</title><p>Working <b>editorial</b> draft for review</p>'
                '<img alt="Coming soon"><span>Original</span>', encoding="utf-8"
            )
            (dist / "site.js").write_text('const caption = "Not published yet";', encoding="utf-8")
            (dist / "tools.csv").write_text('Task,Pending inventory\n', encoding="utf-8")
            (dist / "guide.md").write_text('A draft interview guide needs a pilot.\n', encoding="utf-8")
            with self.assertRaises(ValueError) as captured:
                audit_public_copy(dist)
            message = str(captured.exception)
            for phrase in ("Working editorial draft", "Coming soon", "Original", "Not published yet", "Pending inventory"):
                self.assertIn(phrase, message)
            self.assertNotIn("guide.md", message)
