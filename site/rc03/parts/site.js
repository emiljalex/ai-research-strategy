/* ==========================================================================
   AI RESEARCH STRATEGY · a study of the site in the Assemblies language.
   v4: three lenses are the backbone (Craft, Systems, Influence). Navigation
   never scrolls the page to a section: a click opens a new page, a panel from
   the right, or a layer that closes when you click outside it.
   Skills and workflows come from ars-data.js, generated from the real
   sources by sync-ars-data.mjs. Nothing here is published.
   ========================================================================== */
const arrow = '<span class="arr" aria-hidden="true">→</span>';
const ICON_SEARCH = '<svg viewBox="0 0 20 20" aria-hidden="true"><circle cx="8.5" cy="8.5" r="5.5" fill="none" stroke="currentColor" stroke-width="2.4"/><path d="M13 13l4.5 4.5" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></svg>';
/* a control that opens a side panel; never navigates or scrolls */
const pa = (key, inner, cls = '') => `<a href="#" role="button" class="${cls}" data-panel="${key}">${inner}</a>`;

/* ---------- the three lenses ---------- */
const LENSES = [
  { k: 'craft', n: 'Craft', c: 'y', sub: 'How the craft of research is evolving in the age of AI', q: 'How do I do research now?',
    t: 'AI takes on collection and first-pass analysis. The craft moves to judgment: what to ask, what the evidence can carry, and which case disagrees.',
    doms: [1, 2, 3, 5, 6], wfs: ['ai-interviews', 'generative-study', 'feedback-at-scale', 'agent-evaluation'],
    shifts: [
      ['AI-moderated interviews', 'More conversations, and less control over the next question.', 'Workflow', [['wf', 'ai-interviews'], ['pc', 0], ['task', 'ai_moderation'], ['sk', 'R008']]],
      ['Synthesis that stays traceable', 'Themes arrive in minutes. Checking them against the sessions is the work.', 'Skill', [['sk', 'R014'], ['sk', 'R016'], ['task', 'thematic_analysis']]],
      ['Evaluating AI experiences', 'Where an agent loses context, oversteps, or leaves someone unable to recover.', 'Workflow', [['wf', 'agent-evaluation'], ['sk', 'R053'], ['sk', 'R049'], ['pc', 1]]],
    ] },
  { k: 'systems', n: 'Systems', c: 'b', sub: 'The systems research needs to have impact at scale', q: 'What does research run on?',
    t: 'Research now runs on a stack of tools, repositories, pipelines and agents. How it is built decides what a team can find, trust and reuse.',
    doms: [7, 9], wfs: ['historical-synthesis', 'knowledge-system'],
    shifts: [
      ['Repositories that answer back', 'Knowledge systems that return the original finding, with its permissions.', 'Workflow', [['wf', 'knowledge-system'], ['sk', 'R061'], ['sk', 'R057']]],
      ['Provenance for every claim', 'Keep the steps between a source, an interpretation and a decision.', 'Perspective', [['pc', 2], ['sk', 'R059'], ['sk', 'R058'], ['task', 'source_traceability']]],
      ['Research data management', 'Rules for what is kept, who may see it, and when it is deleted.', 'In development', [['sk', 'R062'], ['wf', 'knowledge-system']],
        'A framework and process for research data management is in development. It is not published yet.'],
    ] },
  { k: 'influence', n: 'Influence', c: 'r', sub: 'How research shapes the decisions that matter', q: 'What does research change?',
    t: 'Decisions move faster than studies. Research earns its place by reaching the choice while it is open, with claims a team can trace.',
    doms: [0, 4, 8], wfs: ['research-to-strategy'],
    shifts: [
      ['Decision-first research', 'Start from the choice and the evidence that could change it.', 'Skill', [['sk', 'R001'], ['pc', 6], ['sk', 'R003']]],
      ['Evidence that arrives in time', 'A sound finding that lands after the decision changes nothing.', 'Perspective', [['pc', 4], ['sk', 'R068'], ['sk', 'R064']]],
      ['Strategy from evidence', 'Which strategic choice would change if an important claim proved wrong?', 'Workflow', [['wf', 'research-to-strategy'], ['sk', 'R038'], ['pc', 3]]],
    ] },
];
const LENS_OF_DOM = []; LENSES.forEach((l, i) => l.doms.forEach(d => { LENS_OF_DOM[d] = i; }));
const SHORT_DOM = ['Framing', 'Collecting evidence', 'Making sense', 'Measuring', 'Strategy', 'Evaluating designs', 'AI experiences', 'Knowledge and integrity', 'Communication', 'AI-native infrastructure'];
const DOM_LINE = [
  'Turning a request into a decision, and the evidence that could change it.',
  'Gathering accounts, records and observations, with AI in the loop.',
  'Coding, synthesis, and the cases that do not fit.',
  'Surveys, analytics, experiments, and the quality of the numbers.',
  'Work, services and opportunity spaces, translated into direction.',
  'Usability, concepts, prototypes and accessibility.',
  'Trust, delegation, failure and value in AI products.',
  'Repositories, provenance, confidence and ethics.',
  'Briefings, workshops and alignment that carry evidence to a decision.',
  'Context, agents, pipelines, and the tools researchers build.',
];

/* the library's public home; every skill links to its folder or specification there */
const REPO = 'https://github.com/emiljalex/ai-research-strategy';
const SKILL_RELEASE = 'research-skills-v0.3.0';
const GH = 'https://github.com/emiljalex/ai-research-strategy/tree/research-skills-v0.3.0/research-skills';
const GH_RELEASE = 'https://github.com/emiljalex/ai-research-strategy/releases/tag/research-skills-v0.3.0';
const GH_DOWNLOAD = 'https://github.com/emiljalex/ai-research-strategy/releases/download/research-skills-v0.3.0';

/* ---------- data helpers ---------- */
const skill = id => ATLAS_SKILLS.find(s => s[0] === id);
const lensOf = s => LENSES[LENS_OF_DOM[s[2]]];
const lensSkills = i => ATLAS_SKILLS.filter(s => LENS_OF_DOM[s[2]] === i);
const wfById = id => WORKFLOWS.find(w => w.id === id);
const wfLens = id => LENSES.find(l => l.wfs.includes(id));
/* skills that carry each workflow (this study's mapping, not the Atlas's) */
const WF_SKILLS = {
  'generative-study': ['R001', 'R009', 'R011', 'R014'],
  'ai-interviews': ['R008', 'R016', 'R058'],
  'feedback-at-scale': ['R012', 'R013', 'R027'],
  'agent-evaluation': ['R050', 'R051', 'R053'],
  'historical-synthesis': ['R019', 'R061', 'R058'],
  'knowledge-system': ['R057', 'R061', 'R062'],
  'research-to-strategy': ['R038', 'R058', 'R068'],
};
/* tool support in each workflow step is the step's Tools Atlas task (see ars-tools.js) */
const HOME_TOOLS = ['dovetail', 'dscout', 'outset', 'marvin', 'maze', 'elicit', 'notebooklm', 'qualtrics', 'lookback', 'user-interviews', 'perplexity', 'condens'];

