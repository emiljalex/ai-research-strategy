# Design and integration

For an estimate, first specify the target denominator and measurement context. An incomplete probability frame can still differ from the target and a high response count alone says little about coverage. Observational effect estimation may be defensible when the identification logic, measurement and counterfactual are credible. Record specialist review when identification depends on strong assumptions or unusual assignment.

Exploratory sequential designs can build survey items after observing local distinctions. Explanatory sequential designs can sample anomalous events after quantifying a pattern. Convergent designs need a merge question and explicit comparability decisions. Preserve the construct history from evidence ID to item ID, pretest comprehension and response process, and retain changes. Where logs and surveys disagree, inspect whether the units, windows, instruments and observed groups actually match.

Provide `decision`, `questions` with `id`, `text`, `inference`, `unit`, and `population`, and `available_methods`. Inference values are description, explanation, estimation, comparison and causal-effect. Add `access` describing approved collection, frame, instrumentation, assignment and missing contexts. For effects, include target, assignment unit and any identification strategy. Use the question fields `outcome_compatible` and `cross_unit_interference` to flag known comparability and interference problems. Supply optional construct records with evidence IDs and instrument items for exploratory sequential designs. The companion checks declared access and produces ordered steps. A researcher establishes power, sample adequacy, design fit and approvals. Estimation from a nonprobability design with defensible adjustment and other context-specific designs need an explicit manual review of the default routing.

- [AAPOR Disclosure Standards](https://aapor.org/standards-and-ethics/disclosure-standards/)
- [CDC cognitive interviewing guidance](https://www.cdc.gov/nchs/ccqder/question-evaluation/cognitive-interviewing.html)
- [Fetters, Curry and Creswell on mixed-methods integration](https://pmc.ncbi.nlm.nih.gov/articles/PMC4097839/)
- [Hernán and Robins on causal identification](https://miguelhernan.org/whatifbook)
