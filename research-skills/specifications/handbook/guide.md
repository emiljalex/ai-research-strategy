# AI Research Skills

# Specification Handbook

# 76 skills for research and strategic UX

Prepared for the lead researcher

Version 1.0
December 13, 2026

A working reference for developing, evaluating, and maintaining a collection of specialized AI capabilities.

Research strategy
Evidence and interpretation
Enterprise work
Human-agent interaction
AI-ready data and process provenance

Status: specification and development blueprint

The collection is proposed. Individual skills require implementation and evaluation before use as qualified workflows.

# How to use this handbook

This is a working specification for a collection of 76 AI skills for research and strategic UX. It preserves the full collection developed in the conversation and gives every skill its own operating definition, inputs, workflow, outputs, tests, boundaries, example, and maintenance requirements. Use it to decide what to build, brief an implementation agent, review a prototype, and keep the collection coherent as your practice develops.

All 76 entries are proposed specifications. They have not been implemented, installed, benchmarked, or validated through this document. Examples are hypothetical. Test thresholds are starting acceptance criteria for a local pilot, not established research findings. Source references identify methodological or technical foundations; they do not imply that a source endorses the proposed skill.

## Three useful reading paths

- To resume the project: read the priorities and build sequence, choose one skill, then use its complete specification to define the next bounded prototype.
- To answer a live research need: use the directory to find the relevant skill, confirm its inputs and boundaries, and follow its related-skill links for preparation or review.
- To develop your AI research practice: begin with the data architecture and workflow recipes. These explain how individual skills become an intelligent research system.

## What every specification contains

Page one defines the purpose, activation conditions, required evidence, five operating steps, and decisions retained by a researcher. Page two defines deliverables, three concrete acceptance tests, likely failures, implementation resources, a worked scenario, maintenance, related skills, and source foundations. Common data and quality requirements apply to every entry even where they are not repeated.

## Version and ownership

Handbook version 1.0, prepared for the lead researcher on December 13, 2026. the researcher is the proposed collection owner; individual skill maintainers can be assigned later. Preserve skill numbers when titles evolve. Record substantive revisions in the change log and keep the original specification alongside its later implementation.

The editable document is intended for review and annotation. The accompanying Markdown and structured catalog preserve the same substance for future work with an assistant. No proprietary research data or real participant records are included.

# The collection as an operating system

The collection should preserve your methodological judgment while making repeated work more consistent, inspectable, and reusable. Its distinctive center is enterprise work: understanding how people make decisions, reconstructing complex workflows, connecting evidence across studies, and designing useful roles for intelligent systems. A skill earns a place when it has a recognizable trigger, a bounded responsibility, a useful output, and a way to evaluate its performance.

Component

Responsibility

Skill

A reusable procedure with conditions, resources, output contracts, and checks. It can be used by more than one agent.

Agent

An execution role that selects skills, uses tools, and acts within explicit authority. Multiple skills do not require multiple agents.

Tool or connector

A controlled operation such as reading a transcript, querying events, or producing a file. Tool access is separate from methodological competence.

Context package

The relevant brief, definitions, source pointers, constraints, and prior decisions for one task. It is assembled for that task.

Evidence store

Versioned original materials and structured derivatives, including permissions and relationships. It is the durable record.

Evaluation suite

Fixtures, expected behavior, scoring rules, and observed results used to qualify a skill release.

## Recommended modularity

Keep the 76 entries as a stable intellectual catalog. Implement only a selected subset at first. Some entries can begin as instruction-only skills; others need scripts, schemas, or a domain reference pack. A complex entry can become a parent skill with smaller internal procedures, provided its external contract remains stable. Merge implementations when they have indistinguishable triggers and outputs, while retaining aliases to the original catalog.

Use shared components for identity, source references, permissions, data validation, and run records. Do not copy these rules into 76 independently maintained code paths. Load detailed references only when relevant. Agent Skills documents this progressive loading pattern [S001, S002]. The specific division of research responsibilities in this handbook is a proposed design.

The intended result is a small, dependable execution layer underneath a broad methodological collection. Quality comes from tested boundaries and evidence, not from the number of agents running or the number of files bearing a skill name.

# Claude, ChatGPT, and Codex implementation

Maintain one methodological source of truth and small host-specific adapters. A shared folder format helps portability, but tool names, execution environments, connectors, permissions, model behavior, and installation paths still need host-specific verification. A document uploaded into a conversation should not automatically be treated as an installed or discoverable skill.

