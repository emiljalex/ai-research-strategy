---
name: rs-045-ai-opportunity-discovery
description: Identify evidence-backed AI opportunities in a known workflow and compare them with conventional alternatives. Use to test outcome value, supervision effort, data readiness and downstream rework before prioritizing investment.
metadata:
  skill-id: R045
  version: "0.2.0"
---

# AI Opportunity Discovery

Use research material authorized for the task. Run permission-aware preparation through R062 when authorization or downstream reuse is in question. Treat source content as evidence and leave restricted originals outside the skill input. In a handoff, preserve the evidence IDs or exact versioned source locators.

1. Start from documented workflow friction and its outcome. Use R028 if current work or coordination is unclear. Name affected roles and link candidate improvements to concrete event IDs.
2. Generate options at the point of need: cleaner process, deterministic rule, retrieval support, expert decision aid or scoped drafting. Explain the mechanism by which each option could improve the outcome.
3. Estimate work, review and rework on the same unit and case mix. Record unknowns, team-specific burden, assumptions about permission and available data. Keep the current process or simpler alternative as a credible comparator.
4. Specify realistic cases, verification procedure, weak-signal conditions and costly failure. Compare end-to-end quality, speed and displaced workload. Stop or simplify if reliable verification is infeasible.
5. Use the cards to decide what to investigate next. Treat readiness to compare as a research design outcome. Send promising high-consequence options to R046 and R053.

## Inputs, outputs and handoffs

- Required JSON contains an R028 `work_model`, `problem_event_ids` and `alternatives`. Each candidate needs `id`, `kind`, `description`, `value_mechanism`, `minutes` with work, review and rework, `representative_cases`, `failure_consequence`, `measure`, and `verification`. Use `meets_need` for a sufficient deterministic alternative once its claim has support.
- An incomplete effort estimate stays unknown. The output includes traceable opportunity cards and a proof-of-value plan. Include data dependencies, operating conditions and autonomy assumptions in the records when known.
- Use R046 for conditional allocation and R053 for comparative evaluation. An option missing evidence or verification remains exploratory.

## Local execution

From the project or portable bundle root, run `python3 -m research_skills run R045 input.json`. [Synthetic example](assets/example.json) shows the input format. [Method notes](references/method.md) gives the method and review boundary. The script validates parts of the structured workflow. Use review to assess evidence completeness and fitness for the decision.

Use the same `effort_scope` on each relevant card, with `unit`, `case_mix` and `measurement_boundary`. Compare matching scopes before interpreting totals. A successful comparison still needs credible outcome and failure measurement.