/* the guide's pieces, from the live site, filed by lens */
const DELEGATED_CREAM = 'A calendar grid on a paper platform. One blue entry slides to a new day, and invitations land on three attendee seats beside it. On one seat a red marker stays: a change someone already made that an undo cannot reverse.';
const PIECES = [
  { t: 'What does an interview uncover?', k: 'Methods investigation', l: 0, d: 'Two studies of AI moderation measured different things. Their choice of measure matters when designing a study of your own.', fig: () => arsFigure('practice', '', '', 'cream') },
  { t: 'When software makes the change', k: 'Product investigation', l: 0, d: 'Follow a scheduling request past the interface to see where a person can inspect, interrupt, and repair an action.', fig: () => arsFigure('delegated', '', '', 'cream', DELEGATED_CREAM) },
  { t: 'Process provenance in AI-enabled research', k: 'Systems proposal', l: 1, d: 'Preserve the steps between a source, an interpretation, and a decision so a team can revisit the work after something changes.', fig: () => atlasFigure('R059', 7) },
  { t: 'When the brief changes', k: 'Organizational investigation', l: 2, d: 'A government service team made a form shorter. Measuring the time people spent exposed work outside the interface.', fig: () => arsFigure('service', '', '', 'cream') },
  { t: 'The Thursday decision', k: 'Thought experiment', l: 2, d: 'A sound research finding that arrives after the choice it could have changed.', fig: () => arsFigure('thursday') },
  { t: 'The decision inside the summary', k: 'Investigation', l: 2, d: 'A library pickup notice shows how a small interpretive choice can become a product decision.', fig: () => arsFigure('lab') },
  { t: 'Before the budget closes', k: 'Working sheet', l: 2, d: 'A working brief for a researcher and the person who can still change an investment.' },
  { t: 'Map one handoff', k: 'Worksheet', l: 0, d: 'A five-part worksheet for recording what crosses a boundary and who may revise it.' },
  { t: 'Two clean trials. One unsupported rollout.', k: 'Experiment record', l: 2, d: 'Two fictional shift swaps cleared a deadline. Widen the proposed pilot by one crew and watch what happens to the recommendation.' },
  { t: 'What changes when one label moves?', k: 'Bench note', l: 0, d: 'A reproducible bench note on a narrow correction that changes a proposed next step.' },
  { t: 'The Intervention Lab', k: 'Interactive study', l: 2, d: 'Change one interpretation and follow what happens to the decision. Fictional material, run in your browser.' },
];
const RULES = [
  ['Start from the decision.', 'Agree with the decision owner on what evidence could change the choice, before any tool runs.', 'R001'],
  ['Keep every claim traceable.', 'Follow each consequential claim to its source, and keep observation apart from interpretation.', 'R058'],
  ['Read the case that disagrees.', 'Fast synthesis favours the majority pattern. Look for the account that does not fit.', 'R016'],
  ['Label synthetic evidence.', 'Generated participants and invented material are marked wherever they appear, and never counted as findings.', 'R043'],
  ['Test a tool on your own material.', 'A listing is a documented capability, not a tested one. Try it on a study you already understand.', null],
];

/* ---------- chrome ---------- */
const NAV = [['Craft', 'craft'], ['Systems', 'systems'], ['Influence', 'influence'], ['Skills', 'skills'], ['Tools', 'tools'], ['Perspectives', 'perspectives']];
const siteHead = (cur = '') => `<header class="s-head">
  <a class="s-brand" href="#home" aria-label="AI Research Strategy, home">${arsLogo()}</a>
  <nav class="s-nav" aria-label="Site">${NAV.map(([n, r], i) => `${i === 3 ? '<span class="s-sep" aria-hidden="true"></span>' : ''}<a href="#${r}"${r === cur ? ' aria-current="page"' : ''}>${i < 3 ? `<i class="sw ${LENSES[i].c}"></i>` : ''}${n}</a>`).join('')}</nav>
  <a class="s-search" href="#" role="button" data-search aria-label="Search the guide">${ICON_SEARCH}<span>Search</span><kbd>/</kbd></a>
</header>`;
const FOOT = [
  ['Lenses', LENSES.map(l => [l.n, `#${l.k}`])],
  ['Library', [['Skills atlas', '#skills'], ['Tools atlas', '#tools'], ['Perspectives', '#perspectives']]],
  ['Project', [['About', 'panel:about'], ['GitHub', GH]]],
];
const siteFoot = () => `<footer class="s-foot">
  <div class="f-id">${arsLogo(true)}<p>An independent field guide to UX and product research in the age of AI, by Emil Alex.</p></div>
  ${FOOT.map(([h, l]) => `<nav class="f-nav" aria-label="${h}"><p class="kick">${h}</p>${l.map(([n, to]) => to.startsWith('panel:') ? pa(to.slice(6), n) : (to.startsWith('http') ? `<a href="${to}" target="_blank" rel="noopener">${n}</a>` : `<a href="${to}">${n}</a>`)).join('')}</nav>`).join('')}
  <p class="f-note">Updated Q4, 2026</p>
</footer>`;
const lensTag = l => `<span class="ltag"><i class="sw ${l.c}"></i>${l.n}</span>`;

