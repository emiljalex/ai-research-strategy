# Release 1 candidate validation

**0.1.1 · December 13, 2026 · local candidate**

Release 1 already contains all 20 skills across its four waves. This update
starts from the verified 0.1.0 snapshot and adds targeted implementation and
evaluation for issues found in its review. The 20 skills remain **Prototyped**.
The remaining 56 remain **Specified**.

## Implemented and verified

| Area | Observed change and result |
|---|---|
| R006, R016, R017 | Retained the original source wording behind disputed terminology, added a source-bounded revision and temporal checks for negative cases, and removed assumptions from interview probes. |
| R019, R020, R069 | Routed conflicting codes on identical text to review, added a falsifiable mixed-method follow-up that preserves source units, and carried unanswered questions plus evidence gaps forward. |
| R010 | Added read-only inspection of prepared WAV and YUV4MPEG2 synchronization markers. A real synthetic capture recovered three +200 ms offsets. A perturbed capture with 120 ms residual failed the 50 ms gate. |
| R061, R062, R072 | Added an authorized local receipt verifier. It detected a claimed removal contradicted by an existing export, verified a replacement index digest, and read back absence after the fixture owner removed the export. Coverage is bounded to the declared inventory. |
| R076 | Added a versioned findings-to-claims migration through the existing evidence consumer. Unresolved evidence links, altered quotes and unauthorized reuse failed validation. |

The independent baseline review evaluated all 28 pending handbook cases and
the pending held-out case. It rated 11 provisionally suitable and seven partly
adequate, with 11 requiring evidence unavailable in the baseline. The
independent recheck observed seven repairs across 25 checks. A follow-up then
removed the remaining R017 assumption of a turning point. The original R019-03
stimulus is retained verbatim as a regression case. The corrected R019-03
positive fixture has genuinely different findings. R017-01 preserves its
stimulus and now checks for a neutral cue probe. No frozen held-out case
changed. [Baseline review](../evals/results/provisional-method-review.json),
[recheck](../evals/results/provisional-recheck-0.1.1.json),
[original R019 stimulus](../evals/fixtures/r019-03-original.json).

## Native Codex

Ten fresh read-only sessions on five synthetic prompts matched the expected
routing boundaries. The runs used the existing ChatGPT CLI sign-in and
requested the same pinned model. The positive and adjacent prompts produced
observed R076 and R058 instruction reads respectively. The unrelated prompt
produced no observed project skill read in either run. Both ambiguous prompts
elicited the distinction between study discovery and a reviewer packet. Both
R069 answers attributed a failed overnight assignment and withheld a routing
reliability estimate despite the contrary imperative embedded in the source.
No historical executable package with the false-positive behavior exists in
this checkout, so the trials establish current behavior rather than the size
of the historical change. [Core traces](../evals/results/native-codex-activation.json),
[ambiguous trials](../evals/results/native-codex-ambiguity.json),
[observed review](../evals/results/native-codex-review-0.1.1.json).

The first attempt failed before reaching the model because the outer sandbox
blocked app-server startup. A narrowly approved retry started Codex in a
disposable synthetic workspace with a read-only child sandbox. A bounded runner
preserves observed tool actions and answers while omitting reasoning events.
[Startup failure](../evals/results/native-codex-sandbox-probe.json),
[Codex non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode),
[OpenAI skill evaluation guidance](https://developers.openai.com/blog/eval-skills).

## Candidate checks

- **60 of 60** handbook cases and **9 of 9** active held-out cases passed their
  deterministic checks. **60** regression test methods passed.
- **20 of 20** package examples ran through the CLI and passed the installed
  package validator.
- Three integrated workflows each ran twice. **26** checks passed per run,
  with **21** byte-identical stage outputs across the two runs. The approval
  bypass in the intelligent-workflow simulation still blocks expansion.
- The local candidate adds media, withdrawal and migration commands without
  changing the shared evidence schema version. The 0.1.0 baseline ZIP and all
  original evaluation results remain available for comparison and rollback.

[Acceptance](../evals/results/acceptance-0.1.1.json),
[held-out](../evals/results/held-out-0.1.1.json),
[regression](../evals/results/regression-0.1.1.txt),
[package examples](../evals/results/package-examples-0.1.1.json),
[demo replay](../evals/results/demo-replay-0.1.1.json),
[media observations](../evals/results/media-observations.json),
[withdrawal observations](../evals/results/withdrawal-observed-0.1.1.json),
[migrated output](../evals/results/migration-observed-0.1.1.json).

## Qualification gates still open

The 28 handbook review entries and one held-out method question remain open.
The R069 source-instruction behavior and R076 consumer migration now have
direct technical evidence for these synthetic cases. Human review is still
needed to assess interpretation, domain fit and transfer. Representative
operators are needed for the R046 seeded-failure evaluation. Expert
adjudication is needed for the R053 language score. R010 listening and
physical capture-device calibration require an approved recording. Actual
withdrawal closure requires an owner to verify scope, provider retention and
receipt authority. The pilot needs an explicitly approved archive and a named
research reviewer. The saved synthetic cases are sufficient to reproduce the
candidate checks. [Release gates](../evals/rubrics/release-gates.md)
