/* ==========================================================================
   RESEARCH DATA MANAGEMENT · a section of the Systems lens
   Built beside v4 without changing it: this file adds its own routes
   (#rdm, #rdm/methods, #rdm/kit, #rdm/build, #rdm/study),
   side panels and search entries to the objects ars.js already defines.
   Field lists, templates and skills come from the starter kit (rdm-data.js).
   There is no worked example: the section explains the practice itself.
   Navigation follows the site's rule: a click opens a page, a panel from
   the right or a layer; nothing scrolls to a section.
   ========================================================================== */

/* ---------- the model: five kinds of information ---------- */
const RDM_DOMS = [
  { k: 'direction', n: 'Direction', q: 'Why the research exists', recs: ['Objectives', 'Decisions to inform', 'Priorities', 'Assumptions'],
    does: 'Set the purpose and the boundaries, and make the demand for research visible.', tables: ['context'], ctx: ['Objective', 'Decision', 'Measurement'] },
  { k: 'definition', n: 'Definition', q: 'What it has to resolve', recs: ['Research questions', 'Scope', 'Requirements', 'Dependencies', 'Constraints'],
    does: 'Define what the work must resolve, and find the gaps and prerequisites before fieldwork starts.', tables: ['requirements'], ctx: ['Scope', 'Constraint', 'Dependency'] },
  { k: 'evidence', n: 'Evidence', q: 'What it rests on', recs: ['New studies', 'Past research', 'Telemetry', 'Policy and market context'],
    does: 'Keep every source with its method, time, scope, eligibility and limits, and keep observation apart from inference.', tables: ['sources', 'evidence'] },
  { k: 'interpretation', n: 'Interpretation', q: 'What it is taken to mean', recs: ['Codes and themes', 'Ratings', 'Comparisons', 'Disagreements'],
    does: 'Apply explicit criteria, keep the rationale and the dissent, and reconcile before anything is counted.', tables: ['links', 'assessments', 'rubric'] },
  { k: 'influence', n: 'Influence', q: 'What it changed', recs: ['Decisions', 'Actions', 'Owners', 'Outcomes'],
    does: 'Record what was decided and what happened next, separate contribution from attribution, and revisit when evidence changes.', tables: ['decisions', 'change_log'] },
];
const RDM_DEF = 'The practice of structuring, connecting and maintaining the information needed to plan, conduct, contextualize and apply research across an organization.';

/* ---------- methods ---------- */
const RDM_METHODS = [
  { n: 'Frame the data requirement', l: 'Decide what the data has to answer before anything is collected.', doms: [0, 1],
    in: 'The decision, the research plan and the questions people intend to ask.', how: ['Establish the unit of analysis.', 'Name the dimensions and the source types.', 'List the queries the data must answer.', 'Set the scope and who may access it.'],
    out: 'A capture plan and a data dictionary.', check: 'Every required field has a purpose.', kit: 'design-research-dataset', sk: ['R001', 'R057'] },
  { n: 'Reconstruct existing research', l: 'Turn past reports and notes into records without inventing what they lack.', doms: [2],
    in: 'Prior reports, notes, artifacts and their metadata.', how: ['Inventory the sources and their versions.', 'Locate the passages that carry each observation.', 'Extract observations, keeping where they sit.', 'Record what is unknown as unknown.'],
    out: 'A source register and normalized observations.', check: 'No metadata is invented.', kit: 'reconstruct-research-records', sk: ['R061', 'R019'] },
  { n: 'Design the working dataset', l: 'Give every record an ID, a type and a rule for what is missing.', doms: [0, 1, 2, 3, 4],
    in: 'The capture plan and real examples.', how: ['Define stable IDs and field types.', 'Separate required from optional fields.', 'Fix categories, units and how missing values are written.', 'Define the relationships between datasets.'],
    out: 'A schema, example rows and validation rules.', check: 'Raw fields are preserved alongside anything derived.', kit: 'design-research-dataset', sk: ['R057', 'R072'] },
  { n: 'Standardize and classify', l: 'Map messy variants onto one vocabulary, and log every mapping.', doms: [2, 3],
    in: 'Raw records and a controlled vocabulary.', how: ['Map variants to canonical fields.', 'Label ambiguities instead of resolving them silently.', 'Version every transformation.'],
    out: 'A normalized dataset and a mapping log.', check: 'Record counts reconcile, and a sample of mappings is checked by hand.', kit: null, sk: ['R072', 'R059'] },
  { n: 'Assess against criteria', l: 'Rate against anchored criteria, keeping who rated and why.', doms: [3],
    in: 'Requirements, observations and the decision they serve.', how: ['Define the rubric and its anchors.', 'Rate each criterion on its own.', 'Keep the assessor, the rationale and any dissent.'],
    out: 'An assessment register.', check: 'An ordinal rating is never read as prevalence or certainty.', kit: 'assess-research-records', sk: ['R060'] },
  { n: 'Aggregate and compare', l: 'Count what can be counted, with its denominator in view.', doms: [3],
    in: 'Eligible records with compatible units.', how: ['Filter by scope.', 'Deduplicate where it is appropriate.', 'Tally, keeping the denominators.', 'Inspect the exceptions.'],
    out: 'A comparison view.', check: 'Link counts, distinct sources and participant counts are never merged.', kit: 'build-research-decision-view', sk: ['R060', 'R063'] },
  { n: 'Connect and trace', l: 'Join records with typed links: supports, challenges, contextualizes.', doms: [2, 3, 4],
    in: 'IDs, records and the decision questions.', how: ['Create explicit, typed links.', 'Include the evidence that challenges and the evidence that only contextualizes.', 'Review each link for relevance.'],
    out: 'A relationship register.', check: 'Every link has a rationale and a review status.', kit: 'link-research-evidence', sk: ['R058', 'R059'] },
  { n: 'Activate and maintain', l: 'Use the linked records for a decision, then record what happened.', doms: [4, 0],
    in: 'Linked datasets, a question, a decision and its owner.', how: ['Retrieve the eligible records.', 'Compare and propose bounded next steps.', 'Have the decision owner review.', 'Update outcomes as they are measured.'],
    out: 'A decision view, a human approval and a follow-up.', check: 'Revisions are recorded without erasing history.', kit: 'build-research-decision-view', sk: ['R068', 'R069', 'R073'] },
];
/* the starter kit's skills, matched to the skill in the library each sits closest to */
const RDM_SK_NEAR = { 'design-research-dataset': 'R057', 'reconstruct-research-records': 'R061', 'assess-research-records': 'R060', 'link-research-evidence': 'R058', 'build-research-decision-view': 'R068' };
const rdmSkill = id => RDM_KIT.skills.find(s => s.id === id);
RDM_KIT.skills.sort((a, b) => RDM_METHODS.findIndex(m => m.kit === a.id) - RDM_METHODS.findIndex(m => m.kit === b.id));

