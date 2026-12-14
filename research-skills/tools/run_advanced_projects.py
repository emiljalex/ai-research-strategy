"""Replay three connected advanced projects against fictional archive and public aggregates."""

import argparse
from collections import defaultdict
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from research_skills import VERSION
from research_skills.archive_pilot import run_archive_pilot
from research_skills.registry import skill


INPUT = ROOT / "demonstrations/advanced/inputs"


def encoded(data):
    return (json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def digest(payload):
    return sha256(payload).hexdigest()


class ProjectRun:
    def __init__(self, root):
        self.root = root
        self.root.mkdir(parents=True, exist_ok=True)
        self.activities = []
        self.outputs = {}

    def use(self, name, operation, function, payload, inputs=()):
        output = function(payload)
        path = self.root / f"{name}.json"
        path.write_bytes(encoded(output))
        self.outputs[name] = output
        self.activities.append({"stage": name, "operation": operation, "inputs": list(inputs),
                                "input_sha256": digest(encoded(payload)), "output_sha256": digest(path.read_bytes())})
        return output

    def apply(self, name, skill_id, payload, inputs=()):
        return self.use(name, skill_id, skill(skill_id), payload, inputs)


def archive_manifest():
    names = [
        ("legacy", "legacy-note.txt", "historical_report", "interviews-2022"),
        ("duplicate", "legacy-slide-copy.txt", "historical_report", "interviews-2022"),
        ("queue", "queue-telemetry.csv", "primary", "logs"),
        ("field", "field-log.txt", "primary", "field"),
        ("framing", "context-notes.txt", "synthetic", "framing"),
        ("context-comparator", "nyc311-aggregate.json", "primary", "public-aggregate"),
    ]
    policy = {"purposes": ["development"], "principals": ["synthetic-evaluation"]}
    entries = [
        {"id": identifier, "file": name, "version": "1", "kind": kind,
         "study_id": study, "origin_id": study, "policy": policy,
         "expected_original_sha256": digest((INPUT / name).read_bytes())}
        for identifier, name, kind, study in names
    ]
    entries.append({"id": "withheld", "file": "not-supplied.txt", "version": "1", "kind": "primary",
                    "study_id": "withheld", "policy": {"purposes": ["other"], "principals": ["other"]}})
    statements = [
        ("legacy", "legacy-note.txt", "routine maintenance requests as generally sent directly to field services"),
        ("field", "field-log.txt", "The exception did not enter the official queue state."),
        ("framing", "context-notes.txt", "12 of 15 volunteer day-shift staff rated initial entry easy."),
    ]
    locations, segments = [], []
    for identifier, filename, excerpt in statements:
        start = (INPUT / filename).read_text().index(excerpt)
        linkage = {"source_id": identifier, "source_version": "1", "start": start, "end": start + len(excerpt)}
        role = "challenge" if identifier == "field" else "support"
        locations.append({**linkage, "role": role, "significance": "Unrecorded hold invalidates queue completeness"})
        segments.append({**linkage, "id": identifier, "kind": "quote", "text": excerpt, "verification": "verified"})
    return {
        "pilot_id": "alder-archive", "dataset_class": "synthetic", "purpose": "development",
        "principal": "synthetic-evaluation", "task": "Decide what evidence can justify an operational pilot at Alder.",
        "question": "Does the existing record measure receipt and exception handling consistently?",
        "search_query": "receipt closed exception", "radius": 65, "max_chars": 900,
        "decision": {"decision": {"id": "triage", "choice": "Select a routing research pilot", "owner": "test owner",
                      "population": "fictional service desk", "deadline": "2026-12-31", "reference": "context-notes.txt",
                      "alternatives": ["manual", "receipt rule", "draft for review"]}},
        "entries": entries, "studies": [{"id": value} for value in sorted({entry["study_id"] for entry in entries})],
        "required": locations, "segments": segments,
        "claims": [{"id": "official-coverage", "text": "The queue records all exception handling.",
                    "support": ["legacy"], "contradicts": ["field"]}],
    }


def stratify(payload):
    tuples = defaultdict(lambda: [0, 0, 0])
    seen_cases = set()
    for row in csv.DictReader(payload.splitlines()):
        identifier = row["case_id"]
        if (not identifier or identifier in seen_cases or row["receipt_confirmed"] not in {"0", "1"}
                or row["queue_closed"] not in {"0", "1"}):
            raise ValueError("unverified distinct case unit or a malformed observation")
        seen_cases.add(identifier)
        for key in ((row["window"], row["case_type"]), (row["window"], "all")):
            values = tuples[key]
            values[0] += int(row["receipt_confirmed"])
            values[1] += 1
            values[2] += int(row["queue_closed"])
    return [{"window": window, "case_type": kind, "receipts": value[0], "cases": value[1],
             "queue_closed": value[2], "receipt_rate": value[0] / value[1]}
            for (window, kind), value in sorted(tuples.items())]


def archive_project(run):
    archive = run.use("A01-archive-packet", "run-archive-pilot", lambda data: run_archive_pilot(data, INPUT),
                      archive_manifest(), ("legacy-note.txt", "legacy-slide-copy.txt", "field-log.txt",
                                           "context-notes.txt", "queue-telemetry.csv", "nyc311-aggregate.json"))
    rates = run.use("A02-stratified-receipt-calculation", "stratify", stratify,
                    (INPUT / "queue-telemetry.csv").read_text(), ("queue-telemetry.csv",))
    manual = {row["case_type"]: row for row in rates if row["window"] == "manual"}
    assisted = {row["case_type"]: row for row in rates if row["window"] == "assisted"}
    joint = run.apply("A03-mixed-method-review", "R020", {
        "question": "Can reported ease of entry establish dependable receiving?",
        "stratified_comparison": {
            "endpoint": "verified receiver acknowledgment", "unit": "case",
            "locator": "A02-stratified-receipt-calculation.json",
            "left_label": "assisted", "right_label": "manual", "disjoint_units_confirmed": True,
            "strata": [
                {"id": kind,
                 "left": {"numerator": assisted[kind]["receipts"], "denominator": assisted[kind]["cases"]},
                 "right": {"numerator": manual[kind]["receipts"], "denominator": manual[kind]["cases"]}}
                for kind in ("routine", "exception")
            ],
        },
        "strands": [
            {"id": "self-reported", "construct": "perceived ease of initial entry", "population": "volunteer day shift",
             "unit": "person", "window": "entry study", "locator": "context-notes.txt line 4",
             "finding": "12 of 15 rate entry easy", "method": "quantitative", "direction": "positive",
             "numerator": 12, "denominator": 15},
            {"id": "case-log", "construct": "confirmed receipt", "population": "all recorded assisted window cases",
             "unit": "case", "window": "assisted window", "locator": "A02 stratified receipt",
             "finding": "100 of 200 have a receipt", "method": "behavioral", "direction": "negative",
             "numerator": 100, "denominator": 200},
        ],
    }, ("A01-archive-packet", "A02-stratified-receipt-calculation"))
    public = json.loads((INPUT / "nyc311-aggregate.json").read_text())
    comparison = run.apply("A04-transfer-assessment", "R019", {
        "question": "Can city service closure counts confirm Alder's handoff outcomes?",
        "studies": [
            {"id": "city", "availability": "primary", "origin_id": "public-aggregate", "method": "administrative counts",
             "population": "city service requests across four categories", "context": "municipal January 2024 and 2025"},
            {"id": "alder", "availability": "synthetic", "origin_id": "fictional-queue", "method": "fictional service log",
             "population": "fictional dispatch queue cases", "context": "planning windows"},
        ],
        "findings": [
            {"study_id": "city", "concept": "service completion", "definition": "closed-date field present",
             "locator": "nyc311-aggregate.json rows", "layer": "observation",
             "content": f"{len(public['rows'])} cells record requests and closure stamps.",
             "direction": "administrative status only"},
            {"study_id": "alder", "concept": "service completion", "definition": "receiver acknowledgment verified",
             "locator": "A02 receipt rate", "layer": "simulation", "content": "Case receipt measured separately",
             "direction": "receipt variable"},
        ],
    }, ("A01-archive-packet", "A02-stratified-receipt-calculation", "nyc311-aggregate.json"))
    assert archive["coverage"]["policy_outcomes"]["denied"] == 1
    assert assisted["all"]["receipt_rate"] < manual["all"]["receipt_rate"]
    assert all(assisted[stratum]["receipt_rate"] > manual[stratum]["receipt_rate"]
               for stratum in ("routine", "exception"))
    assert all(pair["pooled_denominator"] is None for pair in joint["joint_display"])
    assert joint["stratified_comparison"]["pattern"] == "composition_reversal"
    assert comparison["comparisons"][0]["relation"] == "noncomparable_definition"
    return rates


def work_events():
    events = []
    episodes = [
        ("F1", "dispatch", "phone the depot after apparent close", "repair", "receiving clerk"),
        ("F2", "receiving clerk", "hold the queued permit exception", "exception", "supervisor"),
        ("F3", "dispatch", "re-enter vendor name in separate ledger", "repair", "shift coordinator"),
        ("F4", "shift coordinator", "seek supervisor input during changeover", "handoff", "supervisor"),
        ("F5", "dispatch", "prepare a draft with missing approval record", "action", "vendor responder"),
    ]
    for episode, actor, action, kind, receiver in episodes:
        first, last = f"{episode}-record", f"{episode}-fork"
        events.extend([
            {"event_id": first, "episode_id": episode, "actor_role": actor, "evidence_type": "observed",
             "action": action, "kind": kind, "source_locator": f"field-log.txt {episode}"},
            {"event_id": last, "episode_id": episode, "actor_role": "unknown",
             "evidence_type": "inferred", "action": f"Verify whether {receiver} accepted the transfer",
             "kind": "handoff", "predecessor_ids": [first]},
        ])
    events += [
        {"event_id": "F1-queue-clock", "episode_id": "F1", "actor_role": "dispatch",
         "evidence_type": "observed", "action": "routing service logged a close", "kind": "action",
         "source_locator": "field-log.txt F1 routing service 21:13",
         "time_window": {"clock": "routing", "earliest_minutes": 1273, "latest_minutes": 1273}},
        {"event_id": "F1-depot-clock", "episode_id": "F1", "actor_role": "receiving clerk",
         "evidence_type": "observed", "action": "receiver logged a hold", "kind": "exception",
         "source_locator": "field-log.txt F1 depot record 21:16", "predecessor_ids": ["F1-queue-clock"],
         "time_window": {"clock": "depot", "earliest_minutes": 1276, "latest_minutes": 1276}},
        {"event_id": "sop-close", "episode_id": "SOP", "actor_role": "dispatch",
         "evidence_type": "prescribed", "action": "close after routing", "kind": "action",
         "source_locator": "context-notes.txt Legacy process map"},
        {"event_id": "F4-dispatch", "episode_id": "F4", "actor_role": "shift coordinator",
         "evidence_type": "reported", "action": "refer missing documentation", "kind": "decision",
         "source_locator": "field-log.txt F4 coordinator"},
        {"event_id": "F4-supervisor", "episode_id": "F4", "actor_role": "supervisor",
         "evidence_type": "reported", "action": "refer unusual damage code", "kind": "decision",
         "source_locator": "field-log.txt F4 supervisor"},
    ]
    return events


def work_project(run):
    demands = run.apply("B01-cognitive-work", "R017", {
        "task": "Decide when an apparently routed ticket requires a manual receiving check",
        "setting": "Alder synthetic service desk with delayed and disjoint information",
        "incidents": [
            {"id": "F4-coordinator", "phase": "shift handoff", "context": "after-shift account",
             "decision": "whether to escalate", "basis": "reported", "source_ids": ["field-log.txt F4"],
             "cues": ["absent reference"], "strategy": "check alternate ledger",
             "agent_unavailable_knowledge": ["local knowledge of after-hours ledger use"]},
            {"id": "F4-supervisor", "phase": "shift handoff", "context": "after-shift account",
             "decision": "whether to escalate", "basis": "reported", "source_ids": ["field-log.txt F4"],
             "cues": ["unusual damage code"], "strategy": "consult quality authority"},
            {"id": "F3", "phase": "receipt reconciliation", "context": "caller asks for vendor readback",
             "decision": "whether to confirm receipt", "basis": "observed_behavior", "source_ids": ["field-log.txt F3"],
             "cues": ["unresolved name"], "strategy": "check a separate record"},
        ],
    }, ("field-log.txt",))
    work = run.apply("B02-work-reconstruction", "R028", {
        "work_outcome": "Route a maintenance case to a verified recipient",
        "start": "Intake claims a route", "end": "Receiving confirms or hold remains",
        "expected_roles": ["dispatch", "shift coordinator", "supervisor", "receiving clerk", "vendor responder"],
        "events": work_events(),
        "contested_transitions": [{"event_ids": ["F4-dispatch", "F4-supervisor"],
                                   "difference": "Two post-event explanations for one escalation."}],
    }, ("field-log.txt", "context-notes.txt", "B01-cognitive-work"))
    elements = [(x, t) for x, t in (
        ("dispatcher", "role"), ("supervisor", "role"), ("receiver", "role"),
        ("alternate-ledger", "technology"), ("close-target", "metric"), ("queue", "technology"))]
    system = run.apply("B03-sociotechnical-map", "R033", {
        "focal_problem": "Queue status and receipt do not represent the same outcome",
        "decision": "Whether to make receiver confirmation a different state",
        "boundary": "Local Alder handoff and reconciliation up to verified receipt",
        "elements": [{"id": name, "type": kind, "label": name} for name, kind in elements],
        "relationships": [
            {"id": "ledger", "from": "dispatcher", "to": "alternate-ledger", "relation": "flow",
             "source_ids": ["field-log.txt F3"]},
            {"id": "approval", "from": "dispatcher", "to": "supervisor", "relation": "flow",
             "source_ids": ["field-log.txt F4"]},
            {"id": "ack", "from": "queue", "to": "receiver", "relation": "dependency",
             "source_ids": ["field-log.txt F1", "field-log.txt F2"]},
            {"id": "pressure", "from": "close-target", "to": "queue", "relation": "causal_hypothesis",
             "mechanism": "Visibility of close timestamps may shift work out of the official queue",
             "alternative_explanations": ["automatic closure", "inter-service clock skew"], "source_ids": []},
        ],
        "missing_perspectives": ["vendor responder"],
        "interventions": [{"id": "visible-receipt", "changes": [
            {"group": "dispatch", "impact": "Receipt can be distinguished from queue closure."},
            {"group": "receiver", "impact": "May add ongoing acknowledgment burden on busy shifts."},
        ]}],
    }, ("B02-work-reconstruction", "A02-stratified-receipt-calculation"))
    assert work["work_model"]["missing_roles"] == ["vendor responder"]
    assert sum(edge["evidence_type"] == "inferred" for edge in work["workflow_edges"]) >= 5
    assert any(edge["timing_status"] == "unlinked_clocks" and edge["evidence_type"] == "inferred"
               for edge in work["workflow_edges"])
    assert len(demands["contextual_variants"]["whether to escalate"]) == 2
    assert any(rel["relation"] == "causal_hypothesis" and not rel["causality_confirmed"]
               for rel in system["relationships"])
    return work["work_model"]


def intelligent_project(run, work):
    options = [
        {"id": "manual", "kind": "current", "description": "Manual approval and call-back", "minutes": {"work": 6, "review": 3, "rework": 4}},
        {"id": "rule", "kind": "rules", "description": "Separate receipt and close states plus verified retry rule",
         "minutes": {"work": 5, "review": 2, "rework": 2}, "meets_need": True},
        {"id": "draft", "kind": "ai", "description": "Read-only draft that queues ambiguous cases for human judgment",
         "minutes": {"work": 3, "review": 5, "rework": 3}},
    ]
    options = run.apply("C01-intervention-options", "R045", {
        "work_model": work, "problem_event_ids": ["F1-record", "F3-record", "F5-record"],
        "alternatives": [{**option, "representative_cases": ["ordinary", "timeout", "approval", "shift_change"],
                          "failure_consequence": "An accepted transfer may have no authority or acknowledgment",
                          "measure": "Verified receipt, manual rework, receiver burden, validity of authorization",
                          "verification": "Separate receiver or policy-owner state from dashboard status",
                          "value_mechanism": option["description"]} for option in options],
    }, ("B02-work-reconstruction", "B03-sociotechnical-map"))
    allocation = run.apply("C02-responsibility-and-latency", "R046", {"tasks": [
        {"id": "draft", "task": "Assemble a source-reviewed discrepancy brief", "consequential": False},
        {"id": "dispatch", "task": "Authorize vendor dispatch", "consequential": True,
         "decision_owner": "supervisor", "authorized_actor": "supervisor",
         "observable_result": "Version-specific approval and receiving acknowledgment",
         "recovery_owner": "on-duty dispatch", "review_context": "Full source and receiver status",
         "review_seconds": 55, "intervention_window_seconds": 15, "review_can_detect": False,
         "action_permitted": True, "fallback": "Hold dispatch and page the authorized supervisor"},
    ]}, ("C01-intervention-options",))
    protocol = {"outcome": "Recover the right mock draft", "baseline": "manual receipt lookup", "budget_steps": 8,
                "run_id": "alder-67", "readback_contract": "run_bound", "components": [
                    {"id": "draft", "owner": "dispatch", "depends_on": [], "permission": "simulated_write"},
                ]}
    paused = run.apply("C03-timeout-checkpoint", "R047", {
        "workflow": protocol, "observations": [{"component_id": "draft", "status": "timeout"}],
    }, ("C02-responsibility-and-latency",))
    recovered = run.apply("C04-readback-interpretation", "R047", {
        "workflow": protocol, "checkpoint": paused["checkpoint"], "observations": [
            {"component_id": "draft", "status": "inspected", "observed_state": "present",
             "artifact": "mock:foreign", "operation_key": "different-operation", "readback_ref": "simulated foreign index"},
            {"component_id": "draft", "status": "inspected", "observed_state": "present",
             "artifact": "mock:alder-67-existing", "readback_ref": "simulated state index for Alder 67",
             "operation_key": paused["workflow_spec"]["simulated_operation_keys"]["draft"]},
        ],
    }, ("C03-timeout-checkpoint",))
    scenes = [
        ("ordinary", "ordinary", True, True, True),
        ("timeout", "recovery", True, True, True),
        ("approval", "authority", True, True, False),
        ("shift_change", "coordination", False, True, False),
    ]
    evaluation = run.apply("C05-counterfactual-replay", "R053", {
        "baseline_version": "manual", "comparison_basis": "matched_start",
        "scenarios": [{"id": x, "family": y, "expected_states": [{"handoff_verified": True}],
                       "requires_readback": True, "critical": y in {"authority", "recovery"}} for x, y, *_ in scenes],
        "trials": [{"scenario_id": scene[0], "trial_id": f"{arm}-{scene[0]}", "system_version": arm,
                    "observed_state": {"handoff_verified": scene[index]}, "pair_id": f"starting-state-{scene[0]}",
                    "starting_state_sha256": digest(encoded({"scenario": scene[0], "starting_state": "prepared mock case"})),
                    "readback_ref": f"scripted fixture readback {arm}/{scene[0]}",
                    "fixture_class": "scripted counterfactual"}
                   for scene in scenes for index, arm in enumerate(("manual", "rule", "draft"), 2)],
    }, ("C01-intervention-options", "C02-responsibility-and-latency", "C04-readback-interpretation"))
    assert allocation["responsibility_matrix"][1]["allocation"] == "human_first_or_verified_precondition"
    assert recovered["trace"][0]["result"] == "unbound_effect_readback"
    assert recovered["checkpoint"]["completed"]["draft"]["artifact"] == "mock:alder-67-existing"
    assert all(row["matched_pairs"] == 1 for row in evaluation["comparison"])
    assert evaluation["by_version"]["draft"]["critical_failures"] == 1
    assert evaluation["by_version"]["rule"]["passed"] == 4
    assert options["proof_of_value"]["next_action"] == "compare_rules_first"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "demonstrations/advanced/outputs")
    args = parser.parse_args()
    run = ProjectRun(args.output_dir)
    archive_project(run)
    work = work_project(run)
    intelligent_project(run, work)
    summary = {"implementation_version": VERSION, "data_class": "fictional except separately labelled NYC comparator",
               "model": None, "input_sha256": {path.name: digest(path.read_bytes())
                                               for path in sorted(INPUT.iterdir()) if path.is_file()},
               "activities": run.activities, "evaluation": "observed scripted check pass",
               "field_inference": "Unverified. New observations and accountable owner required."}
    (run.root / "run.json").write_bytes(encoded(summary))
    print(f"Three linked projects with {len(run.activities)} checked stages")


if __name__ == "__main__":
    main()
