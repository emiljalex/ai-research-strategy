/* Tools Atlas routes, comparisons, and evidence panels. */
const TT = (() => {
  const P = TD.p.map((r, i) => ({ i, id: r[0], n: r[1], d: r[2], st: r[3], lv: r[4], cats: r[5], pc: r[6], ai: r[7], web: r[8], ver: r[9], own: r[10], up: r[11] }));
  const tasks = TD.tasks.map((t, i) => ({ i, id: t[0], n: t[1], dom: t[2], d: t[3] }));
  const byTask = tasks.map(() => []);
  TD.a.forEach((list, pi) => list.forEach(a => byTask[a[0]].push([pi, a])));
  byTask.forEach(l => l.sort((x, y) => x[1][1] - y[1][1] || P[x[0]].n.localeCompare(P[y[0]].n)));
  return {
    P, tasks, byTask,
    pById: Object.fromEntries(P.map(p => [p.id, p])),
    tById: Object.fromEntries(tasks.map(t => [t.id, t])),
    feat: new Set(TD.feat),
    nSrc: TD.src.length, nA: TD.a.reduce((n, l) => n + l.length, 0),
    vendor: TD.a.reduce((n, l) => n + l.filter(a => TD.words[a[5]] === 'vendor_reported').length, 0),
  };
})();
const N_TOOLS = TD.p.length;
const SNAP = 'November 25, 2026';

/* ---------- twelve groups, by the job the tools do (this study's grouping of the
   atlas's 25 categories; a tool sits in the group of its primary category) ---------- */
const TGROUPS = [
  { k: 'interviews', n: 'Interviews and testing', l: 0, cats: ['ai_moderation', 'usability_testing'],
    line: 'Run interviews and tests with human or AI moderation, including adaptive follow-up questions.',
    person: 'Pilot the guide, watch for leading probes, and read the sessions that went off script.', wf: ['ai-interviews', 'generative-study'], sk: ['R008', 'R040'] },
  { k: 'surveys', n: 'Surveys', l: 0, cats: ['surveys'],
    line: 'Create questionnaires, collect responses and analyse open-text answers.',
    person: 'Own the instrument: the wording, the sample, and what a number can claim.', wf: [], sk: ['R021', 'R027'] },
  { k: 'participants', n: 'Participants and research ops', l: 0, cats: ['recruitment', 'research_operations', 'research_automation'],
    line: 'Recruit, screen, schedule and compensate research participants.',
    person: 'Decide who the sample leaves out, and keep consent and incentives fair.', wf: ['generative-study'], sk: ['R009'] },
  { k: 'analysis', n: 'Analysis and synthesis', l: 0, cats: ['qualitative_analysis', 'transcription'],
    line: 'Transcribe sessions, code evidence and trace themes to the underlying material.',
    person: 'Check every theme against the sessions, and read the case that disagrees.', wf: ['feedback-at-scale', 'historical-synthesis'], sk: ['R013', 'R014', 'R016'] },
  { k: 'literature', n: 'Literature and desk research', l: 0, cats: ['literature_research'],
    line: 'Search, read and summarise papers, with citations you can follow back.',
    person: 'Open the sources, and check that a summary says what the paper says.', wf: [], sk: ['R007', 'R006'] },
  { k: 'synthetic', n: 'Synthetic respondents', l: 0, cats: ['synthetic_research'],
    line: 'Use simulated responses to explore hypotheses and identify questions for research with people.',
    person: 'Label synthetic output, and never count it as a finding about real people.', wf: [], sk: ['R043'] },
  { k: 'platforms', n: 'Research platforms', l: 1, cats: ['research_suite'],
    line: 'Use one platform for several research activities, from recruitment to reporting.',
    person: 'Choose a platform around the steps your team needs most.', wf: ['ai-interviews'], sk: ['R074'] },
  { k: 'knowledge', n: 'Repositories and knowledge', l: 1, cats: ['research_repository', 'knowledge_management', 'enterprise_search'],
    line: 'Find earlier studies and query research collections with links back to the evidence.',
    person: 'Set who may see what, and check each answer against the source it cites.', wf: ['knowledge-system', 'historical-synthesis'], sk: ['R061', 'R057', 'R058'] },
  { k: 'assistants', n: 'General-purpose assistants', l: 1, cats: ['general_ai'],
    line: 'Use general-purpose assistants to query files, gather sources or run selected tools.',
    person: 'Keep participant data out unless your agreements allow it, and verify every claim.', wf: [], sk: ['R069', 'R070'] },
  { k: 'ai', n: 'Building and evaluating AI', l: 1, cats: ['ai_evaluation', 'ai_observability', 'ai_infrastructure', 'open_source_research'],
    line: 'Teams that build AI products need evaluations, traces and human review.',
    person: 'Decide what good looks like, and study real people using the system.', wf: ['agent-evaluation'], sk: ['R053', 'R051', 'R075'] },
  { k: 'signals', n: 'Feedback, behaviour and markets', l: 2, cats: ['product_analytics', 'voice_of_customer', 'market_intelligence', 'competitive_intelligence'],
    line: 'Track product usage, customer feedback and signals from the market.',
    person: 'Use follow-up research to understand what drives a trend and whether it affects the decision.', wf: ['feedback-at-scale'], sk: ['R012', 'R024', 'R036'] },
  { k: 'strategy', n: 'Discovery, experiments and strategy', l: 2, cats: ['product_discovery', 'experimentation'],
    line: 'Connect evidence from discovery and experiments to priorities and product decisions.',
    person: 'Name the decision first, and the evidence that would change it.', wf: ['research-to-strategy'], sk: ['R038', 'R026', 'R001'] },
];
const CAT_GROUP = {}; TGROUPS.forEach((g, gi) => g.cats.forEach(c => { CAT_GROUP[TD.cats.findIndex(x => x[0] === c)] = gi; }));
const LV_RANK = { in_depth: 0, profiled: 1, discovered: 2 };
/* Featured products first, then source coverage. Inactive products appear last. */
const toolRank = p => (p.st !== 'active' ? 100 : 0) + (TT.feat.has(p.i) ? 0 : 10) + (LV_RANK[p.lv] ?? 3) * 2 - Math.min(TD.a[p.i].length, 20) / 21;
TGROUPS.forEach((g, gi) => { g.tools = TT.P.filter(p => CAT_GROUP[p.pc] === gi).sort((a, b) => toolRank(a) - toolRank(b) || a.n.localeCompare(b.n)); });
const groupOf = p => TGROUPS[CAT_GROUP[p.pc]] || TGROUPS[0];
const gById = k => TGROUPS.find(g => g.k === k);

