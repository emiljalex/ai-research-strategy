---
name: rs-058-evidence-provenance-claim-auditor
description: Audit draft research findings, quotations, calculations, and their source lineage before reuse or publication. Use to detect altered quotes, evidence dependence, inaccessible originals, or claim scope that needs review.
metadata:
  skill-id: R058
  version: "0.2.0"
---

# Evidence Provenance & Claim Auditor

Use on existing claims and their evidence links. Use R010 to prepare new extracts, R059 to reconstruct a run, or R016 to investigate a substantive contradiction across the evidence.

1. Split compound claims while preserving exact original wording, population, period, comparator, and implied causality. Register claim IDs and downstream uses.
2. Collect authorized `sources`, `evidence`, and `claims`, with explicit `purpose` and `principal`. Put evidence IDs into separate `support` and `contradicts` lists. Record declared common lineage on source records where documented.
3. Run `python3 -m research_skills run R058 input.json` from the collection root. Review the claim ledger, critical failures, evidence ceilings, and downstream revision targets.
4. Check each percentage against the advertised and source populations, inclusion rules, and units. Compare events, people, and eligible completers separately. For each unblocked claim, inspect counterevidence and propose wording that preserves the measure, setting, and scope. Ask the responsible researcher to confirm entailment and independence.
5. Recheck revised claims and affected summaries, charts, and recommendations. Retain the original claims and adjudication history.

Run the local companion with this [synthetic input](assets/example.json) to see the returned artifact.
