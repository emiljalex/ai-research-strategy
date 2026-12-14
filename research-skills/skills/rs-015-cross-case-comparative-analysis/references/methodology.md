# Useful case comparison

[Gale et al.](https://doi.org/10.1186/1471-2288-13-117) explain the framework
matrix and keeping original case context accessible. [Seawright and
Gerring](https://doi.org/10.1177/1065912907313077) discuss dependence and
strategic case selection, including examining anomalous cases. A shorthand
conditioned contrast supplies leads for comparative analysis; causal claims
still require evidence that addresses mechanisms and alternative explanations.

## Input and review

- Set `case_unit` and provide `cases` with `id`, `organization`, `context`
  and any meaningful condition labels such as `permission`. Add `goals`,
  `constraints`, an observed `sequence` and `tension_ids` as available.
  Evidence references must belong to their declared case.
- Define each comparison `dimension` in `dimensions` using `id`, `question`,
  common `meaning` and expected `protocol` if known. Each `cell` sets
  `case_id`, `dimension_id`, `status`, `evidence_ids`, and its observed
  `meaning`, `protocol` and `qualifier` as appropriate. Use a textual
  `value` only for `present` or `absent_with_evidence`.
- `not_asked`, `unclear`, `not_applicable`, and `unavailable` represent
  different gaps. An unspecified cell is unclear. A denied source stays
  outside the data; design notes can record its absence without its contents.
- Use each `comparisons` object to compare two string `levels` of a
  `factor` with `outcome` (a dimension ID), `outcome_value`, and one
  `condition`. Factor and condition can be case attributes or comparable
  matrix dimensions. Supply `competing_explanations` and `follow_up` where
  a derived contrast has a plausible mechanism or decision consequence.

## Analytical example

Five workers from one branch recall a shared incident. Another describes a
simulation at a separate branch. Compare live episode to live episode, and
treat five viewpoints as insight into a shared event or setting. If size
appears tied to template use but the contrast vanishes inside audit authority
strata, sample a case with similar size and different authority. Look for
chronology and action traces that could distinguish delegation from reporting
or interview differences before treating authority as causal.
