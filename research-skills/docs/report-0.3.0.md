# Evaluation and limitations for Research Skills Library 0.3.0

December 13, 2026

Version 0.3.0 includes 76 specifications and 36 downloadable prototypes. The table identifies the methods covered by the 16 prototypes added in this version and links to their underlying sources and evidence. The evidence contract remains at version 1.0.0. [Version 0.2.0 evaluation](report-0.2.0.md)

| Research area | Method | Evidence |
|---|---|---|
| Research strategy | Inference-aware study design, traceable assumptions, coverage-aware knowledge gaps, and secondary research screening and appraisal | [Sources and method rules](sources-wave5.md) |
| Qualitative interpretation | Distinct coding, reflexive theme development, conditioned case comparison and behavior-based grouping contracts | [Sources](sources-wave6.md) · [Refinement](../evals/expansion/results/qualitative-refinement.md) |
| Strategic UX | Operational and displayed service state, semantic migration, outcome-led opportunities, intervention effects and conditional strategy | [Sources](sources-wave7.md) · [Deterministic comparison](../evals/expansion/results/strategic-ux-deterministic.json) |
| Research infrastructure | Versioned graph lineage, methodological challenge, governed orchestration and replayable handoffs | [Graph method](../skills/rs-057-research-knowledge-graph-architect/references/methodology.md) · [Orchestration method](../skills/rs-070-research-agent-orchestrator/references/methodology.md) |

The 190 regression tests, 108 handbook checks and nine original held-out checks passed. The 108 handbook checks include 48 added in this version. The expanded evaluation set includes 64 tasks with separate rubrics, 32 held out and seven with executable checks. The original 80 advanced cases remain reproducible. Most of the 64 expanded tasks lack independent model evaluation. The acceptance evidence includes 44 method-review annotations and preserves the 29 practitioner questions recorded for earlier versions. [Acceptance](../evals/results/acceptance-0.3.0.json) · [Original held-out](../evals/results/held-out-0.3.0.json) · [Expansion runtime](../evals/expansion/results/expansion-runtime-0.3.0.json)

## Matched Codex trials

Twelve fresh read-only Codex trials used the same GPT-6.2 Sol configuration, fictional materials and output constraints. Three held-out tasks covered methodology design, reflexive thematic analysis and strategic UX. Two isolated AI reviewers independently graded anonymized answers and agreed on all 36 criterion judgments. They found no zero scores or incomplete critical criteria. Two reflexive thematic analysis responses missed a concrete observation to distinguish competing explanations. This was an exploratory sample of three tasks with one trial per condition and a scoring ceiling. [Blinded results](../evals/expansion/results/native-summary-0.3.0.json)

| Condition | Trials | Mean normalized score | Score range | Median input tokens | Median elapsed |
|---|---:|---:|---:|---:|---:|
| Unassisted | 3 | 0.944 | 0.833–1.000 | 20,994 | 15.2 s |
| Strong conventional prompt | 3 | 1.000 | 1.000–1.000 | 21,035 | 17.9 s |
| Full skill workspace | 3 | 1.000 | 1.000–1.000 | 135,147 | 31.8 s |
| Skill instructions only | 3 | 0.944 | 0.833–1.000 | 65,161 | 25.4 s |

The full workspace used about 6.4× the median reported input tokens and 1.8× the elapsed time of the strong prompt at the same scoring ceiling. Reported input tokens include accumulated and potentially cached context. A successful read of the targeted skill was observed in two of three full-workspace trials and all three instructions-only trials. The companion was available in the full condition. The comparison measured neither the separate contribution of the companion nor unprompted activation, repeatability or researcher correction effort. The evidence for the local companion covers governed data transformations, reproducible checks and recovering earlier states.

## Retrieval, modes and original artifacts

- Five retrieval scenarios ran against 100, 1,000 and 5,000 synthetic sources. For a vocabulary-mismatch query with two expected results, lexical found zero and an initial hybrid search found one. Adding the other source's attributable concept relationship brought hybrid to two of two. The two modes matched on the other four scenarios, including no-answer and withdrawn-derivative cases. At 5,000 records the focused run took roughly 22 ms hybrid and 18 ms lexical. The improvement applies to the tested concept relationship. Retrieval quality across other queries and collections remains unmeasured. [Initial measurements](../evals/expansion/results/architecture-benchmark-initial.json) · [Revised measurements](../evals/expansion/results/architecture-benchmark-0.3.0.json)
- Lightweight and Standard completed the same search with one stage and 351 bytes of serialized stage inputs. High-rigor performed a separate challenge and reviewed synthesis, using three stages and 3,774 bytes in the example. Each mode was measured over 25 local repetitions. These are local CPU and context-byte measurements. Model-token differences by orchestration mode and effects on judgments are unmeasured. [Mode measurements](../evals/expansion/results/architecture-benchmark-0.3.0.json)
- Apple Vision extracted three text regions, their image bounds and the source timestamp from one fictional PNG in a local macOS run. Validation covers that image. Speaker identification, speech transcription, general video interpretation and workshop photo analysis remain unverified. [OCR evidence](../evals/expansion/results/r010-screenshot-ocr.json) · [Media process](media-0.3.0.md)
- Demonstrations of R019 preserve rival explanations, scope, supporting and challenging evidence, and an observation that could distinguish those explanations. The R070 demonstrations preserve parallel results, reject scope overrides and unresolved dependencies, and trace a human review to the handoff and source revisions. See the four [investigations with retained artifacts](../demonstrations/expansion/README.md).

## Installation evidence

Codex recognized all 36 packages in the local collection. A clean extraction verified the Claude Code project links. Hosted ChatGPT and Claude upload, invocation and execution of the shared Python components remain unverified. The [distribution catalog](../catalog/distribution.json) lists individual archive names, versions, dependencies and SHA-256 checksums. [Installation](installation.md) · [Codex discovery](../evals/expansion/results/codex-discovery-0.3.0.json)

Before using a prototype for a consequential study, check whether the method, data permissions and output meet that study’s requirements.
