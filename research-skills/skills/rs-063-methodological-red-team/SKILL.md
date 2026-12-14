---
name: rs-063-methodological-red-team
description: Independently challenge consequential research designs, interpretations, and recommendations. Match objections to the study's methodological stance, supporting evidence, and decision risk.
metadata:
  skill-id: R063
  version: "0.3.0"
---

# Methodological Red Team

1. Establish the research contribution, method and intended decision. Consider reviewing the authorized evidence before reading the analyst's rationale. Disclose shared models, instructions, extract selection and inaccessible sources.
2. Compare each material claim with what its design can support. Locate counterexamples, leading questions, missing groups, changed denominators, synthetic transformations, and rival explanations. Pick the challenge most capable of changing the decision, and propose a check that could distinguish explanations.
3. Review method fit. For reflexive thematic analysis, examine reflexivity, thematic coherence and the path from evidence to interpretation. A coding-agreement veto needs a design that actually aims at coder agreement. For causal claims check timing, comparability, measurement, selection, and potential confounding. Inspect proportions or trends under a common eligibility rule before treating a denominator shift as a change in behavior.
4. Use the companion to classify challenges as confirmed error after adjudication, credible threat, unresolved question, mismatch in review criteria, or preference. Connect each material item to the claim, consequence and corrective test. Preserve disputed and repaired entries.
5. Escalate consequential unresolved findings to the researcher. Record which claims still need checks, the review scope and what additional evidence would resolve a remaining dispute.

Run `python3 -m research_skills run R063 skills/rs-063-methodological-red-team/assets/example.json`. See [review notes](references/method.md) for the contract. This skill reviews research methodology and evidence.
