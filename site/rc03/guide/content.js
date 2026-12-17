const RDM={"model":[{"k":"direction","n":"Direction","q":"Why the research exists","recs":["Objectives","Decisions to inform","Priorities","Assumptions"],"does":"Set the purpose and the boundaries, and make the demand for research visible.","tables":["context"],"ctx":["Objective","Decision","Measurement"]},{"k":"definition","n":"Definition","q":"What it has to resolve","recs":["Research questions","Scope","Requirements","Dependencies","Constraints"],"does":"Define what the work must resolve, and find the gaps and prerequisites before fieldwork starts.","tables":["requirements"],"ctx":["Scope","Constraint","Dependency"]},{"k":"evidence","n":"Evidence","q":"What it rests on","recs":["New studies","Past research","Telemetry","Policy and market context"],"does":"Keep every source with its method, time, scope, eligibility and limits, and keep observation apart from inference.","tables":["sources","evidence"]},{"k":"interpretation","n":"Interpretation","q":"What it is taken to mean","recs":["Codes and themes","Ratings","Comparisons","Disagreements"],"does":"Apply explicit criteria, keep the rationale and the dissent, and reconcile before anything is counted.","tables":["links","assessments","rubric"]},{"k":"influence","n":"Influence","q":"What it changed","recs":["Decisions","Actions","Owners","Outcomes"],"does":"Record what was decided and what happened next, separate contribution from attribution, and revisit when evidence changes.","tables":["decisions","change_log"]}],"stages":[{"n":"Working datasets","adds":"Workbooks and exports a person can read, with stable IDs, documented fields, explicit criteria and a register of links.","next":"Several people edit the same records, or access has to differ from record to record."},{"n":"A shared record model","adds":"Typed records in a relational store, with permissions, revisions and validation. Source versions never change; derived records keep their lineage; outcomes keep their history.","next":"People can no longer find what is already recorded with a structured query."},{"n":"Intelligent retrieval","adds":"Structured query first, then full text, then semantic or vector search where it helps. Every result points back to the original record and where the evidence sits.","next":"Retrieval has been tested for evidence fidelity, and the same task repeats often enough to automate."},{"n":"Research systems","adds":"Bounded research agents, validation, reviewer handoffs, versioned outputs and outcome feedback. Each result records how it was produced and who reviewed it.","next":null,"keep":"Any record can be corrected, and everything that depends on it can be recomputed."}],"methods":[{"n":"Frame the data requirement","l":"Decide what the data has to answer before anything is collected.","doms":[0,1],"in":"The decision, the research plan and the questions people intend to ask.","how":["Establish the unit of analysis.","Name the dimensions and the source types.","List the queries the data must answer.","Set the scope and who may access it."],"out":"A capture plan and a data dictionary.","check":"Every required field has a purpose.","kit":"design-research-dataset","sk":["R001","R057"]},{"n":"Reconstruct existing research","l":"Turn past reports and notes into records without inventing what they lack.","doms":[2],"in":"Prior reports, notes, artifacts and their metadata.","how":["Record each source and its version.","Locate the passages that carry each observation.","Extract observations with their source locations.","Mark missing metadata explicitly."],"out":"A source register and normalized observations.","check":"Check every metadata field against its source.","kit":"reconstruct-research-records","sk":["R061","R019"]},{"n":"Design the working dataset","l":"Give every record an ID, a type and a rule for what is missing.","doms":[0,1,2,3,4],"in":"The capture plan and real examples.","how":["Define stable IDs and field types.","Separate required from optional fields.","Fix categories, units and how missing values are written.","Define the relationships between datasets."],"out":"A schema, example rows and validation rules.","check":"Raw fields are preserved alongside anything derived.","kit":"design-research-dataset","sk":["R057","R072"]},{"n":"Standardize and classify","l":"Use a common vocabulary and keep a record of each mapping.","doms":[2,3],"in":"Raw records and a controlled vocabulary.","how":["Map variants to canonical fields.","Label ambiguities instead of resolving them silently.","Version every transformation."],"out":"A normalized dataset and a mapping log.","check":"Record counts reconcile, and a sample of mappings is checked by hand.","kit":null,"sk":["R072","R059"]},{"n":"Assess against criteria","l":"Rate against anchored criteria, keeping who rated and why.","doms":[3],"in":"Requirements, observations and the decision they serve.","how":["Define the rubric and its anchors.","Rate each criterion on its own.","Keep the assessor, the rationale and any dissent."],"out":"An assessment register.","check":"An ordinal rating is never read as prevalence or certainty.","kit":"assess-research-records","sk":["R060"]},{"n":"Aggregate and compare","l":"Compare records with compatible units and report each denominator.","doms":[3],"in":"Eligible records with compatible units.","how":["Filter by scope.","Deduplicate where it is appropriate.","Tally, keeping the denominators.","Inspect the exceptions."],"out":"A comparison view.","check":"Link counts, distinct sources and participant counts are never merged.","kit":"build-research-decision-view","sk":["R060","R063"]},{"n":"Connect and trace","l":"Label each link according to whether it supports, challenges or contextualizes a claim.","doms":[2,3,4],"in":"IDs, records and the decision questions.","how":["Create explicit, typed links.","Include the evidence that challenges and the evidence that only contextualizes.","Review each link for relevance."],"out":"A relationship register.","check":"Every link has a rationale and a review status.","kit":"link-research-evidence","sk":["R058","R059"]},{"n":"Activate and maintain","l":"Use the linked records for a decision, then record what happened.","doms":[4,0],"in":"Linked datasets, a question, a decision and its owner.","how":["Retrieve the eligible records.","Compare and propose bounded next steps.","Confirm the action with the decision owner.","Update outcomes as they are measured."],"out":"A decision view with the chosen action, owner and follow-up.","check":"Revisions are recorded without erasing history.","kit":"build-research-decision-view","sk":["R068","R069","R073"]}],"rules":[["Blank means unknown.","A missing rating is never zero, and it produces no total."],["Count links, not people.","Report link, distinct-source and participant counts separately. Judge confidence from the evidence and its limitations."],["Count only reviewed records.","A link counts when the link, its evidence and its source are all reviewed."],["Keep the raw observation.","Never change an observation to fit a decision. Record a change in the change log."],["Weights are a choice.","Equal weighting is a starting point. Agree it, or change it, for each real decision."],["Proposed is not approved.","Record the decision, the implementation and the measured outcome separately."]],"qs":[{"q":"Which priorities rest on the thinnest evidence?","doms":[0,1,2,3],"ds":["context","requirements","assessments","links","evidence","sources"],"gap":"A repository holds the evidence, but not the priorities it is meant to serve.","how":["Rank research questions by their agreed priority.","Follow each one to the reviewed evidence that supports it.","Count the distinct sources behind that support, not the links or the participants."],"care":"A single strong source can answer a narrow question. Consider its relevance and scope before relying on it for a consequential decision."},{"q":"What do we already know before running a new study?","doms":[1,2],"ds":["requirements","sources","evidence","links"],"gap":"Without links, past research is found by memory, or by whoever happens to remember it.","how":["Match the new question to past questions that resemble it.","Collect the evidence already linked to those questions.","Read each source's scope, date and method before reusing it."],"care":"Check each source’s scope and date. Use what holds up to focus the next study on unanswered questions."},{"q":"Which requirements have conflicting evidence?","doms":[2,3],"ds":["links","evidence","sources"],"gap":"Summaries report the majority view. The evidence that disagrees drops out of sight.","how":["Type every link: supports, challenges or contextualizes.","Find the questions with reviewed links on both sides.","Read the challenging evidence before anyone acts."],"care":"Compare supporting and challenging evidence to see where the conclusion holds."},{"q":"What did research change, and what happened next?","doms":[0,3,4],"ds":["decisions","requirements","links","change_log"],"gap":"Decisions are rarely recorded where the research lives, so its influence goes unseen.","how":["Record each decision with the research questions it rested on.","Record the action, its owner and the measure that will show whether it worked.","Return to the record when the outcome is known."],"care":"Record how research informed the choice. Establishing what caused a later improvement requires separate evidence."},{"q":"Where should research go next?","doms":[0,1,2,3,4],"ds":["context","requirements","assessments","links","decisions"],"gap":"Priorities, evidence, dependencies and decisions each sit with a different owner.","how":["Combine priority with thin or conflicting evidence.","Add the open dependencies that block a decision.","Turn the result into a short list for the decision owner."],"care":"The decision owner sets priorities using the evidence, dependencies and constraints."}]};