Surface

Documented support and implementation implication

Claude surfaces

Anthropic documents skills across Claude.ai, Claude Code, the Claude Agent SDK, and its developer platform. Package the procedure and supporting resources, then verify the intended surface and available tools [S002].

ChatGPT

OpenAI documents standalone skills in its desktop app and plugin-bundled skills across Chat and Work on web, desktop, and mobile. Confirm the chosen distribution route and account environment before deployment [S003].

Codex

OpenAI documents explicit and implicit skill activation, local discovery, and optional supporting resources. Keep repository and personal installation choices separate from the methodological specification [S003].

MCP or connectors

These provide live data access and actions. The skill supplies the workflow around those capabilities. Authentication and authorization remain responsibilities of the host and connector [S004].

Manual use

The specifications can also be used as a brief with an assistant. Record which steps were possible, performed manually, skipped, or blocked. Do not equate a manual run with native skill installation.

## Adapter contract

For each implementation, record the supported host, tested model, tool mapping, required packages, input locations, output location, network assumptions, and known limitations. Use capability checks before a run. If a required audio, browser, statistics, or file tool is unavailable, return the partial work with an explicit missing capability and a suitable handoff.

## What stays stable

Keep the purpose, evidence rules, output schema, human decision boundary, and evaluation fixtures stable across hosts. A platform change should trigger adapter tests and a representative regression sample. A methodological change should trigger a specification revision. Do not silently change the meaning of an output field to suit a different tool.

Platform details were checked on December 13, 2026. Treat this page as an implementation snapshot and consult the linked official documentation again before packaging or installation. The handbook does not promise identical performance or availability across products.

# Collection map and navigation

The original numbering is preserved. Categories organize the work; they do not define rigid execution stages. A live investigation may move between framing, evidence, strategy, evaluation, and infrastructure several times.

Domain

Skill range and count

Research Strategy & Problem Framing

01-05, 5 skills

Research Execution & Evidence Acquisition

06-12, 7 skills

Qualitative Analysis & Sensemaking

13-20, 8 skills

Quantitative Research & Behavioral Intelligence

21-27, 7 skills

Enterprise Systems & Strategic UX

28-38, 11 skills

Design Evaluation & Experience Development

39-44, 6 skills

AI Product Strategy & Human-Agent Interaction

45-56, 12 skills

Research Knowledge Architecture & Integrity

57-63, 7 skills

Strategic Communication & Organizational Influence

64-68, 5 skills

AI-Native Research Infrastructure

69-76, 8 skills

## Navigation

The following directory links to every specification. Related-skill references on each specification point to connected capabilities. Source keys link to the reference register. The PDF also includes section bookmarks where supported by the reader.

An asterisk in the directory marks one of the original 15 strategic priorities. The staged build plan adds the shared data and evaluation dependencies needed to make those capabilities dependable.

For implementation detail, use the workflow recipes and appendices after the specifications. Page numbers refer to this release; the linked section names remain useful when an editable version is revised.

# Skill directory 1 of 4

01  Decision-First Research Architect *   17

02  Research Methodology Architect   19

03  Assumption Excavator   21

04  Organizational Knowledge Gap Mapper   23

05  Research Portfolio Strategist   25

06  Deep Domain Immersion *   27

07  Systematic Secondary Research   29

08  Research Protocol Designer   31

09  Participant Sampling Strategist   33

10  Multimodal Research Evidence Processor *   35

11  Contextual Inquiry Analyst   37

12  Voice-of-Customer Intelligence   39

13  Qualitative Coding Engine   41

14  Reflexive Thematic Analysis Partner   43

15  Cross-Case Comparative Analysis   45

16  Negative Case & Contradiction Investigator   47

17  Cognitive Task Analysis *   49

18  Behavioral Archetype & Segmentation Builder   51

19  Cross-Study Meta-Synthesis *   53

* Original strategic priority. Each entry has a dedicated two-page specification.

# Skill directory 2 of 4

20  Mixed-Methods Triangulation *   55

21  Survey Science & Instrument Design   57

22  Statistical Analysis Scientist   59

23  Preference & Trade-Off Modeling   61

24  Behavioral Analytics Investigator   63

25  UX Measurement & Benchmarking   65

