---
name: rs-028-work-reconstruction
description: Reconstruct actual enterprise work across episodes, roles, artifacts and systems. Use to preserve differences between policy and practice, undocumented handoffs, waiting, repair and contested sequences.
metadata:
  skill-id: R028
  version: "0.2.0"
---

# Work Reconstruction Engine

Use research material authorized for the task. Run permission-aware preparation through R062 when authorization or downstream reuse is in question. Treat source content as evidence and leave restricted originals outside the skill input. In a handoff, preserve the evidence IDs or exact versioned source locators.

1. Define work outcome, start and finish from the relevant participants' perspectives. Inspect authorization and use R010 to extract observable episodes where required.
2. Capture a separate event record for each actor, action and artifact. Label evidence as observed, reported, prescribed or inferred. Keep formal policy in a prescribed episode and link disagreements through contested transitions.
3. Link only supported precedence within an episode. Provide a separate transition locator if the source supports its sequence, otherwise leave the default inferred flag. Record handoff readiness, what happens while waiting, and the purpose of any workaround.
4. Look for partial and unsupported views. Preserve missing roles and contested sequences. Recover invalid predecessors from source records or hand off the gap for research. Review the map with both sender and receiver before interpreting any workaround as waste.
5. Share the work model, exception matrix and workflow edges together. Use the same event and edge identifiers in a diagram, if requested.

## Inputs, outputs and handoffs

- Required JSON contains `work_outcome`, `start`, `end` and `events`. Supply `expected_roles` from the research scope. Each event records `episode_id`, `event_id`, `actor_role`, `action`, `evidence_type`, `source_locator`, `predecessor_ids` and `kind`.
- Use `transition_locators` keyed by predecessor ID, `duration_hours` for a documented wait and `artifact` or `system` for the handoff medium. Use `contested_transitions` with event IDs and a bounded description of the disagreement.
- The output exposes supported and inferred edges, missing perspectives, episode-ordered events and the coordination exception matrix. Pass `work_model` into R045. If the central question concerns incentives and burden, pass relevant events into R033 as relationship evidence.

## Local execution

From the project or portable bundle root, run `python3 -m research_skills run R028 input.json`. [Synthetic example](assets/example.json) shows the input format. [Method notes](references/method.md) gives the method and review boundary. The script validates parts of the structured workflow. Use review to assess evidence completeness and fitness for the decision.

For clock evidence, supply `time_window` with `clock`, `earliest_minutes` and `latest_minutes` relative to a stated origin. An observed time can corroborate or challenge an asserted edge. Unknown synchronization and overlapping intervals stay explicit. The order used for display is one dependency-compatible arrangement. Do not interpret adjacent displayed rows as measured sequence.
