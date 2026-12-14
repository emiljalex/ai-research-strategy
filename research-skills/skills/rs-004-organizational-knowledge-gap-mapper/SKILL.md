---
name: rs-004-organizational-knowledge-gap-mapper
description: Map decision-linked evidence coverage in an approved research archive. Distinguish no retrieved match, inaccessible sources, changed context, missing metadata, and conflicting findings.
metadata:
  skill-id: R004
  version: "0.3.0"
---

# Organizational Knowledge Gap Mapper

1. Write the scoped question, decision, target population, setting, and any dated change that might materially affect transfer. Split questions when evidence can transfer to one outcome yet fail to transfer to another.
2. Record approved collections, terminology used in search and possible inaccessible areas. Use location labels already allowed to appear in the deliverable. Filter access before reading or matching evidence. For alternate terminology, verify whether the archive term actually denotes the intended population.
3. Group reports by verified investigation and preserve report locators and unresolved lineage. Assess relevance to population, setting, phenomenon and conditions of collection. Interpret dates against contextual changes, such as a policy or measurement break.
4. Mark conflicts for methodological interpretation, including operationally different definitions. Compare archived study conditions and evidence quality before recommending transfer. Use a bounded result if the search cannot establish coverage.
5. Use the companion to map gaps and draft a learning agenda. Prioritize authorized retrieval and metadata repair where those steps could avert new collection. Give each proposed action an owner, decision consequence and closure criterion.

Run `python3 -m research_skills run R004 skills/rs-004-organizational-knowledge-gap-mapper/assets/example.json`. See [coverage notes](references/method.md) for permissions, reported fit and review points. Use R061 to locate candidate evidence, and R019 to synthesize comparable findings across studies.
