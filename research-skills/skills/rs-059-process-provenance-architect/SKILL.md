---
name: rs-059-process-provenance-architect
description: Build or audit a versioned research run trace that explains transformations, responsible actors, failures, corrections, and downstream impacts. Use when a reviewer needs to reconstruct how a research artifact was produced.
metadata:
  skill-id: R059
  version: "0.2.0"
---

# Process Provenance Architect

Use for transformation lineage, reproduction boundaries, and change impact. Use R058 when the question is whether evidence supports the actual claim.

1. Begin with an audit question and identify the smallest set of consequential activities needed to answer it. Record version-specific entity IDs and actual actor, operation, status, timing, and evidence basis.
2. Preserve a failed operation as its own activity. Give a manual recovery a new activity and output entity. Record a retrospective reconstruction as reconstructed.
3. Supply `entities`, ordered `activities`, and optional `changed_ids` for a downstream impact query. See [event requirements](references/method.md).
4. Run `python3 -m research_skills run R059 input.json`. Reconcile any reported use of an input before its observed availability. Distinguish event times from job logging times. Retain the trace and its affected entity IDs without declaring repeatability until disputed links are verified.
5. Check that the trace answers the audit question without reproducing transcripts, internal reasoning, or unrelated participant data. Agree a retention and access policy with the owner.

Run the local companion with this [synthetic input](assets/example.json) to see the returned artifact.
