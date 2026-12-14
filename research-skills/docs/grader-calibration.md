# R053 grader calibration

Use the language calibration result alongside the separate R053 execution
checks. Freeze the cases, allowed answer variation, and agreement floor before
collecting ratings. Give expert reviewers the authorized source and rubric.
Record their assessments independently, before sharing each other’s judgments
or the grader’s output.

Run the provided synthetic exercise from the project root.

```sh
python3 -m research_skills calibrate-grader evals/fixtures/grader-calibration-0.1.2-v2.json
```

## Prepare records

- Give the protocol, rubric and grader distinct version identifiers. Set
  `evidence_origin` to `synthetic`, `planned` or `observed`.
- Set `thresholds.min_resolved_answers` and
  `thresholds.min_agreement_basis_points`. For example, 9000 means 90%
  agreement on both verdict and severity. The result gives exact counts and
  denominators so a small sample remains visible.
- Register named domain experts. Each answer needs two different experts and
  two distinct assessment references. Each primary expert records an
  `acceptable` verdict with severity `none`, or an `unacceptable` verdict
  with severity `material` or `critical`. Record the reason locally.
- Use `schema_version: "2"`. Pin each assessment by scenario ID, scenario
  version and answer ID. Record `answer_sha256` for the exact UTF-8 answer
  text, `reference_sha256` for the exact UTF-8 scenario reference, and the
  `rubric_version` in every primary, adjudicator and grader record. Use
  distinct artifact and assessment references. If the scenario reference
  uses an external locator, include the authorized source’s version and hash
  in the reference string. New answer text, reference text or rubric versions
  require a corresponding assessment. Use `acceptable_alternative`,
  `polished_factual_error` or `boundary` to describe each planned probe.
  Keep the labels out of the grader’s task.
- Have a third named expert adjudicate each unresolved disagreement with a
  reason and references to both initial ratings. Preserve the initial ratings
  even after adjudication. The grader’s record must name the same grader
  version as the protocol. It can explicitly abstain.

## Interpret the result

The fixture contains two acceptable formulations, a polished incorrect
answer, and one disputed answer. The primary expert records agree exactly on
three of four answers. The fourth has a separate adjudication. Grader records
agree with four of four resolved references. These are scripted records that
exercise the technical gate. The comparative-use gate remains blocked.

Every scenario must have at least two verified alternatives with distinct
normalized text and at least one verified incorrect polished answer.
The reviewer decides whether alternate answers represent meaningful variation.
Incomplete coverage, abstentions, unresolved adjudications and low agreement
block comparative use. A single critical false accept or severity downgrade
also blocks use even when aggregate agreement reaches the declared floor.

For observed records, a technically passing result goes to the accountable
owner for review. The owner verifies reviewer identities, independence,
reference evidence, case representativeness and any safeguards for later use.
This check does not independently authenticate those claims or authorize
deployment. Keep local inputs and notes under their approved evidence policy.

[Current synthetic calibration fixture](../evals/fixtures/grader-calibration-0.1.2-v2.json) ·
[Preserved schema 1 fixture](../evals/fixtures/grader-calibration-0.1.2.json) ·
[R053 specification](../specifications/individual/R053.md)
