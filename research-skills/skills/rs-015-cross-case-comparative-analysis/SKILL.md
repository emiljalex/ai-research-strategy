---
name: rs-015-cross-case-comparative-analysis
description: Compare bounded qualitative cases, preserve within-case context and organizational clustering, distinguish explicit absence from missingness, and test conditional patterns across meaningful comparators.
metadata:
  skill-id: R015
  version: "0.3.0"
---

# Cross-Case Comparative Analysis

Activate when a research decision depends on variation between teams, episodes,
people, institutions or other bounded cases. For comparing findings from
multiple separate studies, start with R019 and carry through study lineage.

1. Define what counts as a case and its relation to people, events, organizations and archives. Write the within-case claim first, including conditions, connections across events and disagreement.
2. Specify each comparison dimension and its observable scope. Distinguish directly observed presence, explicit negative evidence, unasked, unclear, unavailable and inapplicable. Keep an explicit source locator and coverage note in each substantive cell.
3. Challenge equivalence before interpreting contrasts. Check whether apparently identical categories refer to different acts, collection protocols, periods, risks or access. Treat independent organizational replication separately from multiple participants, logs, or summaries of a common episode.
4. Investigate condition-specific patterns and meaningful exceptions. Compare within a relevant stratum and report where comparison has no overlap. Ask which evidence could distinguish the candidate accounts, and keep causal and population claims bounded to the study design.
5. Deliver `case_profiles.md`, `comparison_matrix.csv` and `comparative_findings.md` with source locators, qualifying conditions, contrasts, and a sampling or observation follow-up.

Use the local helper to validate cells and inspect changes after stratifying.
`python3 -m research_skills run R015 skills/rs-015-cross-case-comparative-analysis/assets/example.json`

Read [method and input notes](references/methodology.md) when forming
comparisons that may span institutions or collection protocols.
