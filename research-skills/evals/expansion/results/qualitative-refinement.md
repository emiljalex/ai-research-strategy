# Wave 6 deterministic projections

Run `python3 -m unittest evals.test_wave6_qualitative` from the collection root.
The run covers all 12 original acceptance cases, frozen task and rubric
integrity, explicit permission and withdrawal gates, shared-bundle quote and
source version verification, case-level provenance, contextual calibration,
thematic rivalry, stratum overlap, state transitions and a small response
comparison.

## Observed failures and fixes

The first 13-method run returned 11 passes and two failures. The first failure
treated a behavioral group's conditions as undecidable when one required
attribute was missing but a different known attribute already contradicted
membership. The second inferred a state transition from an episode whose
evidence had no case context. The revised implementation checks known
contradictions before preserving missingness, and keeps a source-context gap
from assigning provisional membership. Both cases then passed with the
original tests. The final focused run passed all 15 methods.

## Response comparison

Three fictional episodes from two cases were evaluated against predeclared
expected support responses. The episode-based candidate matched three.
A simple organization-size rule matched two and differed on one. Neither
abstained. The same context-dependent operator appears twice. The thresholds,
rules and expected responses for this test were selected to discriminate the
methods and no independent predictive or research-generalization claim follows.
This is a unit-level check of identical-example comparison and outcome
reporting, separate from the frozen, blinded model benchmark.

## Review boundary

The runner preserves candidate layers, disconfirming extracts and human
authority. The acceptance suite checks their handling and does not establish
which reading is defensible in practical research. The [Wave 6 participant
tasks](../tasks/qualitative.json) and [grader rubrics](../rubrics/qualitative.json)
were hashed separately before implementation. They should be administered with
a fresh context, matching conditions, and the rubric withheld from the model.
