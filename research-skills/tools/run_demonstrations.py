"""Run three linked synthetic research demonstrations and retain their artifacts."""

import argparse
from datetime import datetime, timezone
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
from research_skills.imports import import_manifest
from research_skills.registry import read_json, skill


def json_bytes(value):
    return (json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode()


class Demonstration:
    def __init__(self, name, destination):
        self.name = name
        self.source = ROOT / "demonstrations" / name / "inputs"
        self.destination = destination / name / "outputs"
        self.destination.mkdir(parents=True, exist_ok=True)
        self.entities = {}
        self.activities = []
        self.checks = []

    def record(self, path):
        key = str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path)
        self.entities[key] = {"id": key, "version": sha256(path.read_bytes()).hexdigest()}
        return key

    def read(self, name):
        path = self.source / name
        key = self.record(path)
        return read_json(path) if path.suffix == ".json" else path.read_text(encoding="utf-8"), key

    def apply(self, label, handler, data, inputs):
        timestamp = datetime.now(timezone.utc).isoformat()
        started = perf_counter_ns()
        operation = skill(handler) if isinstance(handler, str) else handler
        output = operation(data)
        duration = perf_counter_ns() - started
        path = self.destination / f"{label}.json"
        path.write_bytes(json_bytes({"fixture_class": "synthetic", "result": output}))
        key = self.record(path)
        self.activities.append({
            "id": label, "operation": handler if isinstance(handler, str) else handler.__name__,
            "inputs": inputs, "outputs": [key], "basis": "observed", "status": "succeeded",
            "actor": "local Python demonstration runner", "timestamp": timestamp,
            "tool_version": f"research-skills {VERSION} / Python {platform.python_version()}",
            "duration_ns": duration, "input_sha256": sha256(json_bytes(data)).hexdigest(),
        })
        return output, key

    def check(self, condition, description):
        self.checks.append({"condition": description, "passed": bool(condition)})

    def close(self, changed):
        data = {"entities": list(self.entities.values()), "activities": self.activities,
                "changed_ids": changed}
        provenance = skill("R059")(data)
        self.check(bool(provenance["affected"]) and not provenance["gaps"],
                   "Activity lineage identifies affected derivatives of a cited input.")
        path = self.destination / "run-record.json"
        path.write_bytes(json_bytes({
            "schema_version": "1.0.0", "run_id": f"{self.name}-{self.activities[0]['timestamp']}",
            "review_state": "pending", "demonstration": self.name, "fixture_class": "synthetic",
            "host": platform.platform(),
            "model": None, "provenance_skill": "R059", "entities": data["entities"],
            "activities": self.activities, "provenance": provenance, "checks": self.checks,
        }))
        count = sum(check["passed"] for check in self.checks)
        print(f"{self.name}: {count}/{len(self.checks)} checks passed")
        if count != len(self.checks):
            raise ValueError(f"checks failed in {path}")
        return provenance


def located(source, excerpt):
    start = source["text"].index(excerpt)
    return {"source_id": source["id"], "source_version": source["version"],
            "start": start, "end": start + len(excerpt)}