/* ---------- datasets ---------- */
const RDM_DS = [
  { t: 'context', n: 'Context', d: 0, l: 'Objectives, scope, constraints, dependencies, the decision and its measures.', joins: [] },
  { t: 'requirements', n: 'Requirements', d: 1, l: 'Research questions, each with its context, decision, dependency and owner.', joins: ['context', 'decisions'] },
  { t: 'sources', n: 'Sources', d: 2, l: 'Where evidence comes from: method, scope and denominator, access and review.', joins: [] },
  { t: 'evidence', n: 'Evidence', d: 2, l: 'Observations kept apart from inference, with location and limitation.', joins: ['sources'] },
  { t: 'links', n: 'Links', d: 3, l: 'Typed links from requirements to evidence, each with a reason and a review.', joins: ['requirements', 'evidence'] },
  { t: 'assessments', n: 'Assessments', d: 3, l: 'Relevance and urgency ratings, with rationale and reviewer.', joins: ['requirements'] },
  { t: 'rubric', n: 'Rubric', d: 3, l: 'The criteria, their anchors and the counting rules.', joins: [] },
  { t: 'decisions', n: 'Decisions', d: 4, l: 'Proposed actions, conditions, owners, status and outcomes.', joins: ['requirements'] },
  { t: 'change_log', n: 'Change log', d: 4, l: 'Every change to the records: who, which version and why.', joins: [] },
];
const rdmDs = t => RDM_DS.find(d => d.t === t);

/* ---------- rules the kit keeps ---------- */
const RDM_RULES = [
      ['Blank means unknown.', 'A missing rating is never zero, and it produces no total.'],
      ['Count links, not people.', 'A link count is not a participant count or a confidence. Sources are counted once.'],
      ['Only reviewed records count.', 'A link counts when the link, its evidence and its source are all reviewed.'],
      ['Keep the raw observation.', 'Never change an observation to fit a decision. Record a change in the change log.'],
      ['Weights are a choice.', 'Equal weighting is a starting point. Agree it, or change it, for each real decision.'],
      ['Proposed is not approved.', 'Record the decision, the implementation and the measured outcome separately.'],
];

/* ---------- the build path ---------- */
const RDM_STAGES = [
  { n: 'Working datasets', adds: 'Workbooks and exports a person can read, with stable IDs, documented fields, explicit criteria and a register of links.', next: 'Several people edit the same records, or access has to differ from record to record.' },
  { n: 'A shared record model', adds: 'Typed records in a relational store, with permissions, revisions and validation. Source versions never change; derived records keep their lineage; outcomes keep their history.', next: 'People can no longer find what is already recorded with a structured query.' },
  { n: 'Intelligent retrieval', adds: 'Structured query first, then full text, then semantic or vector search where it helps. Every result points back to the original record and where the evidence sits.', next: 'Retrieval has been tested for evidence fidelity, and the same task repeats often enough to automate.' },
  { n: 'Research systems', adds: 'Bounded research agents, validation, reviewer handoffs, versioned outputs and outcome feedback. Each result records how it was produced and who reviewed it.', next: null, keep: 'Any record can be corrected, and everything that depends on it can be recomputed.' },
];

