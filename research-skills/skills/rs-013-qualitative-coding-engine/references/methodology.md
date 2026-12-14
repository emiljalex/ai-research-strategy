# Controlled coding

Read [MacQueen et al.](https://doi.org/10.1177/1525822X980100020301) for
structured codebook design and team calibration. [Gale et
al.](https://doi.org/10.1186/1471-2288-13-117) describes charting and comparison
within the framework method. The shared corpus validator and purpose constraint
apply before classification.

## Input and review

- Declare `method` as `codebook`, `framework`, or `content_analysis`. A
  `reflexive` brief routes back to R014. Define the `unit` and set
  `allow_overlap` where multi-coding has an analytic rationale.
- Provide `codebook` with `version`, `approved`, and `codes`. Each code has
  `id`, `definition`, `includes`, `excludes`, optional `examples`, and
  optional `parent`. Never change a previously used version in place.
- Supply contextualized, authorized units in `evidence` or the shared
  `bundle`. Use `assignments` with `code_id`, `evidence_id`, `rationale`,
  optional `model_run_id`, and optional exact `excerpt`, `start`, `end` for
  a span within that unit. Draft entries still require human review.
- For a transparent lexical check only, opt into `rule_hints` and define
  `include_terms` and `exclude_terms`. These exact words or phrases identify
  provisional candidates and can miss negation, conditionals or paraphrase.
  An exclusion takes precedence within a code. Competing candidates trigger
  abstention unless the study explicitly supports overlapping codes.
- Supply `calibration` records with `evidence_id`, `proposed_codes` and
  `reviewer_codes`, including empty arrays for deliberate abstentions. Inspect
  the boundary cases and by-code disagreement. Paired decisions describe those
  particular units under the given design.
- On revision supply distinct `previous_runs` with their `codebook`, `unit`,
  and `coded_evidence`. Restrict history to authorized evidence still in
  scope. Include earlier uncoded material in an impact set when code definitions
  or units change, since previously unassigned material may now qualify.

## Practical calibration example

Decide whether “clerks cannot approve out of region” describes authority,
capability or both. A first submission that stopped before assignment gives no
evidence of unavailable authority. A clerk who lacks any authorized escalation
route after routing exposes a possible second code. Challenge the distinction
with a conditional, an explicit negative, and a role-specific counterexample.

The utility returns versioned JSON. Write one CSV row per assignment and a
separate category for abstentions. Place rationale and the source locator next
to the decision, and carry any reviewer correction into a versioned record.
