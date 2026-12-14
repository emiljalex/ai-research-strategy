"""Join the approved RC03 skill views to the published Skills Library manifest."""

import hashlib
import json
import re


_REPOSITORY = "https://github.com/emiljalex/ai-research-strategy"
_SKILL_IDS = {f"R{number:03d}" for number in range(1, 77)}
_PLATFORMS = {"claude", "claude_code", "chatgpt", "codex"}


def _swap(source, original, replacement):
    if source.count(original) != 1:
        raise ValueError(f"RC03 source changed near {original[:90]!r}")
    return source.replace(original, replacement, 1)


def _constant(source, name):
    matches = re.findall(rf"^const {name} = ([^\r\n]+);$", source, re.MULTILINE)
    if len(matches) != 1:
        raise ValueError(f"Expected one RC03 {name} declaration")
    return matches[0]


def _js_json(data):
    return json.dumps(data, ensure_ascii=True, separators=(",", ":")).replace("<", r"\u003c")


def _load_manifest(path):
    content = path.read_bytes()
    manifest = json.loads(content)
    version = manifest["library_version"]
    if manifest["schema_version"] != "1.0.0" or not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError("Unsupported Skills Library manifest version")
    tag = f"research-skills-v{version}"
    tree = f"{_REPOSITORY}/tree/{tag}/research-skills"
    blob = f"{_REPOSITORY}/blob/{tag}/research-skills"
    release = f"{_REPOSITORY}/releases/tag/{tag}"
    download_base = f"{_REPOSITORY}/releases/download/{tag}"
    if (manifest["source_ref"], manifest["library_url"], manifest["release_url"]) != (tag, tree, release):
        raise ValueError("Skills Library manifest points outside the pinned release")

    rows = manifest["skills"]
    entries = {row["id"]: row for row in rows}
    if len(rows) != len(entries) or entries.keys() != _SKILL_IDS:
        raise ValueError("Skills Library must contain every ID from R001 through R076 exactly once")
    distribution = json.loads(path.with_name("distribution.json").read_bytes())["skills"]
    archives = {row["id"]: row for row in distribution}
    if len(distribution) != len(archives):
        raise ValueError("Duplicate package ID in distribution metadata")

    packages = {}
    for key, row in entries.items():
        specification = f"{blob}/specifications/individual/{key}.md"
        if row["specification_url"] != specification or not set(row["related"]) <= entries.keys():
            raise ValueError(f"Invalid published specification or relationships for {key}")
        if not isinstance(row["implemented"], bool):
            raise ValueError(f"Implementation availability must be a boolean for {key}")
        if not row["implemented"]:
            if (row["maturity"] != "Specified" or row["source_url"] != specification
                    or row["download"] is not None or row["example_url"] is not None
                    or row["implementation_version"] is not None or row["platforms"]):
                raise ValueError(f"Unimplemented skill has an invalid package record for {key}")
            continue

        slug = row["slug"]
        package_version = row["implementation_version"]
        package = row["download"]
        if (not re.fullmatch(rf"rs-{key[1:]}-[a-z0-9]+(?:-[a-z0-9]+)*", slug)
                or not re.fullmatch(r"\d+\.\d+\.\d+", package_version)):
            raise ValueError(f"Invalid package name or version for {key}")
        filename = f"{slug}-{package_version}.zip"
        archived = archives.get(key, {})
        if (row["maturity"] != "Prototyped" or row["source_url"] != f"{tree}/skills/{slug}"
                or row["example_url"] != f"{blob}/skills/{slug}/assets/example.json"
                or package["filename"] != filename or package["url"] != f"{download_base}/{filename}"
                or not re.fullmatch(r"[0-9a-f]{64}", package["sha256"])
                or archived.get("sha256") != package["sha256"] or archived.get("archive") != filename
                or archived.get("version") != package_version or archived.get("name") != slug
                or archived.get("dependencies") != row["dependencies"]
                or set(row["platforms"]) != _PLATFORMS):
            raise ValueError(f"Package, integrity, or platform information disagrees for {key}")
        packages[key] = {
            "name": slug, "v": package_version, "deps": row["dependencies"], "download": package,
            "source": row["source_url"], "example": row["example_url"], "platforms": row["platforms"],
        }

    if packages.keys() != archives.keys() or any(
            not set(row["dependencies"]) <= packages.keys() for row in entries.values()):
        raise ValueError("Skills Library package inventory or dependencies disagree")
    if version == "0.3.0" and len(packages) != 36:
        raise ValueError("Skills Library 0.3.0 must contain 36 Prototyped and 40 Specified skills")
    return manifest, entries, packages, hashlib.sha256(content).hexdigest()


