const arrow = '<span class="arr" aria-hidden="true">→</span>';
const ICON_SEARCH = '<svg viewBox="0 0 20 20" aria-hidden="true"><circle cx="8.5" cy="8.5" r="5.5" fill="none" stroke="currentColor" stroke-width="2.4"/><path d="M13 13l4.5 4.5" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></svg>';
/* a control that opens a side panel; never navigates or scrolls */
const pa = (key, inner, cls = '') => `<a href="#" role="button" class="${cls}" data-panel="${key}">${inner}</a>`;

/* ---------- the three lenses ---------- */
const LENSES = [
  { k: 'craft', n: 'Craft', c: 'y', sub: 'How the craft of research is evolving in the age of AI', q: 'How do I do research now?',
    t: 'AI can assist with collection and first-pass analysis. Researchers decide what to ask, which interpretations the evidence supports, and which cases challenge them.',
    doms: [1, 2, 3, 5, 6], wfs: ['ai-interviews', 'generative-study', 'feedback-at-scale', 'agent-evaluation'],
    shifts: [
      ['AI-moderated interviews', 'More conversations, and less control over the next question.', 'Workflow', [['wf', 'ai-interviews'], ['pc', 0], ['task', 'ai_moderation'], ['sk', 'R008']]],
      ['Synthesis that stays traceable', 'Check AI-generated themes against the sessions and trace each interpretation to its source.', 'Skill', [['sk', 'R014'], ['sk', 'R016'], ['task', 'thematic_analysis']]],
      ['Evaluating AI experiences', 'Where an agent loses context, oversteps, or leaves someone unable to recover.', 'Workflow', [['wf', 'agent-evaluation'], ['sk', 'R053'], ['sk', 'R049'], ['pc', 1]]],
    ] },
  { k: 'systems', n: 'Systems', c: 'b', sub: 'The systems research needs to have impact at scale', q: 'What does research run on?',
    t: 'Tools, repositories and automated workflows shape which evidence a team can find, trust and reuse.',
    doms: [7, 9], wfs: ['historical-synthesis', 'knowledge-system'],
    shifts: [
      ['Repositories that answer back', 'Knowledge systems that return the original finding, with its permissions.', 'Workflow', [['wf', 'knowledge-system'], ['sk', 'R061'], ['sk', 'R057']]],
      ['Provenance for every claim', 'Keep the steps between a source, an interpretation and a decision.', 'Perspective', [['pc', 2], ['sk', 'R059'], ['sk', 'R058'], ['task', 'source_traceability']]],
      ['Research data management', 'Organize evidence and decisions, with rules for access and retention.', 'Framework', [['sk', 'R062'], ['wf', 'knowledge-system']]],
    ] },
  { k: 'influence', n: 'Influence', c: 'r', sub: 'How research shapes the decisions that matter', q: 'What does research change?',
    t: 'Identify which decisions are open, when evidence needs to arrive, and how decision owners can trace the claims they use.',
    doms: [0, 4, 8], wfs: ['research-to-strategy'],
    shifts: [
      ['Decision-first research', 'Start from the choice and the evidence that could change it.', 'Skill', [['sk', 'R001'], ['pc', 6], ['sk', 'R003']]],
      ['Evidence that arrives in time', 'Plan when findings must reach a decision owner to inform the choice.', 'Perspective', [['pc', 4], ['sk', 'R068'], ['sk', 'R064']]],
      ['Strategy from evidence', 'Which strategic choice would change if an important claim proved wrong?', 'Workflow', [['wf', 'research-to-strategy'], ['sk', 'R038'], ['pc', 3]]],
    ] },
];
const LENS_OF_DOM = []; LENSES.forEach((l, i) => l.doms.forEach(d => { LENS_OF_DOM[d] = i; }));
const SHORT_DOM = ['Framing', 'Collecting evidence', 'Making sense', 'Measuring', 'Strategy', 'Evaluating designs', 'AI experiences', 'Knowledge and integrity', 'Communication', 'AI-native infrastructure'];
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
const DELEGATED_CREAM = 'On a calendar grid, an entry moves to a new day and invitations reach three attendees. A red marker stays on one seat to represent a change an attendee has already made.';
const PIECES = [
  { id: 'interview-measures', t: 'What does an interview uncover?', k: 'Method note', l: 0, d: 'Compare AI-moderated and human-led interviews on the evidence your study needs.', fig: () => arsFigure('practice', '', '', 'cream') },
  { id: 'software-acts', t: 'When software makes the change', k: 'Product investigation', l: 0, d: 'Follow a scheduling request to see where people can inspect, interrupt and recover from an action.', fig: () => arsFigure('delegated', '', '', 'cream', DELEGATED_CREAM) },
  { id: 'process-provenance', t: 'Process provenance in AI-enabled research', k: 'Systems proposal', l: 1, d: 'Keep the steps between a source, an interpretation and a decision so the team can revisit its work when evidence changes.', fig: () => skillArt('R059') },
  { id: 'brief-changes', t: 'When the brief changes', k: 'Method note', l: 2, d: 'A fictional service redesign shows what teams can learn by measuring the work beyond the interface.', fig: () => arsFigure('service', '', '', 'cream') },
  { id: 'thursday-decision', t: 'The Thursday decision', k: 'Thought experiment', l: 2, d: 'A sound finding arrives after the choice it could have changed.', fig: () => arsFigure('thursday') },
  { id: 'decision-in-summary', t: 'The decision inside the summary', k: 'Illustrative investigation', l: 2, d: 'A fictional library pickup notice shows how one interpretation can steer a product decision.', fig: () => arsFigure('lab') },
  { id: 'before-budget', t: 'Before the budget closes', k: 'Worksheet', l: 2, d: 'Record what evidence could change an investment decision before the commitment is made.' },
  { id: 'map-handoff', t: 'Map one handoff', k: 'Worksheet', l: 0, d: 'Record what crosses a boundary, who can revise it and what depends on it.' },
  { id: 'unsupported-rollout', t: 'Two clean trials. One unsupported rollout.', k: 'Experiment design', l: 2, d: 'Two fictional shift swaps meet the deadline. Test what changes when the proposed pilot adds another crew.' },
  { id: 'label-correction', t: 'What changes when one label moves?', k: 'Bench note', l: 0, d: 'Reclassify one account in a synthetic dataset and trace how the recommended action changes.' },
  { id: 'intervention-lab', t: 'The Intervention Lab', k: 'Interactive example', l: 2, d: 'Change a judgment or evidence link in a fictional employee service study and trace the effect on decision priorities.' },
];
const lensTag = l => `<span class="ltag"><i class="sw ${l.c}"></i>${l.n}</span>`;
const pieceRow = p => `<li><a href="${articleHref(p)}"><span class="lt-k">${p.k}</span><span class="lt-t"><b>${p.t}</b><em><i class="sw ${LENSES[p.l].c}"></i>${LENSES[p.l].n}</em></span>${arrow}</a></li>`;
function viewLens(i) {
  const l = LENSES[i], list = lensSkills(i), pieces = PIECES.filter(p => p.l === i);
  return `<div class="site lens-page ${l.c}">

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
    <ul class="shift3">${l.shifts.map(([h, p, tag], j) => `<li>${pa(`shift:${i}.${j}`, `<i class="tag">${tag}</i><b>${h}</b><em>${p}</em><span class="tlink sm">Go deeper ${arrow}</span>`)}</li>`).join('')}</ul>
  </section>

  <section class="sec" aria-labelledby="lp-ar">
    <div class="sec-h"><div><p class="kick">Skills</p><h2 id="lp-ar">${list.length} skills in ${l.doms.length} areas.</h2></div><p class="lede">${l.k === 'craft' ? 'From gathering evidence to evaluating AI products: the methods, and the judgment they now need.' : l.k === 'systems' ? 'The knowledge, provenance and infrastructure that let a team find, trust and reuse its research.' : 'Framing the decision, translating evidence into direction, and carrying it to the people who choose.'}</p></div>
    <div class="shelves">${l.doms.map(d => shelf(d)).join('')}</div>
    ${l.k === 'systems' ? `<a class="sh-tools" href="#tools"><span><p class="kick">Also in Systems</p><b>The tools atlas</b><em>${typeof N_TOOLS !== 'undefined' ? N_TOOLS : ''} AI tools research runs on, by the job they do, with what each costs, needs and depends on.</em></span><span class="tlink">Open the tools atlas ${arrow}</span></a>` : ''}
  </section>

  <section class="sec" aria-labelledby="lp-tl">
    <div class="sec-h"><div><p class="kick">Tools</p><h2 id="lp-tl">The tools for this work.</h2></div><p class="lede">Open a group to see its tools, the tasks they support and the checks researchers perform.</p></div>
    <div class="tgs tgs-l">${TGROUPS.filter(g => g.l === i).map(g => groupCard(g, 3)).join('')}</div>
  </section>

  <section class="sec" aria-labelledby="lp-wf">
    <div class="sec-h"><div><p class="kick">Workflows</p><h2 id="lp-wf">Work through it.</h2></div><p class="lede">Each workflow pairs tool support with a check the researcher performs.</p></div>
    <div class="wfc">${l.wfs.map(id => { const w = wfById(id); return pa(`wf:${id}`, `<p class="kick">${w.s.length} steps</p><h3>${w.t}</h3><p class="q">${esc(w.d)}</p><ol>${w.s.map(s => `<li>${esc(s[0])}</li>`).join('')}</ol><span class="tlink sm">Open the workflow ${arrow}</span>`, 'wfcard'); }).join('')}</div>
  </section>

  <section class="sec" aria-labelledby="lp-rd">
    <div class="lp-rd">
      <div><p class="kick">Reading</p><h2 id="lp-rd">On ${l.n.toLowerCase()}.</h2></div>
      <ul class="latest-l">${pieces.map(pieceRow).join('')}</ul>
    </div>
  </section>

  <nav class="lp-next" aria-label="Other lenses">${LENSES.map((o, j) => j === i ? '' : `<a class="nx-w" href="#${o.k}"><span class="nx ${o.c}"><b>${o.n}</b>${arrow}</span><span class="nx-s"><span class="kick">Lens 0${j + 1}</span>${o.sub}</span></a>`).join('')}</nav>

</div>`;
}

