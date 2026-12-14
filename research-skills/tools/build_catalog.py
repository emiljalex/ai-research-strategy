"""Regenerate the library registry, indexes and roadmap from clear sources."""

import json
from pathlib import Path
import re
import sys
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "catalog"
sys.path.insert(0, str(ROOT))

from research_skills import VERSION


SUPPLEMENTAL_EVIDENCE = {
    "R001": ["evals/results/archive-pilot-0.1.2.json"],
    "R059": ["evals/results/archive-pilot-0.1.2.json"],
    "R046": ["evals/results/operator-trials-0.1.2.json"],
    "R053": ["evals/results/grader-calibration-0.1.2.json"],
    "R006": ["evals/results/provisional-recheck-0.1.1.json"],
    "R010": ["evals/results/media-observations.json", "evals/results/archive-pilot-0.1.2.json"],
    "R016": ["evals/results/provisional-recheck-0.1.1.json"],
    "R017": ["evals/results/provisional-recheck-0.1.1.json"],
    "R019": ["evals/results/provisional-recheck-0.1.1.json"],
    "R020": ["evals/results/provisional-recheck-0.1.1.json"],
    "R058": ["evals/results/native-codex-activation.json", "evals/results/archive-pilot-0.1.2.json"],
    "R061": ["evals/results/native-codex-ambiguity.json", "evals/results/withdrawal-observed-0.1.1.json"],
    "R062": ["evals/results/withdrawal-observed-0.1.1.json"],
    "R069": ["evals/results/native-codex-activation.json", "evals/results/native-codex-ambiguity.json",
             "evals/results/provisional-recheck-0.1.1.json"],
    "R072": ["evals/results/withdrawal-observed-0.1.1.json", "evals/results/archive-pilot-0.1.2.json"],
    "R076": ["evals/results/native-codex-activation.json", "evals/results/migration-observed-0.1.1.json",
             "evals/results/review-assessment-0.1.2.json"],
}


