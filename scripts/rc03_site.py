"""Publish the approved RC03 sources alongside the permanent public archive."""

import base64
import binascii
from hashlib import sha256
from html import escape
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET

from rc03_skills import synchronize_skills

DOMAIN = "https://airesearchstrategy.com"
SITEMAP_NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
ROUTES = {
    "/": ("home", "AI Research Strategy", "A field guide to UX and product research in the age of AI."),
    "/craft/": ("craft", "Craft", "Research methods and practices for investigating how AI changes work."),
    "/systems/": ("systems", "Systems", "The infrastructure, evidence and workflows research depends on."),
    "/influence/": ("influence", "Influence", "How research changes organizational decisions."),
    "/skills/": ("skills", "Research Skills Library", "Browse 76 research skill specifications and download 36 prototypes."),
    "/tools/": ("tools", "Research Tools Intelligence", "Browse 245 research tools by task, capability and evidence."),
    "/perspectives/": ("perspectives", "Perspectives", "Research investigations, worksheets and examples on Craft, Systems and Influence."),
    "/rdm/": ("rdm", "Research Data Management", "Organize objectives, evidence, interpretation and decisions as linked records."),
    "/rdm/example/": ("rdm/example", "Research Data Management Worked Example", "Explore an interactive fictional research workbook."),
    "/rdm/methods/": ("rdm/methods", "Research Data Management Methods", "Methods and skills for building reusable research records."),
    "/rdm/kit/": ("rdm/kit", "Research Data Management Starter Kit", "Workbook and dataset templates for organizing research."),
    "/rdm/build/": ("rdm/build", "From Workbook to Research System", "Build from a governed workbook to a reusable research system."),
}
IMAGE = re.compile(r"data:image/(webp|png|jpeg);base64,([A-Za-z0-9+/=]+)")
WORKBOOK = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
PREVIEW_MARKERS = ("Concept only · the live site is unchanged", "aria-label=\"Versions\"", "function viewStudy()",
                   "function rdmStudy()", "github.com/emiljalex/ai-research-skills", "data:application/zip;base64,")
# Kept in the adopted source to identify the exact approved standalone used for the source recovery.
APPROVED_PACKAGE_SHA256 = "c4648f70ab4062a4bb580b19e626e136a936c6a9a10bfcaf0154149ce45bce52"
APPROVED_SOURCE_SHA256 = "7d1b234c8f8b4f7113a162ac68cb7c64856895c508b3e6affdba0147e8e300f6"


def replace(source, old, new):
    if source.count(old) != 1:
        raise ValueError(f"RC03 source anchor is missing or repeated: {old[:100]}")
    return source.replace(old, new, 1)


def prepare_application(source):
    source = replace(source, """const route = () => show(location.hash.slice(1) || 'home');""",
                     """const route = () => show(location.hash.slice(1) || document.body.dataset.route || 'home');""")
    source = replace(source, "  const x = v === 'home' || v === 'study' ? v : 'pages';\n", "")
    source = re.sub(r"^  document\.querySelectorAll\('\.x-nav a'\).*\n", "", source, count=1, flags=re.M)
    source += "\n" + """document.querySelector('.site-skip').addEventListener('click', event => {
  event.preventDefault();
  document.getElementById('app').focus();
});""" + "\n"
    return source


def unpack_media(source, assets):
    def binary(encoded, suffix, name=None):
        try:
            payload = base64.b64decode(encoded, validate=True)
        except (ValueError, binascii.Error) as error:
            raise ValueError(f"Invalid RC03 {suffix} asset") from error
        if not payload:
            raise ValueError(f"Empty RC03 {suffix} asset")
        name = name or f"{sha256(payload).hexdigest()[:24]}.{suffix}"
        (assets / name).write_bytes(payload)
        return "/assets/rc03/" + name

    source = IMAGE.sub(lambda m: binary(m[2], m[1]), source)
    filled = re.compile(rf'^(const RDM_FILLED_WORKBOOK = ")data:{re.escape(WORKBOOK)};base64,([A-Za-z0-9+/=]+)(";)$',
                        re.M)
    source, count = filled.subn(lambda m: m[1] + binary(m[2], "xlsx", "worked-example.xlsx") + m[3], source)
    if count != 1:
        raise ValueError("RC03 filled workbook missing")
    template = re.compile(r'^const RDM_KIT = (.+);$', re.M)
    match = template.search(source)
    kit = json.loads(match[1])
    download = binary(kit.pop("xlsx"), "xlsx", "research-data-starter-kit.xlsx")
    source = source[:match.start()] + "const RDM_KIT = " + js(kit) + ";" + source[match.end():]
    return replace(source, f'const rdmXlsxHref = () => `data:{WORKBOOK};base64,${{RDM_KIT.xlsx}}`;',
                   f'const rdmXlsxHref = () => "{download}";')


def js(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).replace("</", "<" + chr(92) + "/")


