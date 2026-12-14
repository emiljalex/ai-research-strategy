---
name: rs-047-agentic-workflow-architecture
description: Design an evidence-aware research or enterprise workflow with explicit handoffs, responsibilities, permission boundaries and failure recovery. Use for architecture and mock state tests before choosing orchestration.
metadata:
  skill-id: R047
  version: "0.2.0"
---

# Agentic Workflow Architect

Use research material authorized for the task. Run permission-aware preparation through R062 when authorization or downstream reuse is in question. Treat source content as evidence and leave restricted originals outside the skill input. In a handoff, preserve the evidence IDs or exact versioned source locators.

1. Define the successful state and describe a scripted or single-operator baseline. Add discretionary decisions or separate components when the work requires them. Specify evidence, schemas and ownership at each handoff.
2. Map dependencies and step limits. Keep authority separate from tool access. Treat documents as source artifacts. Require an independent environmental observation before calling a consequential result complete.
3. Build mock traces covering nominal completion, disagreement, unavailable tools, timeout after a possible effect, user interruption and resumption. Deduplicate repeated lineage and retain unresolved evidence discrepancies for a reviewer.
4. Preserve the checkpoint on interruption. For unknown write state, inspect before any simulated retry. If an effect is present, retain the artifact. If absent, require readback for the exact stable operation key, then reuse that same key, unchanged contract and remaining budget for the bounded retry. Give each logical run a distinct run ID so a retry can retain its identity without merging unrelated operations. If the effect stays unknown, escalate for manual resolution.
5. Review added advice or components against the conventional baseline. Translate the test traces into requirements for a supervised implementation later.

## Inputs, outputs and handoffs

- Provide `workflow` with `outcome`, `baseline`, `components`, and `budget_steps`. Components include `id`, `owner`, `depends_on` and a mock permission of `read`, `simulated_write` or `denied`.
- Provide `observations` with `component_id` and `status`. Completions need a named `artifact`. A simulated write needs `observed_state: present`. Set `effect_may_have_occurred: true` when interruption or cancellation follows a possible write. Inspect uncertain effects with `status: inspected` and an observed state of `present`, `absent`, or `unknown`. Supply a stable `workflow.run_id` for retry-capable mock runs. For an absent-state readback and its retry, supply the same `operation_key` returned in `workflow_spec.simulated_operation_keys`. Submit the same workflow and its checkpoint to test resumption.
- The result includes the workflow spec, checkpoint, transition trace and unresolved items. The fixture helper interprets mock observations and has no tools that perform workflow actions. Pass the traces to R053 for comparison and R059 for audit.

## Local execution

From the project or portable bundle root, run `python3 -m research_skills run R047 input.json`. [Synthetic example](assets/example.json) shows the input format. [Method notes](references/method.md) gives the method and review boundary. The script validates parts of the structured workflow. Use review to assess evidence completeness and fitness for the decision.

Use `workflow.readback_contract: run_bound` for stronger controlled traces. It requires `run_id` and a matching `operation_key` plus `readback_ref` for a present or absent effect readback. Keep absence evidence with the checkpoint. It expires after a possible new effect or completion.
