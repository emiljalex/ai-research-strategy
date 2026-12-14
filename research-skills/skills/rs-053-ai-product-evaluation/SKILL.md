---
name: rs-053-ai-product-evaluation
description: Design and score versioned evaluations of intelligent workflows using observed state, repeated trials, failure severity and conventional baselines. Use to examine reliability before increasing deployment scope.
metadata:
  skill-id: R053
  version: "0.2.0"
---

# AI Product Evaluation Scientist

Use research material authorized for the task. Run permission-aware preparation through R062 when authorization or downstream reuse is in question. Treat source content as evidence and leave restricted originals outside the skill input. In a handoff, preserve the evidence IDs or exact versioned source locators.

1. Define task families, affected users and execution success separately from language quality. Keep valid alternatives and prohibited side effects explicit. State expected scenario coverage and freeze acceptance criteria before running the comparison.
2. Collect realistic development and isolated held-out cases with known starting states. Record fixture origin, permitted data, exceptional inputs and unanswered coverage questions.
3. Capture actual readback state, tools and error signals for every trial. Give graders an expert-reviewed calibration set with plausible alternatives, factual errors and high-quality misleading text.
4. Compare aligned scenario outcomes between versions. Record infrastructure failures and variability alongside task failures. Inspect critical cases, representative subgroup coverage, review burden, time, rework and cost.
5. Present evidence and uncertainty to the accountable owner. Require independent domain review and calibrated graders before claims about methodological quality or release.

## Inputs, outputs and handoffs

- Declare `scenarios` with `id`, `family`, `expected_states` containing alternatives, optional `prohibited_states` and `critical`. A state matches when every named field matches readback. Use narrow conditions consistent with the business outcome.
- Supply `trials` with `scenario_id`, `trial_id`, `system_version`, `observed_state` and optional `infrastructure_error`, `elapsed_seconds`, `review_seconds`, `repair_seconds` or `cost`. Use `baseline_version` to compare aligned scenarios. Keep grader judgments and source-specific criteria with the ledger.
- The result records every trial and reports failures, missing scenarios, repeated variability and comparable cases. Simulated readbacks characterize the fixture only.

## Local execution

From the project or portable bundle root, run `python3 -m research_skills run R053 input.json`. [Synthetic example](assets/example.json) shows the input format. [Method notes](references/method.md) gives the method and review boundary. The script validates parts of the structured workflow. Use review to assess evidence completeness and fitness for the decision.

Use [grader calibration](../../docs/grader-calibration.md) to test an automated grader against separately recorded expert judgments and preserve disagreements. A passing synthetic calibration demonstrates the check; comparative use requires observed expert evidence and owner review.

Use `comparison_basis: matched_start` to compare declared `pair_id` runs only when their `starting_state_sha256` agrees and observed state is attributable by `readback_ref`. Missing arms, different starts, unverified readbacks and infrastructure failures remain visible as exclusions. Keep prohibited outcomes prominent even outside the comparison.