/* ---------- shared pieces ---------- */
const skTile = s => `<a href="#" role="button" class="tile ${lensOf(s).c}" data-panel="skill:${s[0]}" data-sk="${s[0]}" aria-label="${s[0]} ${esc(s[1])}"></a>`;
const skRead = s => `${DIR_C.art[s[0]] ? atlasFigure(s[0], 7, 'sk-rf') : ''}<p class="kick"><span>${s[0]}</span> · ${SHORT_DOM[s[2]]}</p><h4>${esc(s[1])}</h4><p>${esc(s[4])}</p>`;
const skRow = s => pa(`skill:${s[0]}`, `<span class="sr-id">${s[0]}</span><span class="sr-t">${esc(s[1])}</span>`, 'skr');
const skChip = s => pa(`skill:${s[0]}`, `<i class="sw ${lensOf(s).c}"></i><span>${esc(s[1])}<em>${SHORT_DOM[s[2]]}</em></span>`, 'chip');
const toolSupport = tid => { const t = TT.tById[tid]; return `<div class="wf-ai"><p class="kick">Tool support</p><p><b>${t ? t.n : esc(tid)}</b>${t ? pa(`task:${tid}`, `${docN(t.i)} documented tools ${arrow}`) : ''}</p></div>`; };
const stepList = id => {
  const w = wfById(id), c = wfLens(id).c;
  return `<ol class="wf-steps" style="--k:${w.s.length}">${w.s.map(([t, cap, h], i) => `<li>
    <p class="wf-st"><span class="n ${c}">${i + 1}</span>${esc(t)}</p>
    ${toolSupport(cap)}
    <div class="wf-hu"><p class="kick">Your check</p><p>${esc(h)}</p></div>
  </li>`).join('')}</ol>`;
};
const wfPanelBody = id => {
  const w = wfById(id);
  return `<p class="kick">The decision it serves</p>
    <h3 class="q">${esc(w.d)}</h3>
    ${stepList(id)}
    <div class="wf-f"><p class="kick">Skills for this workflow</p><div class="chips">${WF_SKILLS[id].map(skill).map(skChip).join('')}</div>${pa(`wf:${id}`, `Open the workflow ${arrow}`, 'tlink')}</div>`;
};
const pieceRow = p => `<li><a href="${articleHref(p)}"><span class="lt-k">${p.k}</span><span class="lt-t"><b>${p.t}</b><em><i class="sw ${LENSES[p.l].c}"></i>${LENSES[p.l].n}</em></span>${arrow}</a></li>`;
const lensCard = (l, i) => `<a class="lc ${l.c}" href="#${l.k}" data-hover-host>
  <div class="lc-p"><p class="lc-n"><span>0${i + 1}</span>${l.n}</p>${arsFigure(l.k, 'lc-fig', '22 18 276 207')}</div>
  <p class="lc-sub">${l.sub}</p>
  <p class="lc-t">${l.t}</p>
  <p class="lc-f"><span>${lensSkills(i).length} skills · ${l.wfs.length} workflow${l.wfs.length > 1 ? 's' : ''}</span><span class="tlink">Open ${l.n} ${arrow}</span></p>
</a>`;

/* ================= pages ================= */
function viewHome() {
  const firstWf = LENSES[0].wfs[0];
  return `<div class="site home">
  ${siteHead()}
  <section class="hero" aria-labelledby="h-title">
    <div class="hero-g">
      <div class="hero-c">
        <p class="kick">A field guide to UX and product research</p>
        <h1 id="h-title">How research is changing <span>with AI.</span></h1>
        <p class="lede">Read it through three lenses: the craft of doing research well, the systems it now runs on, and the influence it has on decisions. Each comes with the workflows, skills and tools behind it.</p>
        <div class="acts">${pa('wflist', 'Find a workflow', 'btn')}<a class="tlink" href="#skills">Browse ${ATLAS_SKILLS.length} skills ${arrow}</a><a class="tlink" href="#tools">${N_TOOLS} tools ${arrow}</a></div>
      </div>
      <div class="hero-art" data-hover-host>${arsFigure('fronts', 'hero-fig', '22 18 556 358')}</div>
    </div>
  </section>

  <section class="sec" aria-labelledby="lens-h">
    <div class="sec-h"><div><p class="kick">Three lenses</p><h2 id="lens-h">Craft, systems, influence.</h2></div>
      <p class="lede">Three connected perspectives on how research is conducted, what makes it dependable, and how it informs decisions.</p></div>
    <div class="lens3">${LENSES.map((l, i) => `<article class="lx ${l.c}">
      ${lensCard(l, i)}
      <ul class="shift">${l.shifts.map(([h, p, tag], j) => `<li>${pa(`shift:${i}.${j}`, `<span><b>${h}</b><em>${p}</em></span><i class="tag${tag === 'In development' ? ' dev' : ''}">${tag}</i>`)}</li>`).join('')}</ul>
    </article>`).join('')}</div>
  </section>

  <section class="sec" aria-labelledby="work-h">
    <div class="sec-h"><div><p class="kick">Workflows</p><h2 id="work-h">Start from your work.</h2></div>
      <p class="lede">Seven research workflows for AI-assisted practice. Every step names what a tool can take on, and what a person still has to check.</p></div>
    <div class="wf">
      <div class="wf-tabs" role="tablist" aria-label="Workflows">${LENSES.map(l => `<p class="kick">${l.n}</p>${l.wfs.map(id => `<button type="button" role="tab" id="wft-${id}" aria-controls="wf-panel" aria-selected="${id === firstWf}" data-wf="${id}"><i class="sw ${l.c}"></i>${wfById(id).t}</button>`).join('')}`).join('')}</div>
      <div class="wf-panel" id="wf-panel" role="tabpanel" aria-labelledby="wft-${firstWf}" aria-live="polite">${wfPanelBody(firstWf)}</div>
    </div>
  </section>

  <section class="sec" aria-labelledby="lib-h">
    <div class="sec-h"><div><p class="kick">The library</p><h2 id="lib-h">Skills and tools, in one place.</h2></div>
      <p class="lede">Research skill specifications and downloadable prototypes, and an independent atlas of the tools, described from their own documentation.</p></div>
    <div class="lib">
      <div class="sk">
        <div class="sk-top"><div><p class="kick">Skills atlas</p><h3>${ATLAS_SKILLS.length} research skills</h3></div>
          <p>Each skill defines one piece of research work for AI-assisted practice: what it takes in, and what it produces. Open a tile for the detail, and download the packaged prototypes.</p></div>
        <div class="sk-body">
          <div class="sk-grid">${LENSES.map(l => `<div class="sk-f"><p class="kick"><i class="sw ${l.c}"></i>${l.n}</p>${l.doms.map(di => `<div class="sk-row"><span class="sk-d" title="${esc(ATLAS_DOMAINS[di])}">${SHORT_DOM[di]}</span><span class="tiles">${ATLAS_SKILLS.filter(s => s[2] === di).map(skTile).join('')}</span></div>`).join('')}</div>`).join('')}</div>
          <div class="sk-read" aria-live="polite">${skRead(skill('R001'))}</div>
        </div>
        <a class="tlink" href="#skills">Open the skills atlas ${arrow}</a>
      </div>
      <div class="tl">
        <p class="kick">Tools atlas</p><h3>${N_TOOLS} AI research tools</h3>
        <p>The AI tools now on offer for research and strategy, grouped by the job they do, with what to know before you choose.</p>
        <div class="tl-wall" aria-hidden="true">${HOME_TOOLS.map(id => mark(TT.pById[id])).join('')}</div>
        <div class="tl-gs">${TGROUPS.slice(0, 6).map(g => `<a href="#tools/${g.k}"><span>${g.n}</span><b>${g.tools.length}</b></a>`).join('')}</div>
        <div class="acts"><a class="btn btn-g" href="#tools">See all ${TGROUPS.length} groups</a></div>
      </div>
    </div>
  </section>

  <section class="sec" aria-labelledby="rules-h">
    <div class="sec-h"><div><p class="kick">Working rules</p><h2 id="rules-h">Practise it well.</h2></div>
      <p class="lede">Five habits that keep AI-assisted research honest. Each one opens the skill or reference that puts it into practice.</p></div>
    <ol class="rules">${RULES.map(([h, p, id], i) => { const s = id && skill(id); return `<li><span class="rn">${i + 1}</span><h3>${h}</h3><p>${p}</p>${s ? pa(`skill:${id}`, `${esc(s[1])} ${arrow}`) : `<a href="#tools">Tools atlas ${arrow}</a>`}</li>`; }).join('')}</ol>
  </section>

  <section class="sec last" aria-labelledby="latest-h">
    <div class="latest">
      <div class="lt-h"><p class="kick">From the guide</p><h2 id="latest-h">Latest.</h2></div>
      <ul>${[1, 0, 2, 6, 8, 10].map(i => pieceRow(PIECES[i])).join('')}</ul>
      <a class="tlink" href="#perspectives">All perspectives ${arrow}</a>
    </div>
    <div class="about">
      <p class="kick">About the project</p>
      <h2>An independent field guide.</h2>
      <p>For researchers and the people who lead them. Written and maintained by Emil Alex, a researcher with a background in industrial design, design strategy and enterprise product research.</p>
      <p>Every example says whether it is real or invented, and the tools atlas says where its evidence comes from.</p>
      ${pa('about', `About the project ${arrow}`, 'tlink')}
    </div>
  </section>
  ${siteFoot()}
</div>`;
}

