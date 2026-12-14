# Method-dependent challenge and adjudication

For reflexive work inspect how positionality, researcher judgment, source relationships and theme construction shape claims. Ask whether plausible rivals or counterexamples were examined. For effects inspect which comparison would identify the contribution, whether treatment preceded outcome, whether assignment affects comparison, and whether exposure, denominator, or completion definitions shifted. Choose repairs such as recalculating comparable rates, retaining rival accounts, collecting targeted missing evidence, or narrowing the claim. A strong review may leave legitimate interpretations in contention.

Give `decision`, `methodological_stance`, and `coverage` containing stages examined, inaccessible source IDs authorized for disclosure, and shared reviewer dependencies. `claims` use `id`, `text`, `inference`, `design`, `evidence_ids`, and grounded candidate `confounders`. Use `comparison` with before and after population, eligibility and measurement when evaluating changed rates. `challenges` use `id`, `claim_id`, `kind`, `detail`, `evidence_ids`, `decision_consequence` and `check`. Record human adjudication with reason, repair and verification where relevant. The tool tests selected structured warnings; operational study validity, source independence and alternative interpretation remain matters for independent review.

For claimed proportions, add a claim-level `rates` array of records with `id`, `numerator`, `denominator`, `reported_rate` in the interval from 0 to 1, optional `absolute_tolerance` in proportion units, and located `evidence_ids`. Review the calculation and eligibility separately. A matching fraction alone cannot establish that two compared populations were comparable.

- [Braun and Clarke, quality in reflexive thematic analysis](https://uwe-repository.worktribe.com/OutputFile/6634603)
- [Hernán and Robins, causal inference](https://miguelhernan.org/whatifbook)
- [Lewin et al., the origin of GRADE-CERQual](https://pmc.ncbi.nlm.nih.gov/articles/PMC4624425/)