/* ---------- words ---------- */
const COV_N = ['Full', 'Partial', 'Unsupported', 'Unknown', 'Not assessed'];
const COV_C = ['f', 'p', 'u', 'k', 'n'];
const COV_D = [
  'The sources cover the task within the stated scope.',
  'The sources cover a narrower use or specific conditions.',
  'The sources document an explicit exclusion.',
  'The available evidence is inconclusive or conflicting.',
  'The atlas has no assessment for this tool and task.',
];
const W = i => TD.words[i] || '';
const LABEL = {
  active: '', acquired: 'Acquired', discontinued: 'Discontinued', winding_down: 'Winding down', renamed: 'Renamed', unknown: 'Status unknown',
  in_depth: 'Detailed evidence', profiled: 'Standard coverage', discovered: 'Basic coverage',
  ai_native: 'Built AI-first', ai_augmented: 'AI added to an existing product', general_purpose: 'General-purpose AI',
  vendor_reported: 'Vendor-reported', editorial_assessment: 'Atlas assessment', conflicting: 'Conflicting evidence',
  official_docs: 'Documentation', official_product: 'Product page', official_pricing: 'Pricing page', official_release: 'Release note', official_security: 'Security page', official_company: 'Company page', open_source: 'Open-source repository', directory: 'Directory', independent_reporting: 'Independent reporting', vendor_research: 'Vendor research',
  page_open: 'Full page', search_result: 'Search extract',
  native: 'Native', integration: 'Through an integration', api: 'API', mcp: 'MCP', webhook: 'Webhook', sdk: 'SDK', file_export: 'File export', file_import: 'File import', third_party_automation: 'Third-party automation',
  current: '', beta: 'Beta', preview: 'Preview', roadmap: 'Roadmap', legacy: 'Legacy',
};
const lab = k => LABEL[k] ?? String(k || '').replace(/_/g, ' ');
const num = n => n.toLocaleString('en-US');
const catName = i => (TD.cats[i] || [, 'Uncategorized'])[1];
const docN = ti => TT.byTask[ti].filter(([, a]) => a[1] < 2).length;
const covOf = (pi, ti) => TD.a[pi].find(a => a[0] === ti);
const cv = (c, big = '') => `<i class="cv ${COV_C[c]}${big}" aria-hidden="true"></i>`;
const stTag = p => p.st !== 'active' ? `<i class="tag">${p.up ? p.up[0] : lab(p.st)}</i>` : '';
const first = s => { const t = String(s || '').split(/ \| |(?<=\.)\s+(?=[A-Z])/)[0]; return t.length > 150 ? t.slice(0, 147).replace(/\s+\S*$/, '') + '…' : t; };
const lensSw = l => `<i class="sw ${LENSES[l].c}"></i>${LENSES[l].n}`;

/* ---------- logos ---------- */
const MONO = ['#1F5BE0', '#EE3B2A', '#FFC20E', '#1B1A18'];
const mono = (p, cls = 'mono') => { const c = MONO[[...p.id].reduce((n, ch) => n + ch.charCodeAt(0), 0) % MONO.length]; return `<b class="${cls}" style="--mc:${c}${c === '#FFC20E' ? ';--mt:#1B1A18' : ''}" aria-hidden="true">${esc(p.n.replace(/^[^A-Za-z0-9]+/, '')[0] || '?')}</b>`; };
/* short names where the product is better known than its full title */
const SHORT = { 'microsoft-365-copilot': 'Copilot' };
/* the mark at wall size: a wide wordmark alone, otherwise the icon (or a monogram) with the name */
const mark = p => {
  if (p.id === 'chatgpt') return `<span class="mk mk-i mk-chatgpt"><img class="ic" src="${BRAND.chatgpt}" alt=""><span class="mk-n">ChatGPT</span></span>`;
  const [w, ar, wd, ic, idk] = TLOGO[p.i];
  /* optical size: wider wordmarks sit lower, so every mark carries similar weight */
  if (w) return `<span class="mk mk-w${wd ? ' dk' : ''}"><img src="${w}" alt="${esc(p.n)}" style="--s:${Math.max(.5, Math.min(1, 1.75 / Math.sqrt(ar))).toFixed(2)}"></span>`;
  return `<span class="mk mk-i">${ic ? `<img class="ic${idk ? ' dk' : ''}" src="${ic}" alt="">` : mono(p)}<span class="mk-n">${esc(SHORT[p.id] || p.n)}</span></span>`;
};
/* small, inline: icon if there is one, else the wordmark at text height, else a monogram */
const markSm = p => { if (p.id === 'chatgpt') return `<img class="ms" src="${BRAND.chatgpt}" alt="">`; const [, , , ic, idk] = TLOGO[p.i]; return ic ? `<img class="ms${idk ? ' dk' : ''}" src="${ic}" alt="">` : mono(p, 'mono ms'); };
/* a chip: the wordmark alone where there is one, otherwise the small mark and the name */
const toolChip = p => { if (p.id === 'chatgpt') return pa(`tool:${p.id}`, `${markSm(p)}<span>ChatGPT</span>`, 'tchip tchip-chatgpt'); const [w, ar, wd] = TLOGO[p.i]; return w ? pa(`tool:${p.id}`, `<img src="${w}" alt="" style="--s:${Math.max(.55, Math.min(1, 1.75 / Math.sqrt(ar))).toFixed(2)}"><span class="vh">${esc(p.n)}</span>`, `tchip tchip-w${wd ? ' dk' : ''}`) : pa(`tool:${p.id}`, `${markSm(p)}<span>${esc(p.n)}</span>`, 'tchip'); };

/* ---------- before you choose: four short answers per tool ---------- */
const CUR = { USD: '$', EUR: '€', GBP: '£', JPY: '¥', INR: '₹' };
const PER = { monthly: 'a month', annual: 'a year', monthly_billed_annually: 'a month, billed yearly', one_time: 'once', usage: 'by usage' };
const money = (amt, cur) => `${CUR[cur] || ''}${num(+amt)}${cur && !CUR[cur] ? ' ' + cur : ''}`;
const planPrice = r => { const [, amt, cur, per, unit] = r; if (per === 'free' || (amt != null && +amt === 0)) return 'Free'; if (amt) return `${money(amt, cur)} ${PER[per] || ''}${unit && unit !== 'other' ? ` per ${unit.replace(/_/g, ' ')}` : ''}`.replace(/\s+/g, ' ').trim(); return per === 'quote' ? 'On request' : 'Price unavailable'; };
const costLine = pi => {
  const pl = TD.pr[pi]; if (!pl.length) return ['Price unavailable', 'Ask the vendor about plans and pricing.'];
  const free = pl.some(r => planPrice(r) === 'Free');
  const paid = pl.filter(r => r[1] && +r[1] > 0).sort((a, b) => +a[1] - +b[1]);
  const quote = pl.some(r => r[3] === 'quote');
  const s = paid.length ? `${free ? 'Free plan, paid ' : ''}from ${planPrice(paid[0])}` : free ? `Free plan${quote ? ', larger plans on request' : ''}` : quote ? 'On request' : 'Price unavailable';
  return [s.charAt(0).toUpperCase() + s.slice(1), `${pl.length} documented plan${pl.length > 1 ? 's' : ''}.${paid.some(r => !r[2]) ? ' Confirm the currency where unspecified.' : ''}`];
};
const needs = pi => [...TD.need[pi], ...TD.r[pi].filter(x => !TD.need[pi].some(([, v]) => v.includes(x[0].slice(0, 30)))).map(x => ['', x[0]])];
const depends = pi => { const [m, d, li] = TD.dep[pi]; const I = TD.i[pi]; return [...(m ? [['AI models', m]] : []), ...(d ? [['Deployment', d]] : []), ...(li ? [['Licence', li]] : []), ...(I.length ? [['Connects to', `${I.slice(0, 5).map(x => x[0]).join(', ')}${I.length > 5 ? ` and ${I.length - 5} more` : ''}`]] : [])]; };
const limitations = pi => TD.l[pi].map(x => ['', x[0]]);
const goodFor = pi => { const A = TD.a[pi]; return [A.filter(a => a[1] === 0).map(a => TT.tasks[a[0]].n), A.filter(a => a[1] === 1).map(a => TT.tasks[a[0]].n)]; };
const fact = (k, rows, none) => {
  if (!rows.length) return `<div class="bf"><dt>${k}</dt><dd class="none">${none}</dd></div>`;
  const [h, ...rest] = rows, cut = first(h[1]) !== h[1];
  const more = [...(cut ? [['', h[1]]] : []), ...rest];
  return `<div class="bf"><dt>${k}</dt><dd>${h[0] ? `<b>${h[0]}.</b> ` : ''}${esc(first(h[1]))}${more.length ? `<details><summary>${rest.length ? `${rest.length} more` : 'More'}</summary><ul>${more.map(([a, b]) => `<li>${a ? `<b>${a}.</b> ` : ''}${esc(b)}</li>`).join('')}</ul></details>` : ''}</dd></div>`;
};
const beforeChoose = pi => { const c = costLine(pi); return `<dl class="bfs">
  <div class="bf"><dt>Cost</dt><dd><b>${c[0]}.</b> <span class="mut">${c[1]}</span></dd></div>
  ${fact('What it needs', needs(pi), 'Not documented. Ask the vendor about setup, data and access.')}
  ${fact('What it depends on', depends(pi), 'Not documented. Ask which AI models and services it relies on.')}
  ${fact('Watch for', limitations(pi), 'Ask the vendor about limitations for your use case.')}
</dl>`; };

