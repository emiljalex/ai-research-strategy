---
name: rs-020-mixed-methods-triangulation
description: Integrate qualitative, quantitative, and behavioral evidence through a joint display with explicit compatibility and sample-overlap rules.
metadata:
  skill-id: R020
  version: "0.2.0"
---

# Mixed-Methods Triangulation

Use for an integration question where more than one evidence strand can contribute. Retain the original methods and notes on population, sample, unit, construct, time, denominator, and eligibility.

1. State whether strands were planned in parallel, used to design one another, or linked in analysis. Mark a provisional design when it is unknown.
2. Make one strand record per comparable finding. Preserve descriptions and original source locators. Supply counts only for well-defined observed events with explicit denominators; track missing data separately.
3. Run R020 to calculate within-strand rates and build the joint display. Check all construct, population, timing, and unit differences. Distinct sample labels leave independence unresolved. Same-sample strands can supply complementary methods.
4. For disagreement, formulate at least two rival accounts and name an observation that would distinguish them. Separate the different constructs underlying reported experience and observable behavior where appropriate. Keep relationship labels provisional.
5. Deliver the display and a memo describing what the combined account adds, where results diverge, what follow-up is needed, and which interpretation could change a decision. A researcher reviews methodological fit, with statistical input when needed.

Check operational definitions and eligibility even when two sources use the same metric label. When aggregate and subgroup patterns may differ, construct the two-arm count table, compare directions within strata and pooled, and say whether composition, assignment or outcome definition explains why a causal claim is unsafe. Use the same endpoint and observation window for a numeric comparison.

Run the bundled helper from the collection root with `python3 -m research_skills run R020 skills/rs-020-mixed-methods-triangulation/assets/example.json`. Use [method notes](references/methodology.md) when checking interpretation or creating a new input. The [example](assets/example.json) is fictional.

Related skills. R019 for comparisons between studies. R016 for testing explanations of divergent results.

Use the joint display’s candidate integration check to distinguish routine and exception cases where meaningful. Preserve each strand’s unit, sample, records and possible disconfirmation during follow-up.
