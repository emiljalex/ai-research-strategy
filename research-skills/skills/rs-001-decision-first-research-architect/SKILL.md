---
name: rs-001-decision-first-research-architect
description: Frame an unresolved organizational decision, viable alternatives, and evidence that could change action before commissioning research.
metadata:
  skill-id: R001
  version: "0.2.0"
---

# Decision-First Research Architect

Use for an unclear research ask, roadmap pivot, or ambiguous request for validation. A study topic and deliverable alone do not establish a pending decision. Escalate a blocked choice to the named decision owner when the outstanding issue concerns authority, policy, or value trade-offs.

1. Read the supplied brief and identify the choice, alternatives, owner, horizon, affected population, criteria, constraints, and locators. Mark inferred alternatives as candidates for validation. Preserve missing fields.
2. For each alternative, elicit the factual premise it relies on and an observation that could weaken, favor, or eliminate it. Retain the alternative ID or name, evidence locator, sensitivity judgment, and feasibility.
3. Put open empirical uncertainties in the evidence matrix. Refer unsettled policy, authority, and value questions to the named stakeholder. Retain resolved facts and their source links.
4. Run R001 on the structured input. Check the returned dates against the project calendar and required access. Review scope with the researcher and the choice with the accountable stakeholder.
5. Deliver a decision contract, decision-evidence matrix, and minimal, broader, or nonresearch options. Give each option an explicit stop or escalation condition. Record decisions as pending until the accountable person makes them.

Before you schedule work, classify the named choice as open, fixed, or authority-disputed. If the request names a fixed choice, identify a separate reversible downstream decision. Enter empirical prerequisites under `depends_on`. A successor needs its required evidence in time; name the maneuver if an earlier gate fails.

Run the bundled helper from the collection root with `python3 -m research_skills run R001 skills/rs-001-decision-first-research-architect/assets/example.json`. Use [method notes](references/methodology.md) when checking interpretation or creating a new input. The [example](assets/example.json) is fictional.

Related skills. R006 for domain preparation. R069 for transferring the agreed decision frame and evidence to later analysis.