/* ---------- a lens page ---------- */
function viewLens(i) {
  const l = LENSES[i], list = lensSkills(i), pieces = PIECES.filter(p => p.l === i);
  return `<div class="site lens-page ${l.c}">
  ${siteHead(l.k)}
  <section class="lb ${l.c}" aria-labelledby="lb-h">
    <div class="lb-top" data-hover-host>
      <div class="lb-t"><h1 id="lb-h">${l.n}.</h1><p class="lb-sub">${l.sub}</p></div>
      ${arsFigure(l.k, 'lb-fig', '22 18 276 207')}
    </div>
    <div class="lb-bar">
      <div class="lb-l"><p class="kick">Lens ${i + 1} of 3</p><p>${l.t}</p></div>
      <div class="lb-c"><p class="kick">What it covers</p><ul>${l.doms.map(d => `<li>${SHORT_DOM[d]}</li>`).join('')}${l.k === 'systems' ? '<li>Research data management</li><li>The tools atlas</li>' : ''}</ul></div>
      <dl class="lb-s"><div><dt>Skills</dt><dd>${list.length}</dd></div><div><dt>Workflows</dt><dd>${l.wfs.length}</dd></div><div><dt>Tool groups</dt><dd>${typeof TGROUPS !== 'undefined' ? TGROUPS.filter(g => g.l === i).length : '—'}</dd></div><div><dt>Readings</dt><dd>${pieces.length}</dd></div></dl>
    </div>
  </section>

  <section class="sec" aria-labelledby="lp-ch">
    <div class="sec-h"><div><p class="kick">What is changing</p><h2 id="lp-ch">Three shifts.</h2></div><p class="lede">Open a shift for the skills, workflows and reading behind it.</p></div>
    <ul class="shift3">${l.shifts.map(([h, p, tag], j) => `<li>${pa(`shift:${i}.${j}`, `<i class="tag${tag === 'In development' ? ' dev' : ''}">${tag}</i><b>${h}</b><em>${p}</em><span class="tlink sm">Go deeper ${arrow}</span>`)}</li>`).join('')}</ul>
  </section>

  <section class="sec" aria-labelledby="lp-ar">
    <div class="sec-h"><div><p class="kick">Skills</p><h2 id="lp-ar">${list.length} skills in ${l.doms.length} areas.</h2></div><p class="lede">${l.k === 'craft' ? 'From gathering evidence to evaluating AI products: the methods, and the judgment they now need.' : l.k === 'systems' ? 'The knowledge, provenance and infrastructure that let a team find, trust and reuse its research.' : 'Framing the decision, translating evidence into direction, and carrying it to the people who choose.'}</p></div>
    <div class="shelves">${l.doms.map(d => shelf(d, true)).join('')}</div>
    ${l.k === 'systems' ? `<a class="sh-tools" href="#tools"><span><p class="kick">Also in Systems</p><b>The tools atlas</b><em>${typeof N_TOOLS !== 'undefined' ? N_TOOLS : ''} AI tools research runs on, by the job they do, with what each costs, needs and depends on.</em></span><span class="tlink">Open the tools atlas ${arrow}</span></a>` : ''}
  </section>

  <section class="sec" aria-labelledby="lp-tl">
    <div class="sec-h"><div><p class="kick">Tools</p><h2 id="lp-tl">The tools for this work.</h2></div><p class="lede">From the ${N_TOOLS} in the tools atlas, grouped by the job they do. Open a group for what changed, what a person still does, and its tools.</p></div>
    <div class="tgs tgs-l">${TGROUPS.filter(g => g.l === i).map(g => groupCard(g, 3)).join('')}</div>
  </section>

  <section class="sec" aria-labelledby="lp-wf">
    <div class="sec-h"><div><p class="kick">Workflows</p><h2 id="lp-wf">Work through it.</h2></div><p class="lede">Each workflow pairs what a tool can take on with the check a person still owns.</p></div>
    <div class="wfc">${l.wfs.map(id => { const w = wfById(id); return pa(`wf:${id}`, `<p class="kick">${w.s.length} steps</p><h3>${w.t}</h3><p class="q">${esc(w.d)}</p><ol>${w.s.map(s => `<li>${esc(s[0])}</li>`).join('')}</ol><span class="tlink sm">Open the workflow ${arrow}</span>`, 'wfcard'); }).join('')}</div>
  </section>

  <section class="sec" aria-labelledby="lp-rd">
    <div class="lp-rd">
      <div><p class="kick">Reading</p><h2 id="lp-rd">On ${l.n.toLowerCase()}.</h2></div>
      <ul class="latest-l">${pieces.map(pieceRow).join('')}</ul>
    </div>
  </section>

  <nav class="lp-next" aria-label="Other lenses">${LENSES.map((o, j) => j === i ? '' : `<a class="nx-w" href="#${o.k}"><span class="nx ${o.c}"><b>${o.n}</b>${arrow}</span><span class="nx-s"><span class="kick">Lens 0${j + 1}</span>${o.sub}</span></a>`).join('')}</nav>
  ${siteFoot()}
</div>`;
}

/* ---------- the skills atlas ----------
   Skills sit on shelves by area. On a lens page each shelf is anchored by one
   of its skills' plates; on the atlas page by the area's colour and count. */
