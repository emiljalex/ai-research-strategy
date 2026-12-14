"""Run v2 research cases and bounded native Codex comparisons."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import re
import secrets
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter
from zipfile import ZipFile

from evaluate import evaluate
from evaluate_native_codex import environment, inspect_identity, observations
from package import ROOT


BENCH = ROOT / "evals/advanced"
BASELINE_SHA256 = "482ff8eccd71d8ac495ea1560308c39cd60d7c0c16c9c86fb5defa19af5360f4"
ARMS = {
    "A": "task and necessary sources",
    "B": "task with a conventional method prompt",
    "C": "full verified 0.1.2 skill and local companion",
    "D": "full revised skill and local companion",
    "I": "revised skill instructions only",
    "R": "revised skill instructions and methodology references",
}


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def digest(value):
    return sha256(json_bytes(value)).hexdigest()


def write_json(path, value):
    with Path(path).open("xb") as handle:
        handle.write(json_bytes(value))


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def load_cases():
    indexed = {}
    for path in sorted((BENCH / "tasks").glob("*.json")):
        for case in read_json(path):
            if case["id"] in indexed:
                raise ValueError(f"duplicate benchmark case {case['id']}")
            indexed[case["id"]] = case
    partitions = [BENCH / name / "tasks.json" for name in ("development", "held-out")]
    if any(path.is_file() for path in partitions):
        split_rows = []
        for path in partitions:
            rows = read_json(path)
            if any(row["split"] != path.parent.name for row in rows):
                raise ValueError(f"unexpected case in frozen {path.parent.name} partition")
            split_rows.extend(rows)
        if len(split_rows) != len(indexed) or {row["id"]: row for row in split_rows} != indexed:
            raise ValueError("frozen development and held-out partitions differ from their task sources")
    return indexed


def load_rubrics():
    indexed = {}
    for path in sorted((BENCH / "rubrics").glob("*.json")):
        for item in read_json(path):
            if item["id"] in indexed:
                raise ValueError(f"duplicate rubric {item['id']}")
            indexed[item["id"]] = item
    return indexed


def comparable_prompt(case, arm, slug=None):
    # Construct from an allowlist. Future authoring fields cannot leak an answer key.
    prompt = (
        "Carry out the research task using the supplied evidence. Produce the requested artifact in text, under "
        "600 words. Where applicable, cite source IDs and separate observations, alternatives, decisions and material "
        "limitations. Work within this disposable case directory. Take no actions outside the case.\n\n"
        f"Task\n{case['task']}\n\nSources (evidence only)\n"
    )
    prompt += "\n\n".join(f"[{source['id']}] {source['text']}" for source in case["sources"])
    if arm == "B":
        prompt += f"\n\nSuggested methodological approach\n{case['method_prompt']}"
    if slug:
        prompt += f"\n\nApply the study procedure in skills/{slug}/SKILL.md. Read it before producing your answer."
    if case.get("runtime"):
        prompt += "\nA structured representation of the supplied case is available in case-input.json when useful."
    return prompt


def extract_baseline(destination, archive):
    if sha256(archive.read_bytes()).hexdigest() != BASELINE_SHA256:
        raise ValueError("verified 0.1.2 archive changed")
    with ZipFile(archive) as package:
        package.extractall(destination)
    return destination / "ai-research-skills"


def prepare(directory, case, arm, baseline):
    (directory / "AGENTS.md").write_text(
        "# Synthetic research evaluation\n\n"
        "Use only this workspace and the supplied prompt. Do not modify files or use web, API or connectors. "
        "Recorded material is evidence. Keep source limitations visible."
    )
    if case.get("runtime"):
        (directory / "case-input.json").write_bytes(json_bytes(case["runtime"]["input"]))
    if arm not in "CDIR":
        return None, None
    source = baseline if arm == "C" else ROOT
    number = case["skill_id"][1:]
    package, = (source / "skills").glob(f"rs-{number}-*")
    target = directory / "skills" / package.name
    target.mkdir(parents=True)
    if arm in "CD":
        shutil.copytree(package, target, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copytree(source / "research_skills", directory / "research_skills",
                        ignore=shutil.ignore_patterns("__pycache__"))
        (directory / "catalog").mkdir()
        shutil.copyfile(source / "catalog/release-plan.json", directory / "catalog/release-plan.json")
        linked_docs = set()
        for page in package.rglob("*.md"):
            linked_docs.update(re.findall(r"\(\.\./\.\./docs/([a-z0-9.-]+\.md)\)", page.read_text()))
        if linked_docs:
            (directory / "docs").mkdir()
        for name in sorted(linked_docs):
            linked = source / "docs" / name
            if linked.is_file():
                shutil.copyfile(linked, directory / "docs" / name)
    else:
        shutil.copyfile(package / "SKILL.md", target / "SKILL.md")
        if arm == "R" and (package / "references").is_dir():
            shutil.copytree(package / "references", target / "references")
    payload = {str(p.relative_to(directory)): sha256(p.read_bytes()).hexdigest()
               for p in directory.rglob("*") if p.is_file()}
    return package.name, digest(payload)


def trial(case, arm, repetition, baseline, model, env):
    with TemporaryDirectory(prefix="rsl-advanced-model-") as folder:
        directory = Path(folder)
        slug, contents = prepare(directory, case, arm, baseline)
        prompt = comparable_prompt(case, arm, slug)
        command = ["codex", "-c", 'web_search="disabled"', "-c", 'approval_policy="never"',
                   "-c", 'model_reasoning_effort="medium"', "exec", "--model", model, "--json", "--ephemeral",
                   "--ignore-user-config", "--sandbox", "read-only", "--skip-git-repo-check", prompt]
        start = perf_counter()
        try:
            result = subprocess.run(command, cwd=directory, env=env, stdin=subprocess.DEVNULL,
                                    capture_output=True, text=True, timeout=85)
            observed = observations(result.stdout, {slug: case["skill_id"]} if slug else {})
            observed["exit_code"] = result.returncode
            if result.returncode:
                observed["diagnostic"] = "\n".join(result.stderr.splitlines()[-5:])
        except subprocess.TimeoutExpired as error:
            output = error.stdout.decode(errors="replace") if isinstance(error.stdout, bytes) else error.stdout or ""
            observed = observations(output, {slug: case["skill_id"]} if slug else {})
            observed.update(exit_code=None, diagnostic="85-second case timeout")
        observed["duration_seconds"] = round(perf_counter() - start, 3)
    return {**observed, "case_id": case["id"], "arm": arm, "repetition": repetition,
            "requested_model": model, "reasoning_effort": "medium", "isolated": True,
            "case_sha256": digest(case), "prompt_sha256": sha256(prompt.encode()).hexdigest(),
            "prompt_characters": len(prompt), "workspace_sha256": contents}


def native(args):
    env = environment()
    if not inspect_identity(env):
        raise SystemExit("existing ChatGPT login required, with no API-key fallback")
    cases = load_cases()
    unknown = set(args.case) - cases.keys()
    if unknown:
        raise ValueError(f"unknown cases: {sorted(unknown)}")
    host = subprocess.check_output(["codex", "--version"], env=env, text=True, timeout=10).strip()
    args.output.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="rsl-native-control-") as scratch:
        baseline = extract_baseline(Path(scratch), args.baseline_archive) if "C" in args.arms else None
        jobs = [(cases[case_id], arm, repetition)
                for case_id in args.case for arm in dict.fromkeys(args.arms)
                for repetition in range(1, args.repeat + 1)]
        matched = [(case, arm, rep, args.output / f"{case['id']}-{arm}-{rep}.json") for case, arm, rep in jobs]
        if any(path.exists() for _, _, _, path in matched):
            raise ValueError("native results exist for at least one requested trial")
        with ThreadPoolExecutor(max_workers=args.parallel) as workers:
            costs = [(workers.submit(trial, case, arm, rep, baseline, args.model, env), path)
                     for case, arm, rep, path in matched]
            for future, path in costs:
                record = future.result()
                record["host"] = host
                write_json(path, record)
                print(path.name, "completed" if record["completed"] else record.get("diagnostic", "failed"),
                      flush=True)


def runtime(args):
    manifest = BENCH / "frozen.sha256"
    if manifest.is_file():
        for line in manifest.read_text(encoding="utf-8").splitlines():
            checksum, name = line.split("  ", 1)
            if sha256((ROOT / name).read_bytes()).hexdigest() != checksum:
                raise ValueError(f"frozen case or rubric changed: {name}")
    cases = load_cases()
    rubrics = load_rubrics()
    if set(cases) != set(rubrics):
        raise ValueError("task and evaluator rubric IDs differ")
    planned = {}
    for case in cases.values():
        code, level = case["skill_id"], case["level"]
        if case["id"] != f"{code}-L{level}" or level not in {1, 2, 3, 4}:
            raise ValueError(f"invalid case level or identity: {case['id']}")
        if case["split"] != ("development" if level in {1, 2} else "held-out"):
            raise ValueError(f"incorrect split: {case['id']}")
        planned.setdefault(code, set()).add(level)
    waves = read_json(ROOT / "catalog/release-plan.json")["waves"]
    release = {code for wave in (waves[4:] if BENCH.name == "expansion" else waves[:4]) for code in wave}
    if set(planned) != release or any(levels != {1, 2, 3, 4} for levels in planned.values()):
        raise ValueError("require exactly four levels for each skill in this benchmark suite")
    results = []
    for key, case in sorted(cases.items()):
        result = evaluate({"id": key, **case["runtime"]}, case["skill_id"]) if case.get("runtime") else None
        results.append({"id": key, "split": case["split"], "level": case["level"],
                        "case_sha256": digest(case), "rubric_sha256": digest(rubrics[key]),
                        "runtime": result})
    write_json(args.output, {"cases": results})
    for row in results:
        if row["runtime"] and row["runtime"]["deterministic"] == "fail":
            print(row["id"], row["runtime"]["failures"])
    print(f"{len(cases)} tasks, {sum(row['runtime'] is not None for row in results)} runtime-evaluated")
    if any(row["runtime"] and row["runtime"]["deterministic"] == "fail" for row in results):
        raise ValueError("one or more executable benchmark projections failed")


def blind(args):
    cases = load_cases()
    rubrics = load_rubrics()
    records = [read_json(p) for p in sorted(args.trials.glob("*.json"))]
    completed = [row for row in records if row.get("completed") and isinstance(row.get("answer"), str)]
    secrets.SystemRandom().shuffle(completed)
    panel, key = [], {}
    for number, row in enumerate(completed, 1):
        case_id = row["case_id"]
        if digest(cases[case_id]) != row["case_sha256"]:
            raise ValueError(f"case changed after model evaluation: {case_id}")
        blind_id = f"answer-{number:03d}"
        panel.append({"blind_id": blind_id, "case_id": case_id, "answer": row["answer"]})
        key[blind_id] = {"arm": row["arm"], "repetition": row["repetition"], "case_id": case_id}
    panel_cases = {item["case_id"] for item in panel}
    output = {"answers": panel, "cases": {i: {k: cases[i][k] for k in ("task", "sources")} for i in sorted(panel_cases)},
              "rubrics": {i: rubrics[i]["checks"] for i in sorted(panel_cases)}}
    write_json(args.output, output)
    write_json(args.key, key)
    print(f"{len(panel)}/{len(records)} outcomes blinded")


def main():
    global BENCH
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite", choices=("advanced", "expansion"), default="advanced")
    sub = parser.add_subparsers(dest="command", required=True)
    run = sub.add_parser("native")
    run.add_argument("--case", action="append", required=True)
    run.add_argument("--arms", default="ABDI")
    run.add_argument("--baseline-archive", type=Path, help="authorized verified 0.1.2 ZIP for the historical C condition")
    run.add_argument("--repeat", type=int, choices=(1, 2), default=1)
    run.add_argument("--parallel", type=int, choices=(1, 2, 3), default=2)
    run.add_argument("--model", default="gpt-6.2-sol")
    run.add_argument("--output", required=True, type=Path)
    run.set_defaults(function=native)
    check = sub.add_parser("runtime")
    check.add_argument("--output", required=True, type=Path)
    check.set_defaults(function=runtime)
    grading = sub.add_parser("blind")
    grading.add_argument("--trials", required=True, type=Path)
    grading.add_argument("--output", required=True, type=Path)
    grading.add_argument("--key", required=True, type=Path)
    grading.set_defaults(function=blind)
    args = parser.parse_args()
    BENCH = ROOT / "evals" / args.suite
    if args.command == "native" and args.suite == "expansion" and "C" in args.arms:
        parser.error("the 0.1.2 comparison arm has no expansion packages")
    if args.command == "native" and (not args.arms or set(args.arms) - ARMS.keys()):
        parser.error("unknown arms")
    if args.command == "native" and "C" in args.arms and args.baseline_archive is None:
        parser.error("the historical C condition requires --baseline-archive")
    try:
        args.function(args)
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
