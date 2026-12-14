---
name: rs-016-negative-case-contradiction-investigator
description: Investigate an emerging claim against documented exceptions, context changes, measurement differences, and competing explanations.
metadata:
  skill-id: R016
  version: "0.2.0"
---

# Negative Case & Contradiction Investigator

Use when a finding may be too broad, a consequential claim needs challenge, or studies disagree. Work from the original claim, intended decision, and authorized evidence including earlier exclusions.

1. Specify population, setting, mechanism, time, outcome, and falsifying observation. Keep original wording and locators.
2. Search the defined corpus systematically using alternate terminology, disallowed assumptions, known exceptions, and underrepresented cases. Inspect original context. Record excluded, inaccessible, and unsearched areas.
3. Enter observations and hypotheses separately. Record date, scope, measurement concerns, source version and locator where known. Run R016 to classify candidates and flag documented exceptions to universal claims.
4. Test revised wording against both supporting cases and challengers. For a chronology candidate, check rollout dates, instruments, and populations before explaining it as change; for measurement problems, verify the original record first.
5. Deliver the challenge matrix, important case profiles, proposed scoped wording, and focused follow-up. Treat absence of a counterexample as a corpus-bound search result. A researcher approves interpretations and claim changes.

Code each located observation explicitly as confirming, contradicting, or indeterminate on the target outcome. A heading or placement in the challenge corpus does not make it a negative case. Preserve events, instrument boundaries and competing mechanisms separately; what observation would discriminate them?

Run the bundled helper from the collection root with `python3 -m research_skills run R016 skills/rs-016-negative-case-contradiction-investigator/assets/example.json`. Use [method notes](references/methodology.md) when checking interpretation or creating a new input. The [example](assets/example.json) is fictional.

Related skills. R019 to compare across studies. R058 to verify a quotation or source before relying on it.

When a dated in-scope exception invalidates a universal claim, the helper emits a bounded revision with the case locators. When a documented change separates comparable cases, use its temporal checks before interpreting the difference.
