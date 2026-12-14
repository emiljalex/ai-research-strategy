"""Prepare a bounded, reviewable decision packet from a declared local archive."""

import json
from pathlib import Path

from . import CONTRACT, VERSION
from .evidence import fingerprint, validate_bundle
from .imports import import_manifest
from .registry import skill
from .synthesis import _resolve_reuse_lineage


def _text(data, field):
    value = data.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"pilot {field} must be nonempty text")
    return value


def _digest(payload):
    return fingerprint(json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
                                  allow_nan=False))


def _link_original_locators(excerpts, sources):
    """Map extracted text offsets back to page, slide, cell or text spans."""
    for excerpt in excerpts:
        key = (excerpt["source_id"], excerpt["source_version"])
        excerpt["original_locators"] = [
            {"original": locator["original"], "start": max(excerpt["start"], locator["start"]),
             "end": min(excerpt["end"], locator["end"])}
            for locator in sources[key]["original_locators"]
            if locator["end"] > excerpt["start"] and locator["start"] < excerpt["end"]
        ]


def run_archive_pilot(data, base):
    """Inspect only authorized sources and leave decision and method judgments in review."""
    identifier = _text(data, "pilot_id")
    dataset_class = _text(data, "dataset_class")
    if dataset_class not in {"synthetic", "approved_archive"}:
        raise ValueError("pilot dataset_class must be synthetic or approved_archive")
    authorization = None
    reviewer = data.get("reviewer")
    reviewer_kind = data.get("reviewer_kind", "unassigned")
    if dataset_class == "approved_archive":
        authorization = _text(data, "authorization_ref")
        reviewer = _text(data, "reviewer")
        if reviewer_kind not in {"model", "human"}:
            raise ValueError("pilot approved archive requires reviewer_kind model or human")
    elif reviewer_kind not in {"model", "human", "unassigned"}:
        raise ValueError("pilot reviewer_kind must be model, human or unassigned")
    purpose, principal = _text(data, "purpose"), _text(data, "principal")
    scope = {"purpose": purpose, "principal": principal}
    question = _text(data, "question")
    task = _text(data, "task")
    query = data.get("search_query", question)
    entries = data.get("entries")
    if not isinstance(entries, list) or not entries:
        raise ValueError("pilot entries must contain the declared archive sources")
    decision = data.get("decision", {})
    if not isinstance(decision, dict):
        raise ValueError("pilot decision input must be an object")
    stage_digests = {"manifest": _digest(data)}
    events = []

    def record(label, operation, output, inputs):
        stage_digests[label] = _digest(output)
        events.append({"id": label, "actor": "local Python pilot runner", "status": "succeeded",
                       "basis": "observed", "operation": operation, "inputs": inputs,
                       "outputs": [label], "tool_version": VERSION, "review_status": "pending"})
        return output

    framing = record("decision", "R001", skill("R001")({"brief": task, **decision}), ["manifest"])
    governance_args = {**scope, "sources": entries, "withdrawn_ids": data.get("withdrawn_ids", [])}
    governance_args.update({field: data[field] for field in ("processor", "audience", "as_of") if field in data})
    policy = record("access", "R062", skill("R062")(governance_args), ["manifest"])
    eligible = {(row["id"], row["version"]) for row in policy["decisions"]
                if row["status"] == "allowed_for_declared_scope"}
    eligible_sources = {(entry["id"], entry["version"]): entry for entry in entries
                        if (entry["id"], entry["version"]) in eligible}
    selected = list(_resolve_reuse_lineage(eligible_sources).values())
    if dataset_class == "approved_archive":
        for entry in selected:
            _text(entry, "expected_original_sha256")
    imported = record("imports", "local versioned text import", import_manifest(
        {**scope, "entries": selected, "require_scoped_reads": dataset_class == "approved_archive"},
        Path(base),
    ), ["manifest", "access"])
    inventory = record("inventory", "R072", skill("R072")({**scope, "sources": imported["sources"]}),
                       ["imports"])
    ingested_sources = {(row["id"], row["version"]): row for row in inventory["sources"]}
    by_version = _resolve_reuse_lineage(ingested_sources)
    sources = list(by_version.values())
    inherited_exclusions = len(eligible_sources) - len(selected) + len(ingested_sources) - len(by_version)
    source_request = {**scope, "sources": sources}
    retrieved = record("retrieval", "R061", skill("R061")({
        **source_request, "query": query, "radius": data.get("radius", 80),
    }), ["manifest", "inventory"])
    packet = skill("R069")({
        **source_request, "task_id": identifier, "task": task, "question": question,
        "output_contract": "Versioned excerpts, counterevidence and unresolved questions for researcher review",
        "required": data.get("required", []), "needed_evidence": data.get("needed_evidence", []),
        "max_chars": data.get("max_chars", 3000), "radius": data.get("radius", 80),
    })
    _link_original_locators(packet["evidence_packets"], by_version)
    record("context", "R069", packet, ["manifest", "inventory", "retrieval"])
    extracted = record("evidence", "R010", skill("R010")({
        **source_request, "segments": data.get("segments", []),
    }), ["manifest", "inventory"])
    claims = data.get("claims", [])
    audit = skill("R058")({
        **source_request, "evidence": extracted["evidence"], "claims": claims,
    })
    for claim in audit["ledger"]:
        for traces in claim["traces"].values():
            _link_original_locators(traces, by_version)
    record("audit", "R058", audit, ["manifest", "evidence", "context"])

    if audit["critical_failures"]:
        counts = None
        integrity_state = "blocked_critical_claim_issue"
        validation_error = None
    else:
        try:
            counts = validate_bundle({
                "schema_version": CONTRACT, "studies": data.get("studies", []),
                "sessions": data.get("sessions", []), "sources": sources,
                "evidence": extracted["evidence"], "claims": claims,
            }, **scope)
            integrity_state, validation_error = "validated_structure", None
        except ValueError as error:
            counts, integrity_state = None, "blocked_invalid_bundle"
            validation_error = str(error)
    integrity = record("validation", "validate_bundle", {
        "status": integrity_state, "error": validation_error, "counts": counts,
    }, ["manifest", "inventory", "evidence", "audit"])
    bound = {
        "dataset_class": dataset_class, "authorization_ref": authorization, "assigned_reviewer": reviewer,
        "reviewer_kind": reviewer_kind,
        "status": ("blocked_evidence_integrity" if counts is None else
                   "review_incomplete_evidence" if packet["status"] != "ready"
                   or inherited_exclusions or imported["exceptions"] or inventory["excluded"] or extracted["unresolved"] else
                   "review_incomplete_decision_context" if framing["status"] != "review_required" else
                   "method_review_required"),
        "method_review": "pending", "decision": "pending", "qualification": "pending",
    }
    handoff = record("handoff", "prepare local review", {
        "decision_frame": framing, "research_question": question, "context": packet,
        "claim_audit": audit, "disposition": bound,
    }, ["decision", "context", "audit", "validation"])
    lineage = skill("R059")({
        "entities": [{"id": label, "version": digest} for label, digest in stage_digests.items()],
        "activities": events, "changed_ids": ["manifest"],
    })
    return {
        "pilot_id": identifier, "implementation_version": VERSION, "contract_version": CONTRACT,
        "coverage": {"declared_sources": len(entries), "eligible": len(selected), "ingested": len(sources),
                     "inherited_lineage_exclusions": inherited_exclusions,
                     "policy_outcomes": {status: sum(row["status"] == status for row in policy["decisions"])
                                         for status in sorted({row["status"] for row in policy["decisions"]})},
                     "import_exceptions": imported["exceptions"], "inventory_exceptions": inventory["excluded"],
                     "segment_exceptions": extracted["unresolved"]},
        "source_fixity": [{key: row[key] for key in ("id", "version", "original_sha256", "sha256")}
                          for row in sources],
        "duplicate_groups": [
            {**group, "sources": visible}
            for group in inventory["duplicates"]
            if len(visible := [ref for ref in group["sources"] if (ref["id"], ref["version"]) in by_version]) > 1
        ],
        "retrieval": {"status": retrieved["status"], "matching_authorized_versions":
                      retrieved["matching_authorized_versions"]},
        "integrity": integrity, "reviewer_handoff": handoff,
        "process_provenance": {"manifest_sha256": stage_digests["manifest"], "stage_sha256": stage_digests,
                               "model": None, "trace": lineage},
    }