def synchronize_skills(javascript, manifest_path):
    """Use the local, versioned publication artifacts with the original RC03 views."""
    manifest, entries, packages, digest = _load_manifest(manifest_path)
    domain_data = json.loads(_constant(javascript, "ATLAS_DOMAINS"))
    row_data = _constant(javascript, "ATLAS_SKILLS")
    approved_rows = json.loads(row_data)
    if ({row[0] for row in approved_rows} != entries.keys() or len(approved_rows) != len(entries)
            or len(domain_data) != len(set(domain_data))
            or set(domain_data) != {row["domain"] for row in entries.values()}):
        raise ValueError("RC03 artwork IDs or domains do not match the Skills Library")
    rows = []
    for key, _, _, _, summary, inputs, outputs, _, _ in approved_rows:
        record = entries[key]
        rows.append([
            key, record["name"], domain_data.index(record["domain"]), record["maturity"],
            summary, inputs, outputs, record["example"], record["related"],
        ])

    data = {
        "version": manifest["library_version"], "sourceRef": manifest["source_ref"], "digest": digest,
        "libraryUrl": manifest["library_url"], "releaseUrl": manifest["release_url"],
        "evaluationUrl": (f"{_REPOSITORY}/blob/{manifest['source_ref']}/research-skills/"
                          f"docs/report-{manifest['library_version']}.md"),
        "skills": packages,
        "when": {key: row["when_to_use"] for key, row in entries.items()},
        "details": {key: {"description": row["description"], "specification": row["specification_url"],
                          "limitations": row["limitations"]} for key, row in entries.items()},
    }
    before = _constant(javascript, "LIB")
    javascript = _swap(javascript, f"const LIB = {before};", f"const LIB = {_js_json(data)};")
    javascript = _swap(javascript, f"const ATLAS_SKILLS = {row_data};", f"const ATLAS_SKILLS = {_js_json(rows)};")

    updates = (
        (r"const REPO = 'https://github.com/emiljalex/ai-research-strategy';", ""),
        ("const SKILL_RELEASE = 'research-skills-v0.3.0';", ""),
        (f"const GH = '{_REPOSITORY}/tree/research-skills-v0.3.0/research-skills';", "const GH = LIB.libraryUrl;"),
        (f"const GH_RELEASE = '{_REPOSITORY}/releases/tag/research-skills-v0.3.0';", "const GH_RELEASE = LIB.releaseUrl;"),
        (f"const GH_DOWNLOAD = '{_REPOSITORY}/releases/download/research-skills-v0.3.0';", ""),
        (">Release 0.3.0</a>", ">Release ${LIB.version}</a>"),
        ("const s = skill(id), l = lensOf(s);\n    const inWf", "const s = skill(id), l = lensOf(s), detail = LIB.details[id];\n    const inWf"),
        ('<p class="dr-lede">${esc(s[4])}</p></div>', '<p class="dr-lede">${esc(detail.description)}</p></div>'),
        ("const ghSkill = id => PKG(id) ? `${GH}/skills/${PKG(id).name}` : `${REPO}/blob/${SKILL_RELEASE}/research-skills/specifications/individual/${id}.md`;",
         "const ghSkill = id => PKG(id)?.source ?? LIB.details[id].specification;"),
        ("ok: p => p.ok.claude_code && p.ok.claude", "key: 'claude'"),
        ("ok: p => p.ok.chatgpt", "key: 'chatgpt'"),
        ("ok: p => p.ok.codex", "key: 'codex'"),
        ("const ok = h.ok(p);",
         "const host = p.platforms[h.key], ok = host.discovery === 'observed';\n"
         "    const code = h.key === 'claude' && p.platforms.claude_code.host_installation === 'local_links_verified';\n"
         "    const observed = h.key === 'codex' && host.explicit_instruction_read_in_expansion_trial;"),
        ("${ok ? 'Recognition recorded' : 'Not confirmed'}", "${ok ? 'Discovery observed' : 'Hosted execution unverified'}"),
        ('      <a class="uw-dl" href="${p.data}" download="${p.zip}">${ICON_DL} Download prototype ZIP</a>',
         "      ${code ? '<p class=\"uw-l\">Claude Code project links were verified locally. Runtime validation is pending.</p>' : ''}\n"
         "      ${observed ? '<p class=\"uw-l\">An explicit skill instruction read was observed in a synthetic Codex trial. This does not establish companion execution.</p>' : ''}\n"
         '      <a class="uw-dl" href="${p.download.url}">${ICON_DL} Download prototype ZIP</a>'),
        (" · ${p.kb} KB. The skill's instructions", ". The package contains the skill's instructions"),
        ('<a class="tlink" href="${GH_DOWNLOAD}/${p.zip}" target="_blank" rel="noopener">Published ZIP ${arrow}</a>',
         '<a class="tlink" href="${p.download.url}">Published ZIP ${arrow}</a>\n'
         '        <a class="tlink" href="${LIB.details[id].specification}">Specification ${arrow}</a>\n'
         '        <a class="tlink" href="${p.example}">Runnable example ${arrow}</a>\n'
         '        <a class="tlink" href="${LIB.evaluationUrl}">Evaluation and limitations ${arrow}</a>'),
        ("ATLAS_SKILLS.forEach(s => { s[3] = LIB.skills[s[0]] ? 'Prototyped' : 'Specified'; });", ""),
    )
    for original, replacement in updates:
        javascript = _swap(javascript, original, replacement)

    # This copy belongs to the optional exploration view. The production
    # builder can omit the view before or after assembling the skill panels.
    javascript = javascript.replace("read without changes by sync-library.mjs and embedded byte for byte",
                                    "linked from the published Skills Library release")
    if "data:application/zip;base64" in javascript or "github.com/emiljalex/ai-research-skills" in javascript:
        raise ValueError("Stale embedded Skills Library assets or links remain in RC03")
    return javascript
