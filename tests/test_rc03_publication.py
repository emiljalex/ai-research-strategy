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
            self.assertEqual(render(dist, ROOT, production=True), 287)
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
            self.assertEqual(data["website"], "V8")
            self.assertEqual(data["editorial_revision"], "2026-12-17")
            self.assertEqual(data["interface_revision"], "v8.1")
            css = (dist / "assets/rc03/site.css").read_text()
            self.assertIn("rgba(119,111,98,0.4171569) .8px,transparent 1px", css)
            self.assertIn("radial-gradient(ellipse closest-side,black 36%,transparent 98%)", css)
            self.assertEqual(data["homepage_revision"], "V4")
            self.assertEqual(data["homepage_source_sha256"], "05dfec881e19e389089cd59e71920b9f9aea7a4a643c0287d5d0c7b518626b2a")
            self.assertNotEqual(data["approved_source_sha256"], data["skills_manifest_sha256"])
            self.assertNotEqual(data["skills_manifest_sha256"], data["release_manifest_sha256"])
            self.assertEqual(data["skills_release"], "research-skills-v0.3.0")
            self.assertNotIn("approved_package_sha256", data)
            self.assertTrue((dist / "assets/fonts/dm-sans.woff").read_bytes().startswith(b"wOFF"))
            bundles = {
                f"/assets/rc03/site.{kind}": sha256((dist / f"assets/rc03/site.{kind}").read_bytes()).hexdigest()[:16]
                for kind in ("js", "css")
            }
            for file in dist.rglob("*.html"):
                html = file.read_text()
                self.assertEqual(html.count('id="nav"'), 1, file)
                self.assertEqual(html.count('id="foot"'), 1, file)
                for path, digest in bundles.items():
                    attr = "src" if path.endswith(".js") else "href"
                    self.assertEqual(html.count(path), 1, file)
                    self.assertEqual(html.count(f'{attr}="{path}?v={digest}"'), 1, file)
                self.assertLess(html.index('Content-Security-Policy'), html.index('<script'))
                self.assertLess(html.index('Content-Security-Policy'), html.index('<link rel="stylesheet"'))
                self.assertNotRegex(html, r'<(?:title|meta)\b[^>]*>[^<]*[Dd]ownloadable prototype')

            sitemap = ET.parse(dist / "sitemap.xml")
            indexed = {record.text for record in sitemap.iter(f"{{{SITEMAP_NS}}}loc")}
            self.assertEqual(len(indexed), 286)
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

    def test_guide_and_social_copy(self):
        with TemporaryDirectory() as folder:
            dist = Path(folder)
            render(dist, ROOT, production=True)
            copy = json.loads((ROOT / "tests/guide-copy.json").read_text())
            script = (dist / "assets/rc03/site.js").read_text()
            for key, chapter in copy.items():
                for field in ("cap", "gain", "home", "catch"):
                    self.assertIn(chapter[field], script, f"{key} {field}")
                self.assertIn(chapter["emphasis"], chapter["gain"])
            descriptions = set()
            for path, (_, _, description) in ROUTES.items():
                document = (dist / path.lstrip("/") / "index.html").read_text()
                self.assertIn(f'<meta name="description" content="{description}">', document)
                self.assertIn(f'<meta property="og:description" content="{description}">', document)
                self.assertNotIn(description, descriptions)
                descriptions.add(description)
            for key, phrase in (("speed", "competing explanations"),
                                ("scale", "business results"), ("reach", "competitive strategy")):
                self.assertIn(phrase, ROUTES[f"/{key}/"][2])

    def test_branch_build_is_non_indexable(self):
        with TemporaryDirectory() as folder:
            dist = Path(folder)
            render(dist, ROOT)
            self.assertFalse((dist / "sitemap.xml").exists())
            self.assertIn("Disallow: /", (dist / "robots.txt").read_text())
            self.assertIn("X-Robots-Tag: noindex", (dist / "_headers").read_text())
            self.assertFalse(json.loads((dist / "assets/rc03/release.json").read_text())["production"])
            for file in dist.rglob("*.html"):
                page = file.read_text()
                self.assertIn("noindex, nofollow", page)
                self.assertNotIn('rel="canonical"', page)
            script = (dist / "assets/rc03/site.js").read_text()
            for stale in ("function saveAsset", "data:application/zip", "function atlasFigure", "downloadable prototype",
                          "https://airesearchstrategy.com", "/tools/compare/#compare/", "function viewSkills"):
                self.assertNotIn(stale, script)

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
