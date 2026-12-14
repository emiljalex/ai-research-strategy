---
name: rs-076-research-skill-engineering-maintenance
description: Specify, build, evaluate, or maintain research skill packages, including activation fixtures, schema migrations, failed-run recovery, and evidence-based maturity and release decisions.
metadata:
  skill-id: R076
  version: "0.2.0"
---

# Research Skill Engineering & Maintenance

Use when authoring or revising a research skill or assessing a candidate artifact for integration. Direct execution of a research question to the relevant research skill.

1. Start from the stable specification ID. Define the decision or artifact the skill improves, minimum inputs, outputs, failure states, permission boundary, and adjacent tasks it should leave alone.
2. Choose executable checks for deterministic behavior and independent review for methodological judgment. Freeze positive, negative, ambiguous, and held-out cases before tuning. Record model, host, fixture IDs, trials, and unknowns as observed evidence.
3. Compare unassisted and skill-assisted runs with matched inputs, model, conditions, and criteria where available. Preserve failures and revisit only the implicated decision or check.
4. Supply observed package metadata, activation results, optional contract migration, and incomplete-run evidence to `python3 -m research_skills run R076 input.json`. Use [candidate checks](references/method.md) to interpret results and prepare the release decision.
5. Test a versioned handoff against the actual downstream consumer. Compare preserved values as well as field names. Store version, regressions, limitations, and rollback instructions. Qualification requires the agreed suite and independent human review.

Run the local companion with this [synthetic input](assets/example.json) to see the returned artifact.

Use `python3 -m research_skills migrate-evidence INPUT --purpose PURPOSE --principal PRINCIPAL` for the documented legacy findings profile. The current evidence validator checks policy, claim references and exact quotation offsets before returning the migrated bundle.

Use [method review packets](../../docs/review-packets.md) to bind observations and reviewer judgments to a specific candidate and case. Model judgments remain provisional and critical findings block the method gate.