/* ---------- the framework as one plain document (the kit's download) ---------- */
const rdmFrameworkMd = () => {
  const libName = id => (skill(id) || [id, id])[1];
  const L = [];
  L.push('# Research data management', '', `> ${RDM_DEF}`, '',
    'A repository keeps what research found. Research data management also keeps why it was asked, what it rested on and what it changed. Each kind of information is its own dataset, joined to the others by stable IDs.', '');
  L.push('## Five kinds of information', '');
  RDM_DOMS.forEach((d, i) => L.push(`### ${i + 1}. ${d.n}: ${d.q.toLowerCase()}`, '', d.does, '', `Holds: ${d.recs.join(', ')}.`, '',
    `Kept in: ${RDM_DS.filter(x => x.d === i).map(x => x.n).join(', ')}.`, ''));
  L.push('Decisions, outcomes and new questions return to Direction.', '');
  L.push('## Questions no single study answers', '');
  RDM_QS.forEach(x => L.push(`### ${x.q}`, '', x.gap, '', ...x.how.map((h, i) => `${i + 1}. ${h}`), '',
    `Draws on: ${x.ds.map(t => rdmDs(t).n).join(', ')}.`, '', `Read it carefully: ${x.care}`, ''));
  L.push('## Methods', '');
  RDM_METHODS.forEach((m, i) => L.push(`### ${i + 1}. ${m.n}`, '', m.l, '', `- Takes in: ${m.in}`, `- Produces: ${m.out}`, `- The check: ${m.check}`,
    `- Skills from the library: ${m.sk.map(libName).join(', ')}`, '', ...m.how.map((h, j) => `${j + 1}. ${h}`), ''));
  L.push('## Datasets', '', '| Dataset | Kind | Holds | Joins |', '|---|---|---|---|',
    ...RDM_DS.map(d => `| ${d.n} | ${RDM_DOMS[d.d].n} | ${d.l} | ${d.joins.map(j => rdmDs(j).n).join(', ') || '—'} |`), '');
  L.push('## Rules', '', ...RDM_RULES.map(([h, p], i) => `${i + 1}. **${h}** ${p}`), '');
  L.push('## From workbook to research system', '', 'Start from a working dataset. Add architecture when a real question needs it, never before.', '');
  RDM_STAGES.forEach((s, i) => L.push(`### Stage ${i + 1}. ${s.n}`, '', s.adds, '', s.next ? `Move on when: ${s.next}` : `Keep in place: ${s.keep}`, ''));
  return L.join('\n');
};

/* ================= shared pieces ================= */
const rdmBc = (tail = '') => `<p class="kick rdm-bc"><a href="#systems"><i class="sw b"></i>Systems</a> · ${tail ? `<a href="#rdm">Research data management</a> · ${tail}` : 'Research data management'}</p>`;
const rdmDots = doms => `<span class="rdm-dots" aria-label="Joins ${doms.map(d => RDM_DOMS[d].n).join(', ')}">${RDM_DOMS.map((_, i) => `<i${doms.includes(i) ? ' class="on"' : ''}></i>`).join('')}</span>`;
const rdmDomTag = i => `<span class="rdm-dn">${i + 1}</span>${RDM_DOMS[i].n}`;
const rdmRow = (key, k, t, em) => pa(key, `<span class="rr-k">${k}</span><span class="rr-t">${t}${em ? `<em>${em}</em>` : ''}</span>${arrow}`, 'rr');
const rdmDl = (name, href, label) => `<a class="uw-dl" download="${name}" href="${href}">${label}</a>`;
/* a blank template: the dataset's header row only */
const rdmCsvHref = t => `data:text/csv;charset=utf-8,${encodeURIComponent(RDM_KIT.headers[t].map(h => /[",]/.test(h) ? `"${h.replace(/"/g, '""')}"` : h).join(',') + '\n')}`;
const rdmXlsxHref = () => `data:application/vnd.openxmlformats-officedocument.spreadsheetml.sheet;base64,${RDM_KIT.xlsx}`;
const rdmMdHref = md => `data:text/markdown;charset=utf-8,${encodeURIComponent(md)}`;

/* ================= the questions ================= */
const RDM_QS = [
  { q: 'Which priorities rest on the thinnest evidence?', doms: [0, 1, 2, 3], ds: ['context', 'requirements', 'assessments', 'links', 'evidence', 'sources'],
    gap: 'A repository holds the evidence, but not the priorities it is meant to serve.',
    how: ['Rank research questions by their agreed priority.', 'Follow each one to the reviewed evidence that supports it.', 'Count the distinct sources behind that support, not the links or the participants.'],
    care: 'Thin is not wrong. A single strong source can carry a narrow question; the point is to see where a big decision rests on little.' },
  { q: 'What do we already know before running a new study?', doms: [1, 2], ds: ['requirements', 'sources', 'evidence', 'links'],
    gap: 'Without links, past research is found by memory, or by whoever happens to remember it.',
    how: ['Match the new question to past questions that resemble it.', 'Collect the evidence already linked to those questions.', 'Read each source\'s scope, date and method before reusing it.'],
    care: 'Existing knowledge narrows a new study; it rarely replaces one. Check what each source was gathered on and when.' },
  { q: 'Which requirements have conflicting evidence?', doms: [2, 3], ds: ['links', 'evidence', 'sources'],
    gap: 'Summaries report the majority view. The evidence that disagrees drops out of sight.',
    how: ['Type every link: supports, challenges or contextualizes.', 'Find the questions with reviewed links on both sides.', 'Read the challenging evidence before anyone acts.'],
    care: 'A challenge does not cancel support. It narrows what the research can claim.' },
  { q: 'What did research change, and what happened next?', doms: [0, 3, 4], ds: ['decisions', 'requirements', 'links', 'change_log'],
    gap: 'Decisions are rarely recorded where the research lives, so its influence goes unseen.',
    how: ['Record each decision with the research questions it rested on.', 'Record the action, its owner and the measure that will show whether it worked.', 'Return to the record when the outcome is known.'],
    care: 'Contribution is not attribution. A later improvement does not prove the research caused it.' },
  { q: 'Where should research go next?', doms: [0, 1, 2, 3, 4], ds: ['context', 'requirements', 'assessments', 'links', 'decisions'],
    gap: 'Priorities, evidence, dependencies and decisions each sit with a different owner.',
    how: ['Combine priority with thin or conflicting evidence.', 'Add the open dependencies that block a decision.', 'Turn the result into a short list for the decision owner.'],
    care: 'A suggestion for the people who decide, never an automatic approval.' },
];
const rdmJoins = doms => doms.length === 5 ? 'All five' : [...doms].sort().map(d => RDM_DOMS[d].n).join(' · ');

