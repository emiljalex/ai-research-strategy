---
name: rs-002-research-methodology-architect
description: Design a research protocol that fits the requested inference, population, feasible access, and evidence. Use for choosing methods or sequencing studies after the decision is established.
metadata:
  skill-id: R002
  version: "0.3.0"
---

# Research Methodology Architect

1. Write the decision, inference for each question, analysis unit, population, and intended claim. For a causal effect, identify intervention, comparator, outcome and time horizon. Identify the assignment unit, spillovers and concurrent changes separately.
2. Compare two defensible designs using currently authorized access. Volunteer interviews can establish experiences and suggest constructs. A population estimate needs a justified measurement and inference route, including an explicit denominator and coverage, nonresponse or selection assumptions. Log analysis is limited by the events captured.
3. If constructs are unfamiliar, use qualitative evidence to develop and track survey items. Define cognitive pretesting and revision before fielding. For mixed methods, state whether one strand builds the instrument, selects cases, explains an observed pattern or is compared in a joint display. Preserve incompatible measures and unresolved disagreements.
4. Specify recruitment or selection, analysis, adequacy logic, and the strongest defensible claim under access restrictions. Keep permission, consent, pilot and review dependencies in the study sequence. Use a scoped interim design if the preferred design cannot proceed.
5. Use the companion to generate a design and inference contract. Review the proposal with the researcher and check any inferred access or identification assumptions against the study record.

Run `python3 -m research_skills run R002 skills/rs-002-research-methodology-architect/assets/example.json` from the collection root. Use [design notes](references/method.md) for input fields or complex design choices. Use R001 if the underlying decision is still unclear.
