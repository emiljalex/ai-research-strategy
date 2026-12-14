---
name: rs-061-research-repository-intelligence
description: Find authorized versioned research excerpts, expose report-only and stale evidence, and diagnose archival retrieval gaps.
metadata:
  skill-id: R061
  version: "0.3.0"
---

# Research Repository Intelligence

Use to find and responsibly reuse research in an existing governed collection. Verify identity, permitted purpose, retention, and lineage with the data owner before query processing.

1. Triage inventories for source-complete, partial, report-only, and inaccessible materials. Carry stable study and source version IDs and original evidence status. Use R072 for ingestion and R062 for access decisions.
2. Query R061 with the current authorized manifest. Provide a representative request and contextual terms. Expand historical synonyms and actor vocabulary in a second query if needed, keeping the query coverage.
3. Review excerpts in context. Match dates, samples, methods, product versions, limitations, and source layers. Cite the version and original offsets. Keep contradictory or superseded records available where authorized and relevant.
4. On a corrected or withdrawn source, rerun the query from the current manifest and audit externally retained derivatives. Use an explicit missing-evidence result when search provides no relevant match.
5. Report known-answer, confusing, stale, contested, inaccessible, and no-answer retrieval outcomes. Track answer-support quality separately. Ask records owners to authorize access, correction, restriction, and retention, and researchers to approve analytical reuse.

Before ranking a derivative, verify that its complete versioned source chain is eligible for the same task. After retrieval, prioritize a new declared origin over another copy when the review budget is scarce, while retaining informative authorized contradictory and earlier reports.

Run the bundled helper from the collection root with `python3 -m research_skills run R061 skills/rs-061-research-repository-intelligence/assets/example.json`. Use [method notes](references/methodology.md) when checking interpretation or creating a new input. The [example](assets/example.json) is fictional.

Related skills. R062 for authorization decisions. R072 for local intake. R069 for assembling the smallest relevant context.

When a source is withdrawn, verify fresh retrieval and separately check the relevant declared local exports, summaries and indexes with [withdrawal verification](../../docs/local-withdrawal.md).

Use `retrieval_mode: hybrid` with a governed R057 vocabulary and graph, or dates, study, population, and method filters. The result records exact and expanded terms and the eligible relationship IDs. Report alias ambiguity and compare against the default lexical search. Curated aliases support retrieval without making entity identity or inference claims.