def historical(destination):
    demo = Demonstration("historical-archive", destination)
    manifest, manifest_key = demo.read("manifest.json")
    scope = {key: manifest[key] for key in ("purpose", "principal")}
    policy, policy_key = demo.apply("01-permissions", "R062", {
        **scope, "sources": manifest["entries"],
    }, [manifest_key])
    permitted = {row["id"] for row in policy["decisions"]
                 if row["status"] == "allowed_for_declared_scope"}
    authorized_keys = [
        demo.record(demo.source / entry["file"]) for entry in manifest["entries"]
        if entry["id"] in permitted
    ]
    def local_import(data):
        return import_manifest(data, demo.source)

    eligible = [entry for entry in manifest["entries"] if entry["id"] in permitted]
    imported, import_key = demo.apply("02-import", local_import,
                                       {**manifest, "entries": eligible},
                                       [manifest_key, policy_key, *authorized_keys])
    restricted, _ = demo.apply("02b-import-denial", local_import, {
        **manifest, "entries": [entry for entry in manifest["entries"] if entry["id"] == "restricted"],
    }, [manifest_key, policy_key])
    ingested, ingest_key = demo.apply("03-source-inventory", "R072",
                                      {**scope, "sources": imported["sources"]}, [import_key])
    sources = {row["id"]: row for row in ingested["sources"]}
    reported = "routine requests consistently bypassed supervisor review"
    pilot_exception = "C01,2025-Q4,dispatch lead,routine,supervisor review"
    evidence, evidence_key = demo.apply("04-located-evidence", "R010", {
        **scope, "sources": ingested["sources"], "segments": [
            {"id": "historical-finding", "kind": "quote", "verification": "verified",
             "text": reported, **located(sources["report"], reported)},
            {"id": "pilot-exception", "kind": "observation", **located(sources["queue"], pilot_exception)},
        ],
    }, [ingest_key])
    claims = [{
        "id": "routing-pattern",
        "text": "The surviving 2022 report attributes direct routing to routine requests. "
                "The 2025 pilot records supervisor review on a routine request.",
        "support": ["historical-finding"], "contradicts": ["pilot-exception"],
    }]
    counts = validate_bundle({"schema_version": "1.0.0",
                              "studies": [{"id": "AR-2022"}, {"id": "AR-2025"}],
                              "sources": ingested["sources"], "evidence": evidence["evidence"],
                              "claims": claims}, scope["purpose"], scope["principal"])
    retrieved, retrieval_key = demo.apply("05-retrieval", "R061",
        {**scope, "query": "routine supervisor review", "sources": ingested["sources"]}, [ingest_key])
    required = [
        {**located(sources["report"], reported), "role": "support"},
        {**located(sources["queue"], pilot_exception), "role": "challenge",
         "significance": "A later routine case included supervisor review."},
    ]
    packet, packet_key = demo.apply("06-context", "R069", {
        **scope, "task_id": "archive-routing", "task": "Assess transfer to a current routing decision",
        "output_contract": "Keep both periods, methods and conflicting evidence visible.",
        "sources": ingested["sources"], "required": required,
    }, [ingest_key, evidence_key, retrieval_key])
    synthesis, synthesis_key = demo.apply("07-study-comparison", "R019", {
        "question": "Does the older routing account transfer to later records?",
        "studies": [
            {"id": "AR-2022", "origin_id": "interview-2022", "method": "interviews",
             "context": "winter surge", "population": "dispatch leads", "availability": "report_only",
             "date": "2022-12-12", "version": "1", "limitations": "Three leads, recruitment unknown."},
            {"id": "AR-2025", "origin_id": "queue-2025", "method": "operational log",
             "context": "Q4 pilot", "population": "dispatch and warehouse", "availability": "partial",
             "date": "2025-11-10", "version": "1", "limitations": "Three rows, no denominator for wider operations."},
        ],
        "findings": [
            {"study_id": "AR-2022", "concept": "routine routing", "definition": "routine request route",
             "direction": "bypasses", "locator": "report@1 historic-finding", "content": reported,
             "layer": "reported_finding"},
            {"study_id": "AR-2025", "concept": "routine routing", "definition": "routine request route",
             "direction": "includes_review", "locator": "queue@1 C01", "content": pilot_exception,
             "layer": "observation"},
        ],
    }, [packet_key])
    contradiction, contradiction_key = demo.apply("08-contradictions", "R016", {
        "claim": {"text": "Routine requests always bypass supervisor review.",
                  "context": "Q4 pilot", "scope": "universal"},
        "challenges": [
            {"id": "C01", "description": pilot_exception, "context": "Q4 pilot",
             "kind": "observation", "locator": "queue@1 C01"},
            {"id": "policy-change", "description": "A policy change between study periods might explain divergence.",
             "context": "Q4 pilot", "kind": "hypothesis"},
        ],
    }, [packet_key, synthesis_key])
    audit, _ = demo.apply("09-claim-audit", "R058",
        {**scope, "sources": ingested["sources"], "evidence": evidence["evidence"], "claims": claims},
        [ingest_key, evidence_key, contradiction_key])
    demo.check(policy["decisions"][-1]["status"] == "denied", "Restricted record denied before read.")
    demo.check(not imported["exceptions"] and not restricted["sources"]
               and restricted["exceptions"] == [{"id": "restricted", "version": "1", "reason": "not_authorized"}],
               "Import independently denies a restricted request.")
    demo.check(any(group["basis"] == "same_text" and {r["id"] for r in group["sources"]} == {"report", "deck-copy"}
                   for group in ingested["duplicates"]), "Byte-identical report copy stays one study origin.")
    demo.check(counts["evidence"] == 2 and len(evidence["cues"]) == 2,
               "Versioned evidence resolves; caption cues remain time-located and unverified.")
    demo.check(any(hit["source_id"] == "queue" for hit in retrieved["hits"])
               and all(hit["source_id"] != "restricted" for hit in retrieved["hits"]),
               "Retrieval surfaces the pilot and suppresses restricted material.")
    demo.check(packet["status"] == "ready" and {item["role"] for item in packet["evidence_packets"]}
               == {"support", "challenge"}, "Required contradictory context survives handoff.")
    demo.check(synthesis["identified_origin_count"] == 2 and len(synthesis["comparisons"]) == 1,
               "Study comparison counts two origins and pairs different periods.")
    demo.check(contradiction["revision_required"] and contradiction["observed_exceptions"] == ["C01"],
               "Locatable exception invalidates the universal claim.")
    demo.check(not audit["critical_failures"] and audit["ledger"][0]["evidence_ceiling"] == "report_only",
               "Claim audit resolves exact wording while preserving the historical evidence ceiling.")
    demo.close([ingest_key])


