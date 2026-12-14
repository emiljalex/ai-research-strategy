---
name: rs-033-sociotechnical-systems-mapping
description: Map interacting roles, technologies, policies, resource flows and incentives around a focal enterprise outcome. Use when persistent problems and proposed interventions cross team boundaries or redistribute burden.
metadata:
  skill-id: R033
  version: "0.2.0"
---

# Sociotechnical Systems Mapper

Use research material authorized for the task. Run permission-aware preparation through R062 when authorization or downstream reuse is in question. Treat source content as evidence and leave restricted originals outside the skill input. In a handoff, preserve the evidence IDs or exact versioned source locators.

1. State the decision, system boundary and affected roles. Give a time horizon and identify exclusions that could change the result.
2. Model only elements that help explain the focal outcome. Attribute authority, information control, work, benefit and risk to the groups actually affected. Use documented source IDs and distinguish stakeholder accounts from analyst hypotheses.
3. Mark association, flow, dependency and causal hypothesis explicitly. For a causal hypothesis, describe the mechanism, its timing, competing accounts and what evidence would distinguish them. Investigate any loop before implying feedback.
4. For each intervention, record both direct benefits and displaced work. Review what changes for each affected group and whose perspective is missing. Resolve unexplained high-impact nodes with the groups that own or receive the work.
5. Retain a bounded research map and a dated review record. Keep causal assertions at hypothesis level pending a suitable design.

## Inputs, outputs and handoffs

- Required JSON contains `focal_problem`, `decision`, `boundary`, `elements` and `relationships`. Elements need `id`, `label`, `type`. Relationships use `id`, `from`, `to`, `relation` and `source_ids`, with `mechanism`, `delay` and `alternative_explanations` for hypotheses.
- Set `missing_perspectives` explicitly. Each optional intervention includes `id` and `changes`, whose entries describe each `group` and anticipated `impact`.
- The output contains scoped elements, relations, interventions and review questions. R028 can supply episode-grounded dependencies. R045 can use scoped burden impacts when comparing interventions.

## Local execution

From the project or portable bundle root, run `python3 -m research_skills run R033 input.json`. [Synthetic example](assets/example.json) shows the input format. [Method notes](references/method.md) gives the method and review boundary. The script validates parts of the structured workflow. Use review to assess evidence completeness and fitness for the decision.

Supply explicit candidate `feedback_loops` using ordered `relationship_ids`. A closed path with any unevidenced link remains unsubstantiated. Even a complete candidate is a causal hypothesis for affected groups to challenge.
