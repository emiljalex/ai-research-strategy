"""Replay four synthetic investigations and retain actual stage inputs and outputs."""

import argparse
import json
from pathlib import Path
import sys

from package import ROOT
sys.path.insert(0, str(ROOT))

from research_skills import VERSION
from research_skills.evidence import fingerprint
from research_skills.registry import read_json, skill

DEMO = ROOT / "demonstrations/expansion"
POLICY = {"purposes": ["evaluation"], "principals": ["reviewer"]}
SCOPE = {"purpose": "evaluation", "principal": "reviewer"}


def example(code):
    directory, = (ROOT / "skills").glob(f"rs-{code[1:]}-*")
    return read_json(directory / "assets/example.json")


def source(ident, text, *, study=None, origin=None, **fields):
    return {"id": ident, "version": "1", "study_id": study or ident, "kind": "synthetic", "text": text,
            "policy": POLICY, "origin_id": origin or ident, **fields}


def record(log, code, data):
    result = skill(code)(data)
    log.append({"skill": code, "input": data, "output": result})
    return result


def qualitative():
    log = []
    episode = [
        ("Q1", "night", "I call the lead because the handover screen says ready while rework remains.", "new vendor"),
        ("Q2", "day", "The portal opened, but I still call the lead because approvals might have changed.", "known vendor"),
        ("Q3", "day", "The lead signed the form and I accepted the handover without a call.", "regular transfer"),
        ("Q4", "night", "An inaccessible file held the approval. We brought the supervisor in on a parallel call.", "new vendor"),
        ("Q5", "late", "I checked the lead's tracked acknowledgment then handed over without phoning.", "known vendor"),
    ]
    design = example("R002")
    design["decision"] = "Retain the callback, improve visible responsibility, or test both for urgent handover."
    design["questions"][0]["text"] = "Under what conditions do responders seek a second acknowledgment?"
    record(log, "R002", design)
    sources = [source(key, body, modality="transcript", study="callback-interviews", origin="interview-cohort")
               for key, _, body, _ in episode]
    segments = [{"id": key, "source_id": key, "source_version": "1", "start": 0, "end": len(body),
                 "kind": "quote", "text": body, "verification": "verified"}
                for key, _, body, _ in episode]
    extracted = record(log, "R010", {**SCOPE, "sources": sources, "segments": segments})["evidence"]
    contexts = {key: (shift, context) for key, shift, _, context in episode}
    evidence = [row | {"case_id": contexts[row["id"]][0], "context": contexts[row["id"]][1],
                       "locator": f'characters {row["start"]}–{row["end"]}', "policy": POLICY} for row in extracted]
    coding = record(log, "R013", {**SCOPE, "method": "codebook", "unit": "account of acknowledgment",
        "rule_hints": True, "evidence": evidence,
        "codebook": {"version": "v1", "approved": True, "codes": [
            {"id": "contact", "definition": "Direct contact described", "includes": "Calling the authority",
             "excludes": "Completion without calling", "include_terms": ["call the lead", "parallel call"],
             "exclude_terms": ["without a call"]},
            {"id": "tracked_receipt", "definition": "Recorded affirmative acknowledgment",
             "includes": "Signed form or tracked acknowledgment", "excludes": "Screen status alone",
             "include_terms": ["signed the form", "tracked acknowledgment"], "exclude_terms": []},
        ]}})
    record(log, "R014", {**SCOPE, "question": "What makes a handover feel accountable?",
        "position": "The project team designed the status screen and may overstate its importance.",
        "evidence": evidence, "themes": [{"id": "T1", "name": "Making accountability visible",
            "concept": "Responders use acknowledgment to bind someone to the next action.",
            "scope": "Urgent vendor handovers under uncertain authority", "supports": ["Q1", "Q2", "Q4"],
            "complicates": ["Q3", "Q5"], "alternatives": [
                {"reading": "Responders treat unreliable status as a cue to verify again.",
                 "assumption": "The source of authority stays clear while data visibility changes.",
                 "implication": "Repair freshness and access before redesigning roles.", "evidence_ids": ["Q1", "Q4"]},
                {"reading": "A recognized authority matters more than the channel used.",
                 "assumption": "Tracked receipts establish accountability for familiar staff.",
                 "implication": "Make the current accountable actor visible and protect urgent escalation.",
                 "evidence_ids": ["Q2", "Q3", "Q5"]},
            ]}]})
    cells = [("night", "present", "named contact", ["Q1", "Q4"]),
             ("day", "present", "mixed account", ["Q2", "Q3"]),
             ("late", "present", "tracked receipt", ["Q5"])]
    record(log, "R015", {**SCOPE, "case_unit": "shift", "evidence": evidence,
        "cases": [{"id": shift, "organization": "Fictional site", "context": "different incoming staff"} for shift, *_ in cells],
        "dimensions": [{"id": "channel", "question": "What provided acknowledgment?", "meaning": "named acknowledgment"}],
        "cells": [{"case_id": shift, "dimension_id": "channel", "status": status, "value": value,
                   "evidence_ids": refs, "meaning": "named acknowledgment", "protocol": "interview probe"}
                  for shift, status, value, refs in cells]})
    challenge = example("R016")
    challenge["claim"].update(text="A callback is necessary for an accountable handover.")
    challenge["challenges"][0].update(locator="Q5 characters 0–68",
        description="Late shift used a traceable acknowledgment and did not make a callback.")
    record(log, "R016", challenge)
    record(log, "R058", {**SCOPE, "sources": sources, "evidence": extracted, "claims": [
        {"id": "only-call", "text": "All accountable handovers required a phone call.",
         "support": ["Q1", "Q2", "Q4"], "contradicts": ["Q3", "Q5"]}]})
    return {"project": "A · Qualitative research", "release": VERSION, "stages": log, "handoffs": [
        "R010 versioned locators become the R013/R014/R015 evidence rows. Each retains the original interview ID.",
        "R013 shows provisional retrieval hints. R014 interprets original records and countercases independently.",
        "R015 contextualizes channel differences by shift. R016 and R058 carry the negative cases into claim review."],
        "deliverable": "Keep two explanations under review. A stale interface may trigger callbacks, and a named authority "
                       "may remain necessary even with timely information. The late tracked receipt is a useful countercase. "
                       "Observe comparable urgent transfers across shifts before replacing the callback. Treat five fictional "
                       "accounts from one cohort as a demonstration of analysis, with no estimate of frequency.",
        "coding_state": coding.get("status")}