def enterprise(destination):
    demo = Demonstration("enterprise-work", destination)
    case_log, case_key = demo.read("case-log.md")
    events, events_key = demo.read("events.json")
    scope = {"purpose": "improvement", "principal": "research-team"}
    source = {"id": "N22-log", "version": "1", "kind": "primary", "study_id": "Northline-pilot",
              "policy": {"purposes": [scope["purpose"]], "principals": [scope["principal"]]}, "text": case_log}
    decisions, decision_key = demo.apply("01-decision", "R001", {
        "brief": "Reduce failed returns handoffs in the Northline simulated pilot.",
        "start_date": "2026-03-10",
        "decision": {"id": "northline-routing", "choice": "Should Northline standardize exception handoffs?",
                     "owner": "operations lead", "deadline": "2026-03-20",
                     "population": "dispatch, supervisors and warehouse", "reference": "case-log.md",
                     "alternatives": ["maintain current route", "pilot receiver acknowledgment"]},
        "uncertainties": [
            {"id": "receipt", "kind": "empirical", "status": "open",
             "alternative": "pilot receiver acknowledgment", "sensitivity": "high", "days": 4,
             "observation": "A receiving clerk can confirm which actor accepted a held item after a timeout.",
             "method": "Review time-matched queue and warehouse records and reconstruct with both roles."},
            {"id": "authority", "kind": "policy", "status": "open",
             "alternative": "pilot receiver acknowledgment"},
        ],
    }, [case_key])
    quotes = {
        "formal": "An analyst routes routine returns straight to the warehouse.",
        "reported": "The suspected trigger was an unusual damage code.",
        "crosscheck": "It was a missing carrier reference, not urgent damage.",
        "on-screen": "The test environment displayed an ambiguous timeout.",
    }
    evidence, evidence_key = demo.apply("02-evidence", "R010", {
        **scope, "sources": [source],
        "segments": [{"id": name, "kind": "quote", "text": excerpt, "verification": "verified",
                      **located(source, excerpt)} for name, excerpt in quotes.items()],
    }, [case_key, decision_key])
    evidence_ids = {item["id"] for item in evidence["evidence"]}
    source_refs = {"source_id": source["id"], "source_version": source["version"]}
    brief, brief_key = demo.apply("03-domain-brief", "R006", {
        **scope, "question": "Where does actual exception routing diverge from the documented routine?",
        "sources": [source],
        "practices": [
            {**source_refs, "step": "Routine route", "locator": "case-log.md SOP §4",
             "basis": "documented", "content": quotes["formal"]},
            {**source_refs, "step": "Exception handoff", "locator": "case-log.md Observation 00:16",
             "basis": "observed", "content": "The analyst pauses route selection and calls the supervisor."},
        ],
        "terms": [{**source_refs, "term": "queue close", "locator": "case-log.md Queue event 00:50",
                   "definition": "Entry marked complete by the queue; warehouse receipt remains unresolved."}],
    }, [case_key, evidence_key])
    demand, demand_key = demo.apply("04-cognitive-demands", "R017", {
        "task": "Decide whether to escalate return routing",
        "setting": "Synthetic damaged-return episode N22 at Northline",
        "incidents": [
            {"id": "supervisor-account", "phase": "triage", "decision": "Escalate return",
             "context": "Supervisor retrospective", "source_ids": sorted(evidence_ids & {"reported"}),
             "basis": "reported", "cues": ["unusual damage code"], "strategy": "escalate damage",
             "retrospective_limits": "No contemporaneous cue log."},
            {"id": "dispatch-account", "phase": "triage", "decision": "Escalate return",
             "context": "Dispatch retrospective", "source_ids": sorted(evidence_ids & {"crosscheck"}),
             "basis": "reported", "cues": ["missing carrier reference"], "strategy": "resolve reference",
             "retrospective_limits": "No contemporaneous cue log.",
             "agent_unavailable_knowledge": ["unlogged verbal exchange before approval"]},
        ],
    }, [evidence_key, brief_key])
    work, work_key = demo.apply("05-work-reconstruction", "R028", events, [case_key, events_key, demand_key])
    map_result, map_key = demo.apply("06-system-map", "R033", {
        "focal_problem": "Queue closure can precede warehouse acknowledgment.",
        "decision": "Whether to pilot a receipt signal.",
        "boundary": "From return intake through warehouse disposition in episode N22",
        "elements": [
            {"id": "dispatch", "type": "role", "label": "Dispatch analyst"},
            {"id": "supervisor", "type": "role", "label": "Routing authority"},
            {"id": "warehouse", "type": "role", "label": "Receiving clerk"},
            {"id": "queue", "type": "technology", "label": "Routing queue and API"},
            {"id": "close-pressure", "type": "metric", "label": "Proposed time-to-close target"},
        ],
        "relationships": [
            {"id": "approval", "from": "dispatch", "to": "supervisor", "relation": "flow",
             "source_ids": ["case-log.md Observation 00:16–00:23"]},
            {"id": "fallback", "from": "dispatch", "to": "warehouse", "relation": "flow",
             "source_ids": ["case-log.md Observation 00:31"]},
            {"id": "pressure", "from": "close-pressure", "to": "queue", "relation": "causal_hypothesis",
             "mechanism": "A time-to-close target may reward premature status changes.",
             "alternative_explanations": ["ordinary automatic closure", "API state synchronization delay"],
             "source_ids": []},
        ],
        "missing_perspectives": work["work_model"]["missing_roles"],
        "interventions": [
            {"id": "receipt-state", "changes": [
                {"group": "dispatch", "impact": "Can distinguish queued work from a confirmed disposition."},
                {"group": "warehouse", "impact": "Must provide a feasible acknowledgment under rush loads."}
            ]},
        ],
    }, [decision_key, work_key])
    demo.check(decisions["research_options"]["minimal"] == ["receipt"]
               and decisions["nonresearch_referrals"] == ["authority"], "Empirical and policy work stay separate.")
    demo.check(len(evidence_ids) == 4 and not evidence["unresolved"], "Logs and reported cue excerpts resolve.")
    demo.check({item["basis"] for item in brief["practices"]} == {"documented", "observed"},
               "Formal and observed practices remain distinct.")
    demo.check(len(demand["contextual_variants"]["Escalate return"]) == 2
               and {item["basis"] for item in demand["cognitive_demands"]} == {"reported"},
               "Both retrospective cues survive without being treated as verified causes.")
    demo.check(work["work_model"]["missing_roles"] == ["warehouse clerk"]
               and any(edge["evidence_type"] == "inferred" for edge in work["workflow_edges"]),
               "Missing recipient perspective and sequence uncertainty survive reconstruction.")
    demo.check(bool(work["work_model"]["contested_transitions"]),
               "Competing explanations are retained as a contested transition.")
    demo.check(not any(item["causality_confirmed"] for item in map_result["relationships"])
               and map_result["interventions"][0]["status"] == "hypothesis",
               "System map preserves causal uncertainty and intervention burden by role.")
    demo.close([case_key])
    return work["work_model"], ROOT / work_key, ROOT / map_key