/* ================= the side panel ================= */
const refRow = ([kind, id]) => {
  if (kind === 'sk') return relatedTile(id);
  if (kind === 'wf') { const w = wfById(id); return pa(`wf:${id}`, `<span class="rr-k">Workflow</span><span class="rr-t">${w.t}<em>${w.s.length} steps</em></span>${arrow}`, 'rr'); }
  if (kind === 'task') { const t = TT.tById[id]; return pa(`task:${id}`, `<span class="rr-k">Tools</span><span class="rr-t">${t.n}<em>${docN(t.i)} of ${N_TOOLS} tools documented</em></span>${arrow}`, 'rr'); }
  if (kind === 'pc') { const p = PIECES[id]; return `<a class="rr" href="${articleHref(p)}"><span class="rr-k">Reading</span><span class="rr-t">${p.t}<em>${p.k}</em></span>${arrow}</a>`; }
  return '';
};
const PANELS = {
  shift(key) {
    const [i, j] = key.split('.').map(Number), l = LENSES[i], [h, p, , refs] = l.shifts[j];
    return `<p class="kick">${lensTag(l)} · What is changing</p>
      <h2 id="dr-h">${h}</h2>
      <p class="dr-lede">${p}</p>
      <h3 class="dr-h3">Go deeper</h3><div class="rrs">${refs.map(refRow).join('')}</div>
      <a class="tlink" href="#${l.k}">Open the ${l.n} lens ${arrow}</a>`;
  },
  wflist() {
    return `<p class="kick">Workflows</p><h2 id="dr-h">Find a workflow.</h2>
      <p class="dr-lede">Choose a workflow by the research decision it supports.</p>
      ${LENSES.map(l => `<h3 class="dr-h3">${lensTag(l)}</h3><div class="rrs">${l.wfs.map(id => refRow(['wf', id])).join('')}</div>`).join('')}`;
  },
  about() {
    return `<p class="kick">About the project</p><h2 id="dr-h">An independent field guide.</h2>
      <p class="dr-lede">For people who conduct research and those who use it to make decisions.</p>
      <p>Written and maintained by Emil Alex, a researcher with a background in industrial design, design strategy and enterprise product research.</p>
      <h3 class="dr-h3">How to use it</h3>
      <ol class="how-l"><li>Try a workflow on a question from your own work.</li><li>Read a skill specification or try a downloadable skill on a study you already understand.</li><li>Open the cited sources and check whether their setting resembles yours.</li><li>Use the atlas to compare documented capabilities, then test them on your own material.</li></ol>
      <p class="dr-note">Updated Q4, 2026</p>`;
  },
};
const LAYER = { sOpener: null };
const drawer = () => document.getElementById('drawer');
const searchBox = () => document.getElementById('search');
let SEARCH_INDEX;
let buildIndex = () => [
  ...LENSES.map(l => ({ type: 'Lens', label: l.n, sub: l.sub, go: `#${l.k}`, hay: `${l.t} ${l.shifts.map(s => s[0] + ' ' + s[1]).join(' ')}` })),
  { type: 'Page', label: 'Skills library', sub: `${ATLAS_SKILLS.length} research skills`, go: '#skills', hay: 'skills library atlas' },
  { type: 'Page', label: 'Tools atlas', sub: `${N_TOOLS} AI tools in ${TGROUPS.length} groups`, go: '#tools', hay: 'tools products catalogue landscape' },
  { type: 'Page', label: 'Compare tools', sub: 'Compare up to four tools by cost, requirements and dependencies', go: '#compare', hay: 'compare comparison versus' },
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
  if (box.hidden) { LAYER.sOpener = document.activeElement; box.hidden = false; requestAnimationFrame(() => { if (!box.hidden) box.classList.add('open'); }); }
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
  const t = e.target.closest('[data-panel],[data-search],#search [data-close]');
  if (!t) { if (e.target.closest('#search a[href^="#"]')) closeSearch(false); return; }
  e.preventDefault();
  if (t.hasAttribute('data-close')) closeSearch();
  else if (t.hasAttribute('data-search')) openSearch();
  else { const inSearch = t.closest('#search'); if (inSearch) closeSearch(false); openPanel(t.dataset.panel, inSearch ? LAYER.sOpener : t); }
});
document.addEventListener('keydown', e => {
  const sOpen = !searchBox().hidden;
  if (e.key === '/' && !sOpen && !document.querySelector('.layer.open') && !e.ctrlKey && !e.metaKey && !/INPUT|TEXTAREA/.test(document.activeElement.tagName)) { e.preventDefault(); openSearch(); return; }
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

const skChip = s => relatedTile(s[0]);
function shelf(domain) {
  const cards = SK.filter(s => s.dom === domain).map(libraryRow).join('');
  return `<section class="skill-area c-${CLR_OF_DOM[domain]}"><h3>${esc(AREAS[domain])}</h3><div class="area-cards">${cards}</div></section>`;
}
const VIEWS = {craft: () => viewLens(0), systems: () => viewLens(1), influence: () => viewLens(2)};
const WIRE = {};
