# Everyday use

Start with the decision and the intended audience. Use the local router for a
short explicit request or choose by ID in the [skill index](../catalog/skill-index.md).
An ambiguous match asks for a selection. The phrase router is a convenience
for known requests. Codex uses package descriptions for its own implicit
activation. Use an explicit package mention when the responsibility is clear.

Each skill folder contains an `assets/example.json` with a synthetic input.
From the library root, run the companion with the matching ID. Read the skill
for inputs, failure behavior and the interpretation or sign-off needed.

```sh
python3 -m research_skills run R058 skills/rs-058-evidence-provenance-claim-auditor/assets/example.json
python3 -m research_skills import demonstrations/historical-archive/inputs/manifest.json
python3 tools/run_demonstrations.py --output-dir /tmp/research-skills-preview
```

### A stakeholder asks for research

| Skill | Everyday request | What comes back |
|---|---|---|
| R001 | Frame which return scenarios still justify research before the rollout. | Candidate decision contract, deadlines or dependencies, rescoping questions |
| R006 | Get me oriented in dispatch exceptions across the sources we can use. | Context brief, disputed terminology, formal versus actual work, expert probes |
| R016 | Find cases that challenge the claim that supervisors review every exception. | Challenge matrix, scope gaps, possible wording change |
| R019 | Compare three studies before reusing their findings for this year’s roadmap. | Study matrix, coverage, report limits, origin relationships |
| R020 | Reconcile portal usage, survey preferences and contextual interviews. | Joint display with compatible measures, differing contexts and unresolved comparisons |

### Reuse a research archive responsibly

| Skill | Everyday request | What comes back |
|---|---|---|
| R062 | Check whether these notes may be reused for a different audience. | Permission status, contextual review, withdrawal impact |
| R072 | Build a versioned inventory of the older reports and exports. | Fingerprints, source manifest, duplicate groups and exceptions |
| R010 | Prepare exact interview segments and flag uncertain speakers. | Locatable excerpts, rejected quotes, cue and alignment exceptions |
| R061 | Retrieve earlier studies about warehouse approval delays. | Authorized text windows with scope, dates and evidence ceiling |
| R069 | Assemble only the passages needed to brief an investigator, including challenges. | Bounded context manifest, excerpts and budget or access failure status |
| R058 | Verify that these numbers and quotations trace to their cited sources. | Claim ledger, arithmetic or quote issues and review queue |
| R059 | Record how the archive and conclusions were produced so we can trace a correction. | Versioned activity record, impact chain and repeatability limits |

### Design an intelligent workflow

| Skill | Everyday request | What comes back |
|---|---|---|
| R017 | Explain what an experienced dispatcher notices before routing an exception. | Decision episodes, cues, strategies and concrete probes |
| R028 | Reconstruct how returns move after a tool fails. | Event and handoff model, competing pathways and unresolved gaps |
| R033 | Map where the approval policy shifts workload, responsibility and delay. | Relationship map, burden changes, hypotheses and validation questions |
| R045 | Compare rules, process changes and AI drafting for this workflow. | Opportunity cards with effort, failure modes and testable comparisons |
| R046 | Decide who owns the judgment and approval on costly returns. | Responsibility matrix, handoff, timing and intervention conditions |
| R047 | Design a mock workflow that can safely resume after an uncertain effect. | Permission-aware state table, checkpoint and simulated outcome trace |
| R053 | Compare the candidate workflow and manual baseline across exception cases. | Matched scenario results, failure classes and observed gate status |
| R076 | Evaluate a new skill package and check the proposed consumer contract. | Package, activation and handoff evidence with review still due |

### Prepare historical inputs

Place only the approved files and corresponding manifest in a task-owned
directory. The importer reads UTF-8 text, Markdown, CSV, TSV, JSON and WebVTT.
OOXML extraction has bounded support for Word paragraphs, slide text and
spreadsheet cells. If `pypdf` is available, export locatable text PDF pages.
Keep underlying workbooks and presentations available when layout, rendered
formulas, notes, charts or images matter. Text extraction can omit those
details. Image-only PDFs and raw media need separate authorized extraction
and review. R010 works with verified transcripts, descriptions and alignment
anchors. In its output, an unknown speaker or corroboration gap should travel
with the excerpt.

Review the [contract](architecture.md) before chaining derived artifacts.
Archive material can document what was reported or observed in its setting.
Scope changes, incompatible definitions and missing samples need an explicit
review before a finding can inform a current decision.