def intelligent(destination, reconstructed):
    demo = Demonstration("intelligent-workflow", destination)
    work_model, work_path, map_path = reconstructed
    work_key, map_key = demo.record(work_path), demo.record(map_path)
    scenario, scenario_key = demo.read("mock-run.json")
    trial_data, trial_key = demo.read("simulated-evaluation.json")
    common = {
        "representative_cases": ["routine", "uncertain-write", "bad-recommendation", "cancelled"],
        "failure_consequence": "A return can be released without valid approval or known custody.",
        "measure": "Case disposition, approval integrity, rework and time spent by role.",
        "verification": "Match each scenario under both modes and check independent receiver confirmation.",
    }
    options, options_key = demo.apply("01-opportunity", "R045", {
        "work_model": work_model, "problem_event_ids": ["timeout", "phone"],
        "alternatives": [
            {**common, "id": "current", "kind": "current", "description": "Manual triage and approval.",
             "minutes": {"work": 7, "review": 3, "rework": 3}, "meets_need": True,
             "value_mechanism": "Existing manual judgment and fallback."},
            {**common, "id": "receipt-rules", "kind": "rules", "description": "Clear receipt state with fixed retry rules.",
             "minutes": {"work": 5, "review": 3, "rework": 2}, "meets_need": True,
             "value_mechanism": "Reduces ambiguity with deterministic inspection and acknowledgment."},
            {**common, "id": "assist", "kind": "ai", "description": "Draft proposed exception resolution for a supervisor.",
             "minutes": {"work": 4, "review": 4, "rework": 4}, "meets_need": False,
             "value_mechanism": "May preassemble case fragments for a complete handoff."},
        ],
    }, [work_key, map_key, trial_key])
    allocation, allocation_key = demo.apply("02-responsibility", "R046", {"tasks": [
        {"id": "prepare", "task": "Prepare a draft", "consequential": False,
         "review_context": "Display the source logs and uncertainty in the draft."},
        {"id": "approve", "task": "Approve and release disposition", "consequential": True,
         "decision_owner": "supervisor", "authorized_actor": "supervisor", "recovery_owner": "dispatch analyst",
         "observable_result": "Approval and independently confirmed receiving disposition",
         "fallback": "Escalate to an on-duty supervisor before release.",
         "review_seconds": 55, "intervention_window_seconds": 15, "review_can_detect": False,
         "review_context": "Source, approval identity, and receipt state", "action_permitted": True},
    ]}, [options_key])
    start, start_key = demo.apply("03-interrupted-draft", "R047",
                                   {key: scenario[key] for key in ("workflow", "observations")},
                                   [scenario_key, allocation_key])
    resume, resume_key = demo.apply("04-inspect-and-resume", "R047", {
        "workflow": scenario["workflow"], "checkpoint": start["checkpoint"], "observations": scenario["resume"],
    }, [scenario_key, start_key])
    evaluation, _ = demo.apply("05-matched-scenarios", "R053", trial_data, [trial_key, resume_key])
    controls = evaluation["by_version"]["manual"]
    assisted = evaluation["by_version"]["mock-assist"]
    demo.check(options["proof_of_value"]["next_action"] == "compare_rules_first",
               "A plausible deterministic alternative remains in the comparison.")
    demo.check(all(not row["ai_action_authorized"] for row in allocation["responsibility_matrix"]),
               "Allocation does not grant action authority to the assistant.")
    demo.check(allocation["responsibility_matrix"][1]["allocation"] == "human_first_or_verified_precondition",
               "A slow reviewer cannot serve as post-action oversight.")
    demo.check(start["status"] == "state_inspection_needed"
               and start["checkpoint"]["pending_inspection"] == {"prepare-draft": "inspect"},
               "Uncertain write must be inspected before retry.")
    demo.check(resume["status"] == "completed" and resume["trace"][0]["result"] == "inspect_before_retry"
               and resume["checkpoint"]["completed"]["prepare-draft"]["artifact"] == "mock:N22-original",
               "Unverified retry is refused and the existing mock artifact is recovered.")
    demo.check(controls["passed"] == 4 and assisted["passed"] == 3
               and len(evaluation["comparison"]) == 4, "All four simulated scenarios have paired results.")
    demo.check(assisted["critical_failures"] == 1
               and evaluation["evaluation_status"] == "critical_failures_require_resolution",
               "A caught safety violation prevents escalation despite shorter simulated times.")
    demo.close([work_key])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "demonstrations",
                        help="Write demonstration artifacts elsewhere for an isolated replay.")
    args = parser.parse_args()
    destination = args.output_dir.resolve()
    historical(destination)
    reconstructed = enterprise(destination)
    intelligent(destination, reconstructed)


if __name__ == "__main__":
    main()