const DOM_PLATE = {}; Object.keys(DIR_C.art).forEach(id => { const d = skill(id)[2]; if (!(d in DOM_PLATE)) DOM_PLATE[d] = id; });
const PACKAGED = id => typeof LIB !== 'undefined' && LIB.skills[id];
const skCard = s => pa(`skill:${s[0]}`, `<span class="skc-t"><span class="sr-id">${s[0]}</span>${PACKAGED(s[0]) ? `<span class="pkg-label" title="Downloadable prototype; host checks in detail">Packaged · ${esc(s[3])}</span>` : '<span class="skc-dev">In development</span>'}</span><b>${esc(s[1])}</b><em>${esc(s[4])}</em>`, 'skc');
function shelf(d, plate, list = ATLAS_SKILLS.filter(s => s[2] === d)) {
  const l = LENSES[LENS_OF_DOM[d]], f = DOM_PLATE[d];
  return `<section class="shelf ${l.c}">
    <div class="sh-h">
      ${plate && f ? pa(`skill:${f}`, `${atlasFigure(f, 7, 'sh-fig')}<span class="sh-cap">${esc(skill(f)[1])}</span>`, 'sh-pl') : ''}
      ${plate ? `<h3>${SHORT_DOM[d]}</h3><p>${DOM_LINE[d]}</p>` : `<div class="sh-box"><h3>${SHORT_DOM[d]}</h3><p>${DOM_LINE[d]}</p></div>`}
      <span class="sh-n">${list.length} skill${list.length > 1 ? 's' : ''}${(n => n ? ` · ${n} packaged` : '')(list.filter(x => PACKAGED(x[0])).length)}</span>
    </div>
    <div class="sh-g">${list.map(skCard).join('')}</div>
  </section>`;
}
const SK_STATE = { lens: -1, q: '', avail: 0 };
const FEATURED = ['R001', 'R046', 'R047', 'R010', 'R016', 'R072'];
function skList() {
  const q = SK_STATE.q.trim().toLowerCase();
  const hit = s => (!SK_STATE.avail || !!PACKAGED(s[0]) === (SK_STATE.avail === 1)) && (!q || `${s[0]} ${s[1]} ${s[4]}`.toLowerCase().includes(q));
  const lenses = LENSES.map((l, i) => i).filter(i => SK_STATE.lens < 0 || SK_STATE.lens === i);
  let n = 0;
  const html = lenses.map(i => {
    const l = LENSES[i];
    const shelves = l.doms.map(d => { const list = ATLAS_SKILLS.filter(s => s[2] === d && hit(s)); n += list.length; return list.length ? shelf(d, false, list) : ''; }).join('');
    return shelves ? `<section class="sk-lens">
      <a class="sk-lb ${l.c}" href="#${l.k}"><span class="sk-lb-n">${l.n}</span><span class="sk-lb-s">${l.sub}</span><span class="sk-lb-c">${lensSkills(i).length} skills · ${lensSkills(i).filter(s => PACKAGED(s[0])).length} packaged</span><span class="sk-lb-go">Open the lens ${arrow}</span></a>
      ${shelves}</section>` : '';
  }).join('');
  return { n, html: html || '<p class="sk-none">No skill matches. Try a method, an output or an ID.</p>' };
}
function viewSkills() {
  return `<div class="site">
  ${siteHead('skills')}
  <section class="pg-h tl-h">
    <div><p class="kick">Library · Skills atlas</p><h1>The new research skillset.</h1></div>
    <p class="lede">${ATLAS_SKILLS.length} skills for research done with AI, from framing a decision to building the systems behind it. Each one sets out what it takes in, what it produces and the workflows it serves. ${typeof N_BUILT !== 'undefined' ? N_BUILT : ''} are downloadable prototypes. The other ${ATLAS_SKILLS.length - N_BUILT} are published specifications. Platform details are available for each skill.</p>
    <p class="pg-a"><a class="uw-gh" href="${GH}" target="_blank" rel="noopener">${typeof ICON_GH !== 'undefined' ? ICON_GH : ''} GitHub source</a><a class="uw-gh" href="${GH_RELEASE}" target="_blank" rel="noopener">Release 0.3.0</a></p>
  </section>
  <section class="ill-s" aria-labelledby="sk-ill">
    <div class="ill-h"><h2 id="sk-ill">Featured skills</h2><p>Downloadable prototypes to evaluate on your own material.</p></div>
    <div class="ill">${FEATURED.map(skill).map(s => pa(`skill:${s[0]}`, `${atlasFigure(s[0], 7, 'ill-f')}<span class="ill-n"><i class="sw ${lensOf(s).c}"></i><b>${esc(s[1])}</b></span><span class="ill-d">${esc(s[4])}</span><span class="ill-p"><span class="pkg-label">${esc(s[3])} · Downloadable prototype</span></span>`, 'ill-c')).join('')}</div>
  </section>
  <section class="wl-bar sk-bar" aria-label="Find a skill">
    <div class="seg" role="group" aria-label="Lens"><button type="button" data-lens="-1" aria-pressed="true">All lenses</button>${LENSES.map((l, i) => `<button type="button" data-lens="${i}" aria-pressed="false"><i class="sw ${l.c}"></i> ${l.n}</button>`).join('')}</div>
    <div class="seg" role="group" aria-label="Availability"><button type="button" data-avail="0" aria-pressed="true">All ${ATLAS_SKILLS.length}</button><button type="button" data-avail="1" aria-pressed="false">Packaged ${typeof N_BUILT !== 'undefined' ? N_BUILT : ''}</button><button type="button" data-avail="2" aria-pressed="false">In development ${typeof N_BUILT !== 'undefined' ? ATLAS_SKILLS.length - N_BUILT : ''}</button></div>
    <label class="tb-q sk-q">${ICON_SEARCH}<input type="search" data-skq placeholder="Find a skill by method, output or ID" aria-label="Find a skill" autocomplete="off"></label>
  </section>
  <p class="wl-note" data-skn aria-live="polite"></p>
  <div class="sa-list"></div>
  ${siteFoot()}
</div>`;
}
/* ---------- perspectives and an article ---------- */
function viewPerspectives() {
  return `<div class="site">
  ${siteHead('perspectives')}
  <section class="pg-h">
    <p class="kick">The guide</p>
    <h1>Perspectives.</h1>
    <p class="lede">Investigations into how research is changing, filed by lens.</p>
  </section>
  <section class="blk p-grid">${PIECES.slice(0, 6).map(p => `<a class="p-c" href="${articleHref(p)}" data-hover-host>
    ${p.fig()}
    <p class="meta"><i class="sw ${LENSES[p.l].c}"></i>${LENSES[p.l].n} · ${p.k}<span>2 min read</span></p>
    <h3>${p.t}</h3><p>${p.d}</p></a>`).join('')}
  </section>
  ${siteFoot()}
</div>`;
}
function viewArticle() {
  return `<div class="site art-page">
  ${siteHead('perspectives')}
  <article class="ar">
    <header class="ar-h">
      <p class="kick"><a href="#perspectives">Perspectives</a> · <i class="sw y"></i>Craft · Product investigation · 2 min read</p>
      <h1>When software makes the change</h1>
      <p class="lede">Follow a scheduling request past the interface to see where a person can inspect, interrupt, and repair an action.</p>
    </header>
    <div class="ar-fig" data-hover-host>${arsFigure('delegated', '', '', 'cream', DELEGATED_CREAM)}</div>
    <div class="ar-body">
      <aside class="toc"><p class="kick">In this piece</p><p>Follow the consequences</p><p>Consider recovery after handoff</p>
        <p class="kick toc-k">Put it to work</p>${pa('wf:agent-evaluation', 'Evaluate an agentic AI experience')}${pa('skill:R050', 'Human-Agent Delegation Research')}</aside>
      <div class="prose">
        <p>“Move the review to Monday” sounds like a complete instruction. In this fictional example, two reviews share a name, some attendees work in another time zone, and moving the meeting will notify everyone. Each detail becomes a product decision as soon as an assistant is allowed to act.</p>
        <h2>Follow the consequences</h2>
        <p>Before the calendar changes, ask the requester to predict which meeting will move, when it will land, and who will hear about it. Compare that prediction with the proposed operation. A correct guess about the date can coexist with a wrong guess about the audience.</p>
        <h2>Consider recovery after handoff</h2><p>Once an invitation goes out, reversing the calendar entry and reversing the social consequence are different jobs. A successful undo message on the screen cannot establish that everyone has recovered.</p>
      </div>
    </div>
  </article>
  ${siteFoot()}
</div>`;
}

