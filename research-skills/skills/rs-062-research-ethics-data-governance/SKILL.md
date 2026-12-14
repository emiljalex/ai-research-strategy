---
name: rs-062-research-ethics-data-governance
description: Assess reuse authority, research data minimization, contextual reidentification, processor permission, or participant withdrawal across derived artifacts. Use when proposed processing or release depends on data governance.
metadata:
  skill-id: R062
  version: "0.2.0"
---

# Research Ethics & Data Governance

Use before processing or sharing research inputs and when a restriction or withdrawal needs downstream action. Send file recovery to R072 and claim wording to R058.

1. Identify the exact purpose, responsible principal, processor, proposed audience, retention scope, and evidence of authority. Evaluate only minimal approved metadata while permissions are unresolved.
2. Provide versioned source records with applicable allowlists and researcher-marked contextual identifier types. For a sharing request, supply the intended `audience`. When the policy declares a retention cutoff, supply the review date. For withdrawal, use affected pseudonymous source IDs and known dependency records.
3. Run `python3 -m research_skills run R062 input.json`. Honor denied and pending decisions. For contextual risk, ask the data owner to generalize, restrict, or review the necessary combination before release.
4. Keep a receipt or documented limitation for each derivative disposition. Use the data owner's established process for changes. Repeat the affected-artifact inventory after a confirmed change.
5. Ask the responsible data owner or appropriate reviewer to assess policy validity, privacy risk, and unresolved conditions. Treat absence of a flag as an unassessed area.

Run the local companion with this [synthetic input](assets/example.json) to see the returned artifact.

Use `python3 -m research_skills verify-withdrawal manifest.json` to observe receipts in a declared local store. Send scope coverage and unresolved privacy or receipt questions to the data owner. See [local withdrawal verification](../../docs/local-withdrawal.md).
