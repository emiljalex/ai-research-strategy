# Release 0.3.0 validation

December 13, 2026 · Private local candidate · All 36 implemented skills are Prototyped.

Release 0.3.0 adds 16 skills in four waves, retains the 76-entry registry and 29 original practitioner review questions, and leaves the evidence contract at 1.0.0. Before editing, all 409 working-copy payload files matched the verified 0.2.0 ZIP. Use that archive for rollback. [Prior report](report-0.2.0.md) · [Registry](../catalog/skills.json) · [Prioritized pilot decisions](../pilot/priority-0.3.0.md)

| Wave | Implemented method | Evidence |
|---|---|---|
| 5 · Research strategy | Inference-aware study design, traceable assumptions, coverage-aware knowledge gaps, and secondary research screening and appraisal | [Sources and method rules](sources-wave5.md) |
| 6 · Qualitative interpretation | Distinct coding, reflexive theme development, conditioned case comparison and behavior-based grouping contracts | [Sources](sources-wave6.md) · [Refinement](../evals/expansion/results/qualitative-refinement.md) |
| 7 · Strategic UX | Operational and displayed service state, semantic migration, outcome-led opportunities, intervention effects and conditional strategy | [Sources](sources-wave7.md) · [Deterministic comparison](../evals/expansion/results/strategic-ux-deterministic.json) |
| 8 · Research infrastructure | Versioned graph lineage, methodological challenge, governed orchestration and replayable handoffs | [Graph method](../skills/rs-057-research-knowledge-graph-architect/references/methodology.md) · [Orchestration method](../skills/rs-070-research-agent-orchestrator/references/methodology.md) |

All 190 regression methods, 108 handbook cases including 48 new cases, and all nine original held-out cases passed. The expansion collection contains 64 substantive tasks with separate rubrics, 32 frozen held-out. Seven expansion tasks have executable projections. The original 80 advanced cases remain replayable. Independent model evaluation is still pending for most expansion tasks. The acceptance harness carries 44 method-review annotations across the expanded release, and the prior 29 practitioner questions retain their original record. [Acceptance](../evals/results/acceptance-0.3.0.json) · [Original held-out](../evals/results/held-out-0.3.0.json) · [Expansion runtime](../evals/expansion/results/expansion-runtime-0.3.0.json)

## Native matched study

Twelve fresh read-only Codex trials used the same GPT-6.2 Sol configuration, fictional materials and output constraints. Three held-out tasks covered methodology design, reflexive thematic analysis and strategic UX. Two isolated AI reviewers independently graded anonymized answers and agreed on all 36 criterion judgments. They found no zero scores or incomplete critical criteria. Two reflexive thematic analysis responses missed a concrete observation to distinguish competing explanations. This was an exploratory sample of three tasks with one trial per condition and a scoring ceiling. [Blinded results](../evals/expansion/results/native-summary-0.3.0.json)

| Condition | Trials | Mean normalized score | Score range | Median input tokens | Median elapsed |
|---|---:|---:|---:|---:|---:|
| Unassisted | 3 | 0.944 | 0.833–1.000 | 20,994 | 15.2 s |
| Strong conventional prompt | 3 | 1.000 | 1.000–1.000 | 21,035 | 17.9 s |
| Full skill workspace | 3 | 1.000 | 1.000–1.000 | 135,147 | 31.8 s |
| Skill instructions only | 3 | 0.944 | 0.833–1.000 | 65,161 | 25.4 s |

The full workspace used about 6.4× the median reported input tokens and 1.8× the elapsed time of the strong prompt at the same scoring ceiling. Reported input tokens include accumulated and potentially cached context. A successful read of the targeted skill was observed in two of three full-workspace trials and all three instructions-only trials. The companion was available in the full condition. The study provides no isolated estimate of companion effectiveness, natural host activation, repeated performance or researcher correction effort. The local companion gains were scoped to governed data transformations, reproducible checks and recoverability.

## Retrieval, modes and original artifacts

- Five retrieval scenarios ran against 100, 1,000 and 5,000 synthetic sources. For a vocabulary-mismatch query with two expected results, lexical found zero and an initial hybrid search found one. Adding the other source's attributable concept relationship brought hybrid to two of two. The two modes matched on the other four scenarios, including no-answer and withdrawn-derivative cases. At 5,000 records the focused run took roughly 22 ms hybrid and 18 ms lexical. This controlled example validates curated mapping and traversal. Broad retrieval quality remains unmeasured. [Initial measurements](../evals/expansion/results/architecture-benchmark-initial.json) · [Revised measurements](../evals/expansion/results/architecture-benchmark-0.3.0.json)
- Lightweight and Standard completed the same search with one stage and 351 bytes of serialized stage inputs. High-rigor performed a separate challenge and reviewed synthesis, using three stages and 3,774 bytes in the example. Each mode was measured over 25 local repetitions. These are local CPU and context-byte measurements. Model-token differences by orchestration mode and effects on judgments are unmeasured. [Mode measurements](../evals/expansion/results/architecture-benchmark-0.3.0.json)
- Apple Vision extracted three text regions from a fingerprinted fictional PNG, with image bounds and source timestamp. The normal command sandbox blocked the Vision operation. The same image succeeded in a scoped local retry. Only one image was verified. Speaker identification, speech transcription, general video interpretation and workshop photo analysis still require further validation. [OCR evidence](../evals/expansion/results/r010-screenshot-ocr.json) · [Media process](media-0.3.0.md)
- R019 now carries rival explanations, scope, support, counterevidence and a discriminating observation together. R070 preserves parallel results, rejects scope overrides and unresolved dependencies, and binds a supervised review receipt to the actual handoff and upstream revisions. Both are exercised in the four local [investigations with retained artifacts](../demonstrations/expansion/README.md).

## Distribution and pilot

Codex discovered all 36 packages locally. The Claude Code link adapter was verified from clean extraction. Hosted ChatGPT and Claude upload, invocation and shared runtime remain untested. The [sanitized catalog](../catalog/distribution.json) records stable metadata and fingerprints for the individual archives. [Installation](installation.md) · [Codex discovery](../evals/expansion/results/codex-discovery-0.3.0.json)

The original [pilot](../pilot/README.md) remains available with a [prioritized decision list](../pilot/priority-0.3.0.md). Formal advancement beyond Prototyped requires a practitioner and the applicable evidence, governance and methodological review. Continue from the [roadmap for the remaining 40 skills](../catalog/development-backlog.md).
