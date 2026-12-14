# Advanced validation and supervised pilot candidate

**0.2.0 · December 13, 2026 · private workspace release candidate**

Audited and refined all 20 implemented skills against their handbook
specifications. The 76-entry registry remains reconciled with 20 packages.
All 20 retain **Prototyped** maturity. Independent model reviews and
technical replays support a scoped supervised pilot. Field validation and
human methodological approval remain open.

## What the comparative evidence establishes

Two independent graders assessed 24 blinded native answers using the fixed
criterion for each card. Their exact ratings agreed on 80 of 84 criterion
comparisons. They agreed on no critical zero. A partial critical criterion
still signals an issue. Five expert or adversarial tasks had all four
conditions, with one response per task and condition. The five tasks cannot
establish reliability across the 20 skills or estimate trial-to-trial
variation.

| Condition | Trial count | Mean criterion score | Observed score range | Answers with an incomplete critical criterion | Median elapsed | Median input tokens |
|---|---:|---:|---:|---:|---:|---:|
| A. Unassisted | 5 | 91.3% | 83.3–100% | 1 | 15.9 s | 21,025 |
| B. Strong task-specific prompt | 5 | 90.0% | 83.3–100% | 1 | 16.7 s | 21,107 |
| C. Full 0.1.2 skill | 5 | 100% | 100% | 0 | 51.3 s | 164,552 |
| D. Full 0.2.0 skill | 5 | 100% | 100% | 0 | 51.5 s | 171,557 |

The full packages added specificity to the investigation plan for a missing
authorization record in R028 and assigned a human escalation path after
exhausted recovery steps in R047. The strong-prompt answer for R069 omitted
restricted substantive content but cited the restricted derivative itself.
The unassisted R058 answer recognized the difference in measures without
fully resolving why the later release and population could not refute the
earlier observation. All four conditions solved the R020 arithmetic and
scope case on the measured criteria.

C and D both reached the rubric ceiling. These runs establish no additional
model-output advantage from 0.2.0 over 0.1.2. The measured improvement in 0.2.0
comes from executable research decisions and failure handling described
below. D used about 8.1 times the median input tokens and 3.1 times the median
elapsed time of B. Usage includes accumulated, often cached context
reported by the host. The trials do not measure dollar cost, user corrections
or practitioner usefulness. The traces show repeated package inspection,
example execution and manual input assembly on several cases. Use the
prepared pilot runs when the needed evidence is already structured.
[Protocol](../evals/advanced/README.md),
[grade distributions, case notes and disagreements](../evals/advanced/results/native-summary.json)

### Ablations

The instructions-only and instructions-plus-references variants each scored
97.5% over two tasks. Both matched the complete packages on R069. On R058
both received partial credit for triangulation because neither fully
addressed how a release and sample change limited contradiction across
records. The full arms received complete credit. Instructions alone and
instructions plus references took about 24.3 and 23.0 seconds at the median
across those two trials. This tiny sample supports testing lean delivery
for familiar work. It cannot isolate the effect of a single reference,
template or utility. No package component was removed solely on the basis
of this ablation. [Native trial records](../evals/advanced/results/native-summary.json)

## Implemented method refinements

- **Foundation.** Source-modality conflicts no longer promote a text report
  to a multimedia observation. Claim audits check the scope of supplied
  denominators as well as arithmetic. Provenance flags temporal
  inconsistencies. Source policy checks declared audience and retention.
  Duplicate JSON keys fail closed. R076 verifies a consumer readback against
  the expected claim identities. [Foundation audit](audit-foundation.md)
- **Synthesis.** Decision framing respects execution prerequisites and
  already-fixed choices. Domain briefs preserve scoped gaps. Negative-case
  classification distinguishes support, indeterminate outcomes and true
  exceptions. Synthesis preserves simulated evidence and declared sample
  overlap. Joint displays distinguish instrument differences and expose
  composition reversals. Retrieval rejects missing or denied ancestry and
  gives separate origins room. Context packets preserve necessary roles
  while counting repeated spans once. [Synthesis audit](audit-synthesis.md)