/* ---------- comparison selection: up to four, kept across pages ---------- */
// Only public product IDs survive navigation, scoped to this tab. The tray
// and share links still work in browsers that disable session storage.
const compareKey = 'guide-comparison';
const comparisonIds = text => [...new Set(text.split(',').filter(id => Object.hasOwn(TT.pById, id)))].slice(0, 4);
function savedComparison(fallback = []) {
  try { return comparisonIds(sessionStorage.getItem(compareKey) || ''); }
  catch { return fallback; }
}
const CMP = { ids: savedComparison(), showHere: false };
const cmpHas = id => CMP.ids.includes(id);
const cmpLabel = id => cmpHas(id) ? 'In comparison' : CMP.ids.length >= 4 ? 'Comparison full' : 'Add to comparison';
function cmpToggle(id) {
  if (cmpHas(id)) CMP.ids = CMP.ids.filter(x => x !== id);
  else if (CMP.ids.length < 4) CMP.ids.push(id);
  CMP.showHere = true;
  renderTray();
}
function renderTray() {
  try {
    if (CMP.ids.length) sessionStorage.setItem(compareKey, CMP.ids.join(','));
    else sessionStorage.removeItem(compareKey);
  } catch { /* The in-memory tray remains usable. */ }
  document.querySelectorAll('[data-cmp]').forEach(b => {
    b.setAttribute('aria-pressed', cmpHas(b.dataset.cmp));
    b.textContent = cmpLabel(b.dataset.cmp);
  });
  let t = document.getElementById('tray');
  if (!t) { t = document.createElement('div'); t.id = 'tray'; t.className = 'tray'; t.setAttribute('aria-label', 'Comparison'); t.setAttribute('role', 'region'); document.body.appendChild(t); }
  t.hidden = !CMP.ids.length || activeView === 'compare' || (activeView !== 'tools' && !CMP.showHere);
  t.innerHTML = `<p class="kick">Compare ${CMP.ids.length} of 4</p><div class="tr-l">${CMP.ids.map(id => { const p = TT.pById[id]; return `<span class="tr-c">${esc(p.n)}<button type="button" data-uncmp="${id}" aria-label="Remove ${esc(p.n)}">×</button></span>`; }).join('')}</div>
    <a class="btn btn-g" href="/tools/#compare/${CMP.ids.join(',')}">Compare</a><button type="button" class="tr-x" data-uncmp="*">Clear</button>`;
}
document.addEventListener('click', e => {
  const b = e.target.closest('[data-cmp],[data-uncmp],[data-preset],[data-addcmp]');
  if (!b) return;
  e.preventDefault();
  if (b.dataset.cmp) cmpToggle(b.dataset.cmp);
  else if (b.dataset.uncmp) { CMP.ids = b.dataset.uncmp === '*' ? [] : CMP.ids.filter(x => x !== b.dataset.uncmp); renderTray(); if (location.hash.startsWith('#compare')) location.hash = `compare/${CMP.ids.join(',')}`; }
  else if (b.dataset.preset) location.hash = `compare/${b.dataset.preset}`;
  else if (b.dataset.addcmp) { if (!cmpHas(b.dataset.addcmp) && CMP.ids.length < 4) CMP.ids.push(b.dataset.addcmp); location.hash = `compare/${CMP.ids.join(',')}`; }
});

/* ================= 1. the landscape ================= */
const groupCard = (g, n = 6) => `<a class="tg" href="#tools/${g.k}">
  <p class="kick">${lensSw(g.l)}</p>
  <h3>${g.n}</h3>
  <p class="tg-l">${g.line}</p>
  <div class="tg-m" aria-hidden="true">${g.tools.slice(0, n).map(mark).join('')}</div>
  <p class="tg-f"><span><b>${g.tools.length}</b> tools</span>${arrow}</p>
</a>`;
/* ---------- the wall: the whole field at a glance, curated per row, live ----------
   A row shows seven marks and a "+N" tile that opens the rest in place. The same
   wall can be laid out by job (default), by the AI models a tool names, by how AI
   entered it, or by what is published about cost. "Start from a tool you know"
   lights up what sits beside a familiar tool. */
