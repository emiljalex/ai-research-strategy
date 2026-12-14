# Development report

**0.1.0 · December 13, 2026 · private local prototype**

Built 20 Agent Skills packages with runnable Python companions and synthetic
examples. Preserved the two V1.0 source files, extracted 76 specifications and
228 handbook criteria, and cataloged the remaining 56 skills without adding
placeholder packages. The [index](../catalog/skill-index.md) links each skill,
and the [usage guide](usage.md) shows what each implemented skill does.

The source archive includes a content hash of each untouched original. Word
extraction supplied the navigable text. An independent PDF text pass found
the same 76 IDs across 191 pages, and the PDF cover was rendered for inspection. [Source verification](../evals/results/handbook-verification.json)

The [source and output contracts](architecture.md) use local, versioned JSON
with explicit access flags, citation offsets and review state.

## Tested behavior

| Check | Observed result |
|---|---|
| Open Agent Skills package validation | 20 of 20 passed the installed Skill Creator validator |
| Local skill execution | 20 of 20 example inputs ran through the CLI |
| Handbook acceptance cases | 60 of 60 passed deterministic checks across 173 assertions. Twenty-eight include open method or host review. |
| Held-out cases | Nine of nine active checks passed. One says whether clarification wording is appropriate and still needs method review. |
| Regression tests | 35 passing methods covering the shared contracts, routing, ingestion, evidence and all four waves |
| Codex discovery | Codex CLI 0.171.0-alpha.13.2 listed all 20 project skills through its local app-server |
| Integrated demonstrations | 26 passing checks across three synthetic workflows and their versioned handoffs |
| Maturity | Twenty Prototyped. Fifty-six Specified. No Piloted, Qualified or Maintained status. |

[Acceptance evidence](../evals/results/acceptance.json),
[held-out evidence](../evals/results/held-out.json),
[discovery evidence](../evals/results/codex-discovery-local.json),
[example evidence](../evals/results/package-examples.json),
[regression run](../evals/results/regression.txt).

The historical demonstration retained an inaccessible note outside processing,
recognized duplicate content from one older report, and preserved the difference
between the report and later queue records. The enterprise case preserved both
accounts of a routing exception and the gap in warehouse-side evidence. The
intelligent-workflow example performed 4 of 4 scripted manual trials and 3 of
4 scripted assistant trials against the same criteria. The simulated approval
bypass blocks expansion. These are simulation results from supplied trial
records. All 21 stage artifacts matched byte for byte on isolated replay.
[Demonstration artifacts and provenance](../demonstrations/README.md),
[replay evidence](../evals/results/demo-replay.json)

## Matched model comparison

A blinded model grader evaluated one response per card in each of two fresh
Codex sessions. Each arm received the same 20 synthetic work requests. The
assisted session opened the matching skills and ran four local checks.

| Rubric dimensions | Unassisted | Skill-assisted |
|---|---:|---:|
| Central methodological decision | 20/20 | 20/20 |
| Concrete safeguard or follow-up verification | 16/20 | 19/20 |
| Total | 36/40 | 39/40 |

The assisted responses added controls covering unresolved billing exceptions,
approval-intervention testing and report-only source status. Both responses
omitted a requirement for stable retry identity. The result suggests more
complete safeguards on these cards. There was one response per card and arm,
no human grading, and no comparable latency, cost or correction-effort
measurements. Exact model identity and sampling metadata were unavailable to
the delegated trials. [Raw responses, rubric and scores](../evals/baselines/comparison.json)

## Refinements and failures

- **R010.** Corrected WebVTT parsing for CRLF and mixed line endings and
  retained a regression that checks original Unicode offsets. The first
  acceptance run also exposed harness equality treating whole numbers and
  decimal representations as different. The number comparison now accepts
  numerically equal JSON values while checking booleans separately.
- **R019/R020.** Kept simulations out of empirical comparisons and required
  evidence of participant independence despite different sample labels.
- **R047.** Kept possible effects in pending inspection after interruption.
  After the independent comparison exposed the retry gap, added a
  run-specific mock operation key. Verified absence and a matching key are
  required for a bounded retry, and a changed key leaves the operation pending.
  [Regression before the correction](../evals/results/retry-regression-initial.txt),
  [rerun](../evals/results/retry-regression-revised.txt)
- **Independent follow-up.** A fresh agent showed that R047 rejects a foreign
  run’s key and resumes successfully with its own key in the mock. The same
  session verified that R076 blocks an unversioned handoff and recognizes a
  versioned migration while still blocking promotion on one-sided activation.
  [Raw observations and commands](../evals/results/independent-forward.json)
- **Held-out evaluation.** Initial R001 failure used a guessed status label.
  Its frozen bytes and observed failure remain. The superseding case keeps the
  same prompt and checks for no invented decision or research plan. A reviewer
  still grades the clarification for method fit.
  [Initial record](../evals/results/held-out-initial.json)
- **Host discovery.** The sandbox blocked app-server startup. A scoped local
  probe listed the project skills without starting a model turn.
  [Failed attempt](../evals/results/codex-discovery.json),
  [successful readback](../evals/results/codex-discovery-local.json)

## Boundaries and next stage

Ready for supervised local testing with research-owned inputs and an explicit
reviewer. The package guards evidence integrity and computes structured outputs.
Method choice, semantic entailment, source independence, interpretation and
consequential decisions require human review. Ingestion is bounded text
extraction. Raw-media verification, OCR, linked external archives, native
Claude and ChatGPT hosts and production workflow effects are unverified.
The deterministic router and Codex catalog discovery were tested separately
from implicit model activation. The matched comparison explicitly selected
the applicable package. The host install guide records the tested paths.

The release uses JSON and one local runtime instead of the handbook's example
per-skill output filenames or a dedicated repository service. It stores original
locators alongside deterministic shifts between artifacts. The handbook remains
the detailed methodological specification. The [remaining 56](../catalog/development-backlog.md)
are grouped by dependency and practice area.

The next stage is one supervised archive-to-decision pilot using approved
material and a named research reviewer. Grade the 28 open case judgments, run
matched native activation on positive, ambiguous and adjacent work, and measure
repeatability and reviewer correction effort. Promote individual skills when
their stated gates are met. [Release gates](../evals/rubrics/release-gates.md),
[installation](installation.md), [maintenance](maintenance.md)
