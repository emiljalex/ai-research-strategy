"""Versioned text evidence and explicit use-policy checks.

Offsets are zero-based Unicode code points into the untouched source text.
The caller supplies an already verified principal and purpose.
"""

from hashlib import sha256


SOURCE_KINDS = {"primary", "historical_report", "synthetic"}
EVIDENCE_KINDS = {"quote", "observation", "paraphrase", "interpretation", "reported_action"}


def fingerprint(text):
    if not isinstance(text, str):
        raise ValueError("fingerprint requires text")
    return sha256(text.encode("utf-8")).hexdigest()


def can_use(source, purpose, principal):
    """Fail closed for missing, malformed, withdrawn or nonmatching policies."""
    if not isinstance(source, dict) or source.get("withdrawn") is True:
        return False
    policy = source.get("policy")
    if not isinstance(policy, dict) or policy.get("withdrawn") is True:
        return False
    for value, name in ((purpose, "purposes"), (principal, "principals")):
        allowed = policy.get(name)
        if type(value) is not str or not value or not isinstance(allowed, list):
            return False
        if not all(type(entry) is str and entry.strip() for entry in allowed):
            return False
        if value not in allowed:
            return False
    return True


def _text(record, field):
    value = record.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be nonempty text")
    return value


def _rows(bundle, name, keys):
    items = bundle.get(name, [])
    if not isinstance(items, list):
        raise ValueError(f"{name} must be an array")
    index = {}
    for item in items:
        if not isinstance(item, dict):
            raise ValueError(f"{name} requires object records")
        values = tuple(_text(item, key) for key in keys)
        key = values[0] if len(values) == 1 else values
        if key in index:
            raise ValueError(f"{name} contains a duplicate key {key!r}")
        index[key] = item
    return index


def _check_refs(ids, known, label):
    if not isinstance(ids, list) or any(not isinstance(item, str) for item in ids):
        raise ValueError(f"{label} must be a list of identifiers")
    if len(set(ids)) != len(ids) or any(item not in known for item in ids):
        raise ValueError(f"{label} contains duplicate or unresolved identifiers")


def _validate_supersession(sources):
    for source_key in sources:
        seen = {source_key}
        version = sources[source_key].get("supersedes_version")
        while version is not None:
            related = (source_key[0], version)
            if not isinstance(version, str) or related not in sources or related in seen:
                raise ValueError(f"invalid version lineage for {source_key!r}")
            if sources[related]["study_id"] != sources[source_key]["study_id"]:
                raise ValueError(f"study changed across source versions for {source_key!r}")
            seen.add(related)
            version = sources[related].get("supersedes_version")


def validate_bundle(bundle, purpose=None, principal=None):
    """Check referential integrity, use permissions and verbatim evidence."""
    if not isinstance(bundle, dict) or bundle.get("schema_version") != "1.0.0":
        raise ValueError("expected evidence schema version 1.0.0")
    studies = _rows(bundle, "studies", ("id",))
    sources = _rows(bundle, "sources", ("id", "version"))
    sessions = _rows(bundle, "sessions", ("id",))
    evidence = _rows(bundle, "evidence", ("id",))
    claims = _rows(bundle, "claims", ("id",))
    for key, source in sources.items():
        if _text(source, "study_id") not in studies:
            raise ValueError(f"unresolved source study for {key!r}")
        if _text(source, "kind") not in SOURCE_KINDS or not isinstance(source.get("text"), str):
            raise ValueError(f"invalid source record {key!r}")
        if "sha256" in source and source["sha256"] != fingerprint(source["text"]):
            raise ValueError(f"source fingerprint mismatch for {key!r}")
        if not can_use(source, purpose, principal):
            raise ValueError(f"source unavailable for requested use {key!r}")
    _validate_supersession(sources)
    for session_id, session in sessions.items():
        if _text(session, "study_id") not in studies:
            raise ValueError(f"unresolved session study for {session_id}")
    for evidence_id, record in evidence.items():
        key = (_text(record, "source_id"), _text(record, "source_version"))
        source = sources.get(key)
        if source is None:
            raise ValueError(f"unresolved source version for {evidence_id}")
        kind = _text(record, "kind")
        excerpt = _text(record, "text")
        start, end = record.get("start"), record.get("end")
        if kind not in EVIDENCE_KINDS:
            raise ValueError(f"invalid evidence kind for {evidence_id}")
        if type(start) is not int or type(end) is not int or not (0 <= start < end <= len(source["text"])):
            raise ValueError(f"invalid evidence locator for {evidence_id}")
        if kind == "quote" and source["text"][start:end] != excerpt:
            raise ValueError(f"quotation mismatch for {evidence_id}")
        session_id = record.get("session_id")
        if session_id is not None and (
            not isinstance(session_id, str) or session_id not in sessions
            or sessions[session_id]["study_id"] != source["study_id"]
        ):
            raise ValueError(f"invalid session link for {evidence_id}")
    for claim_id, claim in claims.items():
        _text(claim, "text")
        support, challenge = claim.get("support"), claim.get("contradicts")
        _check_refs(support, evidence, f"{claim_id} support")
        _check_refs(challenge, evidence, f"{claim_id} challenges")
        if set(support) & set(challenge):
            raise ValueError(f"{claim_id} assigns the same evidence conflicting roles")
    return {"studies": len(studies), "sources": len(sources), "sessions": len(sessions),
            "evidence": len(evidence), "claims": len(claims)}