/* ============================================================
   EDITORIAL CONTENT
   Three changes (speed, scale, reach), one foundation (data readiness),
   seven questions.
   ============================================================ */
const FORCES = {
  speed: {
    k: 'speed', n: 'Speed', c: 'y', word: 'SPEED',
    gain: 'Research teams can explore more questions in the same amount of time.',
    catch: 'If every efficiency gain becomes a shorter deadline, researchers lose the opportunity to investigate what they might have missed.',
    home: 'Teams can investigate competing explanations at the same time, follow emerging leads and test more ideas within a single research cycle.',
    cap: 'Research cycles are getting shorter, allowing teams to explore more questions, pursue parallel investigations and iterate faster.',
    shifts: [
      ['Parallel inquiry', 'A team investigated a drop in sign-ups one explanation at a time.', 'While AI checks past studies for signs of a pricing problem, the team can test whether setup is getting harder.'],
      ['Follow-up', 'A surprise in the final report meant planning another study.', 'An early read can reveal a gap while there is still time to change the next round of questions.'],
      ['Analysis', 'Organizing the evidence could take most of the time left before a decision.', 'AI can group related observations for a first pass. Researchers can spend more time testing the pattern against exceptions.'],
      ['Capacity', 'A promising lead often had to wait for the next research cycle.', 'A question once too costly to pursue can move up the list if its answer would change a decision.']
    ],
    topics: ['delegate', 'timing'],
    skills: ['R046', 'R047', 'R001', 'R013'],
    tools: ['outset', 'listen-labs', 'looppanel', 'elicit', 'sprig', 'maze']
  },
  scale: {
    k: 'scale', n: 'Scale', c: 'b', word: 'SCALE',
    gain: 'A single question can draw on a much larger body of evidence.',
    catch: 'Different sources can reflect the same underlying event, carry different biases or contradict one another. More information can create a misleading sense of certainty.',
    home: 'A single research question can draw on years of studies, product usage, customer feedback, market intelligence and commercial data.',
    cap: 'Research can draw on unprecedented volumes of information, connecting customer behavior, market shifts and business performance.',
    shifts: [
      ['Volume', 'A review often started with the few studies a team remembered.', 'A team can search years of studies for a pattern and see whether it held across product releases.'],
      ['Sources', 'Customer accounts, usage logs and service records sat in separate systems.', 'Researchers can trace a failed setup from the first error to a support call and a cancellation.'],
      ['Markets', 'A drop in renewals was often examined one product at a time.', 'Teams can compare customer behavior across products and markets alongside price changes and renewal revenue.'],
      ['Comparability', 'Each study described its own sample and measures.', 'Before combining results, check who is missing, whether definitions changed and which records describe the same event.']
    ],
    topics: ['evidence', 'findable'],
    skills: ['R016', 'R058', 'R061', 'R009'],
    tools: ['dovetail', 'marvin', 'coloop', 'synthetic-users', 'glean', 'notebooklm']
  },
  reach: {
    k: 'reach', n: 'Reach', c: 'r', word: 'REACH',
    gain: 'Research can shape the direction of an organization.',
    catch: 'As findings travel further from their original context, their limitations can disappear. A narrow observation can become the basis for a major strategic commitment.',
    home: 'Research can inform decisions about which customers to serve, which markets to enter and where an organization should concentrate its resources.',
    cap: 'Research can shape what an organization builds, where it invests and how it competes.',
    shifts: [
      ['Access', 'Teams relied on a briefing from the people who ran the study.', 'People across the organization can question a finding and inspect its sources, scope and limits.'],
      ['Product direction', 'A team used research to refine a feature already on the roadmap.', 'Evidence about an unmet need can move a different product or customer group to the top of the list.'],
      ['Investment', 'A plan to enter a market might rest on a few customer requests.', 'Before committing funds, leaders can weigh demand against competing offers and the cost of serving that market.'],
      ['Accountability', 'The research record often ended with a recommendation.', 'Link the evidence to the decision, its owner and the outcome so the organization can revisit the choice.']
    ],
    topics: ['provenance', 'strategy', 'impact'],
    skills: ['R059', 'R003', 'R068', 'R064'],
    tools: ['productboard', 'alphasense', 'jira-product-discovery', 'klue', 'fibery', 'amplitude']
  }
};
const FORCE_ORDER = ['speed', 'scale', 'reach'];
/* the foundation beneath all three */
const READY = { k: 'ready', n: 'Data ready', c: 'k', word: 'YOUR RESEARCH DATA' };

