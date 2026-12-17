/* ============================================================
   PANELS (right drawer) and the INDEX (overlay)
   ============================================================ */
const PANEL = {
  collection(id){
    if(id==='workflows') return `<section class="collection"><p class="eyebrow">Put it to work</p><h2>7 workflows</h2>${WF.map(w=>workItem(w,true)).join('')}</section>`;
    return `<section class="collection"><p class="eyebrow">Put it to work</p><h2>11 featured perspectives</h2>${READING_ORDER.map(id=>readingItem(id,true)).join('')}${xa('/perspectives/','All perspectives on the site','btn')}</section>`;
  },
  skill(id) { return skillPanel(SKM[id]); },
  reader(id) { return formatSpec(SKM[id]); },
  preview(id) {
    const t = TOOLS[id];
    return `<div class="pn-tool"><div class="pt-logo">${logo(t)}</div><h2>${esc(t.n)}</h2><p class="pk-d">${esc(t.d)}</p>
      <div class="pk-act"><a class="btn" href="/tools/${esc(id)}/">Open in the tools atlas${ARROW}</a><a class="xl" href="${compareUrl(id)}">Compare with another tool${ARROW}</a>${t.web ? `<a class="xl" href="${esc(t.web)}" target="_blank" rel="noopener">Product website${EXT}</a>` : ''}</div>
      <p class="pk-note">The atlas records what the product documents about its capabilities, costs, requirements and dependencies, with sources. Claims made by vendors are marked as such.</p>
      ${appears('tool', id)}</div>`;
  },
  wf(id) {
    const w = WFM[id];
    return `<div class="pn-wf"><p class="pk-m"><span class="pk-s">Workflow · ${w.s.length} steps</span></p><h2>${esc(w.t)}</h2><p class="pk-d">${q(w.d)}</p>
      <ol class="pw">${w.s.map((s, i) => `<li><span class="wfs-n">${i + 1}</span><b>${esc(s.t)}</b><span class="wfs-ai"><small>AI can help with</small>${taskLink(s)}</span><span class="wfs-ck"><small>The person checks</small>${esc(s.check)}</span><span class="wfs-io"><small>In</small>${esc(s.input)}<small>Out</small>${esc(s.output)}</span><span class="wfs-h"><small>Hand-off</small>${esc(s.hand)}</span></li>`).join('')}</ol>
      <h3>Skills that carry it</h3><div class="pk-rel">${workflowTiles(id)}</div>
      ${appears('wf', id)}</div>`;
  },
  dim(i) {
    const d = DIMS[+i];
    return `<div class="pn-dim"><p class="pk-m"><span class="pk-s g${d.g}">${esc(DIM_GROUPS[d.g][0])}</span><span>Property ${+i + 1} of 13</span></p><h2>${esc(d.n)}</h2><p class="pk-d">${esc(d.line)}</p>
      <div class="pd-x"><h3>Without it</h3><p>${esc(d.miss)}</p></div>
      <div class="pd-r"><h3>What ready looks like</h3><p>${esc(d.ready)}</p></div>
      <div class="pd-s"><h3>Start here</h3><p>${esc(d.start)}</p></div>
      <h3>Skills that help</h3><div class="pk-rel">${d.sk.map(relatedTile).join('')}</div>
      <div class="pd-nav">${+i > 0 ? `<button type="button" class="xl" data-dim="${+i - 1}">← ${esc(DIMS[+i - 1].n)}</button>` : '<span></span>'}${+i < 12 ? `<button type="button" class="xl" data-dim="${+i + 1}">${esc(DIMS[+i + 1].n)} →</button>` : ''}</div>
      <p class="pk-note">${xa('/rdm/', 'More on research data management')}</p></div>`;
  },
  deep(key) {
    const [id, i] = key.split('.'), t = TOPICS[id], d = t.deep[+i], F = FOF(id);
    return `<div class="pn-deep c-${F.c}"><p class="pk-m"><span class="pk-s">${esc(d.k)}</span></p><h2>${esc(d.t)}</h2>
      <p class="pk-from">From <a href="${topicHref(id)}" data-close-nav>${q(t.q)}</a></p>
      ${B[d.b.type](d.b)}</div>`;
  }
};
function appears(kind, id) {
  const hits = Object.keys(TOPICS).filter(t => {
    const T = TOPICS[t];
    if (kind === 'skill') return T.skills.includes(id);
    if (kind === 'tool') return T.tools.some(g => g[2].includes(id));
    if (kind === 'wf') return T.deep.some(d => d.wf === id);
    return false;
  });
  if (!hits.length) return '';
  return `<h3>In this guide</h3><div class="pk-in">${hits.map(t => `<a href="${topicHref(t)}" class="c-${FOF(t).c}">${q(TOPICS[t].q)}</a>`).join('')}</div>`;
}
