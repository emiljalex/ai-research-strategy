---
name: rs-017-cognitive-task-analysis
description: Investigate cues, judgment, expertise and exceptions within specific incidents of skilled work. Use for critical incident elicitation, cognitive demands and novice difficulty, especially before delegating judgment.
metadata:
  skill-id: R017
  version: "0.2.0"
---

# Cognitive Task Analysis

Use research material authorized for the task. Run permission-aware preparation through R062 when authorization or downstream reuse is in question. Treat source content as evidence and leave restricted originals outside the skill input. In a handoff, preserve the evidence IDs or exact versioned source locators.

1. Bound the skilled task and operational setting. Ask what decision, cue or exception the investigation needs to explain. Describe when and how each expert acquired relevant experience.
2. Start with a short task diagram. Mark points where choices diverge. Conduct a knowledge audit and then probe a concrete incident. Use the timeline and artifacts visible to the participant before naming any possible explanation. Record what they noticed, expected, chose and revised.
3. Build one record per incident. Tag the analyst's interpretation, participant's reported strategy or observed behavior. When the available account only lists steps, return the generated probes and identify which artifacts or observation could recover the decision context.
4. Compare strategies within matching and contrasting conditions. Preserve differences in the incidents. Treat relationship knowledge, local expectations and unavailable cues as design dependencies. Present instrumenting or teaching the cue as options for review.
5. Hand the cognitive demands, incident profiles and support options to the relevant practitioners. Ask where the reconstruction misses concurrent work, inaccessible information or timing.

## Inputs, outputs and handoffs

- Required JSON contains `task`, `setting` and `incidents`. Each incident supplies `id`, `phase`, `context`, `decision` and source pointers in `source_ids`. Use `basis` to mark reported reasoning, observed behavior or analyst inference.
- Add `cues`, `uncertainty`, `knowledge`, `strategy`, `novice_difficulty` and `potential_error`. Preserve the actual gap when the incident does not describe these. Use `agent_unavailable_knowledge` for critical inputs unavailable to a proposed AI.
- The output gives a structured demands table, incident profiles, contextual variation, support options and open probes. For broader workflow context use R028. For responsibility design use R046.

## Local execution

From the project or portable bundle root, run `python3 -m research_skills run R017 input.json`. [Synthetic example](assets/example.json) shows the input format. [Method notes](references/method.md) gives the method and review boundary. The script validates parts of the structured workflow. Use review to assess evidence completeness and fitness for the decision.

Keep elicitation neutral. Ask what, if anything, the practitioner noticed, found unclear or considered. Preserve already reported cues and strategies and avoid assuming an undocumented turning point.

The companion emits `cognitive_evidence_status` independently of observed actions. Put an evidenced practitioner's account in a separate reported incident or evidence-linked record. An observed action with a plausible analyst-supplied cue stays an elicitation target.