/* ================= pages ================= */
function rdmHome() {
  return `<div class="site rdm">
  ${siteHead('systems')}
  ${rdmBc()}
  <section class="lb b rdm-lb" aria-labelledby="rdm-h">
    <div class="lb-top" data-hover-host>
      <div class="lb-t"><h1 id="rdm-h">Research data management.</h1><p class="lb-sub">Everything research depends on, produces and changes, kept connected.</p></div>
      ${arsFigure('rdmHero', 'lb-fig', '22 18 276 207')}
    </div>
    <div class="lb-bar">
      <div class="lb-l"><p class="kick">A practice within Systems</p><p>${RDM_DEF}</p></div>
      <div class="lb-c"><p class="kick">What it manages</p><ul>${RDM_DOMS.map(d => `<li>${d.n}</li>`).join('')}</ul></div>
      <dl class="lb-s"><div><dt>Kinds of information</dt><dd>${RDM_DOMS.length}</dd></div><div><dt>Methods</dt><dd>${RDM_METHODS.length}</dd></div><div><dt>Library skills</dt><dd>${new Set(RDM_METHODS.flatMap(m => m.sk)).size}</dd></div><div><dt>Datasets</dt><dd>${RDM_DS.length}</dd></div></dl>
    </div>
  </section>

  <section class="sec" aria-labelledby="rdm-mh">
    <div class="sec-h"><div><p class="kick">The model</p><h2 id="rdm-mh">Five kinds of information.</h2></div>
      <p class="lede">A repository keeps what research found. Research data management also keeps why it was asked, what it rested on and what it changed. Each kind is its own dataset, joined to the others by stable IDs.</p></div>
    <div class="rdm-model" data-hover-host>${arsFigure('rdmModel', 'rdm-mfig')}</div>
    <ol class="rdm-doms">${RDM_DOMS.map((d, i) => `<li>${pa(`rdmdom:${i}`, `<span class="rdm-dn">${i + 1}</span><b>${d.n}</b><em>${d.q}</em><span class="rdm-recs">${d.recs.join(' · ')}</span>`, 'rdm-dom')}</li>`).join('')}</ol>
    <p class="rdm-loop"><span aria-hidden="true">↺</span> Decisions, outcomes and new questions return to Direction.</p>
  </section>

  <section class="sec" aria-labelledby="rdm-qh">
    <div class="sec-h"><div><p class="kick">Connected</p><h2 id="rdm-qh">Questions no single study answers.</h2></div>
      <p class="lede">A repository answers what a study found. Once the five kinds of information link, a team can ask across them. Open a question for what it draws on and what it takes.</p></div>
    <ul class="rdm-qs">${RDM_QS.map((x, i) => `<li>${pa(`rdmq:${i}`, `${rdmDots(x.doms)}<span class="rdm-qj">${rdmJoins(x.doms)}</span><b class="q">${x.q}</b><span class="tlink sm">What it takes ${arrow}</span>`)}</li>`).join('')}</ul>
  </section>

  <section class="sec" aria-labelledby="rdm-gh">
    <div class="sec-h"><div><p class="kick">Go further</p><h2 id="rdm-gh">Put it to work.</h2></div>
      <p class="lede">The methods and skills behind the practice, a starter kit to copy, and a path from a workbook to a research system.</p></div>
    <div class="rdm-doors">
      ${rdmDoor('#rdm/methods', arsFigure('rdmMethods', 'rdm-df', '22 18 276 207'), 'Methods and skills', `${RDM_METHODS.length} methods for structuring, assessing, connecting and maintaining research data, and the skills from the library that carry them.`, 'See the methods')}
      ${rdmDoor('#rdm/kit', arsFigure('rdmKit', 'rdm-df', '22 18 276 207'), 'The starter kit', `A workbook and templates for ${RDM_DS.length} linked datasets, to copy for your own research.`, 'Open the kit')}
      ${rdmDoor('#rdm/build', arsFigure('rdmBuild', 'rdm-df', '24 -117 552 414'), 'From workbook to system', 'Four stages, from a well-kept spreadsheet to research agents, and when each is worth building.', 'See the path')}
    </div>
  </section>

  <nav class="lp-next" aria-label="Related lenses">
    <a class="nx-w" href="#systems"><span class="nx b"><b>Systems</b>${arrow}</span><span class="nx-s"><span class="kick">The lens it sits in</span>${LENSES[1].sub}</span></a>
    <a class="nx-w" href="#influence"><span class="nx r"><b>Influence</b>${arrow}</span><span class="nx-s"><span class="kick">Where the records lead</span>${LENSES[2].sub}</span></a>
  </nav>
  ${siteFoot()}
</div>`;
}
const rdmDoor = (href, fig, h, p, go) => `<a class="rdm-door" href="${href}" data-hover-host>${fig}<span class="rdm-dt"><b>${h}</b><em>${p}</em><span class="tlink sm">${go} ${arrow}</span></span></a>`;

