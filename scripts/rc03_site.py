"""Build the V8 guide and shared navigation alongside the permanent public archive."""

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
    "/": ("home", "AI Research Strategy · How is AI changing research?",
          "An independent field guide to how AI changes what research teams can investigate, the evidence they can connect and the decisions they can shape."),
    "/speed/": ("speed", "Speed", "Shorter research cycles give teams time to test competing explanations, follow unexpected leads and revisit priorities before a decision."),
    "/scale/": ("scale", "Scale", "Connect evidence across studies, products and markets. Check whether customer behavior, operational data and business results tell the same story."),
    "/reach/": ("reach", "Reach", "Explore how research can shape product direction, investment priorities and competitive strategy while keeping decisions tied to evidence."),
    "/speed/delegate/": ("speed/delegate", "Which parts of research can you safely hand to AI?", "Decide which research tasks AI can handle, where to check its work and which judgments a researcher needs to make."),
    "/speed/timing/": ("speed/timing", "Does your research arrive before the decision, or after it?", "Plan backward from the decision, its owner and its deadline. Identify what you can learn in time to change the choice."),
    "/scale/evidence/": ("scale/evidence", "Is AI making your evidence better, or only bigger?", "Test whether a larger body of evidence represents more people, independent observations or several records of the same event."),
    "/scale/findable/": ("scale/findable", "Can your organization find what it already knows?", "Find and assess evidence across studies, products and time. Test how well a research system preserves context and permissions."),
    "/reach/provenance/": ("reach/provenance", "Can you trace a claim back to what a customer actually said?", "Trace a recommendation back to customer evidence and see where a finding can lose its qualifications on the way to a decision."),
    "/reach/strategy/": ("reach/strategy", "Which of your strategic bets rests on the thinnest evidence?", "Identify the assumptions behind a strategic investment and check the evidence for each one before committing resources."),
    "/reach/impact/": ("reach/impact", "How would you know if research changed anything?", "Follow a research recommendation through a decision, an action and an outcome to see what changed and what remains uncertain."),
    "/ready/": ("ready", "Is your research data ready for AI?", "Check whether research records preserve the context, sources and permissions people and AI systems need to reuse evidence reliably."),
    "/craft/": ("craft", "Craft", "Research methods and practices for investigating how AI changes work."),
    "/systems/": ("systems", "Systems", "The infrastructure, evidence and workflows research depends on."),
    "/influence/": ("influence", "Influence", "How research changes organizational decisions."),
    "/skills/": ("skills", "Research Skills Library", "Browse 76 research skill specifications and download 36 skills."),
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
APPROVED_SOURCE_SHA256 = "e38759034f9a8e17e1a632938153bd298bc6a381bc213a7977218f4b1cbfd688"


def replace(source, old, new):
    if source.count(old) != 1:
        raise ValueError(f"RC03 source anchor is missing or repeated: {old[:100]}")
    return source.replace(old, new, 1)


