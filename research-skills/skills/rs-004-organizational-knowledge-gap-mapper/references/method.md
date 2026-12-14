# Question-level coverage and applicability

Track search and evidence gaps independently. A limited search yields no known match in the searched scope and leaves the excluded scope open. Distinguish a material coverage mismatch from missing metadata. Permitted older material may inform the current question when the practice and population are stable. A relevant documented change is a reason to verify applicability and preserve historical evidence.

Use `purpose`, `principal`, and `coverage` with `searched_locations`, `inaccessible_locations` and `complete`. Give `questions` stable IDs and `text`, `decision`, `population`, and `setting`, plus `change_date` or an explicit `gap_consequence` where appropriate. A `reports` row has `id`, `question_ids`, optional verified `study_id`, `date` of collection, `population`, `setting`, `stance`, and `locator`. For approved derivative rows, supply `derived_from` pointing to authorized origin records in the request. A denied, missing or cyclic origin keeps the derivative out. `policy` uses repository `purposes` and `principals`. Purpose and principal are supplied by a verified caller.

The current runtime compares declared values exactly after case and whitespace normalization. Human review handles synonymous terms, partial population overlap, cross-context transfer, qualitative evidence strength, and revising an inaccurate date-of-change or relationship. Study count is distinct registered study IDs, conditional on accurate lineage. Contradictory stances are leads for adjudication, which should recognize epistemological or measurement differences.

- [GRADE-CERQual paper 6, assessing relevance](https://pmc.ncbi.nlm.nih.gov/articles/PMC5791042/)
- [Cochrane handbook, grouping multiple reports of one study](https://www.cochrane.org/authors/handbooks-and-manuals/handbook/current/chapter-05)
