# Release 1 pilot tooling and provisional review

**0.1.2 · December 13, 2026 · local candidate**

Release 1 contains the same 20 implemented skills across four waves. This
candidate builds on the verified 0.1.1 files and adds runnable tools for the
next stage of validation. The 56 later skills remain Specified.

## Work completed

| Release requirement | Observed candidate result |
|---|---|
| Run an archive-to-decision pilot | The new CLI processed four authorized synthetic files and withheld one. It recognized the repeated report, retained the more recent counterexample and linked the passages back to their extraction locators. Changed source bytes and unsupported quotations blocked the affected claim or packet. |
| Prepare auditable method review | The review CLI bound the 28 handbook questions and one held-out question to versioned observations and hashes. It rejects changed evidence and distinguishes model review from human qualification. |
| Measure a seeded-failure R046 operator comparison | Two of four fictional pairs were comparable. The assisted arm used 14 fewer active person-seconds at the median. It also missed a critical intervention and claimed completion with a failed final state. The tool surfaced both and blocked autonomy change. The missing arm and mismatched starting state stayed visible. |
| Calibrate the R053 grader | Scripted primary assessments agreed on three of four answers, and a separately scripted adjudication handled the fourth. The grader matched all four resolved labels. The tool blocked comparative use because the evidence is synthetic. Changing rated text invalidates the old assessments. |
| Prevent misleading longitudinal interpretation | R019 preserves the prior like-for-like change candidate. Changed or missing population, context or method now produces contextual divergence and a list of what differs or is unknown. |

[Archive handoff](../evals/results/archive-pilot-0.1.2.json),
[operator trial evidence](../evals/results/operator-trials-0.1.2.json),
[grader calibration evidence](../evals/results/grader-calibration-0.1.2.json),
[review packet](../evals/results/review-packet-0.1.2.json).

## Method of review

The saved submission contains 26 provisional model assessments and leaves
three cases unscored. R010-01 needs independent listening, R033-03 needs
affected-domain stakeholders, and R061-03 needs verification in a persistent
host. No human score was recorded. The method review gate remains pending. The synthetic archive supports the narrower
statement that the 2022 winter-surge report described bypass and the 2025
pilot logged supervisor review on one routine record. The sources differ in
method, setting and coverage. Their combined evidence cannot establish that
review became more common or that the cases are comparable. The old report
and its copy count as one declared origin.

Independent review reproduced two failure modes. A version and date difference
could cause R019 to label divergent results as temporal despite mismatched
scope. Expert ratings could pass R053 after an answer's text changed under
the same IDs. The candidate retains those reproducers and checks source
scope and answer fixity at the relevant evaluation boundary.

[Provisional submission](../evals/results/provisional-submission-0.1.2.json),
[review status](../evals/results/review-assessment-0.1.2.json),
[R019 before](../evals/results/cross-study-scope-before-0.1.2.txt),
[R019 after](../evals/results/cross-study-scope-after-0.1.2.txt),
[R053 stale-binding check](../evals/results/grader-binding-check-0.1.2.json).

## Candidate verification

The candidate passed all 60 deterministic handbook cases, nine active
held-out cases, and 100 regression methods. The three prior demonstrations
were replayed with the repaired scope check. Both prior ZIPs remain
available for rollback. [Acceptance](../evals/results/acceptance-0.1.2.json),
[held-out](../evals/results/held-out-0.1.2.json),
[regressions](../evals/results/regression-0.1.2.txt).

## Status and next input

This release candidate is suitable for supervised local testing. The saved
operator and grader inputs are synthetic. Representative operator timing,
expert grader ratings, listening and capture calibration, and provider
retention remain unverified. A human researcher or relevant domain expert
must review the supported methodology before qualification. Codex supplied
provisional review in this continuation at the researcher’s request.

The local drop folder is
`an approved local research folder`. It had no approved files
at the checkpoint. A real pilot needs the approved materials, the allowed
purpose and audience, and the named reviewer. The synthetic example and
protocol show how the tooling will process that input and keep its output
local. [Pilot guide](archive-pilot.md), [candidate release gates](../evals/rubrics/release-gates.md)