const TW = { axis: 'job', open: new Set(), focus: null };
const NARROW = matchMedia('(max-width: 720px)');
const showN = () => NARROW.matches ? 7 : 15; /* two lines of tiles, the last cell kept for "+N" */
const PROV = [
  ['openai', 'OpenAI', /OpenAI/, 'Their documentation names OpenAI models, directly or through Azure.'],
  ['anthropic', 'Anthropic', /Anthropic|Claude/, 'Their documentation names Anthropic’s Claude models.'],
  ['google', 'Google', /Google|Gemini|Vertex/, 'Their documentation names Google’s Gemini models.'],
  ['bedrock', 'Amazon Bedrock', /Bedrock|AWS/, 'Models hosted on Amazon Bedrock.'],
  ['speech', 'Speech-to-text services', /Deepgram|AssemblyAI|Rev AI|Whisper|Cartesia/, 'Transcription and voice from Deepgram, AssemblyAI, Rev, Whisper or Cartesia.'],
  ['choice', 'Your choice of model', /choice|[Cc]onfigurable|API keys|Bring keys|Local or cloud/, 'You pick the model or bring your own keys.'],
];
const byRank = l => l.slice().sort((a, b) => toolRank(a) - toolRank(b) || a.n.localeCompare(b.n));
const costKind = pi => { const c = costLine(pi)[0]; return c.startsWith('Free') ? 0 : c.startsWith('From') ? 1 : c === 'On request' ? 2 : 3; };
const AXES = {
  job: { n: 'By job', note: () => 'Choose a group to see its tools, common tasks and the researcher’s role.',
    rows: () => TGROUPS.map(g => ({ k: g.k, n: g.n, l: g.line, lens: g.l, tools: g.tools, href: `#tools/${g.k}` })) },
  runs: { n: 'What it runs on', note: () => { const n = TD.dep.filter(d => d[0]).length; return `Only <b>${n} of ${N_TOOLS}</b> tools say which AI models they use. A tool appears once for each provider it names. For the rest, ask before you share data.`; },
    rows: () => [...PROV.map(([k, n, re, l]) => ({ k, n, l, tools: byRank(TT.P.filter(p => re.test(TD.dep[p.i][0]))) })),
      { k: 'none', n: 'Not documented', l: 'No model provider is named in the sources.', tools: byRank(TT.P.filter(p => !TD.dep[p.i][0])), quiet: 1 }] },
  ai: { n: 'How AI came in', note: () => 'Tools built around AI from the start, beside established products that have added it.',
    rows: () => [['ai_native', 'Built AI-first', 'Products designed around AI capabilities.'], ['ai_augmented', 'AI added', 'Established products that have added AI features.'], ['general_purpose', 'General-purpose AI', 'Assistants that support research among other kinds of work.'], ['unknown', 'AI use unknown', 'The sources do not describe the product’s use of AI.']]
      .map(([k, n, l]) => ({ k, n, l, tools: byRank(TT.P.filter(p => p.ai === k)), quiet: k === 'unknown' })) },
  cost: { n: 'Cost', note: () => 'Pricing from vendor sources. Confirm the plan, billing unit and price before purchase.',
    rows: () => [['Free plan', 'The vendor lists a free plan or tier.'], ['Published price', 'The vendor lists prices for paid plans.'], ['On request', 'Contact sales for pricing.'], ['Price unavailable', 'The sources do not specify plans or pricing.']]
      .map(([n, l], k) => ({ k: 'c' + k, n, l, tools: byRank(TT.P.filter(p => costKind(p.i) === k)), quiet: k === 3 })) },
};
/* what sits beside a familiar tool: recorded relationships, then shared documented tasks */
function besides(id) {
  const p = TT.pById[id], mine = new Set(TD.a[p.i].filter(a => a[1] < 2).map(a => a[0]));
  const rel = TD.rel[p.i].map(([b, t]) => [TT.P[b], t]);
  const sim = TT.P.filter(q => q.id !== id && q.st === 'active' && !rel.some(([r]) => r === q)).map(q => {
    const t = TD.a[q.i].filter(a => a[1] < 2).map(a => a[0]); const sh = t.filter(x => mine.has(x)).length;
    return [q, sh / (mine.size + t.length - sh || 1), sh];
  }).filter(([, j, sh]) => sh >= 2 && j >= .2).sort((a, b) => b[1] - a[1]).slice(0, 8).map(([q]) => q);
  return { p, over: rel.filter(([, t]) => t !== 'complement').map(([q]) => q), comp: rel.filter(([, t]) => t === 'complement').map(([q]) => q), sim };
}
const wTile = (p, cls = '') => pa(`tool:${p.id}`, `${mark(p)}${p.st !== 'active' && p.st !== 'unknown' ? `<i class="wl-st">${p.up ? p.up[0] : lab(p.st)}</i>` : ''}`, `wl-t${cls}`).replace('<a ', `<a data-tid="${p.id}" `);
function wallRows() {
  const B = TW.focus && besides(TW.focus), lit = B && new Set([B.p, ...B.over, ...B.comp, ...B.sim].map(q => q.id));
  return AXES[TW.axis].rows().filter(r => r.tools.length).map(r => {
    const SHOW = showN(), open = TW.open.has(TW.axis + r.k), extra = r.tools.length - SHOW;
    let show = open || extra <= 1 ? r.tools : r.tools.slice(0, SHOW);
    if (lit && !open) show = [...show, ...r.tools.filter(q => lit.has(q.id) && !show.includes(q))];
    const tiles = show.map(q => wTile(q, lit ? (q.id === TW.focus ? ' me' : lit.has(q.id) ? ' lit' : ' dim') : '')).join('');
    const tog = extra > 1 && (open || r.tools.length > show.length) ? `<button type="button" class="wl-more" data-wopen="${r.k}" aria-expanded="${open}">${open ? 'Show fewer' : `<b>+${r.tools.length - show.length}</b>more`}</button>` : '';
    const head = `<h3>${r.n}</h3><p>${r.l}</p><span class="wl-n">${r.tools.length} tool${r.tools.length > 1 ? 's' : ''}${r.href ? ` ${arrow}` : ''}</span>`;
    return `<section class="wl-r${r.quiet ? ' quiet' : ''}">
      ${r.href ? `<a class="wl-h" href="${r.href}">${r.lens != null ? `<p class="kick">${lensSw(r.lens)}</p>` : ''}${head}</a>` : `<div class="wl-h">${head}</div>`}
      <div class="wl-g">${tiles}${tog}</div>
    </section>`;
  }).join('');
}
function focusStrip() {
  if (!TW.focus) return '';
  const B = besides(TW.focus), [f] = goodFor(B.p.i);
  const set = (k, l) => l.length ? `<div class="fs-s" style="--chips:${l.length}"><p class="kick">${k}</p><div class="tchips">${l.map(toolChip).join('')}</div></div>` : '';
  return `<div class="fs">
    <div class="fs-me">${pa(`tool:${B.p.id}`, mark(B.p), 'fs-mk')}<div><p class="kick">Starting from</p><h3>${esc(B.p.n)}</h3><p>${f.length ? `Good for ${f.slice(0, 3).join(', ').toLowerCase()}.` : esc(B.p.d)}</p></div><button type="button" class="fs-x" data-wfocus="">Clear</button></div>
    ${set('Overlaps with it', B.over)}${set('Works alongside it', B.comp)}${set('Covers similar tasks', B.sim)}
    ${!B.over.length && !B.comp.length && !B.sim.length ? '<p class="dr-note">No comparable tools found by documented task or product relationship.</p>' : ''}
  </div>`;
}
function drawWall(root) {
  root.querySelector('[data-wnote]').innerHTML = AXES[TW.axis].note();
  root.querySelector('[data-wfs]').innerHTML = focusStrip();
  root.querySelector('[data-wall]').innerHTML = wallRows();
  normalizeLinks(root.querySelector('[data-wall]'));
  root.querySelector('[data-wall]').classList.toggle('focusing', !!TW.focus);
  root.querySelectorAll('[data-axis]').forEach(b => b.setAttribute('aria-pressed', b.dataset.axis === TW.axis));
}
function viewToolsHome() {
  return `<div class="site">

  <section class="pg-h tl-h">
    <div>
      <p class="kick">Library · Tools atlas · ${lensTag(LENSES[1])}</p>
      <h1>The research tools atlas.</h1>
    </div>
    <p class="lede">${N_TOOLS} AI tools for research and strategy, laid out by the job they do. Open a tool to inspect its documented capabilities, costs, requirements and dependencies.</p>
  </section>
  <section class="wl-bar" aria-label="Arrange the tools">
    <div class="seg" role="group" aria-label="Arrange by">${Object.entries(AXES).map(([k, a]) => `<button type="button" data-axis="${k}" aria-pressed="${k === TW.axis}">${a.n}</button>`).join('')}</div>
    <div class="wl-find"><label class="tb-q">${ICON_SEARCH}<input type="search" data-wq placeholder="Start from a tool you know" aria-label="Start from a tool you know" autocomplete="off"></label><div class="wl-sug" data-wsug></div></div>
  </section>
  <p class="wl-note" data-wnote aria-live="polite"></p>
  <div data-wfs></div>
  <div class="wall" data-wall></div>
  <p class="wl-foot">Updated Q4, 2026 · ${pa('tmethod', 'How to read the atlas')}</p>
  <section class="tl-x">
    <a href="#" role="button" data-search class="tl-xa">${ICON_SEARCH}<span><b>Looking for something else?</b> Search tools, tasks and skills</span><kbd>/</kbd></a>
    <a class="tl-xa" href="#compare/"><span class="arr-b">${arrow}</span><span><b>Comparing a shortlist?</b> Put up to four side by side</span></a>
  </section>

</div>`;
}
function wireToolsHome(root) {
  drawWall(root);
  NARROW.onchange = () => { if (root.querySelector('[data-wall]')) drawWall(root); };
  const q = root.querySelector('[data-wq]'), sug = root.querySelector('[data-wsug]');
  q.addEventListener('input', () => {
    const v = q.value.trim().toLowerCase();
    const hits = v ? TT.P.filter(p => p.n.toLowerCase().includes(v)).sort((a, b) => a.n.toLowerCase().indexOf(v) - b.n.toLowerCase().indexOf(v) || toolRank(a) - toolRank(b)).slice(0, 6) : [];
    sug.innerHTML = hits.map(p => `<button type="button" data-wfocus="${p.id}">${markSm(p)}<b>${esc(p.n)}</b><em>${groupOf(p).n}</em></button>`).join('') || (v ? '<p class="sr-none">No tool by that name.</p>' : '');
  });
  q.addEventListener('keydown', e => { if (e.key === 'Enter') { const b = sug.querySelector('[data-wfocus]'); if (b) b.click(); } });
  root.querySelector('.site').addEventListener('click', e => {
    const b = e.target.closest('[data-axis],[data-wopen],[data-wfocus]'); if (!b) return;
    if (b.dataset.axis) TW.axis = b.dataset.axis;
    else if (b.dataset.wopen) { const k = TW.axis + b.dataset.wopen; TW.open.has(k) ? TW.open.delete(k) : TW.open.add(k); }
    else { TW.focus = b.dataset.wfocus || null; q.value = ''; sug.innerHTML = ''; }
    drawWall(root);
    if (b.dataset.wopen) {
      const toggle = root.querySelector(`[data-wopen="${CSS.escape(b.dataset.wopen)}"]`);
      toggle?.focus();
    } else if (b.hasAttribute('data-wfocus')) q.focus({preventScroll:true});
  });
}
/* hover card: on a pointer, pointing at a logo says what the tool is for, in place */
const HOVER = matchMedia('(hover: hover) and (pointer: fine)');
let hcT = 0;
function hoverCard(p, el) {
  let c = document.getElementById('hc');
  if (!c) { c = document.createElement('div'); c.id = 'hc'; c.className = 'hc'; c.setAttribute('role', 'tooltip'); document.body.appendChild(c); }
  const [f, part] = goodFor(p.i), dep = TD.dep[p.i][0];
  c.innerHTML = `<p class="kick">${groupOf(p).n}${p.ai === 'ai_native' ? ' · Built AI-first' : ''}</p><h4>${esc(p.n)}${stTag(p)}</h4><p class="hc-d">${esc(p.d)}</p>
    ${f.length || part.length ? `<p class="hc-k">Good for</p><p class="hc-f">${(f.length ? f : part).slice(0, 4).join(' · ')}${f.length ? '' : ' (in part)'}</p>` : ''}
    <dl><div><dt>Cost</dt><dd>${costLine(p.i)[0]}</dd></div><div><dt>Runs on</dt><dd>${dep ? esc(first(dep)) : 'Not documented'}</dd></div></dl>
    <p class="hc-go">Click for what it needs and what to watch</p>`;
  c.hidden = false;
  const r = el.getBoundingClientRect(), w = c.offsetWidth, h = c.offsetHeight;
  const x = Math.max(12, Math.min(innerWidth - w - 12, r.left + r.width / 2 - w / 2));
  const top = document.getElementById('nav').getBoundingClientRect().bottom + 8;
  const y = Math.max(top, r.bottom + 10 + h < innerHeight ? r.bottom + 10 : r.top - h - 10);
  c.style.transform = `translate(${x}px, ${y}px)`;
}
const hideCard = () => { clearTimeout(hcT); const c = document.getElementById('hc'); if (c) c.hidden = true; };
document.addEventListener('mouseover', e => {
  if (!HOVER.matches) return;
  const t = e.target.closest('.wl-t'); if (!t) return;
  if (t.contains(e.relatedTarget)) return;
  clearTimeout(hcT); hcT = setTimeout(() => hoverCard(TT.pById[t.dataset.tid], t), 140);
});
document.addEventListener('mouseout', e => { const t = e.target.closest('.wl-t'); if (t && !t.contains(e.relatedTarget)) hideCard(); });
addEventListener('scroll', hideCard, { passive: true });
document.addEventListener('click', hideCard, true);