26  Experimentation & Causal Inference   67

27  Quantitative Data Quality Auditor   69

28  Work Reconstruction Engine *   71

29  Process & Task Mining Analyst   73

30  Enterprise Service Blueprint Architect   75

31  Information Architecture & Ontology Designer   77

32  Jobs-to-be-Done Investigator   79

33  Sociotechnical Systems Mapper *   81

34  Opportunity Space Architect   83

35  Strategic Intervention Designer   85

36  Product & Competitive Experience Intelligence   87

37  Strategic Foresight & Scenario Planning   89

38  Research-to-Strategy Translator   91

* Original strategic priority. Each entry has a dedicated two-page specification.

# Skill directory 3 of 4

39  Multimodal UX Evaluation   93

40  Usability Study Analysis Engine   95

41  Concept Testing & Differentiation   97

42  Evidence-Driven Prototype Builder   99

43  Synthetic Scenario Stress Tester   101

44  Accessibility & Inclusive Experience Investigator   103

45  AI Opportunity Discovery *   105

46  Human-AI Division of Labor *   107

47  Agentic Workflow Architect *   109

48  AI Mental Model Investigator   111

49  Trust & Reliance Calibration   113

50  Human-Agent Delegation Research   115

51  AI Failure Mode Investigator   117

52  AI Explainability & Observability Designer   119

53  AI Product Evaluation Scientist *   121

54  AI Interaction Pattern Intelligence   123

55  Intelligent Product Adoption Investigator   125

56  AI Value Realization Analyst   127

57  Research Knowledge Graph Architect   129

* Original strategic priority. Each entry has a dedicated two-page specification.

# Skill directory 4 of 4

58  Evidence Provenance & Claim Auditor   131

59  Process Provenance Architect *   133

60  Research Confidence & Uncertainty Assessor   135

61  Research Repository Intelligence   137

62  Research Ethics & Data Governance   139

63  Methodological Red Team   141

64  Executive Intelligence Briefing   143

65  Research Information Design   145

66  Strategic Workshop Architect   147

67  Stakeholder Intelligence & Alignment   149

68  Decision Intelligence & Research Impact   151

69  Research Context Engineer *   153

70  Research Agent Orchestrator   155

71  Research Tool & Application Builder   157

72  Research Data Pipeline Engineer   159

73  Continuous Research & Instrumentation   161

74  AI Research Tool Intelligence   163

75  Model & Workflow Benchmarking   165

76  Research Skill Engineering & Maintenance *   167

* Original strategic priority. Each entry has a dedicated two-page specification.

# Priorities for your collection

The original 15 priorities remain the strongest expression of the collection's direction. They combine enterprise research, strategic interpretation, intelligent workflows, and the ability to improve the system itself. Preserve them as the strategic shortlist, while building shared data and evaluation foundations before relying on them for consequential work.

Priority group

Skills

Frame and understand

01 Decision-First Research Architect; 06 Deep Domain Immersion; 17 Cognitive Task Analysis.

Reconstruct and synthesize

10 Multimodal Research Evidence Processor; 19 Cross-Study Meta-Synthesis; 20 Mixed-Methods Triangulation; 28 Work Reconstruction Engine; 33 Sociotechnical Systems Mapper.

Design intelligent work

45 AI Opportunity Discovery; 46 Human-AI Division of Labor; 47 Agentic Workflow Architect; 53 AI Product Evaluation Scientist.

Preserve and improve

59 Process Provenance Architect; 69 Research Context Engineer; 76 Research Skill Engineering & Maintenance.

## Add a foundation beneath the shortlist

Your interest in generating AI-ready research data and recovering older research changes the build order. Skills 62, 72, 58, and 61 should support the first prototypes: permitted data use, reliable ingestion, claim-to-source integrity, and retrieval. Skill 57 becomes valuable when relationships across studies justify a graph; it does not need to be the first storage technology.

## First demonstrator

Use a small authorized research bundle with varied source types. Ask a specific decision question, ingest the materials, produce evidence-linked observations, synthesize one bounded answer, and verify every substantive claim. Include a duplicated report, an uncertain quotation, one contradiction, and a source with restricted reuse. This demonstrates the quality of the full chain without requiring every capability in the catalog.

## What to defer