def guide_data(source, script, root):
    guide = source / "guide"
    figures = json.loads((guide / "figures.json").read_text())
    ids = {f"R{i:03d}" for i in range(1, 77)}
    scenes = {key: value for key, value in figures.items() if re.fullmatch(r"R\d+", key)}
    if scenes.keys() != ids or len(set(scenes.values())) != 76 or not all(
            "skill-fig" in scene and "<svg" in scene for scene in scenes.values()):
        raise ValueError("Expected 76 distinct illustrated skills")
    selected = json.loads((guide / "tools.json").read_text())
    tools = json.loads(re.search(r"^const TD = (.+);$", script, re.M)[1])
    products = {row[0] for row in tools["p"]}
    if (len(selected) != len(set(selected)) or len(selected) != 67 or not set(selected) <= products
            or len(products) != 245 or products != {p.stem for p in (root / "content/atlas/products").glob("*.json")}):
        raise ValueError("Guide tools must resolve to the complete public catalogue")
    workflows = json.loads(re.search(r"^const WORKFLOWS = (.+);$", script, re.M)[1])
    tasks = {row[0] for row in tools["tasks"]}
    steps = [step for workflow in workflows for step in workflow["s"]]
    if len(workflows) != 7 or len(steps) != 23 or any(len(s) != 6 or s[1] not in tasks for s in steps):
        raise ValueError("Missing workflow task or handoff")
    return f"const FIG = {js(figures)};\nconst FEATURED_TOOLS = {js(selected)};\n"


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
    shell = replace(shell, "<!-- CONTENT -->",
                    f'<noscript><div class="nojs"><h1>{escape(title)}</h1><p>{escape(description)}</p>'
                    '<p>Enable JavaScript for interactive views or visit the <a href="/about/">about page</a>.</p>'
                    '</div></noscript>')
    return shell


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
    script = replace(script, '"use strict";\n', '"use strict";\n' + guide_data(source, script, root))
    script = unpack_media(script, assets)
    if any(marker in shell + script for marker in PREVIEW_MARKERS):
        raise ValueError("Unexpected preview or archived package data in production")
    (assets / "site.js").write_text(script, encoding="utf-8")
    guide = source / "guide"
    css = (guide / "guide.css").read_text(encoding="utf-8")
    css += (guide / "home.css").read_text(encoding="utf-8")
    # RC03 components retain their layout rules within their own regions.
    scoped = (source / "site.css").read_text(encoding="utf-8").replace(":root {", ":scope {")
    css += "\n@scope (.retained, #tray, #hc, #search) to (.sk-art, .directory-entry) {\n" + scoped + "\n}\n"
    css += (guide / "integration.css").read_text(encoding="utf-8")
    (assets / "site.css").write_text(css, encoding="utf-8")
    # Pages caches these stable paths in browsers. Give each new payload its
    # own cache key, including on permanent pages that share the navigation.
    def asset_url(name):
        digest = sha256((assets / name).read_bytes()).hexdigest()
        return f"/assets/rc03/{name}?v={digest[:16]}"

    stylesheet = f'<link rel="stylesheet" href="{asset_url("site.css")}">'
    application = f'<script defer src="{asset_url("site.js")}"></script>'
    shell = replace(shell, "<!-- RC03_CSS -->", stylesheet)
    shell = replace(shell, "<!-- RC03_JS -->", application)
    # Reuse the same header, layers, CSP and navigation for permanent documents.
    # Keep the publisher's main landmark, IDs, metadata and page-specific scripts.
    template = page(shell, "/", "permanent", "", "", production)
    header = template.split('<body data-route="permanent">')[1].split("<main ")[0].replace('href="#app"', 'href="#main"')
    tail = template.split("</main>", 1)[1].split("</body>")[0]
    csp = re.search(r'<meta http-equiv="Content-Security-Policy"[^>]+>', template)[0]
    for file in folder.rglob("*.html"):
        route = "/" + file.relative_to(folder).as_posix().removesuffix("index.html")
        if route in ROUTES:
            continue
        doc = file.read_text(encoding="utf-8")
        head, body = doc.split("<body>", 1)
        main = body[body.index('<main id="main"'):body.index("</main>") + 7]
        head = replace(head, '<meta charset="utf-8">', '<meta charset="utf-8">' + csp)
        head = head.replace("</head>", stylesheet + "</head>")
        file.write_text(head + '<body data-route="permanent">' + header + main + tail + '</body></html>', encoding="utf-8")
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
        "website": "V8", "editorial_revision": "2026-12-17",
        "interface_revision": "v8.1",
        "homepage_revision": "V4",
        "homepage_source_sha256": "05dfec881e19e389089cd59e71920b9f9aea7a4a643c0287d5d0c7b518626b2a",
        "approved_source_sha256": APPROVED_SOURCE_SHA256,
        "release_manifest_sha256": "5b13dd7944779c14087e4d973eeddad56529f4e2ac5d2dfbf2fa04df9c059a70",
        "skills_manifest_sha256": manifest_hash,
        "skills_release": json.loads(snapshot.read_text(encoding="utf-8"))["source_ref"],
        "production": production,
    }, indent=2) + "\n", encoding="utf-8")
    return len(set(ROUTES) - {"/", "/tools/", "/perspectives/"})
