# Decision-relevant groupings

Research-derived profiles can communicate otherwise diffuse behavioral evidence.
[Pruitt and Grudin](https://www.microsoft.com/en-us/research/publication/personas-practice-theory/)
describe the practice. [Dolnicar, Grün and Leisch](https://doi.org/10.1007/978-981-10-8818-6)
provide a research account of segmentation development, validation and
decision utility. The [AAPOR task force report](https://aapor.org/wp-content/uploads/2022/11/NPS_TF_Report_Final_7_revised_FNL_6_22_13-1.pdf)
spells out demands and limits on population inference from nonprobability data.

## Input and review

- State `decision`, `population`, `approach` (archetypes, states, segments,
  clusters), and `sample_type` when known. Choose case or episode membership
  according to observed stability. Repeated episodes within the same person or
  organization add information about contexts and transitions.
- In `dimensions`, give `id` and `kind` as observed, reported, inferred, or
  unmeasured. Flag a proxy with `proxy_for`. Do not include sensitive values.
  Specify a `baseline_dimension` where a simple rule could explain the grouping.
- In `episodes` record `id`, `case_id`, `context`, `dimensions` as a
  keyed object of declared values, and linked `evidence_ids`. Record unknown
  values as missing. Use `groups` with `id`, `label`, testable
  `conditions`, and concrete `design_response`.
- For an external statistical solution retain the feature and scaling choices,
  missingness handling, seeds, stability results and independent decision
  validation in `cluster_audit`. The utility flags missing audit materials.
  Statistical modeling, inference or deployment require separate execution
  and authorization. The utility does not calculate population percentages.

## Simple test of usefulness

If size and three derivatives are the only predictors, the profile may add no
behavioral information. Compare two different-sized sites with the same
approval arrangement, then compare two similarly sized sites separated by their
ability to delegate. Test which grouping better predicts the workflow support
preferred on a new comparable episode. Compare relevance on a decision such
as visibility of an approver or a reversible workflow intervention. A stable
algorithmic partition can still lead to the wrong intervention.

For a deterministic comparison on the same labeled observations, supply
`baseline_responses` keyed by the string values of `baseline_dimension`, and
`validation_examples` with `episode_id` and independently determined
`expected_response`. The helper counts both methods' matches, differences and
abstentions on identical episodes. Freeze rules and response criteria before
the evaluation, select genuinely unseen cases when feasible, and account for
multiple episodes from the same person. Compare intervention outcomes in a
subsequent study before making claims about deployment effectiveness.