/* ---------- methods and skills ---------- */
function rdmMethodsPage() {
  return `<div class="site rdm">
  ${siteHead('systems')}
  <section class="pg-h rdm-ph">
    <div>${rdmBc('Methods and skills')}<h1>Methods and skills.</h1>
      <p class="lede">${RDM_METHODS.length} methods take research information from a raw note to a record a decision can rely on. They run in whatever order the work needs, and each ends in a check.</p></div>
    <div data-hover-host>${arsFigure('rdmMethods', 'rdm-pf')}</div>
  </section>
  <ol class="rdm-ms">${RDM_METHODS.map((m, i) => `<li>${pa(`rdmm:${i}`, `<span class="rdm-mn">${String(i + 1).padStart(2, '0')}</span><b>${m.n}</b><em>${m.l}</em><span class="rdm-mo"><span class="kick">Produces</span>${esc(m.out)}</span><span class="rdm-md">${rdmDots(m.doms)}</span>`, 'rdm-m')}</li>`).join('')}</ol>

  <section class="sec" aria-labelledby="rdm-skh">
    <div class="sec-h"><div><p class="kick">Skills</p><h2 id="rdm-skh">Skills from the library.</h2></div>
      <p class="lede">Research data management is wider than any one skill. These skills from the library each carry part of it; open one for what it takes in and produces.</p></div>
    <div class="chips rdm-lib">${[...new Set(RDM_METHODS.flatMap(m => m.sk))].map(skill).filter(Boolean).map(skChip).join('')}</div>
    <h3 class="rdm-h3">Drafted with the kit</h3>
    <p class="rdm-p">Five narrower skills written alongside the starter kit. Each sits close to a skill in the library, and may join it.</p>
    <div class="sh-g rdm-sks">${RDM_KIT.skills.map(s => pa(`rdmsk:${s.id}`, `<span class="skc-t"><span class="sr-id">${s.title}</span></span><b>${esc(s.desc)}</b><em>Closest in the library: ${esc((skill(RDM_SK_NEAR[s.id]) || [, ''])[1])}</em>`, 'skc')).join('')}</div>
  </section>

  <section class="sec" aria-labelledby="rdm-tlh">
    <div class="sec-h"><div><p class="kick">Tools</p><h2 id="rdm-tlh">Tools for the work.</h2></div>
      <p class="lede">The kit's own tools come first. Repository products come from the tools atlas, with what each costs, needs and depends on.</p></div>
    <div class="rdm-tools">
      <div class="rdm-tk"><p class="kick">In the starter kit</p><ul>${[['The workbook', 'Nine linked sheets with formulas for priority and reviewed links.'], ['The link register', 'Requirements joined to evidence, each link typed, reasoned and reviewed.'], ['The rubric', 'Anchored criteria and the rules for what may be counted.'], ['The decision view', 'Priorities and reviewed evidence side by side, kept separate.']].map(([b, p]) => `<li><b>${b}</b>${p}</li>`).join('')}</ul><a class="tlink" href="#rdm/kit">Open the kit ${arrow}</a></div>
      <div class="rdm-tk"><p class="kick">Worth building next</p><ul>${[['Schema designer', 'From a decision and example records to a data dictionary.'], ['Mapping assistant', 'Proposes canonical fields; a person accepts each mapping.'], ['Link validator', 'Finds broken IDs, duplicate pairs and unreviewed links.'], ['Rubric comparison', 'Shows where two assessors disagree, criterion by criterion.'], ['Evidence tracer', 'Follows one question from its objective to the evidence and the decision.'], ['Readiness audit', 'Checks whether a body of research can be reconstructed.']].map(([b, p]) => `<li><b>${b}</b>${p}</li>`).join('')}</ul></div>
      ${typeof groupCard === 'function' && TGROUPS.find(g => g.k === 'knowledge') ? groupCard(TGROUPS.find(g => g.k === 'knowledge'), 6) : ''}
    </div>
  </section>
  ${rdmNext('methods')}
  ${siteFoot()}
</div>`;
}

