"""Local, deterministic research infrastructure checks for the six foundation skills."""

import csv
import io
import json
import re
from collections import Counter, defaultdict, deque
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from statistics import median

from .evidence import can_use, fingerprint


def _rows(data, field):
    rows = data.get(field, [])
    if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
        raise ValueError(f"{field} must be a list of records")
    return rows


def _text(item, key):
    value = item.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{key} must be a nonempty string")
    return value


def _ids(record, key):
    values = record.get(key, [])
    if not isinstance(values, list) or any(not isinstance(x, str) or not x for x in values):
        raise ValueError(f"{key} must be a list of nonempty identifiers")
    return values


def _index(rows, *, versioned=False):
    result = {}
    for row in rows:
        identifier = _text(row, "id")
        if versioned:
            identifier = (identifier, _text(row, "version"))
        if identifier in result:
            raise ValueError(f"duplicate record identity: {identifier!r}")
        result[identifier] = row
    return result


def _authorized(data):
    purpose, principal = _text(data, "purpose"), _text(data, "principal")
    sources = _index(_rows(data, "sources"), versioned=True)
    allowed = {
        key: row for key, row in sources.items()
        if can_use(row, purpose, principal)
    }
    return allowed, [{"id": key[0], "version": key[1], "reason": "policy_not_authorized"}
                     for key in sources if key not in allowed]


def _impacts(rows, changed):
    """Return the transitive downstream closure of explicit dependency records."""
    dependents = defaultdict(set)
    for identifier, row in _index(rows).items():
        for upstream in _ids(row, "inputs"):
            dependents[upstream].add(identifier)
    reached = set(changed)
    queue = deque(changed)
    while queue:
        for downstream in dependents[queue.popleft()] - reached:
            reached.add(downstream)
            queue.append(downstream)
    return sorted(reached - set(changed))


def _actions(affected, dispositions):
    known = _index(dispositions)
    result = []
    for identifier in affected:
        record = known.get(identifier, {})
        status = record.get("status", "pending")
        if status not in ("pending", "restricted", "removed", "rederived", "blocked"):
            raise ValueError(f"unknown disposition for {identifier}")
        reference = record.get("receipt")
        if status != "pending" and (not isinstance(reference, str) or not reference.strip()):
            raise ValueError(f"disposition {status} for {identifier} requires a receipt or blocker")
        result.append({"id": identifier, "status": status, "receipt": reference})
    return result


