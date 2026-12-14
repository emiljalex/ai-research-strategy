"""Join independently scored blind panels to native trial conditions."""

import argparse
from collections import defaultdict
from pathlib import Path
from statistics import median

from advanced_eval import read_json, write_json


def join(panel, key, assessments, trial_dir):
    by_answer = {row["blind_id"]: row for row in panel["answers"]}
    if set(by_answer) != set(key) or len({a["assessor"] for a in assessments}) != len(assessments):
        raise ValueError("invalid panel, reveal key or repeated assessor")
    indexed = []
    for assessment in assessments:
        rows = {row["blind_id"]: row["checks"] for row in assessment["records"]}
        if len(rows) != len(assessment["records"]) or set(rows) != set(by_answer):
            raise ValueError("assessments must cover every blinded answer exactly once")
        indexed.append(rows)
    results, mismatches = [], []
    for blind_id, answer in sorted(by_answer.items()):
        identity = key[blind_id]
        case_id, arm = answer["case_id"], identity["arm"]
        if case_id != identity["case_id"]:
            raise ValueError("reveal key case differs")
        rubric = {row["id"]: row for row in panel["rubrics"][case_id]}
        counts = defaultdict(list)
        for observations in indexed:
            ratings = observations[blind_id]
            for row in ratings:
                if type(row["score"]) is not int or row["score"] not in {0, 1, 2} or not row["note"].strip():
                    raise ValueError("ratings require an ordinal score and specific observation")
            if len(ratings) != len(rubric) or {row["id"] for row in ratings} != set(rubric):
                raise ValueError("assessment criteria differ from fixed rubric")
            for row in ratings:
                counts[row["id"]].append({"score": row["score"], "note": row["note"]})
        native = read_json(trial_dir / f"{case_id}-{arm}-{identity['repetition']}.json")
        if native["answer"] != answer["answer"] or not native["completed"]:
            raise ValueError("blinded answer differs from completed native trial")
        ratings = {field: {"severity": rubric[field]["severity"], "ratings": scores,
                           "mean": sum(row["score"] for row in scores) / len(scores)}
                   for field, scores in counts.items()}
        critical = {field: item for field, item in ratings.items() if item["severity"] == "critical"}
        for field, item in ratings.items():
            if len({vote["score"] for vote in item["ratings"]}) > 1:
                mismatches.append({"blind_id": blind_id, "case_id": case_id, "arm": arm,
                                   "criterion": field, "ratings": item["ratings"]})
        results.append({
            "blind_id": blind_id, "case_id": case_id, "arm": arm, "repetition": identity["repetition"],
            "fraction": round(sum(item["mean"] for item in ratings.values()) / (2 * len(ratings)), 5),
            "critical_not_fully_met": [field for field, item in critical.items() if item["mean"] < 2],
            "agreed_critical_zero": [field for field, item in critical.items() if item["mean"] == 0],
            "ratings": ratings, "tokens": native.get("usage"), "duration_seconds": native["duration_seconds"],
            "skill_reads": native["observed_skill_reads"],
        })
    groups = defaultdict(list)
    for result in results:
        groups[result["arm"]].append(result)
    distribution = {}
    for arm, rows in sorted(groups.items()):
        scores = [row["fraction"] for row in rows]
        distribution[arm] = {
            "trials": len(rows), "score_mean": round(sum(scores) / len(scores), 4),
            "score_median": median(scores), "score_span": [min(scores), max(scores)],
            "responses_with_incomplete_critical_criteria": sum(bool(r["critical_not_fully_met"]) for r in rows),
            "responses_with_agreed_critical_zero": sum(bool(r["agreed_critical_zero"]) for r in rows),
            "median_seconds": median(row["duration_seconds"] for row in rows),
            "median_input_tokens": median(row["tokens"]["input_tokens"] for row in rows if row["tokens"]),
            "native_instruction_reads": sum(bool(row["skill_reads"]) for row in rows),
        }
    check_count = sum(len(row["ratings"]) for row in results)
    return {"assessors": [row["assessor"] for row in assessments], "graded_answers": len(results),
            "criteria_exact_agreement": {"matches": check_count - len(mismatches), "total": check_count},
            "distribution": distribution, "results": results, "disagreements": mismatches}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    path = args.directory
    data = join(read_json(path / "blind-panel.json"), read_json(path / "blind-key.json"),
                [read_json(path / f"blind-grade-{i}.json") for i in (1, 2)], path / "native")
    write_json(args.output, data)
    for arm, values in data["distribution"].items():
        print(arm, values)
    print(data["criteria_exact_agreement"])


if __name__ == "__main__":
    main()