/* ---------- the starter kit ---------- */
function rdmKitPage() {
  return `<div class="site rdm">
  ${siteHead('systems')}
  <section class="pg-h rdm-ph">
    <div>${rdmBc('Starter kit')}<h1>The starter kit.</h1>
      <p class="lede">A workbook and templates for ${RDM_DS.length} linked datasets, to copy for your own research. Nothing in it depends on one spreadsheet or one AI platform.</p></div>
    <div data-hover-host>${arsFigure('rdmKit', 'rdm-pf')}</div>
  </section>
  <div class="rdm-dls">
    <div class="rdm-dl1"><p class="kick">Workbook · .xlsx · ${Math.round(RDM_KIT.xlsx.length * 0.75 / 1024)} KB</p><h2>The workbook.</h2><p>Eight empty sheets, a starting rubric and a decision view, with the formulas in place. Add your records and the decision view fills in.</p>${rdmDl('Research_Data_Management_Workbook.xlsx', rdmXlsxHref(), 'Download the workbook')}</div>
    <div class="rdm-dl1"><p class="kick">Framework · .md</p><h2>The framework.</h2><p>The model, the methods, the rules and the build path, as one plain document.</p>${rdmDl('Research_Data_Management_Framework.md', rdmMdHref(rdmFrameworkMd()), 'Download the framework')}</div>
    <div class="rdm-dl1"><p class="kick">Skills · SKILL.md</p><h2>The skills.</h2><p>${RDM_KIT.skills.length} instruction packages. Open one to read it and download it.</p><a class="tlink" href="#rdm/methods">See the skills ${arrow}</a></div>
  </div>

  <section class="sec" aria-labelledby="rdm-dsh">
    <div class="sec-h"><div><p class="kick">The datasets</p><h2 id="rdm-dsh">Nine tables, five kinds of information.</h2></div>
      <p class="lede">Each table has its own unit of analysis, and stable IDs join it to the rest. Open one for its fields and a blank template.</p></div>
    <div class="rdm-map">${RDM_DOMS.map((d, i) => `<section class="rdm-mc"><h3 class="rdm-ch">${rdmDomTag(i)}</h3>${RDM_DS.filter(x => x.d === i).map(x => pa(`rdmds:${x.t}`, `<span class="rdm-ck"><b>${x.n}</b>${RDM_KIT.headers[x.t].length} fields</span><span class="rdm-cb">${x.l}</span>${x.joins.length ? `<span class="rdm-cm">Joins ${x.joins.map(j => rdmDs(j).n).join(', ')}</span>` : ''}`, 'rdm-card')).join('')}</section>`).join('')}</div>
  </section>

  <section class="sec" aria-labelledby="rdm-ruh">
    <div class="sec-h"><div><p class="kick">Rules the kit keeps</p><h2 id="rdm-ruh">Six rules.</h2></div>
      <p class="lede">They hold in a workbook, and in any system built after it.</p></div>
    <ol class="rules rdm-rules">${RDM_RULES.map(([h, p], i) => `<li><span class="rn">${i + 1}</span><h3>${h}</h3><p>${p}</p></li>`).join('')}</ol>
  </section>
  ${rdmNext('kit')}
  ${siteFoot()}
</div>`;
}

/* ---------- the build path ---------- */
function rdmBuildPage() {
  return `<div class="site rdm">
  ${siteHead('systems')}
  <section class="pg-h rdm-bh">
    ${rdmBc('From workbook to system')}<h1>From workbook to research system.</h1>
    <p class="lede">Start from a working dataset. Add architecture when a real question needs it, never before.</p>
  </section>
  <div class="rdm-build" data-hover-host>${arsFigure('rdmBuild', 'rdm-bf')}</div>
  <ol class="rdm-stages">${RDM_STAGES.map((s, i) => `<li data-stage="${i}"><p class="kick">Stage ${i + 1}</p><h3>${s.n}</h3><p>${s.adds}</p><div class="rdm-nx"><p class="kick">${s.next ? 'Move on when' : 'Keep in place'}</p><p>${s.next || s.keep}</p></div></li>`).join('')}</ol>
  <section class="rdm-band" aria-labelledby="rdm-bdh">
    <h2 id="rdm-bdh">At every stage.</h2>
    <ul>
      <li><b>The original record is the source of truth.</b> A vector index helps people find things. It is never where a fact lives.</li>
      <li><b>Permissions come before retrieval.</b> Scope and access are enforced before an agent sees a record.</li>
      <li><b>Each result says how it was made.</b> Which records, which steps, who reviewed it, so it can be corrected.</li>
    </ul>
  </section>
  ${rdmNext('build')}
  ${siteFoot()}
</div>`;
}
const RDM_PAGES = [['methods', 'Methods and skills'], ['kit', 'The starter kit'], ['build', 'From workbook to system']];
const rdmNext = cur => `<nav class="rdm-nav" aria-label="Research data management">${[['', 'Overview'], ...RDM_PAGES].map(([k, n]) => k === cur ? `<span aria-current="page">${n}</span>` : `<a href="#rdm${k ? '/' + k : ''}">${n}</a>`).join('')}</nav>`;

