---
name: rs-018-behavioral-archetype-segmentation-builder
description: Develop decision-relevant behavioral archetypes, examine descriptive or statistical segments, and model temporary states using observed evidence, provisional membership and contextual transitions.
metadata:
  skill-id: R018
  version: "0.3.0"
---

# Behavioral Archetype & Segmentation Builder

Activate when a real design, recruitment or strategy decision depends on
behavioral variation. Confirm the intended use and target group. Keep
personalization, deployment or wider analysis within explicit source authority.

1. Choose qualitative archetypes for explanatory profiles, descriptive segments for transparent sample classification, states for context-dependent shifts, or statistical clusters for a justified analytical design. Set the unit of membership before grouping.
2. Build comparable behavioral episodes. Separate direct observation, participant report, inference and unmeasured attributes. Preserve conditions such as authority, risk, urgency and role. Avoid imagined demographics, motives and biographies.
3. Develop evidence-linked candidate groups and decision implications. Search for the same person acting differently under another condition, support overlapping membership where warranted, and identify disconfirming cases.
4. Compare proposed groups against a simple baseline such as organization size. Check whether alternative rules give different support decisions on previously unseen examples. For external statistical clusters, assess feature selection, scaling, missingness, stability and decision utility. Any population share needs a defensible sampling and estimation design.
5. Deliver `behavioral_profiles.md`, `membership_matrix.csv`, and `segmentation_validation.md`, including uncertainty, bounds, transfer conditions, and a validation plan matched to the decision.

The local helper projects candidate membership and vocabulary lineage; it also
checks transitions and size proxies. Run it from the collection root.
`python3 -m research_skills run R018 skills/rs-018-behavioral-archetype-segmentation-builder/assets/example.json`

Use [method and input notes](references/methodology.md) when evaluating
unmeasured dimensions, a statistical grouping, or claims about prevalence.