/* ================= 2. a group ================= */
const toolCard = p => pa(`tool:${p.id}`, `<span class="tc-m">${mark(p)}</span><span class="tc-b"><b>${esc(p.n)}</b>${stTag(p)}<em>${esc(p.d)}</em></span>`, 'tc');
function groupTasks(g) {
  const n = {};
  g.tools.forEach(p => TD.a[p.i].forEach(a => { if (a[1] < 2) n[a[0]] = (n[a[0]] || 0) + 1; }));
  return Object.entries(n).map(([ti, c]) => [+ti, c]).sort((a, b) => b[1] - a[1]).slice(0, 5);
}
function viewGroup(g) {
  const gi = TGROUPS.indexOf(g), prev = TGROUPS[(gi + TGROUPS.length - 1) % TGROUPS.length], next = TGROUPS[(gi + 1) % TGROUPS.length];
  const shown = g.tools.slice(0, 12), jobs = groupTasks(g);
  const lead = g.tools.filter(p => p.st === 'active').slice(0, 4).map(p => p.id);
  const priced = g.tools.filter(p => TD.pr[p.i].some(r => r[1])).length;
  return `<div class="site">

  <section class="gp-h">
    <p class="kick"><a href="#tools">Tools atlas</a> · ${lensTag(LENSES[g.l])}</p>
    <h1>${g.n}.</h1>
    <div class="gp-i">
      <div><p class="kick">What changed</p><p class="gp-l">${g.line}</p></div>
      <div class="gp-p"><p class="kick">What a person still does</p><p>${g.person}</p></div>
      <dl class="gp-n"><div><dt>Tools</dt><dd>${g.tools.length}</dd></div><div><dt>Built AI-first</dt><dd>${g.tools.filter(p => p.ai === 'ai_native').length}</dd></div><div><dt>Published price</dt><dd>${priced}</dd></div></dl>
    </div>
  </section>
  <section class="gp-t" aria-label="Tools in this group">
    <div class="tcs">${shown.map(toolCard).join('')}</div>
    ${g.tools.length > 12 ? pa(`tgall:${g.k}`, `All ${g.tools.length} in this group ${arrow}`, 'more-l') : ''}
  </section>
  <section class="gp-x">
    <div class="gp-j"><p class="kick">What these tools take on</p><ul>${jobs.map(([ti, c]) => `<li>${pa(`task:${TT.tasks[ti].id}`, `<b>${TT.tasks[ti].n}</b><span>${c} of these tools</span>${arrow}`)}</li>`).join('')}</ul></div>
    <div class="gp-c">
      ${lead.length > 1 ? `<div class="gp-cmp"><p class="kick">Compare the first ${lead.length}</p><div class="gp-cl">${lead.map(id => mark(TT.pById[id])).join('')}</div><a class="btn btn-g" href="#compare/${lead.join(',')}">Compare side by side</a></div>` : ''}
      ${g.wf.length || g.sk.length ? `<div class="gp-r"><p class="kick">Put it to work</p><div class="rrs">${g.wf.map(id => refRow(['wf', id])).join('')}${g.sk.map(id => refRow(['sk', id])).join('')}</div></div>` : ''}
    </div>
  </section>
  <nav class="gp-nav" aria-label="Other groups"><a href="#tools/${prev.k}"><span class="kick">Previous</span>${prev.n}</a><a href="#tools" class="gp-all">All groups</a><a href="#tools/${next.k}"><span class="kick">Next</span>${next.n}</a></nav>

</div>`;
}
function viewTools(arg) { const g = arg && gById(arg); return g ? viewGroup(g) : viewToolsHome(); }