/* ================= the side panel ================= */
const refRow = ([kind, id]) => {
  if (kind === 'sk') { const s = skill(id); return pa(`skill:${id}`, `<span class="rr-k">Skill</span><span class="rr-t">${esc(s[1])}<em>${SHORT_DOM[s[2]]}</em></span>${arrow}`, 'rr'); }
  if (kind === 'wf') { const w = wfById(id); return pa(`wf:${id}`, `<span class="rr-k">Workflow</span><span class="rr-t">${w.t}<em>${w.s.length} steps</em></span>${arrow}`, 'rr'); }
  if (kind === 'task') { const t = TT.tById[id]; return pa(`task:${id}`, `<span class="rr-k">Tools</span><span class="rr-t">${t.n}<em>${docN(t.i)} of ${N_TOOLS} tools documented</em></span>${arrow}`, 'rr'); }
  if (kind === 'pc') { const p = PIECES[id]; return `<a class="rr" href="${articleHref(p)}"><span class="rr-k">Reading</span><span class="rr-t">${p.t}<em>${p.k}</em></span>${arrow}</a>`; }
  return '';
};
const PANELS = {
  skill(id) {
    const s = skill(id), l = lensOf(s);
    const inWf = Object.keys(WF_SKILLS).filter(w => WF_SKILLS[w].includes(id));
    const when = typeof LIB !== 'undefined' && LIB.when[id], pk = PACKAGED(id);
    const deps = pk ? pk.deps.map(skill).filter(Boolean) : [];
    return `<div class="dr-hd">
        <div><p class="kick">${lensTag(l)} · ${SHORT_DOM[s[2]]} · ${id} · ${esc(s[3])}</p>
        <h2 id="dr-h">${esc(s[1])}</h2>
        <p class="dr-lede">${esc(s[4])}</p></div>
        ${DIR_C.art[id] ? `<div class="dr-thumb" data-hover-host>${atlasFigure(id, 7, 'dr-fig')}</div>` : ''}
      </div>
      <div class="dr-2"><div><h3>Takes in</h3><ul class="bl">${s[5].map(x => `<li>${esc(x)}</li>`).join('')}</ul></div><div><h3>Produces</h3><ul class="bl">${s[6].map(x => `<li>${esc(x)}</li>`).join('')}</ul></div></div>
      ${when || deps.length ? `<div class="dr-bf"><h3 class="dr-h3">Before you start</h3>${when ? `<p>${esc(when)}</p>` : ''}${deps.length ? `<p class="dr-dep"><b>Works best after</b></p><div class="chips">${deps.map(skChip).join('')}</div>` : ''}</div>` : ''}
      ${typeof useWith === 'function' ? useWith(id) : ''}
      ${s[7] ? `<div class="dr-ex"><p class="kick">Example</p><p>${esc(s[7])}</p></div>` : ''}
      ${inWf.length ? `<h3 class="dr-h3">Used in</h3><div class="rrs">${inWf.map(w => refRow(['wf', w])).join('')}</div>` : ''}
      ${s[8].length ? `<h3 class="dr-h3">Related skills</h3><div class="chips">${s[8].map(skill).filter(Boolean).map(skChip).join('')}</div>` : ''}`;
  },
  wf(id) {
    const w = wfById(id), l = wfLens(id);
    return `<p class="kick">${lensTag(l)} · Workflow · ${w.s.length} steps</p>
      <h2 id="dr-h">${w.t}</h2>
      <p class="kick dr-k">The decision it serves</p><p class="q dr-q">${esc(w.d)}</p>
      <ol class="dr-steps">${w.s.map(([t, cap, h, inp, out, hand], i) => `<li><p class="wf-st"><span class="n ${l.c}">${i + 1}</span>${esc(t)}</p>
        ${inp || out ? `<div class="wf-io"><div><p class="kick">Takes in</p><p>${esc(inp)}</p></div><div><p class="kick">Produces</p><p>${esc(out)}</p></div></div>` : ''}
        ${toolSupport(cap)}
        <div class="wf-hu"><p class="kick">Your check</p><p>${esc(h)}</p>${hand ? `<p class="wf-hand"><b>Handoff.</b> ${esc(hand)}</p>` : ''}</div></li>`).join('')}</ol>
      <h3 class="dr-h3">Skills that carry it</h3><div class="chips">${WF_SKILLS[id].map(skill).map(skChip).join('')}</div>
      <p class="dr-note">Tool counts are the tools in the atlas documented for each step's task.</p>`;
  },
  shift(key) {
    const [i, j] = key.split('.').map(Number), l = LENSES[i], [h, p, , refs, note] = l.shifts[j];
    return `<p class="kick">${lensTag(l)} · What is changing</p>
      <h2 id="dr-h">${h}</h2>
      <p class="dr-lede">${p}</p>
      ${note ? `<div class="dr-ex dev"><p class="kick">In development</p><p>${note}</p></div>` : ''}
      <h3 class="dr-h3">Go deeper</h3><div class="rrs">${refs.map(refRow).join('')}</div>
      <a class="tlink" href="#${l.k}">Open the ${l.n} lens ${arrow}</a>`;
  },
  wflist() {
    return `<p class="kick">Workflows</p><h2 id="dr-h">Find a workflow.</h2>
      <p class="dr-lede">Pick the work in front of you. Each workflow pairs tool support with the check a person still owns.</p>
      ${LENSES.map(l => `<h3 class="dr-h3">${lensTag(l)}</h3><div class="rrs">${l.wfs.map(id => refRow(['wf', id])).join('')}</div>`).join('')}`;
  },
  about() {
    return `<p class="kick">About the project</p><h2 id="dr-h">An independent field guide.</h2>
      <p class="dr-lede">For researchers and the people who lead them.</p>
      <p>Written and maintained by Emil Alex, a researcher with a background in industrial design, design strategy and enterprise product research.</p>
      <h3 class="dr-h3">How to use it</h3>
      <ol class="how-l"><li>Try a workflow on a question from your own work.</li><li>Download a skill and run it on a study you already understand.</li><li>Open the cited sources and check whether their setting resembles yours.</li><li>Treat a product capability in the atlas as an invitation to examine the documentation and test the fit.</li></ol>
      <p class="dr-note">Updated Q4, 2026</p>`;
  },
};
const LAYER = { stack: [], opener: null, sOpener: null };
const drawer = () => document.getElementById('drawer');
const searchBox = () => document.getElementById('search');
function openPanel(key, opener) {
  const d = drawer();
  if (d.hidden) { LAYER.stack = []; LAYER.opener = opener || document.activeElement; }
  LAYER.stack.push(key);
  if (d.hidden) { d.hidden = false; requestAnimationFrame(() => requestAnimationFrame(() => d.classList.add('open'))); }
  document.documentElement.classList.add('locked');
  renderPanel();
}
function renderPanel() {
  const d = drawer(), key = LAYER.stack[LAYER.stack.length - 1], i = key.indexOf(':');
  const kind = i < 0 ? key : key.slice(0, i), id = i < 0 ? '' : key.slice(i + 1);
  d.querySelector('.dr-back').hidden = LAYER.stack.length < 2;
  const body = d.querySelector('.dr-b');
  body.innerHTML = PANELS[kind](id);
  d.querySelector('.drawer').scrollTop = 0;
  Motion.observe(body);
  d.querySelector('.drawer').focus({ preventScroll: true });
}
function closePanel() {
  const d = drawer(); if (d.hidden) return;
  d.classList.remove('open');
  setTimeout(() => { if (!d.classList.contains('open')) d.hidden = true; }, 260);
  LAYER.stack = [];
  if (searchBox().hidden) document.documentElement.classList.remove('locked');
  if (LAYER.opener && LAYER.opener.isConnected) LAYER.opener.focus({ preventScroll: true });
}