/* ================= side panels ================= */
const rdmDsRow = t => { const d = rdmDs(t); return rdmRow(`rdmds:${t}`, 'Dataset', d.n, `${RDM_KIT.headers[t].length} fields · ${d.l}`); };
Object.assign(PANELS, {
  rdmdom(i) {
    i = +i; const d = RDM_DOMS[i];
    const ms = RDM_METHODS.map((m, j) => [m, j]).filter(([m]) => m.doms.includes(i) && m.doms.length < 5);
    const sks = [...new Set(ms.flatMap(([m]) => m.sk))].map(skill).filter(Boolean);
    return `<p class="kick"><i class="sw b"></i> Research data management · ${i + 1} of 5</p>
      <h2 id="dr-h">${d.n}</h2>
      <p class="dr-lede">${d.q}. ${d.does}</p>
      <h3 class="dr-h3">What it holds</h3><ul class="rdm-tags">${d.recs.map(x => `<li>${x}</li>`).join('')}</ul>
      <h3 class="dr-h3">Where it is kept</h3><div class="rrs">${RDM_DS.filter(x => x.d === i).map(x => rdmDsRow(x.t)).join('')}</div>
      <h3 class="dr-h3">Methods that act on it</h3><div class="rrs">${ms.map(([m, j]) => rdmRow(`rdmm:${j}`, `Method ${j + 1}`, m.n, m.l)).join('')}</div>
      ${sks.length ? `<h3 class="dr-h3">Skills from the library</h3><div class="chips">${sks.map(skChip).join('')}</div>` : ''}
      ${i < 4 ? `<p class="rdm-pn">${pa(`rdmdom:${i + 1}`, `Next: ${RDM_DOMS[i + 1].n} ${arrow}`, 'tlink')}</p>` : `<p class="rdm-pn">Decisions, outcomes and new questions return to Direction. ${pa('rdmdom:0', `Direction ${arrow}`, 'tlink')}</p>`}`;
  },
  rdmq(i) {
    const x = RDM_QS[+i];
    return `<p class="kick"><i class="sw b"></i> Ask across it · ${rdmDots(x.doms)} ${rdmJoins(x.doms)}</p>
      <h2 id="dr-h">${x.q}</h2>
      <p class="dr-lede">${x.gap}</p>
      <h3 class="dr-h3">What it takes</h3><ol class="rdm-how">${x.how.map(s => `<li>${s}</li>`).join('')}</ol>
      <h3 class="dr-h3">What it draws on</h3><div class="rrs">${x.ds.map(rdmDsRow).join('')}</div>
      <div class="dr-ex"><p class="kick">Read it carefully</p><p>${x.care}</p></div>`;
  },
  rdmm(i) {
    i = +i; const m = RDM_METHODS[i], k = m.kit && rdmSkill(m.kit);
    return `<p class="kick"><i class="sw b"></i> Method ${i + 1} of ${RDM_METHODS.length} · ${rdmJoins(m.doms)}</p>
      <h2 id="dr-h">${m.n}</h2>
      <p class="dr-lede">${m.l}</p>
      <div class="dr-2"><div><h3>Takes in</h3><p>${esc(m.in)}</p></div><div><h3>Produces</h3><p>${esc(m.out)}</p></div></div>
      <h3 class="dr-h3">How</h3><ol class="rdm-how">${m.how.map(s => `<li>${s}</li>`).join('')}</ol>
      <div class="dr-ex"><p class="kick">The check</p><p>${m.check}</p></div>
      <h3 class="dr-h3">Skills from the library</h3><div class="chips">${m.sk.map(skill).filter(Boolean).map(skChip).join('')}</div>
      ${k ? `<h3 class="dr-h3">Drafted with the kit</h3><div class="rrs">${rdmRow(`rdmsk:${k.id}`, 'Skill', k.title, esc(k.desc))}</div>` : ''}
      ${i < RDM_METHODS.length - 1 ? `<p class="rdm-pn">${pa(`rdmm:${i + 1}`, `Next: ${RDM_METHODS[i + 1].n} ${arrow}`, 'tlink')}</p>` : ''}`;
  },
  rdmsk(id) {
    const s = rdmSkill(id), near = skill(RDM_SK_NEAR[id]);
    const steps = s.steps.split(/(?<=\.)\s+/).filter(Boolean);
    const ms = RDM_METHODS.map((m, j) => [m, j]).filter(([m]) => m.kit === id);
    return `<p class="kick"><i class="sw b"></i> Research data management · Skill</p>
      <h2 id="dr-h">${s.title}</h2>
      <p class="dr-lede">${esc(s.desc)}</p>
      <div class="dr-2"><div><h3>Takes in</h3><p>${esc(s.inputs)}</p></div><div><h3>Produces</h3><p>${esc(s.outputs)}</p></div></div>
      <h3 class="dr-h3">Steps</h3><ol class="rdm-how">${steps.map(x => `<li>${esc(x)}</li>`).join('')}</ol>
      <div class="dr-ex"><p class="kick">Before anyone relies on it</p><p>${esc(s.gate)}</p></div>
      <div class="uw-pk"><p class="uw-z"><b>${s.name}</b> · SKILL.md</p>${rdmDl(`${s.name}-SKILL.md`, rdmMdHref(s.md), 'Download')}</div>
      ${ms.length ? `<h3 class="dr-h3">Carries</h3><div class="rrs">${ms.map(([m, j]) => rdmRow(`rdmm:${j}`, `Method ${j + 1}`, m.n, m.l)).join('')}</div>` : ''}
      ${near ? `<h3 class="dr-h3">Closest in the skills library</h3><div class="chips">${skChip(near)}</div>` : ''}
      <p class="dr-note">Instructions drafted with the starter kit. They have not been run in Claude Code or Codex.</p>`;
  },
  rdmds(t) {
    const d = rdmDs(t), H = RDM_KIT.headers[t];
    return `<p class="kick"><i class="sw b"></i> Dataset · ${rdmDomTag(d.d)}</p>
      <h2 id="dr-h">${d.n}</h2>
      <p class="dr-lede">${d.l}</p>
      <h3 class="dr-h3">Fields</h3><ul class="rdm-tags">${H.map(h => `<li>${esc(h)}</li>`).join('')}</ul>
      ${d.joins.length ? `<h3 class="dr-h3">Joins</h3><div class="rrs">${d.joins.map(rdmDsRow).join('')}</div>` : ''}
      <div class="uw-pk"><p class="uw-z"><b>${t}.csv</b> · blank template, header row only</p>${rdmDl(`${t}.csv`, rdmCsvHref(t), 'Download')}</div>`;
  },
});