def enterprise():
    log = []
    events = example("R028")
    blueprint = example("R030")
    sid = blueprint["evidence"][0]["source_id"]
    brief = ("A contractor substitution can appear approved in the scheduling form while still lacking clearance "
             "from the site sponsor. A reviewer can request a scoped emergency approval for urgent access.")
    record(log, "R006", {**SCOPE, "question": "Who can grant a temporary badge and where is the state visible?",
        "sources": [source(sid, brief, study="badge-work")],
        "practices": [{"source_id": sid, "source_version": "1", "locator": "scenario paragraph",
                       "basis": "reported", "step": "The sponsor or authorized delegate confirms the substitution."}]})
    assumptions = example("R003")
    assumptions["decision"] = "Move badge approvals into a self-service portal or preserve assisted routing."
    assumptions["assumptions"][0].update(statement="Portal approval means permission to enter the site.",
                                         source_id=sid, locator="scenario paragraph")
    record(log, "R003", assumptions)
    record(log, "R028", events)
    record(log, "R030", blueprint)
    record(log, "R031", example("R031"))
    record(log, "R034", example("R034"))
    record(log, "R035", example("R035"))
    record(log, "R038", example("R038"))
    return {"project": "B · Enterprise strategic UX", "release": VERSION, "stages": log, "handoffs": [
        "The site access example frames a gap between approval on screen and operational clearance.",
        "Work reconstruction surfaces actors and disputed transitions before applying the service blueprint.",
        "The ontology treats approval status and approval authority as separate concepts. Opportunity and intervention "
        "artifacts retain their original scope, evidence, alternatives and owner roles."],
        "deliverable": "Preserve an assisted urgent route. Test clearer approval status separately from delegating authority. "
                       "Use completion and repeat-contact measures for ordinary requests, and missed urgent access and "
                       "contractor burden as safeguards. The examples contain fictional evidence and illustrative thresholds."}