/* ================= the search layer ================= */
let SEARCH_INDEX;
let buildIndex = () => [
  ...LENSES.map(l => ({ type: 'Lens', label: l.n, sub: l.sub, go: `#${l.k}`, hay: `${l.t} ${l.shifts.map(s => s[0] + ' ' + s[1]).join(' ')}` })),
  { type: 'Page', label: 'Skills atlas', sub: `${ATLAS_SKILLS.length} research skills`, go: '#skills', hay: 'skills library atlas' },
  { type: 'Page', label: 'Tools atlas', sub: `${N_TOOLS} AI tools in ${TGROUPS.length} groups`, go: '#tools', hay: 'tools products catalogue landscape' },
  { type: 'Page', label: 'Compare tools', sub: 'Up to four tools: cost, needs, dependencies', go: '#compare', hay: 'compare comparison versus' },
  ...LENSES.flatMap((l, i) => l.shifts.map(([h, p], j) => ({ type: 'Shift', label: h, sub: `${l.n} · ${p}`, panel: `shift:${i}.${j}`, hay: '' }))),
  ...WORKFLOWS.map(w => ({ type: 'Workflow', label: w.t, sub: wfLens(w.id).n, panel: `wf:${w.id}`, hay: w.d + ' ' + w.s.map(s => s[0] + ' ' + s[2]).join(' ') })),
  ...ATLAS_SKILLS.map(s => ({ type: 'Skill', label: s[1], sub: `${s[0]} · ${SHORT_DOM[s[2]]}`, panel: `skill:${s[0]}`, hay: s[4] })),
  ...PIECES.map(p => ({ type: 'Reading', label: p.t, sub: `${LENSES[p.l].n} · ${p.k}`, go: articleHref(p), hay: p.d })),
];
const searchFor = q => {
  const toks = q.toLowerCase().split(/\s+/).filter(Boolean);
  if (!toks.length) return [];
  return SEARCH_INDEX.map(it => {
    const lab = it.label.toLowerCase(), all = `${lab} ${it.sub} ${it.hay}`.toLowerCase();
    if (!toks.every(t => all.includes(t))) return null;
    const score = (lab.startsWith(toks[0]) ? 4 : 0) + toks.filter(t => lab.includes(t)).length * 2 + (it.type === 'Lens' || it.type === 'Workflow' ? 1 : 0);
    return [score, it];
  }).filter(Boolean).sort((a, b) => b[0] - a[0]).slice(0, 9).map(x => x[1]);
};
const SUGGEST = ['AI moderation', 'provenance', 'repository', 'Dovetail', 'synthetic', 'recruitment'];
function renderSearch() {
  const box = searchBox(), q = box.querySelector('input').value.trim(), res = box.querySelector('.sr-res');
  const hits = searchFor(q);
  res.innerHTML = !q ? `<p class="kick">Try</p><div class="sr-sug">${SUGGEST.map(s => `<button type="button" data-sug="${s}">${s}</button>`).join('')}</div>`
    : hits.length ? `<ul aria-label="Results">${hits.map((h, i) => `<li>${h.panel ? `<a href="#" role="button" data-panel="${h.panel}" data-opt${i === 0 ? ' class="act"' : ''}>` : `<a href="${h.go}" data-opt${i === 0 ? ' class="act"' : ''}>`}<span class="sr-ty">${h.type}</span><span class="sr-l"><b>${esc(h.label)}</b><em>${esc(h.sub)}</em></span>${arrow}</a></li>`).join('')}</ul>`
    : `<p class="sr-none">Nothing matches “${esc(q)}”. Try a method, a tool task or a skill.</p>`;
}
function openSearch() {
  const box = searchBox();
  SEARCH_INDEX = SEARCH_INDEX || buildIndex();
  if (box.hidden) { LAYER.sOpener = document.activeElement; box.hidden = false; requestAnimationFrame(() => requestAnimationFrame(() => box.classList.add('open'))); }
  document.documentElement.classList.add('locked');
  renderSearch();
  box.querySelector('input').focus();
}
function closeSearch(restore = true) {
  const box = searchBox(); if (box.hidden) return;
  box.classList.remove('open'); box.hidden = true;
  if (drawer().hidden) document.documentElement.classList.remove('locked');
  if (restore && LAYER.sOpener && LAYER.sOpener.isConnected) LAYER.sOpener.focus({ preventScroll: true });
}

