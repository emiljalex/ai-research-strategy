"""Execute saved handbook and held-out cases without a model or external API."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import platform
import sys
from time import perf_counter_ns

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from research_skills import VERSION
from research_skills.evidence import validate_bundle
from research_skills.registry import plan, read_json, route, skill


def same(left, right):
    """JSON booleans are distinct from numbers."""
    if isinstance(left, list) and isinstance(right, list):
        return len(left) == len(right) and all(same(a, b) for a, b in zip(left, right))
    if isinstance(left, dict) and isinstance(right, dict):
        return left.keys() == right.keys() and all(same(left[key], right[key]) for key in left)
    if type(left) in (int, float) and type(right) in (int, float):
        return left == right
    return type(left) is type(right) and left == right


def evaluate(case, skill_id=None):
    assertions = case.get("assertions", [])
    expected_error = case.get("error_contains")
    review = case.get("review")
    start = perf_counter_ns()
    record = {"id": case["id"], "skill_id": skill_id, "description": case.get("description"),
              "review": "pending" if review else "not-scored", "review_question": review}
    if not (assertions or expected_error) and "input" not in case:
        if not review:
            raise ValueError(f"{case['id']} lacks an assertion or review question")
        return {**record, "deterministic": "review-only"}
    if not (assertions or expected_error or review):
        raise ValueError(f"{case['id']} lacks an evaluation criterion")
    failures = []
    output = None
    try:
        operation = case.get("operation")
        if operation == "route":
            output = route(case["input"])
        elif operation == "validate":
            output = validate_bundle(case["input"], purpose=case.get("purpose"),
                                     principal=case.get("principal"))
        else:
            output = skill(skill_id or case["skill"])(case["input"])
        if expected_error:
            failures.append(f"Expected ValueError containing {expected_error!r}")
        for assertion in assertions:
            actual = output
            try:
                for key in assertion["path"]:
                    actual = actual[key]
                if "equals" in assertion:
                    passed = same(actual, assertion["equals"])
                elif "contains" in assertion:
                    expected = assertion["contains"]
                    passed = any(same(item, expected) for item in actual) if isinstance(actual, list) else expected in actual
                else:
                    raise ValueError("unsupported assertion")
                if not passed:
                    failures.append({"assertion": assertion, "actual": actual})
            except (KeyError, IndexError, TypeError) as error:
                failures.append({"assertion": assertion, "error": str(error)})
    except ValueError as error:
        if not isinstance(expected_error, str) or expected_error not in str(error):
            failures.append(f"ValueError: {error}")
    except Exception as error:
        failures.append(f"{type(error).__name__}: {error}")
    status = "fail" if failures else "pass" if assertions or expected_error else "review-only"
    return {**record, "deterministic": status, "failures": failures, "observed": output,
            "duration_ns": perf_counter_ns() - start}


def run_suite(suite):
    if suite == "held-out":
        references = (ROOT / "evals/held-out/frozen.sha256").read_text().splitlines()
        cases = []
        for line in references:
            digest, relative = line.split()
            path = ROOT / relative
            if sha256(path.read_bytes()).hexdigest() != digest:
                raise ValueError(f"held-out fixture changed since freeze: {relative}")
            cases.extend(read_json(path))
        identities = {case["id"] for case in cases}
        superseded = {case["supersedes"] for case in cases if "supersedes" in case}
        if len(identities) != len(cases) or not superseded <= identities:
            raise ValueError("invalid held-out case identity or supersession")
        return [evaluate(case) for case in cases if case["id"] not in superseded]
    specs = {row["id"]: row["acceptance_tests"] for row in read_json(ROOT / "catalog/specifications.json")}
    scope = {code for wave in plan()["waves"] for code in wave}
    expected = {f"{code}-{index:02d}" for code in scope for index in range(1, 4)}
    cases = {}
    for source in sorted((ROOT / "evals/fixtures").glob("wave*.json")):
        for case in read_json(source):
            if case["id"] in cases:
                raise ValueError(f"duplicate acceptance case {case['id']}")
            cases[case["id"]] = case
    if expected != cases.keys():
        raise ValueError(f"case mapping incomplete, missing={sorted(expected - cases.keys())}; "
                         f"extra={sorted(cases.keys() - expected)}")
    results = []
    for case_id in sorted(cases):
        skill_id, index = case_id.split("-")
        result = evaluate(cases[case_id], skill_id)
        result["handbook_criterion"] = specs[skill_id][int(index) - 1]
        results.append(result)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("suite", choices=("acceptance", "held-out"))
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    cases = run_suite(args.suite)
    report = {"suite": args.suite, "implementation_version": VERSION, "host": platform.system(),
              "python": platform.python_version(), "model": None, "cases": cases}
    if args.output:
        with args.output.open("w", encoding="utf-8") as handle:
            json.dump(report, handle, ensure_ascii=False, indent=2, allow_nan=False)
            handle.write("\n")
    counts = {status: sum(row["deterministic"] == status for row in cases)
              for status in ("pass", "fail", "review-only")}
    print(f"{args.suite}: {counts}, {sum(row['review'] == 'pending' for row in cases)} pending reviews")
    for row in cases:
        if row["deterministic"] == "fail":
            print(f"{row['id']}: {row['failures']}")
    return int(bool(counts["fail"]))


if __name__ == "__main__":
    raise SystemExit(main())