def archive():
    log = []
    graph = example("R057")
    graph["nodes"].append({"id":"concept","kind":"concept","label":"handover authorization",
                           "aliases":["clearance routing", "credential mismatch"],"source_id":"terms",
                           "source_version":"1","locator":"governed terminology table","policy":POLICY})
    graph["edges"][4].update({"to":"concept"})
    graph["nodes"].append({"id":"authority-finding","kind":"finding","label":"Authority to clear a handover",
                           "source_id":"b","source_version":"1","locator":"walkthrough line 1","policy":POLICY})
    graph["edges"].append({"id":"authority-concept","from":"authority-finding","to":"concept","relation":"applies_to",
                           "source_id":"b","source_version":"1","locator":"walkthrough line 1",
                           "assertion":"reported","asserted_by":"walkthrough team","policy":POLICY})
    prepared = record(log, "R072", SCOPE | {"sources": [row | {"format":"text"} for row in graph["sources"]]})
    query = {**SCOPE,"sources":graph["sources"],"query":"clearance routing"}
    record(log, "R061", query)
    record(log, "R061", query | {"retrieval_mode":"hybrid","nodes":graph["nodes"],"edges":graph["edges"]})
    record(log, "R057", graph | {"corrections":[{"id":"finding"}]})
    studies = [{"id":name,"origin_id":"shared-shifts","availability":"synthetic","method":method,
                "population":"handover staff","context":context,"date":date,"version":"1"}
               for name, method, context, date in [("a","interviews","night","2025-01-15"),
                                                   ("b","walkthrough","day","2026-02-15")]]
    findings = [{"id":"early","study_id":"a","concept":"approval latency","definition":"time to clearance",
                 "direction":"delayed","locator":"a v1 line 1","layer":"simulation","content":graph["sources"][0]["text"]},
                {"id":"later","study_id":"b","concept":"approval latency","definition":"time to clearance",
                 "direction":"variable","locator":"b v1 line 1","layer":"simulation","content":graph["sources"][1]["text"]}]
    record(log, "R019", {"question":"Is a credential issue the likely constraint across both periods?",
        "studies":studies,"findings":findings,"sample_relationships":[{"study_ids":["a","b"],
        "relationship":"overlapping","locator":"shared shift roster"}],"interpretations":[
            {"id":"system","mechanism":"Credential mismatch delays clearance on affected shifts.",
             "condition":"Approver has recognized authority and sufficient staffing.",
             "discriminating_observation":"Same staffing and cases before and after credential correction.",
             "support_ids":["early"],"counter_ids":["later"]},
            {"id":"authority","mechanism":"Uneven authority coverage generates variable dwell time.",
             "condition":"Policy changes redistribute permission to clear handovers.",
             "discriminating_observation":"Compare moves of approval rights while technical credentials remain fixed.",
             "support_ids":["later"],"counter_ids":["early"]}]})
    trace = example("R059")
    record(log, "R059", trace)
    return {"project": "C · Research knowledge architecture", "release":VERSION,"stages":log,
            "intake_keys": sorted(prepared),
            "deliverable":"Retrieve dated evidence with attributable paths and mark the summary as a derivative. "
                          "The same cohort appears in two protocols. Test credential failures and authority coverage "
                          "as competing explanations; changes in shift, protocol and date constrain interpretation."}


def _synthesis_from_archive():
    request = next(item["input"] for item in archive()["stages"] if item["skill"] == "R019").copy()
    request.pop("question")
    return request


def orchestration():
    log = []
    baseline = example("R070")
    find = baseline["stages"][0] | {"id":"retrieve","artifact":"authorized_handover_records"}
    critique = example("R063")
    critique["decision"] = "Decide whether to replace a second clearance check."
    critique["coverage"]["inaccessible_sources"] = ["overnight contractor observations"]
    critique["claims"][0].update(text="The new status field removes the need for the second check.")
    review = {"id":"challenge","artifact":"challenge_register","owner":"method reviewer","skill_id":"R063",
              "policy":POLICY,"input":critique,"requires_output":["challenge_ledger"]}
    synthesis = _synthesis_from_archive()
    final = {"id":"decision_review","artifact":"decision_evidence_packet","owner":"lead practitioner","skill_id":"R019",
             "policy":POLICY,"input":synthesis,"review_gate":True,"depends_on":["retrieve","challenge"],
             "handoffs":[{"stage":"retrieve","field":"query","into":"question"},
                         {"stage":"retrieve","field":"hits","into":"retrieved_hits"},
                         {"stage":"challenge","field":"challenge_ledger","into":"method_challenge"}],
             "requires_output":["comparisons","handoff_context"]}
    record(log,"R070",{"request":"Search the archive and synthesize findings before deciding whether to change handover."})
    plan = baseline | {"request":"Investigate whether to replace an additional approval check in urgent handover.",
                       "consequential":True,"stages":[find,review,final]}
    independent = record(log,"R070",plan)
    approvals = {"decision_review": {"reviewer": "fictional lead practitioner",
                 "digest": independent["stages"]["decision_review"]["review_digest"]}}
    missing = {**plan,"checkpoint":independent["checkpoint"],"review_receipts":approvals,
               "sources":[row | {"withdrawn":True} if row["id"] == "a" else row for row in plan["sources"]]}
    record(log,"R070",missing)
    completed = record(log,"R070",plan | {"checkpoint":independent["checkpoint"],"review_receipts":approvals})
    return {"project":"D · Resumable research coordination","release":VERSION,"stages":log,
            "deliverable":"Use two independently scoped research stages, then hold the synthesis for the named practitioner. "
                          "A withdrawn source blocks its path on replay; the critique survives. Jurisdiction over approval "
                          "and missing overnight observations remain open for the practitioner. The review receipt here is "
                          "fictional and exercises handoff behavior.",
            "observed_completion":completed["status"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    for slug, build in (("a-qualitative",qualitative),("b-strategic-ux",enterprise),
                        ("c-knowledge",archive),("d-orchestration",orchestration)):
        file = DEMO / "results" / f"{slug}.json"
        raw = json.dumps(build(), ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False) + "\n"
        if args.verify:
            if raw != file.read_text():
                raise SystemExit(f"replay differs: {file.name}")
        else:
            file.write_text(raw)
        print(file.name, fingerprint(raw)[:12])


if __name__ == "__main__":
    main()