/* ================= wiring ================= */
document.addEventListener('click', e => {
  const sug = e.target.closest('[data-sug]');
  if (sug) { const inp = searchBox().querySelector('input'); inp.value = sug.dataset.sug; renderSearch(); inp.focus(); return; }
  const t = e.target.closest('[data-panel],[data-search],[data-close],.dr-back');
  if (!t) { if (e.target.closest('#search a[href^="#"]')) closeSearch(false); return; }
  e.preventDefault();
  if (t.classList.contains('dr-back')) { LAYER.stack.pop(); renderPanel(); }
  else if (t.hasAttribute('data-close')) { if (!searchBox().hidden) closeSearch(); else closePanel(); }
  else if (t.hasAttribute('data-search')) openSearch();
  else { const inSearch = t.closest('#search'); if (inSearch) closeSearch(false); openPanel(t.dataset.panel, inSearch ? LAYER.sOpener : t); }
});
document.addEventListener('keydown', e => {
  const sOpen = !searchBox().hidden;
  if (e.key === 'Escape') { if (sOpen) closeSearch(); else closePanel(); return; }
  if (e.key === '/' && !sOpen && !/INPUT|TEXTAREA/.test(document.activeElement.tagName)) { e.preventDefault(); openSearch(); return; }
  if (sOpen && /ArrowDown|ArrowUp|Enter/.test(e.key) && document.activeElement.matches('#search input')) {
    const opts = [...searchBox().querySelectorAll('[data-opt]')]; if (!opts.length) return;
    let i = opts.findIndex(o => o.classList.contains('act'));
    e.preventDefault();
    if (e.key === 'Enter') { opts[Math.max(i, 0)].click(); return; }
    opts.forEach(o => o.classList.remove('act'));
    i = (i + (e.key === 'ArrowDown' ? 1 : -1) + opts.length) % opts.length; opts[i].classList.add('act'); opts[i].scrollIntoView({ block: 'nearest' });
  }
});
document.addEventListener('input', e => { if (e.target.matches('#search input')) renderSearch(); });
/* keep focus inside an open layer */
document.addEventListener('focusin', e => {
  const s = searchBox(), d = drawer();
  if (!s.hidden && !s.contains(e.target)) s.querySelector('input').focus();
  else if (s.hidden && !d.hidden && d.classList.contains('open') && !d.contains(e.target)) d.querySelector('.drawer').focus({ preventScroll: true });
});

function wireHome(root) {
  const panel = root.querySelector('#wf-panel'), read = root.querySelector('.sk-read');
  const tabs = [...root.querySelectorAll('[data-wf]')];
  const pick = b => {
    tabs.forEach(t => { const on = t === b; t.setAttribute('aria-selected', on); t.tabIndex = on ? 0 : -1; });
    panel.setAttribute('aria-labelledby', b.id);
    panel.innerHTML = wfPanelBody(b.dataset.wf);
  };
  tabs.forEach((b, i) => {
    b.tabIndex = i ? -1 : 0;
    b.addEventListener('click', () => pick(b));
    b.addEventListener('keydown', e => {
      const d = { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1 }[e.key];
      if (!d) return; e.preventDefault();
      const n = tabs[(i + d + tabs.length) % tabs.length]; n.focus(); pick(n);
    });
  });
  /* hovering or focusing a tile previews it; a click opens the panel */
  const tiles = [...root.querySelectorAll('[data-sk]')];
  const show = id => { read.innerHTML = skRead(skill(id)); tiles.forEach(t => t.classList.toggle('cur', t.dataset.sk === id)); };
  tiles.forEach(t => { const f = () => show(t.dataset.sk); t.addEventListener('mouseenter', f); t.addEventListener('focus', f); });
  show('R001');
}
function wireSkills(root) {
  const list = root.querySelector('.sa-list'), note = root.querySelector('[data-skn]');
  const sync = () => {
    root.querySelectorAll('[data-lens]').forEach(b => b.setAttribute('aria-pressed', +b.dataset.lens === SK_STATE.lens));
    root.querySelectorAll('[data-avail]').forEach(b => b.setAttribute('aria-pressed', +b.dataset.avail === SK_STATE.avail));
    const r = skList();
    const cnt = SK_STATE.q || SK_STATE.avail ? ` <b>${r.n}</b> ${['', 'packaged ', 'in-development '][SK_STATE.avail]}skill${r.n === 1 ? '' : 's'}${SK_STATE.q ? (r.n === 1 ? ' matches' : ' match') : ''}.` : '';
    note.innerHTML = SK_STATE.lens < 0 ? `Three lenses, ten areas.${cnt || ' Open a lens for its workflows, shifts and tools.'}` : `<b>${LENSES[SK_STATE.lens].n}.</b> ${LENSES[SK_STATE.lens].t}${cnt}`;
    list.innerHTML = r.html;
  };
  root.querySelectorAll('[data-lens]').forEach(b => b.addEventListener('click', () => { SK_STATE.lens = +b.dataset.lens; sync(); }));
  root.querySelectorAll('[data-avail]').forEach(b => b.addEventListener('click', () => { SK_STATE.avail = +b.dataset.avail; sync(); }));
  const q = root.querySelector('[data-skq]'); q.value = SK_STATE.q;
  q.addEventListener('input', () => { SK_STATE.q = q.value; sync(); });
  sync();
}

/* ================= routing ================= */
const VIEWS = {
  home: viewHome, craft: () => viewLens(0), systems: () => viewLens(1), influence: () => viewLens(2),
  skills: viewSkills, tools: viewTools, perspectives: viewPerspectives, article: viewArticle,
};
const WIRE = { home: wireHome, skills: wireSkills };
function show(route) {
  let [v, arg] = route.split(/\/(.*)/s);
  if (!VIEWS[v]) v = 'home';
  closeSearch(false); closePanel();
  const app = document.getElementById('app');
  app.innerHTML = VIEWS[v](arg);
  const x = v === 'home' || v === 'study' ? v : 'pages';
  if (typeof renderTray === 'function') renderTray();
  document.querySelectorAll('.x-nav a').forEach(a => { if (a.dataset.v === x) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current'); });
  if (WIRE[v]) WIRE[v](app);
  Motion.observe(app);
  /* a new page starts at its top, at once: no animated scroll */
  scrollTo({ top: 0, left: 0, behavior: 'instant' });
}
if ('scrollRestoration' in history) history.scrollRestoration = 'manual';
/* every hash is a page; nothing scrolls to an anchor */
const route = () => show(location.hash.slice(1) || 'home');
addEventListener('hashchange', route);
queueMicrotask(route); /* after ars-tools.js has added its pages and panels */