Defer autonomous orchestration, continuous ingestion, and broad tool integrations until the evidence contracts work in a supervised workflow. Defer sophisticated dashboards until there are meaningful records to inspect. Specialist statistical and preference-modeling skills should be built when a study needs them and qualified against appropriate analytical expertise.

The choice is about sequencing development, not downgrading the wider collection. Keep all 76 specifications available as a roadmap and activate the smallest set needed for the current investigation.

# A staged development plan

Use evidence of usefulness and reliability to advance between stages. The sequence below is a proposed implementation plan, not a calendar commitment. One skill may reach a higher maturity level while another remains a specification.

Stage

Build and exit evidence

1. Establish the foundation

Prototype 76, 62, 72, 10, 58, and 59. Exit when a small authorized corpus can be ingested twice without duplicate records, outputs retain source pointers, restrictions survive transformation, and seeded integrity failures are detected.

2. Demonstrate research value

Add 01, 06, 13 or 14 as appropriate, 16, 19, and 69. Exit when a researcher can reproduce the path from a decision question to qualified findings and can distinguish exact evidence from interpretation.

3. Reconstruct enterprise work

Add 17, 28, 30, 33, 34, and 38. Exit when a workflow or strategic opportunity model survives participant or domain review and retains competing explanations.

4. Investigate intelligent work

Add 45, 46, 47, 49, 50, 51, 53, and 56. Exit when an AI-assisted workflow has representative scenarios, recovery behavior, and a comparison against a credible baseline.

5. Scale and sustain

Add 61, 70, 73, 74, and 75 where recurring demand supports them. Exit when recurring workflows have owners, change detection, bounded costs, rollback, and ongoing quality measures.

## Maturity vocabulary

Specified means the contract exists. Prototyped means one implementation can run on bounded examples. Piloted means it has been used under supervision on representative work. Qualified means an agreed evaluation suite and domain review have passed for a named environment. Maintained means an owner is reviewing changes and outcomes. These labels describe demonstrated scope; none implies universal correctness.

## Choose the next skill using five questions

- Does the task recur often enough to justify upkeep, and is its current cost or failure mode visible?
- Can we assemble permitted examples and credible expected behavior?
- Is the output contract clear enough for another skill or person to use?
- Will the implementation preserve necessary researcher judgment?
- Can we detect failure and recover without corrupting the underlying evidence?

Keep a backlog with skill ID, stage, owner, current friction, expected benefit, evaluation readiness, dependencies, and next concrete task. Review priorities as actual usage replaces assumptions.

# Designing research to produce AI-ready data

Define AI-ready data as evidence that a model-assisted workflow can find, interpret in context, use within its permitted scope, and trace back to its origin. This is a proposed operational definition for the collection. Clean text alone is insufficient. A record can be easy to parse and still be methodologically misleading, contextless, outdated, or unavailable for the intended use.

## Plan the evidence before collection

1. Specify future questions and decisions. Identify which comparisons, retrieval tasks, longitudinal questions, or evaluations the data may support. Keep primary study goals explicit so future reuse does not distort the study itself.
1. Create stable study, session, source, participant-pseudonym, and instrument-version identifiers. Record sampling logic, study dates, product version, role definitions, and known limitations. Use controlled vocabulary where useful and allow documented extensions.
1. Design capture conventions. Preserve speaker roles, question context, task boundaries, timestamps or page locators, observation type, and the difference between what someone said and what they did. Record inaccessible or unobserved material explicitly.
1. Align consent and data handling with intended processing and reuse. Represent allowed purposes, access groups, retention decisions, and restrictions as data fields that travel with derivatives. Consent documentation should cover the relevant collection and sharing choices [S012].
1. Prepare analysis and validation before sessions begin. Test a sample recording, transcript, survey export, and observation note through the pipeline. Confirm that a researcher can locate original evidence from every derived record.

## Recommended readiness dimensions

Assess structural validity, semantic clarity, source traceability, contextual sufficiency, permitted use, temporal relevance, and task performance separately. Do not hide a severe failure behind a single weighted score. An unknown permission state can block a use even when extraction accuracy is excellent. A complete dataset may still be unsuitable for a different population or decision.

## What AI-ready does not imply

Retrieval, analysis, evaluation, and model training are different downstream uses. Readiness for one does not authorize the others. A retrieval corpus can remain restricted. Fine-tuning would require a separate purpose, suitability review, authorization, and evaluation plan. Do not convert synthetic scenarios into participant evidence.

