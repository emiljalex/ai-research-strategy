const ICON_GH = '<svg viewBox="0 0 16 16" width="18" height="18" aria-hidden="true"><path fill="currentColor" d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"/></svg>';
const ICON_DL = '<svg viewBox="0 0 20 20" width="17" height="17" aria-hidden="true"><path d="M10 3v9m0 0-3.5-3.5M10 12l3.5-3.5M4 15.5h12" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>';
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const SKM = Object.fromEntries(SK.map(s => [s.id, s]));
const WFM = Object.fromEntries(WF.map(w => [w.id, w]));
/* each skill domain takes the colour of the change it serves most */
const CLR_OF_DOM = { 1: 'y', 2: 'y', 3: 'b', 5: 'y', 6: 'y', 7: 'b', 9: 'b', 0: 'r', 4: 'r', 8: 'r' };
const DOM_SHORT = ['Strategy and framing', 'Collecting evidence', 'Making sense', 'Quantitative research', 'Enterprise systems', 'Design evaluation', 'AI products', 'Knowledge and integrity', 'Communication and influence', 'AI-native infrastructure'];
const ARROW = '<svg class="guide-arrow" viewBox="0 0 20 20" aria-hidden="true"><path d="M4 10h11M11 5.5 15.5 10 11 14.5" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>';
const EXT = '<svg class="guide-arrow ar-x" viewBox="0 0 20 20" aria-hidden="true"><path d="M7 13 14 6M8 6h6v6" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>';
const PANEL_IC = '<svg class="guide-arrow" viewBox="0 0 20 20" aria-hidden="true"><rect x="3" y="4" width="14" height="12" rx="2.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M11.5 4v12" stroke="currentColor" stroke-width="2"/></svg>';
const q = esc;
const xa = (url, label, cls = 'xl') => `<a class="${cls}" href="${esc(url)}"${url.startsWith('/') ? '' : ' target="_blank" rel="noopener"'}>${label}${url.startsWith('/') ? ARROW : EXT}</a>`;
const FOF = id => (TOPICS[id].f === 'ready' ? READY : FORCES[TOPICS[id].f]);
const topicHref = id => (TOPICS[id].f === 'ready' ? '/ready/' : `/${TOPICS[id].f}/${id}/`);
const posOf = id => { const F = FOF(id); return F.topics ? [F.topics.indexOf(id) + 1, F.topics.length] : [1, 1]; };
const MIN = {};
const minutes = id => MIN[id] || (MIN[id] = Math.max(3, Math.round([TOPICS[id].sig, ...TOPICS[id].support].map(b => (B[b.type] ? B[b.type](b) : '')).join(' ').replace(/<[^>]+>/g, ' ').split(/\s+/).filter(Boolean).length / 180) + 1));

/* ---------- figures ---------- */
function fig(key, cls = '') {
  if (key === 'anatomy') return anatomy(false);
  if (Object.hasOwn(SKM,key)) return skillArt(key,cls);
  const raw = FIG[key];
  return raw ? `<div class="figw ${cls}">${raw}</div>` : '';
}
/* Each skill uses one spatial assembly in every placement, including related
   skills. Gradients have instance-local IDs so two panels can coexist. */
