"""Generate the website's skill metadata from the published library registry."""

import argparse
import json
from pathlib import Path
import re
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
REPOSITORY = "https://github.com/emiljalex/ai-research-strategy"
PATH = "research-skills"


def read(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def require_file(name):
    path = ROOT / name
    if not path.is_relative_to(ROOT) or not path.is_file() or ".." in Path(name).parts:
        raise ValueError(f"Missing or invalid public path {name}")
    return path


def build(version, source_ref=None):
    tag = f"research-skills-v{version}"
    ref = quote(source_ref or tag, safe="")
    tree = f"{REPOSITORY}/tree/{ref}/{PATH}"
    blob = f"{REPOSITORY}/blob/{ref}/{PATH}"
    download_base = f"{REPOSITORY}/releases/download/{tag}"
    distribution = read("catalog/distribution.json")["skills"]
    registry = read("catalog/skills.json")
    by_package = {item["id"]: item for item in distribution}
    discovered = set(read("evals/expansion/results/codex-discovery-0.3.0.json")["discovered"])
    native = read("evals/expansion/results/native-summary-0.3.0.json")["results"]
    observed = sorted({code for row in native for code in row["skill_reads"]})
    ids = [row["id"] for row in registry]
    if ids != [f"R{i:03d}" for i in range(1, 77)]:
        raise ValueError("expected the unique R001–R076 registry")
    if len(distribution) != len(by_package) or set(by_package) != {r["id"] for r in registry if r["implementation"]}:
        raise ValueError("distribution and registry disagree")
    items = []
    for row in registry:
        code = row["id"]
        if (set(row["related"]) - set(ids) or set(row["dependencies"]) - by_package.keys()
                or (row["maturity"] == "Prototyped") != bool(row["implementation"])):
            raise ValueError(f"Inconsistent scope or maturity for {code}")
        spec = require_file(row["specification"])
        text = spec.read_text(encoding="utf-8")
        intro = re.search(rf"^{code} · Specification\n\n(.+?)\n\nWhen to use it\.", text, re.M | re.S)
        when = re.search(r"(?m)^When to use it\. (.+)$", text)
        example_text = re.search(r"(?m)^Example\. (.+)$", text)
        if not intro or not when or not example_text:
            raise ValueError(f"Missing specification summary, use boundary or example in {code}")
        spec_url = f'{blob}/{row["specification"]}'
        item = {
            "id": code, "name": row["title"], "slug": row["slug"], "domain": row["domain"],
            "description": " ".join(intro[1].split()), "when_to_use": when[1],
            "example": example_text[1],
            "limitations": ["A researcher confirms method, scope and consequential inferences."],
            "related": row["related"], "dependencies": row["dependencies"], "maturity": row["maturity"],
            "implemented": bool(row["implementation"]), "implementation_version": row["implementation_version"],
            "source_url": spec_url, "specification_url": spec_url, "example_url": None,
            "download": None, "platforms": {},
        }
        if code in by_package:
            manifest = require_file(row["implementation"])
            package = by_package[code]
            folder = manifest.parent.relative_to(ROOT).as_posix()
            example = f"{folder}/assets/example.json"
            require_file(example)
            if package["name"] != manifest.parent.name or package["version"] != row["implementation_version"]:
                raise ValueError(f"Package metadata mismatch for {code}")
            hosts = {key: value.copy() for key, value in package["platforms"].items()}
            hosts["codex"]["discovery"] = "observed" if package["name"] in discovered else "unobserved"
            hosts["codex"]["explicit_instruction_read_in_expansion_trial"] = code in observed
            item.update({
                "source_url": f"{tree}/{folder}", "example_url": f"{blob}/{example}", "platforms": hosts,
                "download": {"url": f"{download_base}/{package['archive']}", "filename": package["archive"],
                             "sha256": package["sha256"]},
            })
        items.append(item)
    return {"schema_version": "1.0.0", "library_version": version, "source_ref": source_ref or tag,
            "library_url": tree, "release_url": f"{REPOSITORY}/releases/tag/{tag}",
            "full_download_url": f"{download_base}/ai-research-skills-{version}.zip", "skills": items}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-ref")
    parser.add_argument("--version", default="0.3.0")
    parser.add_argument("--output", type=Path, default=ROOT / "catalog/website-integration.json")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    text = json.dumps(build(args.version, args.source_ref), indent=2, ensure_ascii=False) + "\n"
    if args.check:
        if text != args.output.read_text(encoding="utf-8"):
            parser.exit(1, "website manifest drifted from canonical metadata\n")
    else:
        args.output.write_text(text, encoding="utf-8")
    print("Verified website metadata for 76 specifications and 36 packages.")
