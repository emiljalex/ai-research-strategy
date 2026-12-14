"""Migrate a documented legacy handoff through the real evidence consumer."""

from . import CONTRACT
from .evidence import validate_bundle


LEGACY = "research-evidence/findings-v1"


def migrate_evidence(bundle, purpose, principal):
    """Validate and re-encode the legacy claims bucket without mutating input.

    The legacy contract uses the current evidence record types. Its claim
    collection is named findings. Source payloads remain subject to consumer
    access checks and exact evidence locator validation.
    """
    if bundle.get("schema_version") != LEGACY:
        raise ValueError(f"expected legacy evidence schema {LEGACY}")
    if "claims" in bundle or not isinstance(bundle.get("findings"), list):
        raise ValueError("expected an unambiguous legacy findings collection")
    migrated = {key: value for key, value in bundle.items() if key != "findings"}
    migrated.update(schema_version=CONTRACT, claims=bundle["findings"])
    counts = validate_bundle(migrated, purpose, principal)
    return {"previous_version": LEGACY, "candidate_version": CONTRACT,
            "consumer": "research_skills.evidence.validate_bundle",
            "validated_counts": counts, "bundle": migrated}
