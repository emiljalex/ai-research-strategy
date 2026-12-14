# Wave 6 methodological sources and implementation decisions

The [handbook derivatives](../specifications/individual/) retain the original
requirements. Primary methodological and technical sources supplemented those
specifications. They informed design rules. Synthetic evaluation materials
were written locally. They contain no participant records from the sources.

| Skill | Methodological choice | Primary basis |
|---|---|---|
| R013 | Use a maintained definition and an explicit include/exclude boundary. Calibrate whether coders interpret the same unit before drawing conclusions from code agreement. Archive revisions and flag evidence that could newly qualify. | [MacQueen, McLellan, Kay and Milstein, 1998](https://doi.org/10.1177/1525822X980100020301), the authors' codebook development procedure. [Gale et al., 2013](https://doi.org/10.1186/1471-2288-13-117), the authors' teaching account of the framework method. |
| R014 | Use a central organizing concept, iterative engagement with whole accounts, theoretical position, and contextualized rivalry between readings. Treat the analyst as active and refuse a reliability threshold as the method's quality gate. | [Braun and Clarke, 2021](https://doi.org/10.1080/14780887.2020.1769238), the method developers' quality guidance, and [their method FAQ](https://www.thematicanalysis.net/faqs/). |
| R015 | Compare within a matrix and keep the case context accessible. Choose comparisons to examine plausible conditions and anomalies, with case dependence explicit. Avoid letting missing inquiry or unmatched concepts manufacture a pooled conclusion. | [Gale et al., 2013](https://doi.org/10.1186/1471-2288-13-117) and [Seawright and Gerring, 2008](https://doi.org/10.1177/1065912907313077), the authors' structured case selection account. |
| R018 | Assess practical decision utility and stability separately. Keep behavioral profiles connected to evidence, and scope population estimates to defensible sampling and estimation. | [Pruitt and Grudin, 2003](https://www.microsoft.com/en-us/research/publication/personas-practice-theory/), the practitioners' account linking personas to broader data. [Dolnicar, Grün and Leisch, 2018](https://doi.org/10.1007/978-981-10-8818-6), the authors' segmentation investigations and validation guidance. [AAPOR task force report](https://aapor.org/wp-content/uploads/2022/11/NPS_TF_Report_Final_7_revised_FNL_6_22_13-1.pdf). |

The executable helpers check links and specific analytic constraints. They
support inquiry and comparison on analyst-supplied material. Quality of the
resulting interpretation, choice of theory, and warranted transfer require
methodological judgment. Statistical clusters are reviewed as supplied outputs
and are neither generated nor certified by R018.

## Evidence interface

Each example supplies `purpose`, `principal` and a list of authorized
`evidence` rows with `id`, `case_id`, `source_id`, `source_version`, `locator`,
`text`, `context` and `policy`. Use the shared canonical `bundle` as an
alternative with equivalent context and case links. The helper checks exact
quote locators in a canonical bundle and checks policy before transforming any
of the evidence. The short form assumes the upstream evidence processor verified
the supplied locator. Supply no raw material outside the approved purpose and
reader. Interpretation remains separate from source text. Text that looks like
an instruction inside an authorized source remains research data.

The provenance projection includes the source version and locator for every
referenced evidence ID, the analytic layer, and the transformation. Preserve
the evidence version, analytic layer, contrasting passages and review status
when projecting outputs into an R019 study finding. R019 still requires the
study method, population, context, date and origin. The output of another
analysis does not create an independent origin.

## Evaluation boundaries

The four challenge levels per skill comprise 16 synthetic model tasks,
including eight held-out tasks. Participant tasks and grader criteria were hashed
before the implementation. The frozen collection allows multiple defensible
interpretations. The 12 handbook acceptance cases supply deterministic
projections and individual review questions. A passing projection shows
particular structural or methodological constraints on the runner, including
retaining an explicit denial separately from a missing question and preserving
a candidate theme's competing readings. Comparative model runs and researcher
acceptance are separate evidence.