def package_version(path):
    frontmatter = path.read_text(encoding="utf-8").split("---", 2)[1]
    match = re.search(r'^  version: "([0-9]+\.[0-9]+\.[0-9]+)"$', frontmatter, re.M)
    return match[1] if match else "0.1.0"


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def build():
    specifications = json.loads((CATALOG / "specifications.json").read_text())
    plan = json.loads((CATALOG / "release-plan.json").read_text())
    evaluation = ROOT / f"evals/results/acceptance-{VERSION}.json"
    if not evaluation.is_file():
        evaluation = ROOT / "evals/results/acceptance.json"
    results = json.loads(evaluation.read_text())["cases"] if evaluation.is_file() else []
    evaluation_link = evaluation.relative_to(ROOT).as_posix()
    advanced_path = ROOT / "evals/advanced/results/advanced-runtime-0.2.0.json"
    advanced = json.loads(advanced_path.read_text())["cases"] if advanced_path.is_file() else []
    native_path = ROOT / "evals/advanced/results/native-summary.json"
    native = json.loads(native_path.read_text())["results"] if native_path.is_file() else []
    expansion_path = ROOT / "evals/expansion/results/expansion-runtime-0.3.0.json"
    expansion = json.loads(expansion_path.read_text())["cases"] if expansion_path.is_file() else []
    expansion_native_path = ROOT / "evals/expansion/results/native-summary-0.3.0.json"
    expansion_native = json.loads(expansion_native_path.read_text())["results"] if expansion_native_path.is_file() else []
    audit_paths = {
        1: "docs/audit-foundation.md",
        2: "docs/audit-synthesis.md",
        3: "docs/audit-enterprise.md",
        4: "docs/audit-enterprise.md",
        5: "docs/report-0.3.0.md",
        6: "docs/report-0.3.0.md",
        7: "docs/report-0.3.0.md",
        8: "docs/report-0.3.0.md",
    }
    waves = {code: wave for wave, ids in enumerate(plan["waves"], 1) for code in ids}
    ids = {spec["id"] for spec in specifications}
    if len(ids) != 76 or len(waves) != 36 or not set(waves) <= ids:
        raise ValueError("expected 76 unique specifications and 36 wave IDs")
    expected = {code for wave in plan["waves"] for code in wave}
    if set(plan["dependencies"]) != expected or set(plan["routes"]) != expected:
        raise ValueError("missing or extra release-plan entry")
    for code, prereqs in plan["dependencies"].items():
        frontier, seen = list(prereqs), set()
        while frontier:
            dep = frontier.pop()
            if dep == code or dep not in expected:
                raise ValueError(f"cyclic or missing dependency for {code}")
            if dep not in seen:
                seen.add(dep)
                frontier.extend(plan["dependencies"][dep])
    registry = []
    index = ["# Skill index", "", "| ID | Skill | Wave | Maturity | Package |",
             "|---|---|---|---|---|"]
    backlog = ["# Roadmap for later skills", "",
               "Use this provisional order to prioritize after the supervised evaluation of Release 1.",
               "Handbook relationships identify useful inputs and review peers. They can be cyclic.", ""]
    stages = [
        ("Method design, governance and evaluation", [2, 3, 4, 7, 8, 9, 22, 26, 27, 57, 60, 63, 71, 74, 75]),
        ("Fieldwork and evidence analysis", [11, 12, 13, 14, 15, 18, 21, 23, 24, 25, 29, 31, 32, 73]),
        ("Enterprise design and AI interaction", [30, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44,
                                                 48, 49, 50, 51, 52, 54, 55, 56, 70]),
        ("Practice management and communication", [5, 64, 65, 66, 67, 68]),
    ]
    by_number = {}
    for spec in specifications:
        code, title = spec["id"], spec["title"]
        if not set(spec["related"]) <= ids:
            raise ValueError(f"invalid related ID in {code}")
        number = int(code[1:])
        normalized = unicodedata.normalize("NFKD", title.lower())
        slug = f"rs-{number:03d}-" + "-".join(re.findall(r"[a-z0-9]+", normalized))
        matches = list((ROOT / "skills").glob(f"rs-{number:03d}-*/SKILL.md"))
        if len(matches) > 1 or (matches and code not in waves):
            raise ValueError(f"unexpected package count for {code}")
        package = matches[0] if matches else None
        if package:
            slug = package.parent.name
        observed = [r for r in results if r["id"].startswith(code + "-")]
        implemented = package is not None
        status = "Prototyped" if implemented else "Specified"
        path = package.relative_to(ROOT).as_posix() if implemented else None
        deps = plan["dependencies"].get(code, [])
        if any(d not in waves or waves[d] > waves[code] for d in deps):
            raise ValueError(f"invalid implementation dependency for {code}")
        statuses = {kind: sum(r[kind] == value for r in observed)
                    for kind, value in (("deterministic", "pass"), ("review", "pending"))}
        item = {key: value for key, value in spec.items() if key != "acceptance_tests"}
        item.update(slug=slug, wave=waves.get(code), dependencies=deps,
                    implementation_version=package_version(package) if implemented else None, implementation=path,
                    environments=["local Python", "Codex project"] if implemented else [],
                    maturity=status, latest_evaluation={
                        "cases": len(observed), "deterministic_pass": statuses["deterministic"],
                        "deterministic_fail": sum(r["deterministic"] == "fail" for r in observed),
                        "review_pending": statuses["review"],
                        "report": evaluation_link if observed else None,
                        "supplemental_evidence": [record for record in SUPPLEMENTAL_EVIDENCE.get(code, [])
                                                  if (ROOT / record).is_file()],
                    }, outstanding_tests=["Method review", "Repeated host evaluation"] if implemented
                    else ["Implement and translate three handbook cases"],
                    known_issues=[f"See docs/report-{VERSION}.md and package method boundaries"] if implemented else [],
                    human_review="Researcher signs off on method, scope and consequential inferences."
                    if implemented else "Assign an owner before development.",
                    next_action="Run independent supervised pilot with named reviewers." if implemented
                    else "Define inputs, prerequisites and three evaluation cases from the specification.")
        if implemented:
            new = waves[code] >= 5
            skill_cases = [case for case in (expansion if new else advanced) if case["id"].startswith(code + "-")]
            projections = [case["runtime"] for case in skill_cases if case["runtime"] is not None]
            comparisons = [run for run in (expansion_native if new else native) if run["case_id"].startswith(code + "-")]
            item["advanced_evaluation"] = {
                "case_count": len(skill_cases), "held_out": sum(c["split"] == "held-out" for c in skill_cases),
                "deterministic_pass": sum(p["deterministic"] == "pass" for p in projections),
                "deterministic_fail": sum(p["deterministic"] == "fail" for p in projections),
                "method_only_task_count": len(skill_cases) - len(projections),
                "native_trials": len(comparisons),
                "runtime_report": (expansion_path if new else advanced_path).relative_to(ROOT).as_posix() if skill_cases else None,
                "native_report": (expansion_native_path if new else native_path).relative_to(ROOT).as_posix() if comparisons else None,
                "audit": audit_paths[waves[code]],
            }
        registry.append(item)
        by_number[number] = item
        link = f"[Open](../{path})" if path else "—"
        index.append(f"| {code} | [{title}](../{spec['specification']}) | {waves.get(code, 'Later')} | {status} | {link} |")
    covered = []
    for label, numbers in stages:
        backlog.extend(["## " + label, ""])
        for number in numbers:
            item = by_number[number]
            if item["id"] in waves:
                continue
            covered.append(number)
            related = ", ".join(item["related"])
            backlog.append(f"- [{item['id']} {item['title']}](../{item['specification']}). Related {related}.")
        backlog.append("")
    if len(covered) != 40 or set(covered) != {n for n in by_number if by_number[n]["id"] not in waves}:
        raise ValueError("roadmap does not cover exactly the remaining 40 skills")
    write_json(CATALOG / "skills.json", registry)
    write_json(CATALOG / "dependencies.json", {
        "execution_prerequisites": plan["dependencies"],
        "handbook_relationships": {s["id"]: s["related"] for s in specifications},
    })
    (CATALOG / "skill-index.md").write_text("\n".join(index) + "\n", encoding="utf-8")
    (CATALOG / "development-backlog.md").write_text("\n".join(backlog), encoding="utf-8")
    print(f"Registry contains {len(registry)} entries and {sum(bool(s['implementation']) for s in registry)} packages.")


if __name__ == "__main__":
    build()
