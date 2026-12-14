---
name: rs-019-cross-study-meta-synthesis
description: Compare research findings across studies while retaining data dependence, non-equivalent concepts, evidence layers, and contexts.
metadata:
  skill-id: R019
  version: "0.3.0"
---

# Cross-Study Meta-Synthesis

Use for cumulative research that crosses studies, archives, products, or periods. Start with a synthesis question, intended decision, transparent inclusion criteria, and explicit analytic method.

1. Catalogue method, population, context, timing, product and policy versions, original data availability, limitations, and underlying dataset for each study or report. Record inaccessible or excluded studies and source overlap. Never infer independent origins from report count.
2. Extract source-grounded study findings into a matrix. Keep primary observations, authors’ findings, synthesis interpretations, and simulations in distinct layers. Use locators appropriate to the original artifact.
3. Preserve study-specific meanings when matching concepts. Use R019 to compare directions, highlight candidate version/time differences, and display source dependence. Review flagged differences by opening the original documents.
4. Propose higher-order interpretations with named contributions and limits. Test the new interpretation against negative cases and include plausible alternatives and unanswered evidence gaps.
5. Describe the method actually performed. Obtain researcher approval for consequential conceptual translations and transfer claims before drafting the final synthesis.

Classify each finding independently of the parent study. For example, a report containing field observations can also contain a tabletop simulation. Use simulation to explore hypotheses and never count it as fresh empirical corroboration. Record partial participant or dataset overlap even where origins have separate IDs.

Run the bundled helper from the collection root with `python3 -m research_skills run R019 skills/rs-019-cross-study-meta-synthesis/assets/example.json`. Use [method notes](references/methodology.md) when checking interpretation or creating a new input. The [example](assets/example.json) is fictional.

Related skills. R061 for permission-aware repository search. R016 for challenging the cross-study interpretation. R020 for mixed-method integration.

Check any direction-coding conflict against both original passages. Identical text with inconsistent direction labels requires recoding or corroboration before being used as evidence of change.

Before interpreting disagreement as a possible change over time, check that both records declare comparable populations, contexts and methods. Treat missing or different scope as a contextual divergence and retain both locators.

For explanatory synthesis, use the optional `interpretations` list. Each candidate names a mechanism, boundary condition, distinguishing observation, and visible finding IDs for support and counterevidence. Retain competing accounts and review sample dependence before choosing an explanation.
