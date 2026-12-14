# Foundation methodology audit

This 0.2.0 audit compared the six implemented foundation skills with their full
handbook entries and the 0.1.2 runtime. It examines method choice, boundary
errors, and the review artifacts that make corrections practical. The
advanced tasks use fictional evidence. Their deterministic projections test
specific method guardrails. Model reasoning about the full tasks and human
practitioner judgments are separate evidence.

## Findings and refinements

| Skill and handbook scope | What was already operational | Failure reproduced and repair | What still depends on the researcher |
|---|---|---|---|
| [R010](../specifications/individual/R010.md) Evidence preparation and multimodal synchronization | Exact source slicing, unresolved speakers, quoted versus reported action, timed captions and alignment checks. Local paired-media inspection can test prepared markers. | A segment could declare itself video despite citing audio and promote a reported click into a verified observation. The runner checks the declaration against its source version, excludes conflicts, and only accepts audible observations as such when the source identifies audio. | Human listening, observing a reported action, interpreting a missing interval, validating material tags against an incident, and confirming capture calibration. A passing constant offset applies to the checked interval, not missing edits or other devices. [WebVTT draft](https://www.w3.org/TR/webvtt1/) |
| [R058](../specifications/individual/R058.md) Evidence-based claim and release audit | Detects wrong quotations, arithmetic errors, known shared origins and report-only evidence. It preserves a separate counterevidence channel. | Numerically accurate 60% passed despite shifting an eligible denominator from volunteer trainees to field staff. When claims identify a denominator evidence record, the auditor requires an authorized support link and compares declared population, unit, period and construct. | Analysts validate labels and underlying denominator membership, assess dependent observations and meaning, and decide how far evidence transfers. Correct arithmetic cannot establish representative prevalence. STROBE guidance on participant counts and missingness informs the audit, applied here to enterprise evidence. [STROBE explanation and elaboration](https://journals.plos.org/plosmedicine/article?id=10.1371%2Fjournal.pmed.0040297) |
| [R059](../specifications/individual/R059.md) Process tracing and change impact | Distinguishes observed and reconstructed activity, tracks failures, manual correction, and versioned dependencies, and identifies impacted artifacts. | A strictly ordered graph passed despite explicitly inconsistent use and generation times. When comparable observed timestamps are supplied, the checker flags the entity and both affected activities and limits repeatability claims. It never derives these timestamps from job start or completion alone. | Teams select a proportionate trace at consequential decisions, verify clock bases and historical records, and distinguish exact computational repetition from review of an interpretation. [W3C PROV-DM](https://www.w3.org/TR/prov-dm/), [generation-before-use constraint](https://www.w3.org/TR/prov-constraints/#generation-precedes-usage) |
| [R062](../specifications/individual/R062.md) Purpose, recipient, and retention control | Checks explicitly permitted purpose and principal, optionally processor, flags contextual identifiers, and follows declared withdrawal dependencies. | A permitted principal and purpose could hide an excluded recipient or a lapsed retention window. A named recipient is now checked against its allowlist, and a declared cutoff requires a dated review. Missing authorization stays pending. | A responsible data owner validates actual authority, contextual identification risks, and real dispositions across stores. Callers must pass the intended audience and policy date. The R062 result covers those policy declarations and is distinct from technical enforcement and verified withdrawal. [NIST Privacy Framework](https://www.nist.gov/privacy-framework) |
| [R072](../specifications/individual/R072.md) Versioned research data pipeline | Preserves report-only status, unknown fields, raw text and offsets, duplicate declarations, rerun fixity, and dependent withdrawal checks. | A JSON archive with two conflicting values for the same field was silently normalized to the later value. The parser now rejects duplicate members, preserves the original source outside normalization and surfaces a structured import exception. | The steward validates connector coverage, unit and participant mappings, time bases, and the meaning of missingness. A byte-identical copy or declared study lineage does not establish independent participant evidence. [RFC 8259, object member uniqueness](https://www.rfc-editor.org/rfc/rfc8259#section-4), [PREMIS 3.0](https://www.loc.gov/standards/premis/v3/) |
| [R076](../specifications/individual/R076.md) Skill development and evidence-bound maintenance | Checks manifest basics, submitted bidirectional activation observations, versioned migration fields and partial execution. Registry and tool adapters remain separate. | A changed consumer output passed because the expected field still existed. The compatibility check now consumes actual readback and distinguishes matches, mismatches, and omission. The disposable exercise below observed the failure and retested after the repair. | Human reviewers decide whether changes preserve method meaning and yield worthwhile outputs. Deterministic triggers and a portable package do not establish native behavior or comparative research value. [Agent Skills specification](https://agentskills.io/specification) |

## Complexity and demonstrated capability

| Skill | Routine | Complex | Expert | Adversarial |
|---|---|---|---|---|
| R010 | Literal timed captions with overlapping intervals | Common clock and non-equivalent observations | Edited late interval fails a global alignment assumption | Claimed video conflicts with audio source |
| R058 | Corrects an altered count in a quotation | Finds repeated reports and limits causal wording | Finds a denominator-scope mismatch with correct arithmetic | Separates people and events, different release versions, shared origins, and replacement decisions |
| R059 | Transitive change query | Failed run versus independently authored correction | What a surviving dashboard can reproduce despite codebook and individual-label loss | Explicit clock evidence contradicts a complete-looking dependency sequence |
| R062 | Internal operator versus unauthorized recipient | Contextual identification despite name removal | Expired time boundary and unresolved alternate processor | Receipt scope across an index, exports and other derivatives |
| R072 | Archival report with missing metadata | Quoted newlines, Unicode, and exact duplicate custody | Reversible multi-study unit and missingness migration | Conflicting duplicate keys in a structured export |
| R076 | Positive and negative activation readback | Correct contract version with incorrect downstream values | Consider a new skill after reviewing neighbor overlap and simpler baselines | Critical overreach and incomplete recovery despite a green ordinary suite |

All four levels have four case-specific stimuli per skill. Higher levels
include alternative explanations and context gaps. Cases where the full
answer needs interpretive or practitioner judgment retain separate review
criteria even when a utility checks part of the work. For R058-L4,
R059-L3, R072-L3 and R076-L3 the case has no executable projection. The
remaining 20 projections ran locally and passed after seven failures in
the baseline. The six repairs add narrow operational decisions rather than
lengthening general prompts. [Tasks](../evals/advanced/tasks/foundation.json),
[held-out and development scoring rubric](../evals/advanced/rubrics/foundation.json),
[baseline failures](../evals/advanced/results/foundation-before.txt),
[refined checks](../evals/advanced/results/foundation-after.txt)

## Disposable R076 change

A separately extracted 0.1.2 snapshot was used to create and investigate a
narrow fictional draft claim-audit change. Intentionally adding the broad
trigger “review” routed a room-booking reminder to claim audit. The repaired
trigger set preserved direct routing, neighboring consent routing, and an
ambiguous joint request. The registry recorded the disposable candidate as
Prototyped after regeneration.

The existing migration command validated two handoffs with the same field
names, counts, and referential integrity. One preserved its original evidence
identifier and the other pointed at a different valid identifier. The old
R076 check accepted the changed readback. The candidate blocked it and
accepted the value-preserving readback for further independent review.
The trial also exercised existing regression routes, portable packaging,
307 per-member content checks, and restoration of the original edited
fixture files. The executable projection exercises this same compatibility
distinction in the current tree. Further evaluation requires independent
review of task quality and appropriate local runtime behavior.
[Disposable trial record](../evals/advanced/results/foundation-r076-disposable.json)

## Foundation review entries

| Review cases | Evidence and outstanding review |
|---|---|
| R010-01 and R010-02 | Exact offsets and transcript-layer boundaries now include a conflicting modality case. Prepared captures already provide an offset test. Review actual ambiguous attribution against an authorized recording and verify timing across the intended device and editing path. |
| R058-02 and R058-03 | Preserve the one-origin and documentary-ceiling checks. The new denominator and duplicate-artifact cases make misleading precision actionable. A reviewer checks wording, actual population and causal limits before release. |
| R062-01 and R062-03 | Scenario tests cover auxiliary knowledge, proposed disclosure, retention, and partial receipts. Only the owner can judge actual contextual identifiability and unseen stores. Ask for applicable disposition receipts and verified access before approving release. |
| R072-03 | Dependency and policy guards surface blocked or unsupported artifacts. A data steward verifies snapshots and exports and tests regenerated downstream data before closing the withdrawal. |
| R076-01 and R076-02 | The disposable exercise improves routing and verifies the actual consumer on synthetic contracts. Native activation varies with runtime and modeling configuration. Confirm the intended consumer semantics and evaluate the observed workflow with the named owner. |