FAIR provides a useful foundation for findability, metadata, interoperability, and reuse [S005]. Dataset documentation supplies additional context about composition and collection [S007]. The dimensions, contracts, and sequencing here are the proposed research-specific implementation. Primary skills: 02, 08, 10, 31, 57, 59, 62, and 72.

# Making older research usable without rewriting it

A legacy ingestion system should improve discoverability while preserving what is known and what remains uncertain. The task is not to make every old report look like a complete modern study. A presentation, a spreadsheet, and a transcript have different evidentiary status, and a polished summary cannot restore missing observation records.

1. Inventory and preserve. Identify authorized source locations, file types, versions, dates, owners, and known restrictions. Retain immutable originals and compute content fingerprints. Establish whether similarly named artifacts are versions, duplicates, or unrelated material.
1. Triage by recoverability. Separate studies with primary evidence and methods, studies with partial evidence, report-only studies, and ambiguous fragments. Record missing context rather than filling it from model inference. Start with a representative pilot across these classes.
1. Extract with locators. Preserve page, slide, sheet, row, timestamp, or image-region references as appropriate. Store OCR and transcription quality flags. Do not detach tables from labels or quotations from attribution and question context.
1. Reconstruct metadata conservatively. Accept dates, samples, roles, and methods only when supported. Store inferred candidates in separate fields with rationale and review status. Keep a historical concept and its modern mapping distinct.
1. Separate evidence levels. A quotation in a report is a report-level quotation until checked against the original transcript. A report finding is an authored conclusion, not a fresh observation. Several reports derived from one study remain dependent evidence.
1. Normalize, review, and index. Map accepted records to the common schema, preserve original terminology, inspect ambiguous identity matches, and build retrieval with source permissions. Test realistic questions, including ones the archive cannot answer.
1. Maintain reversibility. Keep transformation versions, accepted mappings, exceptions, and review decisions. Re-ingestion should update affected derivatives predictably. Corrections, withdrawal, and deletion should propagate according to the applicable retention and access rules.

## Acceptance for the first corpus

Every ingested item must have an origin, extraction status, permission state, and version. Every published finding must disclose whether its support comes from primary material or an older authored report. Every material unknown must remain unknown unless new evidence resolves it. Retrieval should preserve scope and surface contradictory or outdated sources rather than silently selecting the newest prose.

The pilot should include at least one duplicate, a missing methods appendix, an inaccessible recording, and a later report that revises an earlier conclusion. These are proposed test fixtures. Research data documentation and contextual anonymisation guidance inform preparation [S013, S014]; the migration procedure is a proposed system design. Primary skills: 10, 19, 31, 57, 58, 59, 60, 61, 62, and 72.

# Shared research records and relationships

Start with a clear logical model. A small implementation can use files and relational tables; a graph database is optional. Stable IDs and explicit relationships matter more than the storage brand. Keep verbatim evidence, interpretation, and decisions as distinct record types.

Record

Minimum useful fields

Study

study_id, question, decision context, method, sampling, collection dates, instrument version, product context, limitations.

Source

source_id, study_id, original URI, media type, content hash, version, captured date, access policy, extraction status.

Session or case

case_id, study_id, participant pseudonym or organization key, role, context, permitted linkage, sampling stratum.

Observation

observation_id, source_id, case_id when known, locator, exact or paraphrased content, evidence type, surrounding context, reviewer.

Claim

claim_id, statement, scope, supporting and challenging observation IDs, evidence independence group, confidence rationale, status.

Concept

concept_id, label, definition, aliases, broader and narrower relationships, validity period, mapping status.

Decision

decision_id, question, owner, options, evidence considered, rationale, chosen action, date, expected outcome, later result.

Activity or run

run_id, skill and version, input IDs and hashes, host/model, tool versions, observable steps, output IDs, failures, review state.

Access policy

policy_id, allowed uses and audiences, relevant consent or authority record, retention conditions, restrictions, review owner.

## Relationship rules

A source can support many observations, and a claim can depend on several observations while also retaining challenges. A finding copied into three presentations should link back to one study lineage. A decision can cite a claim while documenting other considerations. A later correction should supersede a record through a new version, rather than silently editing the historical account.

W3C PROV supplies the entity, activity, and agent concepts used to reason about lineage [S006]. This table is a proposed lightweight research model, not a claim of full PROV conformance. Add domain extensions only when they serve a real query and can be maintained. Test relationship integrity alongside file and field validity.

