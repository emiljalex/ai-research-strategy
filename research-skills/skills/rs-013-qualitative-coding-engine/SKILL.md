---
name: rs-013-qualitative-coding-engine
description: Apply or revise a maintained qualitative codebook for deductive coding, descriptive content analysis, or team framework analysis. Calibrate close boundaries, preserve abstentions, and reprocess affected material without losing earlier coding.
metadata:
  skill-id: R013
  version: "0.3.0"
---

# Qualitative Coding Engine

Activate when someone needs to develop, apply, calibrate, or revise a controlled
classification scheme. For reflexive inquiry into patterned meaning, use R014.
For case comparisons with substantive contextual differences, use R015.

1. Confirm the analytic approach, approved purpose and reader, coding unit, context available to coders, and whether overlapping codes are allowed. Mark a missing decision as open. Seek the preceding and following turns when a quote alone would alter its likely classification.
2. Check neighbouring definitions with near misses and contradictory examples. Distinguish active scope from withdrawn, prospective, and hypothetical descriptions. Keep new labels provisional and separate from the approved codebook.
3. Double-code a small, defensibly chosen boundary sample with independently produced decisions. Review disagreement by code, unit and context. Distinguish unitization problems, overlapping definitions, and evidence gaps before deciding whether the scheme needs revision.
4. Apply approved rules with short, source-linked rationales. Keep abstentions, missing context and emergent material visible. Preserve candidate assignments for ambiguous boundaries as proposals and leave approval with the named researcher.
5. Preserve the exact prior unit specification, codebook and assignments across a revision. Revisit previously eligible uncoded units, and treat comparisons across changed definitions, source contexts, or collection designs as conditional.

Produce `coded_evidence.csv` with context locator, version, review state and
rationale, `codebook.json` with definitions, boundaries and lineage, and
`coding_review.md` with calibration, drift risks and the reprocessing set.
Use the local helper for validation and transformation.
`python3 -m research_skills run R013 skills/rs-013-qualitative-coding-engine/assets/example.json`

Read [method and input notes](references/methodology.md) when preparing data,
redesigning calibration, or interpreting an apparent code drift.