/* ================= compare ================= */
const CMP_STATE = { tasks: false };
const PRESETS = [
  ['Research repositories', 'dovetail,condens,marvin,aurelius'],
  ['AI-moderated interviews', 'outset,listen-labs,strella,voicepanel'],
  ['Participant recruitment', 'user-interviews,respondent,prolific,askable'],
  ['General-purpose assistants', 'chatgpt,claude,gemini,notebooklm'],
];
const cell = (pi, ti) => { const a = covOf(pi, ti); return a ? pa(`claim:${TT.P[pi].id}~${TT.tasks[ti].id}`, `${cv(a[1])}<span>${COV_N[a[1]]}</span>`, 'cc') : `<span class="cc none">${cv(4)}<span>Not assessed</span></span>`; };
function viewCompare(arg) {
  if (arg !== undefined) CMP.ids = comparisonIds(arg);
  const ps = CMP.ids.map(id => TT.pById[id]), pis = ps.map(p => p.i), cols = ps.length;
  const rel = [], seen = new Set();
  pis.forEach(a => TD.rel[a].forEach(([b, type, , why]) => { const k = [Math.min(a, b), Math.max(a, b)].join(); if (pis.includes(b) && !seen.has(k)) { seen.add(k); rel.push([a, b, type, why]); } }));
  const row = (k, f) => `<div class="ct-row ct-tx"><div class="ct-k"><b>${k}</b></div>${pis.map(pi => `<div class="ct-c">${f(pi)}</div>`).join('')}</div>`;
  const short = (rows, none) => rows.length ? `<p>${rows[0][0] ? `<b>${rows[0][0]}.</b> ` : ''}${esc(first(rows[0][1]))}</p>${rows.length > 1 ? `<p class="ct-more">and ${rows.length - 1} more</p>` : ''}` : `<p class="ct-none">${none}</p>`;
  const rowsT = TT.tasks.filter(t => pis.some(pi => covOf(pi, t.i)));
  const head = `<div class="ct-row ct-head"><div class="ct-k"></div>${ps.map(p => `<div class="ct-p">${pa(`tool:${p.id}`, `<span class="ct-mk">${mark(p)}</span><b>${esc(p.n)}</b><em>${groupOf(p).n}</em>`)}${stTag(p)}<button type="button" class="ct-x" data-uncmp="${p.id}" aria-label="Remove ${esc(p.n)}">×</button></div>`).join('')}</div>`;
  return `<div class="site">

  <section class="pg-h cp-h">
    <p class="kick"><a href="#tools">Tools atlas</a> · Compare</p>
    <h1>Compare tools.</h1>
    <p class="lede">Compare up to four tools by documented capabilities, cost, requirements and security.</p>
  </section>
  <section class="cp">
    <div class="cp-pick">
      ${cols < 4 ? `<label class="tb-q">${ICON_SEARCH}<input type="search" data-cq placeholder="Add a tool by name" aria-label="Add a tool to the comparison" autocomplete="off"></label><div class="cp-sug" aria-live="polite"></div>` : ''}
      ${cols < 2 ? `<div class="cp-pre"><p class="kick">Or start from a shortlist</p>${PRESETS.map(([n, ids]) => `<button type="button" data-preset="${ids}">${n}</button>`).join('')}</div>` : ''}
    </div>
    ${cols ? `<div class="cmt" style="--cols:${cols}" role="table" aria-label="Comparison">${head}
      ${row('Documented capabilities', pi => { const [f, p] = goodFor(pi); return f.length ? `<ul class="ct-ul">${f.slice(0, 4).map(n => `<li>${n}</li>`).join('')}</ul>${f.length > 4 ? `<p class="ct-more">and ${f.length - 4} more</p>` : ''}` : p.length ? `<p>In part: ${p.slice(0, 3).join(', ')}</p>` : '<p class="ct-none">No documented task coverage</p>'; })}
      ${row('Cost', pi => `<p><b>${costLine(pi)[0]}</b></p>`)}
      ${row('What it needs', pi => short(needs(pi), 'Not documented'))}
      ${row('What it depends on', pi => short(depends(pi), 'Not documented'))}
      ${row('Watch for', pi => short(limitations(pi), 'Limitations unknown'))}
      ${row('Security and data: documented for', pi => TD.gov[pi].length ? `<p>${TD.gov[pi].map(([k]) => k).join(' · ')}</p>` : '<p class="ct-none">Not documented</p>')}
    </div>
    ${rel.length ? `<div class="cp-rel"><p class="kick">How these relate</p><ul>${rel.map(([a, b, type, why]) => `<li><b>${esc(TT.P[a].n)} and ${esc(TT.P[b].n)}: potential ${type.replace(/_/g, ' ')}</b><span>${esc(why)}</span></li>`).join('')}</ul></div>` : ''}
    <div class="cp-ev">
      <button type="button" class="more" data-ctasks aria-expanded="${CMP_STATE.tasks}">${CMP_STATE.tasks ? 'Hide' : 'Show'} the task-by-task evidence (${rowsT.length} tasks)</button>
      ${CMP_STATE.tasks ? `${covLegend()}<div class="cmt cmt-t" style="--cols:${cols}">${[...new Set(rowsT.map(t => t.dom))].map(di => `<div class="ct-dom"><p class="kick">${TD.doms[di][1]}</p></div>${rowsT.filter(t => t.dom === di).map(t => `<div class="ct-row"><div class="ct-k">${pa(`task:${t.id}`, t.n)}</div>${pis.map(pi => `<div class="ct-c">${cell(pi, t.i)}</div>`).join('')}</div>`).join('')}`).join('')}</div>` : ''}
    </div>
    <p class="dr-note">Vendor documentation as of ${SNAP}. Check current prices, plans and availability before choosing a tool.</p>` : ''}
  </section>

</div>`;
}
function wireCompare(root) {
  const q = root.querySelector('[data-cq]'), sug = root.querySelector('.cp-sug');
  if (q) {
    const draw = () => {
      const v = q.value.trim().toLowerCase();
      const hits = v ? TT.P.filter(p => !cmpHas(p.id) && p.n.toLowerCase().includes(v)).sort((a, b) => a.n.toLowerCase().indexOf(v) - b.n.toLowerCase().indexOf(v)).slice(0, 6) : [];
      sug.innerHTML = hits.map(p => `<button type="button" data-addcmp="${p.id}">${markSm(p)}<b>${esc(p.n)}</b><em>${groupOf(p).n}</em></button>`).join('') || (v ? '<p class="sr-none">No tool by that name.</p>' : '');
    };
    q.addEventListener('input', draw);
    q.addEventListener('keydown', e => { if (e.key === 'Enter') { const b = sug.querySelector('[data-addcmp]'); if (b) b.click(); } });
  }
  const t = root.querySelector('[data-ctasks]');
  if (t) t.addEventListener('click', () => { CMP_STATE.tasks = !CMP_STATE.tasks; const y = scrollY; renderRoute(); scrollTo({ top: y, behavior: 'instant' }); });
}