/* Original investigations, method notes and worksheets on the live site */
const READING = {
  'interview-measures': { t: 'What does an interview uncover?', k: 'Method note', f: 'speed', url: '/perspectives/ai-moderated-interviews/', fig: 'practice', d: 'Two studies of AI moderation measured different things. Why the choice of measure matters when you design your own.' },
  'software-acts': { t: 'When software makes the change', k: 'Product investigation', f: 'speed', url: '/perspectives/delegated-actions/', fig: 'delegated', d: 'Follow a scheduling request past the interface to see where a person can inspect, interrupt and repair an action.' },
  'map-handoff': { t: 'Map one handoff', k: 'Worksheet', f: 'speed', url: '/methods/map-a-handoff/', fig: 'R028', d: 'Record what crosses a boundary between people and systems, who may revise it and what depends on it.' },
  'process-provenance': { t: 'Process provenance in AI-enabled research', k: 'Proposal', f: 'scale', url: '/perspectives/process-provenance/', fig: 'R059', d: 'Keep the steps between a source, an interpretation and a decision, so a team can revisit its work when something changes.' },
  'connected-evidence': { t: 'What is holding up onboarding?', k: 'Interactive example', f: 'scale', url: '/methods/connected-evidence/', fig: 'onboarding', d: 'Inspect a set of linked synthetic records and revise an interpretation as the evidence changes.' },
  'label-correction': { t: 'What changes when one label moves?', k: 'Bench note', f: 'scale', url: '/field-notes/when-one-label-moves/', fig: 'lab', d: 'Reclassify one account in a synthetic dataset and trace how the recommended action changes.' },
  'brief-changes': { t: 'When the brief changes', k: 'Method note', f: 'reach', url: '/perspectives/when-evidence-changes-a-decision/', fig: 'service', d: 'A service team made a form shorter. Measuring the time people spent exposed work outside the interface.' },
  'thursday-decision': { t: 'The Thursday decision', k: 'Thought experiment', f: 'reach', url: '/perspectives/the-thursday-decision/', fig: 'thursday', d: 'A sound finding arrives after the choice it could have changed.' },
  'decision-in-summary': { t: 'The decision inside the summary', k: 'Investigation', f: 'reach', url: '/perspectives/the-missing-decision/', fig: 'R065', d: 'How one small interpretive choice in a summary can quietly become a product decision.' },
  'before-budget': { t: 'Before the budget closes', k: 'Worksheet', f: 'reach', url: '/methods/before-the-budget-closes/', fig: 'R001', d: 'Record what evidence could change an investment, with the person who can still change it.' },
  'unsupported-rollout': { t: 'Two clean trials. One unsupported rollout.', k: 'Experiment design', f: 'reach', url: '/field-notes/two-clean-trials/', fig: 'R003', d: 'Widen a proposed pilot by one crew and watch what happens to the recommendation.' },
  'intervention-lab': { t: 'The Intervention Lab', k: 'Interactive example', f: 'reach', url: '/lab/', fig: 'lab', d: 'Change one judgment or evidence link and trace its effect on decision priorities.' },
  'rdm': { t: 'Research data management', k: 'Framework', f: 'scale', url: '/rdm/', fig: 'rdmModel', d: 'Objectives, requirements, evidence, interpretation and decisions as linked records: the model, eight methods and a starter kit.' }
};

