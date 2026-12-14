---
name: rs-046-human-ai-division-of-labor
description: Allocate information gathering, decisions, action, verification and recovery between people and AI. Use to evaluate whether oversight is observable, timely and authorized for consequential work.
metadata:
  skill-id: R046
  version: "0.2.0"
---

# Human-AI Division of Labor

Use research material authorized for the task. Run permission-aware preparation through R062 when authorization or downstream reuse is in question. Treat source content as evidence and leave restricted originals outside the skill input. In a handoff, preserve the evidence IDs or exact versioned source locators.

1. Decompose an outcome into information gathering, interpretation, decision, action, verification and recovery. Include the party accountable for each consequential action and the person who can actually prevent or reverse it.
2. Identify what the reviewer sees and whether it reveals the seeded failure before an irreversible deadline. Observe actual detection and correction under realistic workload rather than counting approvals.
3. When a consequential action lacks permission, observation or recovery, mark it blocked. When review is ineffective, move the decision earlier or keep the person in control of execution. Preserve burden and exceptions in the handoff.
4. Define acknowledgment, escalation treatment and ownership of the fallback when review is refused or the owner is away. Identify review context and completion evidence. Design a seeded-failure pilot compared with human-only work.
5. Present the operating model and pilot separately for owner review. Reevaluate when latency, model reliability, staffing or decision rights change.

## Inputs, outputs and handoffs

- Supply `tasks` with `id`, `task`, `consequential`, `decision_owner`, `authorized_actor`, `observable_result`, `recovery_owner`, `fallback`, `action_permitted`, `review_context`, `review_can_detect`, `review_seconds` and `intervention_window_seconds`. Missing review evidence degrades the proposed allocation.
- The output includes a responsibility matrix, handoff contracts and a baseline-pilot plan. Review context may summarize the evidence packet and its availability conditions.
- Use R017 to understand cognition and hard-to-observe cues. R047 takes the proposed allocation and designs the workflow. R053 measures actual quality and correction after execution.

## Local execution

From the project or portable bundle root, run `python3 -m research_skills run R046 input.json`. [Synthetic example](assets/example.json) shows the input format. [Method notes](references/method.md) gives the method and review boundary. The script validates parts of the structured workflow. Use review to assess evidence completeness and fitness for the decision.

Use [seeded-failure pilot measurements](../../docs/operator-trials.md) to compare matched operator observations, workload, recovery and outcome quality. A saved stop signal stays visible even when the assisted arm appears faster.

When oversight timing matters, supply located `review_timing_evidence` with `basis`, `source_ref`, `tail_seconds` and `queue_seconds` upstream of the irreversible window. Only `observed` and located inputs support the timing check. Use a documented tail statistic under matched load rather than a throughput average.
