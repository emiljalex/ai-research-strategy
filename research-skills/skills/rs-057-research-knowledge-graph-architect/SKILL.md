---
name: rs-057-research-knowledge-graph-architect
description: Design or query a permission-scoped research knowledge graph with typed evidence lineage, unresolved entity matches, and downstream correction impact. Use for recurring relationship questions across studies and decisions.
metadata:
  skill-id: R057
  version: "0.3.0"
---

# Research Knowledge Graph Architect

1. Ask for two or three relationships the researcher repeatedly needs to follow. Start with governed JSON tables. Define graph edges only where a competency question needs them.
2. Inventory source versions, policies, original locators, temporal validity and study dependence. Retain labels as published. Queue ambiguous names and overlapping samples for a steward.
3. Define typed and directional relationships. Cite the version and locator for every edge. Record its asserter and whether the relationship is observed, reported, inferred or reviewed.
4. Follow authorized paths for the competency questions. Keep inferred edges visibly provisional. A shared sample or a report aggregating studies changes evidence dependence. A graph path supplies no additional observations.
5. Rebuild on a permission change or correction. Use reverse lineage to flag decisions and outcomes for review. Report aggregate unavailable coverage and publish the remaining data only inside its authorized scope.

Run `python3 -m research_skills run R057 skills/rs-057-research-knowledge-graph-architect/assets/example.json` from the collection root. See [method and contract](references/methodology.md).