/* The thirteen properties of research data that is ready for AI */
const DIM_GROUPS = [
  ['Structure', 'How the records are built'],
  ['Quality', 'How far they can be trusted'],
  ['Context', 'What they mean'],
  ['Care over time', 'How they stay safe and current']
];
const DIMS = [
  { g: 0, n: 'Research data management', s: 'Managed, not filed', line: 'Treat research inputs, records and decisions as managed data with owners and rules, not as documents in folders.',
    miss: 'Each study leaves behind a different set of files in a different shape. An AI reading them has to guess what each one is.',
    ready: 'Every study leaves the same kinds of records in known places, and someone is responsible for each dataset.',
    start: 'Name the records every study must leave behind, and who looks after them.', sk: ['R057', 'R062'] },
  { g: 0, n: 'Dataset architecture', s: 'Separate, linked datasets', line: 'Keep context, sources, evidence, interpretations and decisions as separate datasets, joined by stable IDs.',
    miss: 'Observations, opinions and decisions share a paragraph. Retrieval returns the paragraph, and the AI treats all three as fact.',
    ready: 'An observation, the theme built from it and the decision it informed are different records, each with an ID, linked to one another.',
    start: 'Take one past study apart into sources, observations and interpretations, and give each an ID.', sk: ['R057', 'R072'] },
  { g: 0, n: 'Standardization and classification', s: 'One vocabulary', line: 'Use a shared vocabulary for products, segments, journeys and methods, and keep a record of every mapping.',
    miss: 'The same customer group appears under four names. Ask about one and the AI finds a quarter of the evidence.',
    ready: 'A controlled list of terms, mapped from the words each team actually uses, with retired terms kept as aliases.',
    start: 'List every name used for your three most important customer segments across past reports.', sk: ['R031', 'R072'] },
  { g: 1, n: 'Data quality and completeness', s: 'Known gaps', line: 'Know what is missing. A blank should mean unknown, never zero.',
    miss: 'Gaps are invisible, so the AI answers confidently about a market where nobody has spoken to a customer.',
    ready: 'Required fields are defined, missing values are marked as unknown, and coverage by segment, market and product is visible.',
    start: 'Map the segments, regions and products your research has never covered.', sk: ['R027', 'R004'] },
  { g: 1, n: 'Scoring and evaluation', s: 'Explained ratings', line: 'Rate against anchored criteria, with a named reviewer and a reason.',
    miss: 'Priority and severity scores carry no explanation. The AI repeats a number without knowing how it was produced.',
    ready: 'Every score names its criteria, its scale, who assigned it and why. Weights are agreed for each decision, not inherited.',
    start: 'Write down the criteria behind one priority list your team already uses.', sk: ['R060', 'R025'] },
  { g: 1, n: 'Contradictions and uncertainty', s: 'Disagreement kept', line: 'Keep disagreeing evidence attached to the claim it disagrees with, and say how sure you are.',
    miss: 'Summaries carry the majority view. The evidence that challenges it is never retrieved, so the AI never mentions it.',
    ready: 'Each claim carries a level of confidence and links to the evidence that supports it, challenges it or only adds context.',
    start: 'For your five most-cited findings, record the evidence that cuts against each one.', sk: ['R016', 'R060', 'R063'] },
  { g: 2, n: 'Context and metadata', s: 'Who, when, how', line: 'Record who took part, when, with which product version, by which method and in which market.',
    miss: 'A finding from an old pilot with administrators is retrieved as if it described today’s end users.',
    ready: 'Every source records its method, date, population, product version and conditions in consistent fields.',
    start: 'Agree a minimum set of metadata fields and apply them to the next study.', sk: ['R010', 'R061'] },
  { g: 2, n: 'Research objectives and original requirements', s: 'Why it was asked', line: 'Keep the question each study was run to answer, and the decision it was meant to inform.',
    miss: 'Findings are read without their purpose. Evidence gathered to choose between two designs is reused to justify a strategy.',
    ready: 'Each study links to its research questions and the decision behind them, so its findings are read for what they were meant to answer.',
    start: 'Put the original research questions at the top of every report in the repository.', sk: ['R001', 'R002'] },
  { g: 2, n: 'Dependencies, constraints and scope', s: 'Where it stops', line: 'Record what a finding assumes, and the people and conditions it does not cover.',
    miss: 'Limits written in a methods appendix never reach the answer. A finding about one region is applied to every region.',
    ready: 'Scope and known limits are fields on the record, and they travel with every claim that uses it.',
    start: 'Write one sentence of scope for each key finding: who, where, when and under what conditions.', sk: ['R009', 'R003'] },
  { g: 2, n: 'Relationships between findings and evidence', s: 'Claims linked to sources', line: 'Link every claim to the observations behind it, and every observation to its source and location.',
    miss: 'An answer cites a report, not a passage. Nobody can check whether the report says what the AI claims it says.',
    ready: 'Claims link to observations, and observations link to the moment in a recording or the line in a transcript.',
    start: 'Require at least one linked source passage for every new finding.', sk: ['R058', 'R059'] },
  { g: 3, n: 'Permissions and governance', s: 'Consent that travels', line: 'Keep consent, access and retention rules with the record, and make retrieval respect them.',
    miss: 'Material shared under a narrow consent surfaces in an assistant the whole organization can use.',
    ready: 'Each source carries its consent terms, who may see it and when it must be deleted, and retrieval enforces all three.',
    start: 'Find out which consent terms cover your existing recordings before anything is indexed.', sk: ['R062'] },
  { g: 3, n: 'Knowledge maintenance and relevance over time', s: 'Still true?', line: 'Give findings review dates and a status, and point superseded findings to what replaced them.',
    miss: 'Findings about a retired feature are retrieved with the same weight as last month’s study.',
    ready: 'Findings carry a review date and a status. Superseded records point forward, and changes are logged.',
    start: 'Flag the findings tied to features, policies or markets that have since changed.', sk: ['R061', 'R060'] },
  { g: 3, n: 'Connections to decisions and outcomes', s: 'What happened next', line: 'Record what was recommended, what was decided, what was done and what happened.',
    miss: 'The AI recommends an approach the organization tried and abandoned, because the outcome was never recorded beside the research.',
    ready: 'Recommendations, decisions, actions and outcomes are separate records, each linked to the evidence behind it.',
    start: 'Keep a simple log of decisions research informed, with a date, an owner and a link.', sk: ['R068', 'R038'] }
];

/* Readiness is relative to the job: each rung needs more of the thirteen */
const LADDER = [
  ['Find past studies on a topic', [2, 6, 10]],
  ['Summarize what is known about a segment', [2, 6, 10, 8, 9, 11]],
  ['Answer a stakeholder with sources they can check', [2, 6, 10, 8, 9, 11, 3, 5]],
  ['Rank research questions by the strength of evidence', [2, 6, 10, 8, 9, 11, 3, 5, 1, 4, 7]],
  ['Let an agent draft recommendations', [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]]
];