/* ================= routes ================= */
VIEWS.rdm = arg => {
  const [p, a] = (arg || '').split('/');
  return p === 'methods' ? rdmMethodsPage() : p === 'kit' ? rdmKitPage() : p === 'build' ? rdmBuildPage() : rdmHome();
};
WIRE.rdm = root => {
  /* pointing at a domain card lights its station; a stage card, its stage */
  const fig = root.querySelector('.rdm-mfig');
  if (fig) root.querySelectorAll('.rdm-dom').forEach((a, i) => {
    const on = () => fig.dataset.hi = i, off = () => delete fig.dataset.hi;
    a.addEventListener('mouseenter', on); a.addEventListener('focus', on); a.addEventListener('mouseleave', off); a.addEventListener('blur', off);
  });
  const bf = root.querySelector('.rdm-bf');
  if (bf) root.querySelectorAll('[data-stage]').forEach(li => {
    const on = () => bf.dataset.hi = li.dataset.stage, off = () => delete bf.dataset.hi;
    li.addEventListener('mouseenter', on); li.addEventListener('mouseleave', off);
  });
};

/* ================= glue into v4 (to become edits to ars.js on merge) ================= */
/* 1 · the Systems shift card no longer says "in development" */
{
  const sh = LENSES[1].shifts.find(s => s[0] === 'Research data management');
  if (sh) { sh[1] = 'Objectives, requirements, evidence and decisions, kept as linked records.'; sh[2] = 'Framework'; sh.length = 4; }
  const shiftPanel = PANELS.shift;
  PANELS.shift = key => {
    const [i, j] = key.split('.').map(Number);
    if (LENSES[i].shifts[j][0] !== 'Research data management') return shiftPanel(key);
    return `<p class="kick">${lensTag(LENSES[1])} · What is changing</p>
      <h2 id="dr-h">Research data management</h2>
      <p class="dr-lede">${RDM_DEF}</p>
      <h3 class="dr-h3">Go deeper</h3><div class="rrs">
        <a class="rr" href="#rdm"><span class="rr-k">Section</span><span class="rr-t">Research data management<em>The model, the questions it opens, methods and the kit</em></span>${arrow}</a>
        ${['R057', 'R061', 'R062'].map(id => refRow(['sk', id])).join('')}</div>
      <a class="tlink" href="#rdm">Open research data management ${arrow}</a>`;
  };
}
/* 2 · a band on the Systems lens page, beside the tools atlas */
{
  const lens = VIEWS.systems;
  VIEWS.systems = () => lens().replace('<section class="sec" aria-labelledby="lp-tl">', () => `<a class="sh-tools rdm-band-l" href="#rdm"><span><p class="kick">Also in Systems</p><b>Research data management</b><em>Objectives, requirements, evidence, interpretation and decisions as linked records: the model, ${RDM_METHODS.length} methods, the skills and a starter kit.</em></span><span class="tlink">Open the section ${arrow}</span></a>
  <section class="sec" aria-labelledby="lp-tl">`);
}
/* 3 · search finds the section, its domains, questions, methods, skills and datasets */
{
  const base = buildIndex;
  buildIndex = () => [
    ...base(),
    { type: 'Page', label: 'Research data management', sub: 'Systems · the model, questions, methods and kit', go: '#rdm', hay: 'rdm data management repository records datasets workbook ' + RDM_DEF },
    { type: 'Page', label: 'Research data starter kit', sub: 'Workbook, datasets and skills to download', go: '#rdm/kit', hay: 'kit workbook xlsx csv download template' },
    { type: 'Page', label: 'From workbook to research system', sub: 'Research data management · four stages', go: '#rdm/build', hay: 'architecture database vector retrieval agents stages' },
    ...RDM_DOMS.map((d, i) => ({ type: 'Data', label: d.n, sub: `Research data management · ${d.q}`, panel: `rdmdom:${i}`, hay: d.recs.join(' ') + ' ' + d.does })),
    ...RDM_QS.map((x, i) => ({ type: 'Question', label: x.q, sub: 'Research data management', panel: `rdmq:${i}`, hay: '' })),
    ...RDM_METHODS.map((m, i) => ({ type: 'Method', label: m.n, sub: `Research data management · ${m.l}`, panel: `rdmm:${i}`, hay: m.in + ' ' + m.out + ' ' + m.how.join(' ') })),
    ...RDM_KIT.skills.map(s => ({ type: 'Skill', label: s.title, sub: 'Research data management · draft skill', panel: `rdmsk:${s.id}`, hay: s.desc })),
    ...RDM_DS.map(d => ({ type: 'Dataset', label: d.n, sub: 'Research data management · starter kit', panel: `rdmds:${d.t}`, hay: d.l })),
  ];
}