/* ================= 3 and 4. panels ================= */
const srcLine = si => { const s = TD.src[si]; if (!s) return ''; return `<li><a href="${esc(s[2])}" target="_blank" rel="noopener noreferrer">${esc(s[0] || s[2])}<span class="ext" aria-hidden="true">↗</span></a><em>${[s[1], lab(W(s[3])), lab(W(s[5])), s[4]].filter(Boolean).map(esc).join(' · ')}</em></li>`; };
const covLegend = () => `<ul class="cvl">${[0, 1, 2, 3, 4].map(c => `<li>${cv(c)}${COV_N[c]}</li>`).join('')}</ul>`;
Object.assign(PANELS, {
  tool(id) {
    const p = TT.pById[id], pi = p.i, g = groupOf(p), [f, part] = goodFor(pi);
    const sim = [...TD.rel[pi].map(r => TT.P[r[0]]), ...g.tools.filter(x => x.id !== id && x.st === 'active')].filter((x, i, a) => a.indexOf(x) === i).slice(0, 6);
    return `<div class="tp-h">${mark(p)}</div>
      <p class="kick"><a href="#tools/${g.k}">${g.n}</a> · ${p.ai === 'unknown' ? 'AI use unknown' : lab(p.ai)}</p>
      <h2 id="dr-h">${esc(p.n)}</h2>
      <p class="dr-lede">${esc(p.d)}</p>
      ${p.st !== 'active' ? `<div class="dr-ex dev"><p class="kick">${p.up ? esc(p.up[0]) : lab(p.st)}</p><p>${esc(p.up ? p.up[2] : p.own || `Product status as of ${p.ver || SNAP}.`)}</p></div>` : ''}
      <div class="dr-acts"><a href="/tools/${id}/" class="tlink">Product profile ${arrow}</a><a href="${compareUrl(id)}" class="tlink">Compare two tools ${arrow}</a><button type="button" class="btn btn-g" data-cmp="${id}" aria-pressed="${cmpHas(id)}">${cmpLabel(id)}</button>${p.web ? `<a class="tlink sm" href="${esc(p.web)}" target="_blank" rel="noopener noreferrer">Website ↗</a>` : ''}</div>
      <h3 class="dr-h3">Good for</h3>
      ${f.length ? `<ul class="gf">${f.slice(0, 6).map(n => `<li>${n}</li>`).join('')}</ul>${f.length > 6 ? `<p class="dr-note">and ${f.length - 6} more in the evidence.</p>` : ''}` : part.length ? `<p class="gf-p">In part: ${part.slice(0, 4).join(', ')}.</p>` : '<p class="dr-note">No documented task coverage.</p>'}
      <h3 class="dr-h3">Before you choose</h3>
      ${beforeChoose(pi)}
      ${sim.length ? `<h3 class="dr-h3">Similar tools</h3><div class="tchips">${sim.map(toolChip).join('')}</div>` : ''}
      ${pa(`tev:${id}`, `<span><b>See the evidence</b><em>${[[TD.a[pi].length, 'assessed task'], [TD.f[pi].length, 'feature'], [TD.pr[pi].length, 'plan']].filter(([n]) => n).map(([n, w]) => `${n} ${w}${n > 1 ? 's' : ''}`).join(', ') || 'Documentation and source coverage'}</em></span>${arrow}`, 'ev-l')}
      <p class="dr-note">Documentation snapshot, ${SNAP}.</p>`;
  },
  tev(id) {
    const p = TT.pById[id], pi = p.i, A = TD.a[pi];
    const doms = [...new Set(A.map(a => TT.tasks[a[0]].dom))].sort((a, b) => a - b);
    const F = TD.f[pi], top = F.map((x, i) => [x, i]).filter(([x]) => x[3] < 0);
    const srcs = [...new Set([...A.flatMap(a => a[7]), ...F.flatMap(x => x[4]), ...TD.i[pi].flatMap(x => x[3]), ...TD.l[pi].flatMap(x => x[2]), ...TD.r[pi].flatMap(x => x[2])])];
    const fit = TD.fit[pi];
    return `<p class="kick">${esc(p.n)} · Evidence</p>
      <h2 id="dr-h">What the sources say.</h2>
      <dl class="dr-facts"><div><dt>Evidence depth</dt><dd>${lab(p.lv)}</dd></div><div><dt>As of</dt><dd>${p.ver || SNAP}</dd></div><div><dt>Sources</dt><dd>${srcs.length}</dd></div></dl>
      <h3 class="dr-h3">Assessed for ${A.length} of ${TT.tasks.length} tasks</h3>
      ${A.length ? `${covLegend()}<div class="pt">${doms.map(di => `<p class="kick">${TD.doms[di][1]}</p>${A.filter(a => TT.tasks[a[0]].dom === di).map(a => pa(`claim:${id}~${TT.tasks[a[0]].id}`, `${cv(a[1])}<span>${TT.tasks[a[0]].n}</span><em>${COV_N[a[1]]}</em>`, 'pt-r')).join('')}`).join('')}</div>` : ''}
      <p class="dr-note">Coverage is unknown for the other ${TT.tasks.length - A.length} tasks.</p>
      ${fit[0] || fit[1].length ? `<h3 class="dr-h3">Use case fit</h3>${fit[0] ? `<p><b>Best fit:</b> ${esc(fit[0])}</p>` : ''}${fit[1].length ? `<ul class="fit">${fit[1].map(([v, t]) => `<li><i class="tag">${esc(v || 'note')}</i>${esc(t)}</li>`).join('')}</ul>` : ''}` : ''}
      ${TD.pr[pi].length ? `<h3 class="dr-h3">Plans</h3><ul class="pl">${TD.pr[pi].map(r => `<li><b>${esc(r[0])}</b><span>${planPrice(r)}${r[8] ? ' · trial' : ''}</span></li>`).join('')}</ul>` : ''}
      ${TD.gov[pi].length ? `<h3 class="dr-h3">Security and data, as documented</h3><ul class="pl">${TD.gov[pi].map(([k, v]) => `<li><b>${k}</b><span>${esc(v)}</span></li>`).join('')}</ul>` : ''}
      ${top.length ? `<h3 class="dr-h3">Named features</h3><ul class="fl">${top.map(([x, i]) => { const kids = F.filter(y => y[3] === i).length; return `<li><b>${esc(x[0])}${lab(W(x[2])) ? ` <i class="tag">${lab(W(x[2]))}</i>` : ''}</b>${x[1] ? `<span>${esc(x[1])}</span>` : ''}${kids ? `<em>${kids} part${kids > 1 ? 's' : ''}</em>` : ''}</li>`; }).join('')}</ul>` : ''}
      ${TD.advice[pi].length ? `<h3 class="dr-h3">Before adopting</h3><ul class="bl">${TD.advice[pi].map(x => `<li>${esc(x)}</li>`).join('')}</ul>` : ''}
      ${srcs.length ? `<details class="srcs"><summary>All ${srcs.length} sources</summary><ul>${srcs.map(srcLine).join('')}</ul></details>` : ''}
      <p class="dr-note">${num(TT.vendor)} of ${num(TT.nA)} assessments in the atlas are vendor-reported.</p>`;
  },
  claim(key) {
    const [id, tid] = key.split('~'), p = TT.pById[id], t = TT.tById[tid], a = covOf(p.i, t.i);
    const c = a ? a[1] : 4;
    return `<p class="kick">${esc(p.n)} · Assessment</p>
      <h2 id="dr-h">${t.n}</h2>
      <div class="dr-big cvb">${cv(c, ' lg')}<span><b class="cvn">${COV_N[c]}</b>${COV_D[c]}</span></div>
      ${a ? `${a[2] ? `<div class="dr-ex"><p class="kick">Scope</p><p>${esc(a[2])}</p></div>` : ''}
      <div class="dr-ex"><p class="kick">Researcher’s role</p><p>${esc(TD.hum[a[3]])}</p></div>
      <dl class="dr-facts"><div><dt>Evidence</dt><dd>${lab(W(a[5]))}</dd></div><div><dt>Uses AI</dt><dd>${a[4] === null ? 'Unknown' : a[4] ? 'Yes' : 'No'}</dd></div><div><dt>As of</dt><dd>${a[6]}</dd></div></dl>
      ${a[7].length ? `<h3 class="dr-h3">Sources</h3><ul class="sl">${a[7].map(srcLine).join('')}</ul>` : '<p class="dr-note">No citation available for this assessment.</p>'}` : ''}
      <div class="rrs">${pa(`tool:${id}`, `<span class="rr-k">Tool</span><span class="rr-t">${esc(p.n)}<em>${groupOf(p).n}</em></span>${arrow}`, 'rr')}${pa(`task:${tid}`, `<span class="rr-k">Task</span><span class="rr-t">${t.n}<em>${docN(t.i)} tools documented</em></span>${arrow}`, 'rr')}</div>`;
  },
  task(tid) {
    const t = TT.tById[tid]; if (!t) return '';
    const L = TT.byTask[t.i].filter(([, a]) => a[1] < 2), full = L.filter(([, a]) => a[1] === 0);
    const uses = []; WORKFLOWS.forEach(w => w.s.forEach(s => { if (s[1] === tid) uses.push([w, s[0]]); }));
    const pre = full.filter(([pi]) => TT.P[pi].st === 'active').slice(0, 4).map(([pi]) => TT.P[pi].id);
    return `<p class="kick">Tools atlas · Task</p>
      <h2 id="dr-h">${t.n}</h2>
      <p class="dr-lede">${esc(t.d)}</p>
      <div class="dr-big"><b>${L.length}</b><span>of ${N_TOOLS} tools are documented for it: ${full.length} in full, ${L.length - full.length} in part.</span></div>
      ${full.length ? `<h3 class="dr-h3">In full</h3><div class="tchips">${full.map(([pi]) => toolChip(TT.P[pi])).join('')}</div>` : ''}
      ${L.length > full.length ? `<details class="srcs"><summary>${L.length - full.length} in part</summary><div class="tchips">${L.filter(([, a]) => a[1] === 1).map(([pi]) => toolChip(TT.P[pi])).join('')}</div></details>` : ''}
      ${pre.length > 1 ? `<a class="btn btn-g" href="#compare/${pre.join(',')}">Compare ${pre.length} with full coverage</a>` : ''}
      ${uses.length ? `<h3 class="dr-h3">Where it comes up</h3><div class="rrs">${uses.map(([w, s]) => pa(`wf:${w.id}`, `<span class="rr-k">Step</span><span class="rr-t">${esc(s)}<em>${w.t}</em></span>${arrow}`, 'rr')).join('')}</div>` : ''}`;
  },
  tgall(k) {
    const g = gById(k);
    return `<p class="kick">${lensTag(LENSES[g.l])} · Tools atlas</p><h2 id="dr-h">${g.n}</h2>
      <label class="tb-q">${ICON_SEARCH}<input type="search" data-gq placeholder="Filter ${g.tools.length} tools" aria-label="Filter tools"></label>
      <div class="tchips tchips-l" data-gl>${g.tools.map(toolChip).join('')}</div>`;
  },
  tmethod() {
    const c = TD.cov;
    return `<p class="kick">${lensTag(LENSES[1])} · Tools atlas</p><h2 id="dr-h">How to read the atlas.</h2>
      <p class="dr-lede">Each tool is described from its own documentation: what it is good for, what it costs, what it needs and depends on, and what to watch for. Underneath, every claim is an assessment of one tool against one research task, with its sources.</p>
      <ul class="cvd">${[0, 1, 2, 3, 4].map(i => `<li>${cv(i)}<span><b>${COV_N[i]}</b>${COV_D[i]}</span></li>`).join('')}</ul>
      <dl class="dr-facts"><div><dt>Tools</dt><dd>${N_TOOLS}</dd></div><div><dt>Tasks</dt><dd>${TT.tasks.length}</dd></div><div><dt>Assessed pairs</dt><dd>${num(TT.nA)}</dd></div><div><dt>Not assessed</dt><dd>${num(c.unassessed)}</dd></div></dl>
      <ul class="bl"><li>Sources include vendor documentation, pricing, security and release pages, and search extracts as of ${SNAP}.</li><li>${num(TT.vendor)} of ${num(TT.nA)} assessments rely on vendor reporting. Use a trial with representative tasks to compare performance.</li><li>Unknown means the sources do not establish a price, control or capability. When the sources describe AI use, check the researcher’s role for what remains under human control.</li><li>The twelve groups organize 25 categories by research activity.</li></ul>`;
  },
});
/* filter inside the "all in this group" panel, in place */
document.addEventListener('input', e => {
  if (!e.target.matches('[data-gq]')) return;
  const v = e.target.value.trim().toLowerCase();
  e.target.closest('.dr-b').querySelectorAll('[data-gl] .tchip').forEach(c => { c.hidden = !!v && !c.textContent.toLowerCase().includes(v); });
});

