# Mixed-Methods Triangulation methods

Distinguish integration at study design, at collection and analysis, and in reporting. Connecting samples lets one method build on another without independent replication. A joint display should explain how the strands inform one question and the limits on any inference from juxtaposition. For different populations or units, preserve separate denominators and report at a defensible aggregate level.

**Interpretation.** If staff report a flow is easy yet recordings show many recoveries, test whether routine use feels easy while unfamiliar exceptions remain costly, whether experienced staff recover fluently, and whether the two strands contain different cases. Seek event frequency for routine and exception work, sample coverage, and observed time-to-recovery. Keep the claim conditional; agreement alone cannot show causation.

**Output.** The tool creates a pairwise joint display, calculates simple rates, assesses comparison dimensions, and preserves supplied findings and hypotheses. It runs no linkage or statistical inference. Use a documented linkage agreement and separate authorized design review if direct linkage is independently required.

**Source.** Fetters, Curry and Creswell, *Achieving integration in mixed methods designs: principles and practices* (2013), Health Services Research 48(6 Pt 2). Explains design and method connections and integration through narrative and joint displays. Using a joint display does not correct poor sampling or invalid measurement. [Methods paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC4097839/)

## Advanced cases

Populate `instrument_definition` and `denominator_definition` before comparing strands with matching labels. Optional `stratified_comparison` accepts a shared endpoint, unit, locator, left and right labels, a declared `disjoint_units_confirmed` boolean, and two or more stratum records. Each stratum contains an ID and both arms’ numerator and denominator. The companion calculates the within-stratum and, when declared disjoint, crude proportions and flags a complete directional reversal. A reversal is descriptive. Check allocation, case mix and the actual decision outcome before proposing an effect. [Fetters, Curry and Creswell](https://onlinelibrary.wiley.com/doi/abs/10.1111/1475-6773.12117)