/* What each group of properties looks like when it is missing */
const GROUP_SYMPTOMS = [
  [['Two people ask the same question and get different answers.', 2], ['An opinion in a report comes back as if it were an observation.', 1]],
  [['It answers confidently about a segment the research never covered.', 3], ['A severity score is repeated with no idea how it was set.', 4]],
  [['A summary presents what three participants said as what customers think.', 8], ['Nobody can tell which study an answer came from.', 9]],
  [['It quotes a finding about a feature retired two releases ago.', 11], ['It surfaces interview material cleared only for the original team.', 10]]
];
/* three places to start, one per group where it matters most */
const READY_START = [
  [0, 'Name the records every study must leave behind, and who looks after each one.', 'R057'],
  [2, 'Require at least one linked source passage for every new finding.', 'R058'],
  [3, 'Find out which consent terms cover your recordings before anything is indexed.', 'R062']
];

/* ---------------- THE QUESTIONS ----------------
   Each page: a short answer, one signature visual, at most two supporting
   sections, and deeper material that opens beside the page. */
const TOPICS = {
  /* ======== SPEED ======== */
  delegate: {
    f: 'speed', q: 'Which parts of research can you safely hand to AI?',
    short: 'Hand over the steps where mistakes are visible and cheap to fix. Check the steps where mistakes look plausible. Keep the steps where the mistake would be in the judgment itself.',
    take: 'A map of which steps to hand over, which to check and which to keep, and three tests for any step that is not on it.',
    hook: 'What to hand over, what to check and what to keep, from recruiting to synthesis.',
    fig: 'R046',
    sub: ['What does a researcher still need to read personally?', 'How do you check a theme an AI produced?', 'How do you research a product that acts on its own?'],
    sig: { type: 'matrix', h: 'Where each step of a study usually belongs',
      cols: ['Hand it over', 'Hand it over and check', 'Keep it'],
      rows: [
        ['Scheduling, reminders and incentives', 0, 'Errors are visible and quickly corrected.'],
        ['Transcription and translation', 0, 'Spot-check against the recording, especially names and numbers.'],
        ['Literature and desk search', 1, 'Every citation has to resolve to a source that says what is claimed.'],
        ['Drafting a discussion guide', 1, 'Drafts are fluent and often leading. Pilot before fielding.'],
        ['Moderating interviews', 1, 'A guide can be followed without being understood. Read whole transcripts.'],
        ['Coding and themes', 1, 'Themes can sound right and rest on very few accounts. Trace each to its sources.'],
        ['Deciding what the study is for', 2, 'The decision and its owner come from people, not prompts.'],
        ['Judging what the evidence supports', 2, 'This is the step that makes it research.']
      ] },
    support: [
      { type: 'tests', h: 'Three tests for any other step', items: [
        ['Can you see the error?', 'If a mistake shows up in the output, delegation is cheap. If the mistake is an absence, such as a probe never asked, you need a different check.'],
        ['Can you afford to find it late?', 'Errors in recruiting surface in synthesis. Errors in synthesis surface in the product. The later, the costlier.'],
        ['Does someone still read the evidence?', 'Decide who reads what, in full, before the study starts. Otherwise research becomes a summary of summaries.']
      ] }
    ],
    deep: [
      { wf: 'ai-interviews', k: 'Workflow', t: 'AI-moderated interviews, step by step' },
      { k: 'In detail', t: 'What tends to go wrong', b: { type: 'pitfalls', items: [
        ['Checking the summary instead of the sessions', 'A summary cannot show you what it left out.'],
        ['Counting coded mentions as prevalence', 'How often a code appears depends on how the guide was written and how the model reads it.'],
        ['Adopting the tool’s categories', 'A default taxonomy quietly becomes the team’s view of its customers.'],
        ['Automating a step nobody had defined', 'If people did it inconsistently, software will do it consistently wrong.'],
        ['Forgetting what was delegated', 'Months later nobody can tell which parts of a finding were produced by a model.']
      ] } },
      { k: 'In detail', t: 'When the product itself acts on its own', b: { type: 'study', intro: 'When software takes actions for people, the thing to study is a chain of delegation: what the person asked for, what the system understood, what it did, and whether the person could notice and recover.', items: [
        ['Mental models', 'What people expect the system to know, remember, access and do.', 'R048'],
        ['Delegation', 'How people specify the work, set its limits and decide it is finished.', 'R050'],
        ['Reliance', 'Whether people rely on the system as much as its performance warrants, task by task.', 'R049'],
        ['Failure and recovery', 'Where errors spread, who notices, how late, and whether the effect can be reversed.', 'R051']
      ] } },
      { read: 'interview-measures' }
    ],
    skills: ['R046', 'R047', 'R013', 'R014'],
    tools: [
      ['AI-moderated interviews', 'Platforms that run interviews with adaptive follow-up questions.', ['outset', 'listen-labs', 'strella', 'conveo']],
      ['Analysis with links back to the source', 'Coding and synthesis that keep each theme tied to its passages.', ['looppanel', 'coloop', 'atlas-ti', 'maxqda']]
    ]
  },

  timing: {
    f: 'speed', q: 'Does your research arrive before the decision, or after it?',
    short: 'Many sound findings change nothing, because the choice they bear on was made before they arrived. Start from the decision, its owner and its deadline, and plan the evidence backward.',
    take: 'A way to plan research backward from the decision it is meant to change.',
    hook: 'Start from the choice, the person who owns it and the evidence that could change it. Then plan backward.',
    fig: 'thursday',
    sub: ['Who actually owns the decision this research is for?', 'What evidence would change this decision?', 'What can existing evidence answer before a study is fielded?'],
    sig: { type: 'window', h: 'The same finding, at three different moments' },
    support: [
      { type: 'contract', h: 'Four things to know before planning a study', items: [
        ['The decision', 'What is actually being chosen, and between which options.'],
        ['The owner', 'Who can still change it, and who only needs to be informed.'],
        ['The deadline', 'When the choice stops being open, which is often earlier than the official date.'],
        ['The deciding evidence', 'What would have to be true for each option to win.']
      ] }
    ],
    deep: [
      { k: 'In detail', t: 'What changes with AI', b: { type: 'pair', items: [
        ['A wider window', 'Faster fieldwork lets research reach decisions it used to miss.'],
        ['Look before you field', 'Existing evidence can often answer part of the question in days, if it can be found.'],
        ['Cheap starts', 'When starting a study costs little, teams start studies with no decision attached.'],
        ['Briefings on demand', 'Evidence can be shaped for the decision owner at the moment they need it.']
      ] } },
      { k: 'In detail', t: 'What tends to go wrong', b: { type: 'pitfalls', items: [
        ['Research questions with no decision', 'The study answers something nobody needed to know by then.'],
        ['Alignment mistaken for a decision', 'Agreement in a meeting is not a choice between options.'],
        ['Reporting when the study ends', 'Report when the decision needs it, even if the study is not finished.'],
        ['Designing for unnecessary certainty', 'Some decisions need direction, not proof.']
      ] } },
      { read: 'thursday-decision' },
      { read: 'before-budget' }
    ],
    skills: ['R001', 'R003', 'R064', 'R067'],
    tools: [
      ['Continuous signals', 'Evidence that is already flowing, so research can arrive early.', ['sprig', 'maze', 'posthog', 'amplitude']],
      ['Where product decisions live', 'Put evidence next to the choice, not in a separate report.', ['productboard', 'jira-product-discovery']]
    ]
  },

  /* ======== SCALE ======== */
  evidence: {
    f: 'scale', q: 'Is AI making your evidence better, or only bigger?',
    short: 'A support ticket, a failed payment and a cancellation may all describe one customer’s experience. Before treating them as three signals, check how the records connect, who they represent and what each can establish.',
    take: 'Five questions that tell you what an AI-assisted study can support, whatever its size.',
    hook: 'Check whether the sources are independent, who is missing and how far the evidence can take you.',
    fig: 'practice',
    sub: ['Should an AI moderator follow the guide, or the participant?', 'When are synthetic respondents useful, and when do they mislead?', 'How many people actually stand behind a theme?'],
    sig: { type: 'scale', h: 'What grows with AI, and what does not',
      more: ['Sessions run', 'Transcripts', 'Coded passages', 'Themes', 'Charts'],
      better: ['Depth of each account', 'Follow-up on the unexpected', 'Knowing who is missing', 'Confidence in a claim’s scope'] },
    support: [
      { type: 'checklist', h: 'Five questions to ask of any AI-assisted study', items: [
        'What question was the study designed to answer, and does the method fit it?',
        'Who could not take part, and what might they have said?',
        'How many distinct people stand behind each claim?',
        'Which findings came from people and which from models, and is that labelled?',
        'What evidence would have changed the conclusion, and did anyone look for it?'
      ] }
    ],
    deep: [
      { k: 'In detail', t: 'Three new kinds of evidence, and how to check each', b: { type: 'sources', items: [
        { n: 'AI-moderated interviews', good: 'Breadth across many participants, and consistent coverage of a guide.', bad: 'Studies that need a single episode reconstructed in detail, or where the important answer sits off the guide.', check: 'Read complete transcripts for missed probes. Compare a few against human-led sessions on the same question.' },
        { n: 'Synthetic respondents', good: 'Exploring hypotheses, stress-testing a guide, finding the questions worth asking real people.', bad: 'Any claim about what a population thinks or does.', check: 'Label synthetic output at the source, keep it out of customer evidence, and never count it with human responses.' },
        { n: 'Automated synthesis', good: 'A first pass across a large corpus, and finding passages quickly.', bad: 'Reporting themes as prevalence, and losing the cases that do not fit.', check: 'Trace every theme to its accounts. Look for the negative cases on purpose.' }
      ] } },
      { wf: 'generative-study', k: 'Workflow', t: 'A generative study, with the check at each step' },
      { k: 'In detail', t: 'What tends to go wrong', b: { type: 'pitfalls', items: [
        ['Mixing human and synthetic responses', 'Once counted together they cannot be separated, and the study cannot say what customers think.'],
        ['Mistaking fluency for support', 'A well-written summary hides how few accounts sit beneath it.'],
        ['Treating agreement as validation', 'Synthetic output that agrees with you is still synthetic.'],
        ['Losing the exceptions', 'The cases that do not fit are the ones most likely to change a decision.']
      ] } },
      { read: 'unsupported-rollout' }
    ],
    skills: ['R016', 'R058', 'R043', 'R009'],
    tools: [
      ['AI-moderated interviews', 'Breadth and consistency, with transcripts you can audit.', ['outset', 'listen-labs', 'voicepanel', 'conveo']],
      ['Synthetic respondents', 'For exploring and rehearsing, not for evidence about customers.', ['synthetic-users', 'aaru', 'electric-twin', 'ask-rally']]
    ]
  },

  findable: {
    f: 'scale', q: 'Can your organization find what it already knows?',
    short: 'Ask what changed for a customer group after a product release. A useful answer connects studies with behavior over time, shows where sources disagree and respects who may see the records.',
    take: 'The difference between finding documents and getting answers, and five tests to run before trusting either.',
    hook: 'Look for an answer that connects evidence across studies and products, with its limits and permissions intact.',
    fig: 'systems',
    sub: ['What should a repository return: a report, a highlight or a finding?', 'Should support tickets and interviews sit in the same index?', 'How do you test retrieval before trusting it?'],
    sig: { type: 'retrieval', h: 'Three ways to ask the same question' },
    support: [
      { type: 'checklist', h: 'Test retrieval before you trust it', items: [
        'Ask questions whose answers you already know, and check what comes back.',
        'Check that every answer cites an original record, not a summary of one.',
        'Ask about restricted material, and confirm it does not appear.',
        'Ask something the research has never covered, and see whether the system says so.',
        'Ask the same question twice and compare the answers.'
      ] }
    ],
    deep: [
      { k: 'In detail', t: 'What retrieval has to preserve', b: { type: 'pair', items: [
        ['Scope', 'Who the finding is about, when, and under what conditions.'],
        ['Source', 'A link to the passage, not just the report.'],
        ['Permission', 'Who may see the underlying material.'],
        ['Disagreement', 'Evidence that challenges the answer, not only evidence that supports it.'],
        ['Freshness', 'Whether the finding still holds, and what has replaced it.'],
        ['Kind of evidence', 'Whether it came from a study, a support ticket, telemetry or a model.']
      ] } },
      { wf: 'knowledge-system', k: 'Workflow', t: 'Building a research knowledge system' },
      { wf: 'historical-synthesis', k: 'Workflow', t: 'Synthesizing past research for a new decision' },
      { k: 'In detail', t: 'What tends to go wrong', b: { type: 'pitfalls', items: [
        ['Ingesting everything at once', 'Volume buries the records that are actually ready to use.'],
        ['Indexing summaries instead of sources', 'Each summary drops something, and the index forgets it was ever there.'],
        ['Retrieval that ignores consent', 'A permission model applied after indexing is a permission model that leaks.'],
        ['Measuring documents ingested', 'The useful measure is questions answered correctly, with sources.']
      ] } }
    ],
    skills: ['R061', 'R057', 'R019', 'R069'],
    tools: [
      ['Research repositories', 'Built for research material, with links to the evidence.', ['dovetail', 'marvin', 'condens', 'aurelius']],
      ['Organizational knowledge', 'Search across the organization, with its permissions.', ['glean', 'guru', 'onyx', 'notebooklm']]
    ]
  },

  /* ======== REACH ======== */
  provenance: {
    f: 'reach', q: 'Can you trace a claim back to what a customer actually said?',
    short: 'A recommendation to invest in a product can start with a single customer’s difficulty. Keep the original observation, the interpretation and the limits of the evidence together so a decision maker can check each step.',
    take: 'What to preserve as a customer’s words become a finding, a recommendation and a decision.',
    hook: 'Trace a recommendation back to the people, observations and judgments behind it.',
    fig: 'R059',
    sub: ['Which conclusions need revisiting when a source changes?', 'How do qualifiers disappear between a transcript and a slide?'],
    sig: { type: 'drift', h: 'How a claim drifts on its way to a decision',
      steps: [
        ['Transcript', 'Three of the eight administrators we spoke to could not find the export settings during setup.'],
        ['Synthesis', 'Administrators struggled to find export settings.'],
        ['Summary', 'Users find exporting confusing.'],
        ['Slide', 'Fix export.']
      ],
      notes: ['Lost: how many, and of whom', 'Lost: which users', 'Lost: what was observed'] },
    support: [
      { type: 'record', h: 'What to keep at each step', items: [
        ['Source', 'The original file and its version, how it was collected, and the consent that covers it.'],
        ['Observation', 'The exact passage or moment, kept apart from any interpretation of it.'],
        ['Interpretation', 'Who made it, from which observations, and what evidence challenges it.'],
        ['Transformation', 'Any summarizing, translating or coding step, including whether a model did it.'],
        ['Claim', 'The wording used, its scope and the confidence attached to it.']
      ] }
    ],
    deep: [
      { k: 'In detail', t: 'When provenance pays for itself', b: { type: 'pair', items: [
        ['A finding is challenged', 'You can show exactly what it rests on.'],
        ['A participant withdraws consent', 'You can find every claim that used their material.'],
        ['The product changes', 'You can see which conclusions depended on the old version.'],
        ['A model output is questioned', 'You can see what it was given, and what it changed.']
      ] } },
      { k: 'In detail', t: 'What tends to go wrong', b: { type: 'pitfalls', items: [
        ['Quotes without locations', 'A quote nobody can find again cannot be checked.'],
        ['Summaries that drop qualifiers', '“Some” becomes “users”, and “in the pilot” disappears.'],
        ['Regenerated outputs', 'An output produced again from changed inputs, with nothing recording the change.'],
        ['Linking to the report', 'The link has to reach the passage, or nobody follows it.']
      ] } },
      { read: 'process-provenance' },
      { read: 'decision-in-summary' }
    ],
    skills: ['R059', 'R058', 'R060', 'R010'],
    tools: [
      ['Analysis that keeps the source', 'Each theme and clip tied to its transcript passage.', ['looppanel', 'coloop', 'condens', 'dovetail']],
      ['Citation-aware literature tools', 'Desk research where each claim resolves to a source.', ['elicit', 'scite', 'consensus']]
    ]
  },

  strategy: {
    f: 'reach', q: 'Which of your strategic bets rests on the thinnest evidence?',
    short: 'Strategies cite research, but rarely say which claim the plan depends on. Mapping each choice to the evidence beneath it shows where one old study or an untested assumption is holding up a large investment.',
    take: 'Five questions that show which bets in a plan rest on the least evidence.',
    hook: 'Strategy documents cite research. Few show which claim would change the plan if it proved wrong.',
    fig: 'R003',
    sub: ['Which assumptions in our strategy have never been tested?', 'Where does competitive intelligence belong beside customer research?'],
    sig: { type: 'support', h: 'The evidence beneath four bets' },
    support: [
      { type: 'checklist', h: 'Questions that expose the thin spots', items: [
        'Which claims would change this plan if they proved wrong?',
        'How many independent sources support each of them?',
        'When was each last checked, and has the product or market changed since?',
        'Which assumptions have never been tested at all?',
        'What contradicting evidence exists, and who has seen it?'
      ] }
    ],
    deep: [
      { k: 'In detail', t: 'What AI makes possible, and what it needs first', b: { type: 'pair', items: [
        ['Tracing at scale', 'With structured research records, an assistant can follow each claim in a plan to its sources and flag the ones that rest on little.'],
        ['Only as good as the links', 'Without linked evidence the same assistant will find support for anything. Check the sources before relying on the answer.'],
        ['Outside evidence in the same map', 'Market and competitive signals belong beside customer research, labelled by where they came from.'],
        ['Red-teaming the plan', 'Ask for the strongest case against each bet, with the evidence that would support it.']
      ] } },
      { wf: 'research-to-strategy', k: 'Workflow', t: 'Connecting evidence to a strategy' },
      { read: 'brief-changes' },
      { read: 'intervention-lab' }
    ],
    skills: ['R038', 'R003', 'R063', 'R037'],
    tools: [
      ['Market and competitive evidence', 'External signals, labelled by source, in the same map as customer research.', ['alphasense', 'klue', 'crayon']],
      ['Where strategy meets evidence', 'Prioritization workspaces that can hold the links.', ['productboard', 'jira-product-discovery', 'fibery']]
    ]
  },

  impact: {
    f: 'reach', q: 'How would you know if research changed anything?',
    short: 'Research value is usually asserted after the fact. Recording the recommendation, the decision, the action and the outcome as separate things turns it into something an organization can examine, including where research was ignored, or wrong.',
    take: 'A simple record that turns research influence into something you can examine.',
    hook: 'Record the decision, the action and the outcome separately, and value becomes something you can show.',
    fig: 'lab',
    sub: ['How should an organization judge an investment in AI-powered research?', 'What should research record after a decision is made?'],
    sig: { type: 'influence', h: 'Proposed is not approved' },
    support: [
      { type: 'pair', h: 'Judging an investment in AI-powered research', items: [
        ['Count outcomes, not throughput', 'Studies completed and hours saved describe activity. Decisions informed and rework avoided describe value.'],
        ['Include the hidden costs', 'Setup, oversight, failures and rework belong in the calculation.'],
        ['Time to a trustworthy answer', 'How long it takes to answer a real question with evidence someone can check.'],
        ['Compare against the alternative', 'The baseline is what the organization would otherwise have decided, and how.']
      ] }
    ],
    deep: [
      { k: 'In detail', t: 'What to record for every consequential recommendation', b: { type: 'record', items: [
        ['Recommendation', 'What was recommended, on what evidence, with what confidence.'],
        ['Decision', 'What was decided, by whom, when and why, including a decision not to act.'],
        ['Action', 'What was actually done, which is often not what was decided.'],
        ['Outcome', 'What happened, how it was measured and when.'],
        ['Reflection', 'What the team would do differently next time.']
      ] } },
      { k: 'In detail', t: 'What tends to go wrong', b: { type: 'pitfalls', items: [
        ['Measuring studies completed', 'Volume says nothing about consequence.'],
        ['Recording only the wins', 'The ignored and the mistaken recommendations teach the most.'],
        ['Agreement recorded as a decision', 'A nod in a meeting is not a commitment.'],
        ['Losing the link', 'The decision lives in another tool, and the trail back to the evidence breaks.']
      ] } },
      { read: 'before-budget' },
      { read: 'intervention-lab' }
    ],
    skills: ['R068', 'R056', 'R073', 'R065'],
    tools: [
      ['Decision and delivery workspaces', 'Where decisions can be recorded next to the evidence.', ['productboard', 'fibery', 'jira-product-discovery']],
      ['Outcome signals', 'Feedback and behaviour that show what happened next.', ['enterpret', 'thematic', 'posthog', 'amplitude']]
    ]
  },

  /* ======== THE FOUNDATION ======== */
  readiness: {
    f: 'ready', flagship: true, q: 'Is your research data ready for AI?',
    short: 'Could another team tell whether a finding from one market applies in another? To reuse it reliably, people and AI systems need to know where the evidence came from, how it was gathered and what limits its use.',
    take: 'Four requirements for data readiness, how to spot gaps and three places to start.',
    hook: 'Check whether another team can trace a finding to its sources, understand its context and reuse it responsibly.',
    fig: 'anatomy',
    sub: ['Why does the AI give different answers to the same question?', 'What does every study need to record before it is filed?', 'How do you keep consent attached to a recording?', 'Do we need a platform, or better records?'],
    sig: { type: 'groups', h: 'Four things data readiness requires' },
    support: [
      { type: 'ladder', h: 'Ready enough for what?', intro: 'Readiness depends on the job. Finding past studies needs a few of the thirteen properties. Letting an agent draft recommendations needs all of them.' },
      { type: 'start', h: 'Three places to start' }
    ],
    deep: [
      { k: 'The model', t: 'Five kinds of information, kept connected', b: { type: 'rdmModel', intro: 'A repository keeps what research found. To make data ready for AI, also record why the team asked the question, what evidence it used and what changed. Each kind is its own dataset, joined to the others by stable IDs.' } },
      { k: 'The path', t: 'From a spreadsheet to a research system', b: { type: 'stages', intro: 'Most teams do not need a platform first. They need records they can trust in a spreadsheet. Move up a stage only when the one you are on stops working.' } },
      { k: 'The methods', t: 'Eight methods, with inputs, outputs and checks', b: { type: 'methods', intro: 'Each method has a defined input, output and check, and the skills from the library that carry it.' } },
      { k: 'The rules', t: 'Six rules worth adopting this week', b: { type: 'rules' } },
      { ext: '/rdm/kit/', k: 'Starter kit', t: 'A workbook and templates for nine linked datasets' },
      { ext: '/rdm/example/', k: 'Worked example', t: 'Trace evidence and contradictions in a linked workbook' }
    ],
    skills: ['R057', 'R072', 'R059', 'R062'],
    tools: [
      ['Research repositories', 'Store, tag and retrieve research with links to the evidence. None can supply context a team never recorded.', ['dovetail', 'marvin', 'condens', 'aurelius']],
      ['Organizational knowledge', 'Permission-aware retrieval across the wider organization.', ['glean', 'guru', 'onyx', 'notebooklm']]
    ]
  }
};
const TOPIC_ORDER = ['delegate', 'timing', 'evidence', 'findable', 'provenance', 'strategy', 'impact'];