/* ---------- search, routes ---------- */
const _buildIndex = buildIndex;
buildIndex = () => [
  ..._buildIndex(),
  ...TGROUPS.map(g => ({ type: 'Tool group', label: g.n, sub: `${g.tools.length} tools · ${LENSES[g.l].n}`, go: `#tools/${g.k}`, hay: g.line + ' ' + g.cats.join(' ') })),
  ...TT.P.map(p => ({ type: 'Tool', label: p.n, sub: `${groupOf(p).n}${p.st !== 'active' ? ' · ' + lab(p.st) : ''}`, panel: `tool:${p.id}`, hay: `${p.d} ${p.cats.map(catName).join(' ')}` })),
  ...TT.tasks.map(t => ({ type: 'Tool task', label: t.n, sub: `${docN(t.i)} tools documented`, panel: `task:${t.id}`, hay: t.d })),
];
Object.assign(VIEWS, { tools: viewTools, compare: viewCompare });
Object.assign(WIRE, { compare: wireCompare, tools: root => {
  if (root.querySelector('[data-wall]')) wireToolsHome(root);
  if (!location.hash && document.body.dataset.route === 'tools') {
    const task = new URLSearchParams(location.search).get('task');
    if (Object.hasOwn(TT.tById, task)) openPanel(`task:${task}`, root, false);
  }
} });
