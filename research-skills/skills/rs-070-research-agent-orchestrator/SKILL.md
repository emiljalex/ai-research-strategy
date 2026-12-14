---
name: rs-070-research-agent-orchestrator
description: Route a research investigation, coordinate authorized research skill stages, verify handoffs, and resume partial work while preserving evidence dependence and human decisions.
metadata:
  skill-id: R070
  version: "0.3.0"
---

# Research Agent Orchestrator

1. Identify the intended decision, research objective, affected groups and evidence scope. Classify the request and ask for the missing commitment when materially different methods fit. Start with one skill when sufficient.
2. For multiple tasks, propose stages with an owner, explicit dependencies, authorized source versions, input and output requirements, context budget and named review gates. Assign each stage a unique artifact. Run independent analyses in parallel only when they need no intermediate results.
3. Use **lightweight** for a focused task, **standard** for a bounded multi-skill investigation, or **high-rigor** for consequential investigations that need a separate methodological challenge before a human review. Apply authorization and critical handoff checks in every mode.
4. Check for blocked evidence, dependencies and output violations before integrating. Preserve competing interpretations. Count underlying evidence origins across stages. Keep decision ownership with the lead researcher.
5. Resume with the same plan and checkpoint after rechecking authorization and current source versions. Records show stages that completed, failed or need review. Seek approval for a changed human decision through the existing pilot process.

From the collection root use `python3 -m research_skills run R070 skills/rs-070-research-agent-orchestrator/assets/example.json`. See [method and execution contract](references/methodology.md).
