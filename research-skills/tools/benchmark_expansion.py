"""Measure governed retrieval and workflow compute on matched synthetic inputs."""

import argparse
import json
from pathlib import Path
from statistics import median
import sys
from time import perf_counter_ns

from package import ROOT
sys.path.insert(0, str(ROOT))

from research_skills.infrastructure import MODE_LIMITS, orchestrate
from research_skills.registry import read_json, skill

DEMO = ROOT / "demonstrations/expansion/results"


def timed(handler, payload, repetitions):
    values, output = [], None
    for _ in range(repetitions):
        start = perf_counter_ns()
        output = handler(payload)
        values.append((perf_counter_ns() - start) / 1_000_000)
    return output, round(median(values), 4)


def retrieve():
    demo = read_json(DEMO / "c-knowledge.json")
    packet = demo["stages"][2]["input"]
    base_rows = packet["sources"]
    scenarios = [
        {"query": "clearance routing", "expected": ["a", "b"], "case": "controlled_alias_and_governed_link"},
        {"query": "walkthrough observations", "expected": ["b"], "case": "distinctive_exact_terms"},
        {"query": "clinic laboratory", "expected": [], "case": "no_answer"},
        {"query": "credential mismatch", "expected": ["a"], "case": "unrelated_match_distractor"},
        {"query": "rolls up", "expected": [], "case": "closed_derivative_with_withdrawal", "withdrawn": ["a"]},
    ]
    result = []
    for size in (100, 1000, 5000):
        distracting = [base_rows[0] | {"id": f"noise-{index}", "study_id": f"study-{index}",
                       "text": f"Stock procurement and generator service incident {index}."}
                       for index in range(size - len(base_rows))]
        for task in scenarios:
            rows = [row | {"withdrawn": True} if row["id"] in task.get("withdrawn", []) else row for row in base_rows]
            for arm in ("lexical", "hybrid"):
                payload = packet | {"limit": 2, "retrieval_mode": arm, "sources": rows + distracting, "query": task["query"]}
                output, duration = timed(skill("R061"), payload, 5)
                hits = [row["source_id"] for row in output["hits"]]
                expected = set(task["expected"])
                relevant = len(expected & set(hits))
                result.append({"case": task["case"], "records": size, "mode": arm, "repetitions": 5,
                               "top_two": hits, "expected": sorted(expected), "relevant_hits": relevant,
                               "precision": relevant / len(hits) if hits else None,
                               "recall": relevant / len(expected) if expected else None,
                               "false_hits": len(set(hits) - expected), "median_ms": duration})
    return result


def orchestration():
    demo = read_json(DEMO / "d-orchestration.json")
    shared = demo["stages"][1]["input"]
    routine = shared | {"stages": [shared["stages"][0]], "consequential": False}
    samples = []
    for mode in MODE_LIMITS:
        if mode == "high-rigor":
            payload = demo["stages"][-1]["input"]
        else:
            payload = {**routine, "mode": mode}
        observed, median_ms = timed(orchestrate, payload, 25)
        samples.append({"mode": mode, "shape": "search_then_challenge_and_review" if mode == "high-rigor" else "search",
                        "repetitions": 25, "median_ms": median_ms, "dispatches": observed["dispatches"],
                        "context_bytes": observed["context_bytes"], "status": observed["status"]})
    return samples


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    report = {"classification": "synthetic_attribution_controlled_cpu_comparison",
              "retrieval": retrieve(), "orchestration": orchestration()}
    args.output.write_text(json.dumps(report, indent=2) + "\n")