def _policy_date(raw, field):
    if not isinstance(raw, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", raw):
        raise ValueError(f"{field} must be a YYYY-MM-DD date")
    return date.fromisoformat(raw)


def _scope_restriction(policy, audience, as_of):
    """Remain within documented downstream audience and retention authority."""
    if audience and "audiences" not in policy:
        return "permission_pending", "audience_authority_unresolved"
    if audience and audience not in _ids(policy, "audiences"):
        return "denied", "audience_not_authorized"
    if "retain_through" in policy:
        through = _policy_date(policy["retain_through"], "retain_through")
        if as_of is None:
            return "permission_pending", "retention_review_date_required"
        if as_of > through:
            return "denied", "retention_window_closed"
    return None


def governance(data):
    purpose, principal = _text(data, "purpose"), _text(data, "principal")
    audience = _text(data, "audience") if "audience" in data else None
    as_of = _policy_date(data["as_of"], "as_of") if "as_of" in data else None
    processor = data.get("processor")
    if processor is not None and (not isinstance(processor, str) or not processor.strip()):
        raise ValueError("processor must be an explicit processor identifier")
    withdrawn = _ids(data, "withdrawn_ids")
    decisions = []
    for key, row in _index(_rows(data, "sources"), versioned=True).items():
        decision = {"id": key[0], "version": key[1], "reidentification_risk": "unassessed"}
        if key[0] in withdrawn:
            decision.update(status="denied", reason="withdrawn")
        elif not can_use(row, purpose, principal):
            decision.update(status="denied", reason="purpose_or_principal_not_authorized")
        elif restriction := _scope_restriction(row["policy"], audience, as_of):
            decision.update(status=restriction[0], reason=restriction[1],
                            action="Check the relevant release or retention authority with the owner.")
        elif processor and processor not in _ids(row["policy"], "processors"):
            decision.update(status="permission_pending", reason="processor_authority_unresolved",
                            action="Obtain a decision from the person authorized to approve reuse.")
        else:
            contextual_markers = _ids(row, "quasi_identifiers")
            if contextual_markers:
                decision.update(
                    status="review_required", reason="contextual_identifiers",
                    reidentification_risk="flagged",
                    action="Generalize or remove contextual combinations, or restrict the use.",
                    contextual_marker_count=len(contextual_markers),
                )
            else:
                decision.update(status="allowed_for_declared_scope", reason="policy_match")
        decisions.append(decision)
    affected = _impacts(_rows(data, "tracked_derivatives"), withdrawn)
    return {"decisions": decisions, "affected": _actions(affected, _rows(data, "dispositions")),
            "human_review": "Verify ownership, contextual privacy, and withdrawal outcomes with receipts."}


def _extract(source):
    """Parse supported supplied text; never normalize away original character offsets."""
    content = source.get("text")
    if not isinstance(content, str) or not content.strip():
        return None, "missing_content"
    text_format = source.get("text_format", "text")
    try:
        if text_format == "csv":
            return list(csv.reader(io.StringIO(content, newline=""), strict=True)), None
        if text_format == "json":
            return json.loads(content, parse_constant=_reject_constant, object_pairs_hook=_unique_json_keys), None
    except (ValueError, csv.Error):
        return None, "malformed_structured_text"
    if text_format in ("text", "markdown", "vtt"):
        return None, None
    return None, "unsupported_text_format"


def _reject_constant(value):
    raise ValueError(f"nonfinite JSON number: {value}")


def _unique_json_keys(pairs):
    value = {}
    for key, member in pairs:
        if key in value:
            raise ValueError("duplicate JSON member")
        value[key] = member
    return value


def pipeline(data):
    allowed, excluded = _authorized(data)
    previous = _index(_rows(data, "previous_manifest"), versioned=True)
    latest = _index(_rows(data, "prior_heads"))
    removed = _ids(data, "removed_ids")
    manifest, output, changes = [], [], []
    fingerprints, origins = defaultdict(list), defaultdict(list)
    for (identifier, version), row in allowed.items():
        if identifier in removed:
            excluded.append({"id": identifier, "version": version, "reason": "removed"})
            continue
        kind = _text(row, "kind")
        if kind not in ("primary", "historical_report", "synthetic"):
            raise ValueError(f"unknown source kind for {identifier}")
        parsed, error = _extract(row)
        if error:
            excluded.append({"id": identifier, "version": version, "reason": error})
            continue
        text = row["text"]
        digest = fingerprint(text)
        origin = row.get("origin_id")
        if origin is not None and (not isinstance(origin, str) or not origin):
            raise ValueError(f"origin_id must be an explicit identifier for {identifier}")
        entry = {
            "id": identifier, "version": version, "sha256": digest, "origin_id": origin,
            "completeness": "report_only" if kind == "historical_report" else "content_available",
            "study_id": row.get("study_id"), "format": row.get("format"),
            "study_date": row.get("study_date"), "sample_size": row.get("sample_size"),
            "consent_reference": row.get("consent_reference"),
        }
        old = previous.get((identifier, version))
        if old and old != entry:
            raise ValueError(f"immutable manifest conflict for {identifier}@{version}")
        prior = latest.get(identifier)
        if prior and (identifier, _text(prior, "version")) not in previous:
            raise ValueError(f"prior head for {identifier} requires the corresponding manifest")
        if old is None:
            changes.append({"id": identifier, "version": version,
                            "supersedes": prior["version"] if prior else None})
        ref = {"id": identifier, "version": version}
        fingerprints[digest].append(ref)
        if origin:
            origins[origin].append(ref)
        manifest.append(entry)
        record = dict(row)
        if row.get("text_format") in ("csv", "json"):
            record["parsed"] = parsed
        output.append(record)
    changed = removed + [row["id"] for row in changes if row["supersedes"] is not None]
    affected = _impacts(_rows(data, "tracked_derivatives"), changed)
    return {
        "sources": output, "manifest": manifest, "excluded": excluded, "changes": changes,
        "duplicates": [
            {"basis": basis, "sources": rows}
            for basis, groups in (("same_text", fingerprints), ("declared_shared_origin", origins))
            for rows in groups.values() if len(rows) > 1
        ],
        "affected": _actions(affected, _rows(data, "dispositions")),
    }


def _locator(row, source):
    if not source or not isinstance(source.get("text"), str):
        return None
    start, end = row.get("start"), row.get("end")
    if type(start) is int and type(end) is int and 0 <= start < end <= len(source["text"]):
        return source["text"][start:end]
    return None


def _alignment(plan, allowed_ids):
    source = _text(plan, "source_id")
    reference = _text(plan, "reference_id")
    result = {"source_id": source, "reference_id": reference, "offset_ms": None}
    if source not in allowed_ids or reference not in allowed_ids or source == reference:
        return result | {"status": "unresolved", "reason": "source_pair_unavailable_or_invalid"}
    tolerance = plan.get("tolerance_ms")
    if type(tolerance) is not int or tolerance < 0:
        raise ValueError("alignment tolerance_ms must be a nonnegative integer")
    correspondences = set()
    for anchor in _rows(plan, "anchors"):
        local, remote = anchor.get("local_ms"), anchor.get("reference_ms")
        if (anchor.get("verified") is True and type(local) is int and type(remote) is int
                and min(local, remote) >= 0):
            correspondences.add((local, remote))
    offsets = [remote - local for local, remote in correspondences]
    local_marks = {local for local, _ in correspondences}
    reference_marks = {remote for _, remote in correspondences}
    if len(local_marks) < 2 or len(reference_marks) < 2:
        return result | {"status": "unresolved", "reason": "insufficient_distinct_verified_anchors"}
    if len(local_marks) != len(correspondences) or len(reference_marks) != len(correspondences):
        return result | {"status": "unresolved", "reason": "conflicting_anchor_pairs"}
    offset = median(offsets)
    residual = max(abs(delta - offset) for delta in offsets)
    if residual > tolerance:
        return result | {"status": "unresolved", "reason": "anchor_residual_exceeds_tolerance",
                         "max_residual_ms": residual}
    return result | {"status": "aligned", "offset_ms": offset, "max_residual_ms": residual,
                     "verified_anchors": len(correspondences), "basis": "constant_offset_on_verified_anchors"}


_VTT_TIME = re.compile(r"(?:(\d{2,}):)?([0-5][0-9]):([0-5][0-9])\.(\d{3})")


def _timeline_ms(stamp):
    match = _VTT_TIME.fullmatch(stamp)
    if match is None:
        raise ValueError("invalid WebVTT timestamp")
    hours, minutes, seconds, milliseconds = (int(piece or 0) for piece in match.groups())
    return ((hours * 60 + minutes) * 60 + seconds) * 1000 + milliseconds


def _vtt_cues(source):
    """Return literal cue-body locators without interpreting tags or speaker labels."""
    content = source.get("text")
    if not isinstance(content, str):
        raise ValueError("WebVTT extraction requires source text")
    line_end = r"(?:\r\n|(?<!\r)\n|\r(?!\n))"
    separator = re.compile(rf"{line_end}[ \t]*{line_end}(?:{line_end})*")
    header = re.match(r"\A\ufeff?WEBVTT(?:[ \t][^\r\n]*)?(?=\r|\n|$)", content)
    if not header:
        raise ValueError("missing WebVTT header")
    first = separator.search(content, header.end())
    if first is None:
        return []
    cues = []
    position = first.end()
    while position < len(content):
        next_block = separator.search(content, position)
        stop = next_block.start() if next_block else len(content)
        block = content[position:stop].rstrip("\r\n")
        lines = block.splitlines(keepends=True)
        first_line = lines[0].strip() if lines else ""
        if lines and first_line not in {"NOTE", "STYLE", "REGION"} and not first_line.startswith(("NOTE ", "NOTE\t")):
            time_line = 0 if "-->" in first_line else 1
            fields = lines[time_line].strip().split() if time_line < len(lines) else []
            if len(fields) < 3 or fields[1] != "-->" or time_line + 1 >= len(lines):
                raise ValueError("malformed WebVTT cue")
            start_ms, end_ms = _timeline_ms(fields[0]), _timeline_ms(fields[2])
            if end_ms <= start_ms:
                raise ValueError("WebVTT cue ends before or at its start")
            start = position + sum(len(line) for line in lines[:time_line + 1])
            end = position + len(block)
            cues.append({
                "source_id": source["id"], "source_version": source["version"], "start": start, "end": end,
                "start_ms": start_ms, "end_ms": end_ms, "text": content[start:end],
                "speaker": None, "verification": "pending",
            })
        if next_block is None:
            break
        position = next_block.end()
    return cues


def multimodal(data):
    allowed, excluded = _authorized(data)
    evidence, unresolved = [], []
    valid_kind = {"quote", "observation", "paraphrase", "interpretation", "reported_action"}
    for identifier, segment in _index(_rows(data, "segments")).items():
        key = (_text(segment, "source_id"), _text(segment, "source_version"))
        row = allowed.get(key)
        exact = _locator(segment, row)
        kind = _text(segment, "kind")
        if kind not in valid_kind:
            raise ValueError(f"unsupported evidence kind: {kind}")
        if exact is None:
            unresolved.append({"id": identifier, "reason": "source_or_locator_unavailable"})
            continue
        supplied = segment.get("text")
        verification = segment.get("verification", "pending")
        if kind == "quote" and (supplied != exact or verification != "verified"):
            reason = "quote_mismatch" if supplied is not None and supplied != exact else "quote_unverified"
            unresolved.append({"id": identifier, "reason": reason})
            continue
        source_modality = row.get("modality")
        supplied_modality = segment.get("modality")
        if source_modality not in (None, "unknown") and supplied_modality not in (None, source_modality):
            unresolved.append({"id": identifier, "reason": "source_modality_conflict"})
            continue
        modality = source_modality if source_modality not in (None, "unknown") else supplied_modality or "unknown"
        if kind == "observation" and modality in {"audio", "transcript"}:
            if source_modality != "audio" or segment.get("behavior_channel") != "audible":
                kind = "reported_action"
        speaker = None if segment.get("overlap") or segment.get("speaker_uncertain") else segment.get("speaker")
        if segment.get("overlap") or segment.get("speaker_uncertain"):
            unresolved.append({"id": identifier, "reason": "speaker_attribution_unresolved"})
        evidence.append({
            "id": identifier, "source_id": key[0], "source_version": key[1],
            "start": segment["start"], "end": segment["end"], "kind": kind,
            "text": exact if supplied is None else _text(segment, "text"),
            "modality": modality, "speaker": speaker, "verification": verification,
            "study_id": row.get("study_id"), "session_id": row.get("session_id"),
            "extraction_method": segment.get("extraction_method", "supplied_text_locator"),
        })
    versions = Counter(key[0] for key in allowed)
    alignments = [_alignment(plan, {key for key, n in versions.items() if n == 1})
                  for plan in _rows(data, "alignments")]
    cues = []
    for key, source in allowed.items():
        if source.get("text_format") == "vtt":
            try:
                cues.extend(_vtt_cues(source))
            except ValueError:
                unresolved.append({"id": key[0], "version": key[1], "reason": "malformed_webvtt"})
    return {"evidence": evidence, "unresolved": unresolved, "excluded": excluded,
            "alignments": alignments, "cues": cues}


def _number_check(record):
    if not isinstance(record, dict):
        return "invalid_denominator_or_count"
    try:
        count = Decimal(str(record["count"]))
        total = Decimal(str(record["total"]))
        stated = Decimal(str(record["stated_percent"]))
        tolerance = Decimal(str(record.get("tolerance_pp", "0.1")))
        if (not all(n.is_finite() for n in (count, total, stated, tolerance))
                or count < 0 or total <= 0 or count > total or stated < 0 or stated > 100 or tolerance < 0
                or count != count.to_integral_value() or total != total.to_integral_value()):
            return "invalid_denominator_or_count"
        if abs(count * 100 - stated * total) > tolerance * total:
            return "percentage_mismatch"
        return "arithmetic_match"
    except (KeyError, InvalidOperation, TypeError):
        return "invalid_denominator_or_count"


def _declared_scope(claim, source_evidence):
    required = ("population", "unit")
    optional = ("period", "construct")
    left, right = claim.get("scope"), source_evidence.get("scope")
    if not isinstance(left, dict) or not isinstance(right, dict):
        return "denominator_scope_unverified"
    for dimension in required + optional:
        if dimension not in required and dimension not in left and dimension not in right:
            continue
        available = tuple(item.get(dimension) for item in (left, right))
        if any(not isinstance(value, str) or not value.strip() for value in available):
            return "denominator_scope_unverified"
        if available[0] != available[1]:
            return "denominator_scope_mismatch"
    return "declared_scope_matches"


def audit_claims(data):
    allowed, _ = _authorized(data)
    evidence = _index(_rows(data, "evidence"))
    ledger, critical = [], []
    for identifier, claim in _index(_rows(data, "claims")).items():
        support_refs, counter_refs = _ids(claim, "support"), _ids(claim, "contradicts")
        issues, origins, traces = [], set(), {"support": [], "contradicts": []}
        if set(support_refs) & set(counter_refs):
            issues.append({"code": "reference_in_both_channels"})
        for channel, references in (("support", support_refs), ("contradicts", counter_refs)):
            for ref in dict.fromkeys(references):
                record = evidence.get(ref, {})
                key = (record.get("source_id"), record.get("source_version"))
                source = allowed.get(key)
                excerpt = _locator(record, source)
                if excerpt is None:
                    issues.append({"code": "source_or_locator_unavailable", "evidence_id": ref})
                    continue
                if record.get("kind") == "quote" and excerpt != record.get("text"):
                    issues.append({"code": "quotation_mismatch", "evidence_id": ref})
                    continue
                if not isinstance(record.get("text"), str) or not record["text"].strip():
                    issues.append({"code": "missing_evidence_text", "evidence_id": ref})
                    continue
                origin = source.get("origin_id")
                if channel == "support" and isinstance(origin, str) and origin:
                    origins.add(origin)
                traces[channel].append({
                    "evidence_id": ref, "source_id": key[0], "source_version": key[1],
                    "start": record["start"], "end": record["end"], "source_kind": source.get("kind"),
                })
        if "calculation" in claim:
            calculation = claim["calculation"]
            numeric = _number_check(calculation)
            if numeric != "arithmetic_match":
                issues.append({"code": numeric})
            if isinstance(calculation, dict) and "denominator_evidence_id" in calculation:
                ref = _text(calculation, "denominator_evidence_id")
                if ref not in {trace["evidence_id"] for trace in traces["support"]}:
                    issues.append({"code": "denominator_evidence_not_linked", "evidence_id": ref})
                elif (declared := _declared_scope(claim, evidence[ref])) != "declared_scope_matches":
                    issues.append({"code": declared, "evidence_id": ref})
        codes = [issue["code"] for issue in issues]
        for code in codes:
            critical.append({"claim_id": identifier, "code": code})
        usable = traces["support"]
        ceiling = "unavailable"
        if usable:
            ceiling = ("report_only" if all(trace["source_kind"] == "historical_report" for trace in usable)
                       else "synthetic_only" if all(trace["source_kind"] == "synthetic" for trace in usable)
                       else "inspect_available_sources")
        ledger.append({
            "claim_id": identifier, "original_text": _text(claim, "text"), "traces": traces,
            "declared_origin_count": len(origins), "declared_origins": sorted(origins),
            "independent_participant_count": None, "evidence_ceiling": ceiling,
            "status": "blocked" if issues else "unverifiable" if not usable else "method_review_required",
            "issues": issues,
            "downstream_revisions": _ids(claim, "downstream_artifacts"),
        })
    return {"ledger": ledger, "critical_failures": critical,
            "human_review": "Check meaning, context, sampling, contrary evidence, and final wording."}


def _activity_clock(row, field):
    """Read only explicitly reported input-use or output-availability times."""
    if field not in row:
        return None
    value = _text(row, field)
    try:
        clock = datetime.fromisoformat(value[:-1] + "+00:00" if value.endswith("Z") else value)
    except ValueError as exc:
        raise ValueError(f"{field} requires an ISO 8601 timestamp with a UTC offset") from exc
    if clock.utcoffset() is None:
        raise ValueError(f"{field} requires an ISO 8601 timestamp with a UTC offset")
    return clock


def provenance(data):
    entities = _index(_rows(data, "entities"))
    for entity in entities.values():
        _text(entity, "version")
    activities = _rows(data, "activities")
    _index(activities)
    claimed_outputs = set()
    dependencies, gaps, recorded = [], [], []
    for row in activities:
        identifier = _text(row, "id")
        status, basis = _text(row, "status"), _text(row, "basis")
        actor, operation = _text(row, "actor"), _text(row, "operation")
        inputs, outputs = _ids(row, "inputs"), _ids(row, "outputs")
        if status not in ("succeeded", "failed", "manual_override", "unknown"):
            raise ValueError(f"unsupported activity status: {status}")
        if basis not in ("observed", "reconstructed"):
            raise ValueError(f"unsupported activity basis: {basis}")
        if (status in ("failed", "unknown") and outputs
                or set(inputs) & set(outputs) or claimed_outputs.intersection(outputs)
                or len(set(outputs)) != len(outputs)):
            raise ValueError(f"invalid generated artifact versions for {identifier}")
        if missing := set(inputs + outputs) - entities.keys():
            raise ValueError(f"{identifier} refers to unknown entities: {sorted(missing)}")
        for key, needed in (("tool_version", row.get("requires_tool_version")),
                            ("model", row.get("requires_model"))):
            if needed is True and not row.get(key):
                gaps.append({"activity_id": identifier, "missing": key})
        if basis == "reconstructed":
            gaps.append({"activity_id": identifier, "missing": "contemporaneous_record"})
        claimed_outputs.update(outputs)
        dependencies.extend({"id": output, "inputs": inputs} for output in outputs)
        recorded.append({
            "id": identifier, "status": status, "basis": basis, "actor": actor, "operation": operation,
            "inputs": [{"id": key, "version": entities[key]["version"]} for key in inputs],
            "outputs": [{"id": key, "version": entities[key]["version"]} for key in outputs],
            "timestamp": row.get("timestamp"), "tool_version": row.get("tool_version"),
            "model": row.get("model"), "review_status": row.get("review_status", "pending"),
            "failure_code": row.get("failure_code"), "access_scope": row.get("access_scope"),
            "declared_rationale_ref": row.get("declared_rationale_ref"),
        })
    available = set(entities) - claimed_outputs
    clocks = {}
    observed_rows = _index(activities)
    for row in recorded:
        if any(entity["id"] not in available for entity in row["inputs"]):
            raise ValueError(f"activity order or lineage cycle at {row['id']}")
        metadata = observed_rows[row["id"]]
        if row["basis"] == "observed":
            used_at = _activity_clock(metadata, "inputs_used_at")
            available_at = _activity_clock(metadata, "outputs_available_at")
            if used_at is not None:
                row["inputs_used_at"] = metadata["inputs_used_at"]
                for entity in row["inputs"]:
                    entity_id = entity["id"]
                    if entity_id in clocks and used_at < clocks[entity_id][0]:
                        gaps.append({"activity_id": row["id"], "missing": "chronological_lineage_consistency",
                                     "entity_id": entity_id, "producer_activity_id": clocks[entity_id][1]})
            if available_at is not None:
                row["outputs_available_at"] = metadata["outputs_available_at"]
                for entity in row["outputs"]:
                    clocks[entity["id"]] = (available_at, row["id"])
        available.update(entity["id"] for entity in row["outputs"])
    changed = _ids(data, "changed_ids")
    if unknown := set(changed) - entities.keys():
        raise ValueError(f"unknown changed entities: {sorted(unknown)}")
    return {"activities": recorded, "affected": _impacts(dependencies, changed), "gaps": gaps,
            "repeatability": "limited_by_record_gaps" if gaps else "trace_available_replay_unverified"}


def _compatibility(row):
    previous, candidate = _text(row, "previous_version"), _text(row, "candidate_version")
    required = _ids(row, "consumer_fields")
    prior = row.get("handoff")
    mapping = row.get("migration", {})
    if (not isinstance(prior, dict) or not isinstance(mapping, dict)
            or any(not isinstance(v, str) or not v for v in mapping.values())):
        raise ValueError("compatibility requires a handoff object and a string-key migration map")
    if len(set(mapping.values())) != len(mapping):
        raise ValueError("migration destinations must be unique")
    projected = {}
    collision = False
    for key, value in prior.items():
        output_key = mapping.get(key, key)
        if output_key in projected:
            collision = True
        projected[output_key] = value
    migrated = bool(mapping)
    missing = sorted(set(required) - projected.keys())
    readback = row.get("consumer_readback")
    mismatches = []
    if "consumer_readback" in row:
        if not isinstance(readback, dict):
            raise ValueError("consumer_readback must be an object")
        mismatches = sorted(
            field for field in set(required)
            if field not in readback or field not in projected or
            json.dumps(readback[field], sort_keys=True, allow_nan=False) !=
            json.dumps(projected[field], sort_keys=True, allow_nan=False)
        )
    verified = not collision and not missing and bool(required) and (not migrated or previous != candidate)
    return {"status": "field_handoff_pass" if verified and not mismatches else "field_handoff_blocked",
            "missing_fields": missing, "migration_collision": collision, "migrated": migrated,
            "versioned": previous != candidate,
            "consumer_readback_status": (
                "unmeasured" if readback is None else "mismatch" if mismatches else "matches"
            ),
            "readback_mismatches": mismatches}


def skill_maintenance(data):
    package = data.get("package")
    if not isinstance(package, dict):
        raise ValueError("package metadata is required")
    name, description = _text(package, "name"), _text(package, "description")
    structure_ok = (
        len(name) <= 64 and re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name) is not None
        and len(description) <= 1024 and name == package.get("folder", name)
    )
    cases, seen_candidates = [], set()
    for identifier, case in _index(_rows(data, "activation_observations")).items():
        expected = case.get("expected")
        previous, revised = case.get("previous"), case.get("revised")
        if type(expected) is not bool or type(previous) is not bool or type(revised) is not bool:
            raise ValueError(f"{identifier} requires explicit boolean expected, previous, and revised values")
        seen_candidates.add(expected)
        cases.append({"id": identifier, "expected": expected,
                      "previous_pass": previous == expected, "revised_pass": revised == expected})
    routing = ("unmeasured_or_one_sided" if seen_candidates != {False, True}
               else "observed_pass" if all(case["revised_pass"] for case in cases) else "observed_failure")
    compatibility = data.get("compatibility")
    if compatibility is not None and not isinstance(compatibility, dict):
        raise ValueError("compatibility must be an object")
    operational_checks = data.get("operations", {})
    if not isinstance(operational_checks, dict):
        raise ValueError("operations must be an object")
    failed_steps = _ids(operational_checks, "failed_steps")
    missing_inputs = _ids(operational_checks, "missing_inputs")
    retained = _ids(operational_checks, "partial_artifact_ids")
    field_check = _compatibility(compatibility) if compatibility is not None else None
    partial = bool(failed_steps or missing_inputs)
    blocked = (not structure_ok or routing != "observed_pass" or partial
               or (field_check is not None and field_check["status"] != "field_handoff_pass"))
    return {"structure_ok": structure_ok, "routing": routing, "activation_cases": cases,
            "compatibility": field_check, "failed_steps": failed_steps, "missing_inputs": missing_inputs,
            "run_status": "partial" if partial else "no_reported_failure",
            "retained_partial_artifact_ids": retained,
            "release_status": "blocked" if blocked else "pending_independent_review",
            "next_action": (
                "Retain artifacts and retry the failed step only when inputs and authority exist."
                if partial else "Review remaining behavioral, methodological, and release evidence."
            )}


HANDLERS = {
    "R010": multimodal, "R058": audit_claims, "R059": provenance,
    "R062": governance, "R072": pipeline, "R076": skill_maintenance,
}