def page(shell, path, route, title, description, production):
    head = (
        f'<title>{escape(title)}</title>\n'
        f'<meta name="description" content="{escape(description, quote=True)}">\n'
        f'<meta property="og:title" content="{escape(title, quote=True)}">\n'
        f'<meta property="og:description" content="{escape(description, quote=True)}">\n'
        '<meta property="og:type" content="website">\n'
        '<meta http-equiv="Content-Security-Policy" content="default-src &apos;self&apos;; '
        'img-src &apos;self&apos; data:; style-src &apos;self&apos; &apos;unsafe-inline&apos;; '
        'script-src &apos;self&apos; https://static.cloudflareinsights.com/beacon.min.js '
        'https://static.cloudflareinsights.com/beacon.min.js/; '
        'object-src &apos;none&apos;; base-uri &apos;none&apos;; '
        'form-action &apos;self&apos;">\n'
    )
    if production:
        head += f'<link rel="canonical" href="{DOMAIN}{path}">\n<meta property="og:url" content="{DOMAIN}{path}">'
    else:
        head += '<meta name="robots" content="noindex, nofollow">'
    shell = replace(shell, '<meta name="robots" content="noindex, nofollow">\n<title>AI Research Strategy</title>', head)
    shell = replace(shell, "<body>", f'<body data-route="{escape(route, quote=True)}">')
    shell = re.sub(r'<main id="app"><noscript>[\s\S]*?</noscript>',
                   '<a class="site-skip" href="#app">Skip to content</a>'
                   '<main id="app" tabindex="-1"><noscript>'
                   f'<div class="nojs"><h1>{escape(title)}</h1><p>{escape(description)}</p>'
                   '<p>Enable JavaScript for interactive views or visit the <a href="/about/">about page</a>.</p>'
                   '</div></noscript>', shell, count=1)
    shell = replace(shell, "<!-- RC03_CSS -->", '<link rel="stylesheet" href="/assets/rc03/site.css">')
    return replace(shell, "<!-- RC03_JS -->", '<script defer src="/assets/rc03/site.js"></script>')


def publish(folder, root, production):
    source = root / "site" / "rc03"
    shell = (source / "shell.html").read_text(encoding="utf-8")
    fragments = json.loads((source / "scripts.json").read_text(encoding="utf-8"))
    script = "".join((source / part).read_text(encoding="utf-8") for part in fragments)
    snapshot = root / "research-skills" / "catalog" / "website-integration.json"
    manifest_hash = sha256(snapshot.read_bytes()).hexdigest()
    assets = folder / "assets" / "rc03"
    assets.mkdir()
    script = synchronize_skills(script, snapshot, assets=assets)
    script = prepare_application(script)
    script = unpack_media(script, assets)
    if any(marker in shell + script for marker in PREVIEW_MARKERS):
        raise ValueError("Unexpected preview or archived package data in production")
    (assets / "site.js").write_text(script, encoding="utf-8")
    css = (source / "site.css").read_text(encoding="utf-8")
    css += (
        "\n.site-skip{position:fixed;top:.5rem;left:.5rem;z-index:100;padding:.65rem 1rem;"
        "background:#fff;color:#151515;transform:translateY(-180%)}"
        ".site-skip:focus{transform:none;outline:3px solid #1f5be0}\n"
    )
    (assets / "site.css").write_text(css, encoding="utf-8")
    for path, (route, title, description) in ROUTES.items():
        destination = folder / path.lstrip("/") / "index.html"
        destination.parent.mkdir(parents=True, exist_ok=True)
        document = page(shell, path, route, title, description, production)
        if any(marker in document for marker in PREVIEW_MARKERS):
            raise ValueError(f"Unexpected preview marker at {path}")
        destination.write_text(document, encoding="utf-8")

    if production:
        sitemap = folder / "sitemap.xml"
        tree = ET.parse(sitemap)
        urlset = tree.getroot()
        known = {element.text for element in urlset.iter(f"{{{SITEMAP_NS}}}loc")}
        for path in ROUTES:
            if DOMAIN + path not in known:
                node = ET.SubElement(urlset, f"{{{SITEMAP_NS}}}url")
                ET.SubElement(node, f"{{{SITEMAP_NS}}}loc").text = DOMAIN + path
        ET.register_namespace("", SITEMAP_NS)
        tree.write(sitemap, encoding="utf-8", xml_declaration=True)
    (assets / "release.json").write_text(json.dumps({
        "website": "RC03", "approved_source_sha256": APPROVED_SOURCE_SHA256,
        "approved_package_sha256": APPROVED_PACKAGE_SHA256,
        "skills_manifest_sha256": manifest_hash,
        "skills_release": json.loads(snapshot.read_text(encoding="utf-8"))["source_ref"],
        "production": production,
    }, indent=2) + "\n", encoding="utf-8")
    return len(set(ROUTES) - {"/", "/tools/", "/perspectives/"})