- **Enterprise.** Probes distinguish when evidence was available from later
  accounts. Reconstruction flags uncertain chronology and separates policy
  from observed work. System mapping reports feedback candidates without
  causal promotion. Intervention and approval comparisons require compatible
  evidence windows. Readback must bind to the current mock run. AI product
  comparisons can require matched starting state and receipt evidence.
  [Enterprise audit](audit-enterprise.md)
- **Archive integration.** Two failing tests showed that a child could
  open before a denied parent was checked and that the pilot did not pass
  audience and date to governance. Both now fail closed before candidate
  files are opened, with separate repair regressions. [Before](../evals/advanced/results/archive-boundaries-before.txt),
  [after](../evals/advanced/results/archive-boundaries-after.txt)

## Challenge-set results and practical use

| Complexity level | Cases | Executable projections | 0.1.2 | 0.2.0 |
|---|---:|---:|---:|---:|
| Routine | 20 | 20 | 19/20 | 20/20 |
| Complex | 20 | 20 | 16/20 | 20/20 |
| Expert | 20 | 4 | 1/4 | 4/4 |
| Adversarial | 20 | 11 | 3/11 | 11/11 |
| All | 80 | 55 | 39/55 | 55/55 |

The 25 method-only cases also ran. Five received the matched native
comparison. The other 20 used two delegated batches and a separate
model reviewer, scoring **112/118** with all 22 critical checks met. Six
ordinary checks were partial. These covered a testable coordination
hypothesis, group comparison, rubric version, rollout evidence, recovery
evaluation and maintenance ownership. The batched runs extend coverage.
They supply no matched baseline or professional review. Two responses
slightly exceeded the 180-word target and were retained. The authors’
familiarity with the challenge collection limits the strength of the
held-out evidence. [Benchmark and replay](../evals/advanced/README.md),
[transfer evidence and specific partials](../evals/advanced/results/transfer-summary.json)

All 60 original handbook and nine original active held-out checks passed.
A separate current natural-language smoke test observed the appropriate R076
and R058 instruction reads and no project skill read for the unrelated
request. It covers three prompts. Twenty package examples and 128 regression methods also passed. The older 0.1.1 and 0.1.2 ZIPs were rebuilt
byte for byte from new extractions. [Native activation](../evals/advanced/results/native-activation-0.2.0.json),
[archived baselines](../evals/advanced/results/baselines.json),
[candidate acceptance](../evals/results/acceptance-0.2.0.json),
[candidate held-out](../evals/results/held-out-0.2.0.json),
[package checks](../evals/advanced/results/package-checks-0.2.0.json),
[regressions](../evals/advanced/results/regression-0.2.0.txt)

The three new linked projects use a 400-case fictional enterprise archive
and a separately labeled aggregate from NYC Open Data. They expose a
composition reversal, unrecorded coordination and uncertain receipts.
A deterministic receipt check remains a credible alternative to AI drafting.
The City comparator supplies eight aggregate cells only, with no
individual requests or private archive material. [Projects and provenance](../demonstrations/advanced/README.md)

The disposable R076 exercise tested a trigger conflict, a field migration
that preserved structure while changing evidence, registry regeneration,
regression, clean packaging and exact rollback. The independent failed and
successful paths are retained. This supports a bounded maintenance workflow
for the remaining 56 specifications. [R076 observed exercise](../evals/advanced/results/foundation-r076-disposable.json)

## Supervised pilot and readiness

The [pilot workspace](../pilot/README.md) has three task cards, ready
materials and invocation instructions. The [human review packet](../pilot/review-packet.md)
reconciles all 28 handbook entries and one held-out method question. Two
bounded technical items have direct evidence, and the remaining practitioner,
operator, capture, expert-judgment and data-owner requirements stay visible.
The current acceptance run still records the original review questions
pending. No user material or human approval was assumed.

The useful next comparison is an independently authored transfer set with
harder discriminators, replicated model runs and measured researcher
correction. Test a prepared-input path on complex cases before defaulting to
a full context load. The full suite presently supports supervised testing
within its scope.