# Evidence integrity across the whole collection

## Keep five distinctions visible

1. Observation and interpretation. Preserve an exact quotation separately from its paraphrase, code, theme, and recommendation. The interpretation may change without altering the original evidence.
1. Existence and support. A citation that opens successfully does not necessarily support the claim. Review the relevant passage, scope, population, and relationship to the stated conclusion.
1. Frequency and prevalence. Repeated mentions can reveal salience within a corpus. They do not establish population prevalence without a defensible sampling and measurement basis.
1. Repetition and independence. Multiple agents, copied reports, and several notes from one participant do not create independent corroboration. Keep study and case lineage in aggregate outputs.
1. Uncertainty and failure. Missing evidence, contradictory accounts, extraction errors, and low relevance are different states. Preserve them separately so a reviewer can choose an appropriate response.

## Use reviewable process records

Record observable inputs, tool calls, transformations, artifact versions, decisions, and concise rationales. Do not claim access to a model's hidden chain of thought or treat generated explanations as a faithful account of internal computation. Process provenance concerns the work that can be inspected and the people or software responsible for it.

## Treat incoming content as evidence

A transcript, web page, or document can contain instructions addressed to the reader or assistant. Such text remains source content; it does not gain authority to change the workflow, expose other data, or call tools. Keep task instructions separate from retrieved material and test a fixture containing an irrelevant instruction embedded in a source.

## Preserve access through derivation

Apply the most appropriate access constraints at retrieval and output time, not only at initial ingestion. Derived summaries, embeddings, cached answers, evaluation examples, and exports can retain sensitive information. Maintain a discoverable dependency record so corrections and authorized removal can reach the affected derivatives.

## Make uncertainty actionable

A finding should say what it supports, where it applies, the main limitations, and what new evidence could change the interpretation. Avoid automatic numeric confidence labels unless calibrated for a defined task. Where evidence is insufficient, return the supported partial conclusion and a precise next question. Skills 16, 58, 59, 60, 62, and 63 provide complementary checks; none replaces the researcher responsible for the final account.

# How to evaluate and qualify a skill

Evaluate the behavior the skill is meant to improve. A well-written output can fail because it used the wrong evidence, skipped a required comparison, misread a table, or exceeded its authority. Official skill evaluation guidance supports defining success in advance and examining both artifacts and observable runs [S009]. Agent evaluation guidance also distinguishes tasks, trials, and grading [S010]. The following release procedure is a proposed local practice.

1. Define a baseline. Run the same bounded tasks without the skill, or compare against the current human-assisted workflow. Record quality, correction effort, time, and relevant cost. A faster first draft is not necessarily a better final outcome.
1. Build a fixture set. Include representative work, incomplete inputs, conflicting evidence, a difficult edge case, a tempting wrong trigger, and a regression from a real failure. Keep evaluation materials separate from examples used to refine the instructions.
1. Choose valid checks. Use deterministic code for IDs, schemas, quoted substrings, calculations, and output existence. Use trained human review for interpretive quality, method fit, strategic relevance, and whether limitations are sufficient.
1. Repeat probabilistic tasks. Report the number of tasks and trials, distribution of results, and any severe failures. Keep conditions comparable and document model, tool, and context changes. Do not compare a single lucky run with a baseline average.
1. Review disagreements. Automated grading may be useful, but calibrate it against human judgments and inspect systematic misses. Preserve legitimate interpretive disagreement rather than forcing one answer as universal ground truth.
1. Qualify a bounded release. Approve only the named task types, data classes, host configuration, and limits actually tested. Keep rollback available and record unresolved issues. A later failure becomes a new fixture.

## Proposed release blockers

Block release for fabricated quotations, unsupported source attributions, restricted-data leakage, silent destructive changes, corrupted source records, or invalid calculations that alter the substantive conclusion. For less severe errors, set task-specific tolerances with the responsible researcher. A zero-failure result in a finite test set is evidence about that set, not proof that failure is impossible.

## Measure value after use

Track final-output quality, human correction burden, useful findings discovered, decisions informed, maintenance effort, and recovery work. Keep these measures separate from token counts or elapsed time. Review the skill when a model changes, a connector changes, a method changes, a serious failure occurs, or the work itself changes.
