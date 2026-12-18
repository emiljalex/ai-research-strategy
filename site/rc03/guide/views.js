/* ---------- reusable pieces ---------- */
function skillTile(id) {
  const s = SKM[id]; if (!s) return '';
  return `<button type="button" class="skt c-${CLR_OF_DOM[s.dom]}" data-skill="${id}">
    ${skillArt(id)}
    <span class="skt-b"><span class="skt-m"><span class="dot"></span>${esc(DOM_SHORT[s.dom])}</span>
    <b>${esc(s.n)}</b><em>${esc(s.d)}</em>
    <span class="skt-s ${isPackaged(s) ? 'is-p' : ''}">${isPackaged(s) ? ICON_DL+' Available · v'+PACKAGE[s.id].version : 'Skill specification'}</span></span>
  </button>`;
}
function skillChip(id) {
  const s = SKM[id]; if (!s) return '';
  return `<button type="button" class="skc c-${CLR_OF_DOM[s.dom]}" data-skill="${id}"><span class="dot"></span>${esc(s.n)}</button>`;
}
function logo(t, small = false) {
  if (t.w && !small) return `<span class="lg lg-w${t.wd ? ' dk' : ''}"><img src="${t.w}" alt="${esc(t.n)}" style="--s:${Math.max(.5, Math.min(1, 1.75 / Math.sqrt(t.ar || 4))).toFixed(2)}"></span>`;
  if (t.ic) return `<span class="lg lg-i"><img class="${t.idk ? 'dk' : ''}" src="${t.ic}" alt=""><span>${esc(t.n)}</span></span>`;
  if (t.w) return `<span class="lg lg-w${t.wd ? ' dk' : ''}"><img src="${t.w}" alt="${esc(t.n)}" style="--s:.8"></span>`;
  return `<span class="lg lg-i"><span class="mono">${esc(t.n[0])}</span><span>${esc(t.n)}</span></span>`;
}
function toolTile(id) {
  const t = TOOLS[id]; if (!t) return '';
  return `<button type="button" class="tl" data-tool="${id}" aria-label="${esc(t.n)}">${logo(t)}</button>`;
}
function entrance(id) {
  const t=TOPICS[id],F=FOF(id);
  return `<a class="qe c-${F.c}" href="${topicHref(id)}"><span class="qe-q">${q(t.q)}</span><span class="qe-m">${minutes(id)} min read</span><span class="qe-go" aria-hidden="true">${ARROW}</span></a>`;
}
function crumbs(parts) {
  return `<nav class="crumbs" aria-label="You are here">${parts.map((p, i) => i < parts.length - 1 ? `<a href="${p[1]}">${esc(p[0])}</a><span aria-hidden="true">/</span>` : `<span aria-current="page">${esc(p[0])}</span>`).join('')}</nav>`;
}
const glyph = (k, light) => `<span class="glyph" aria-hidden="true">${navGlyph(k, light)}</span>`;

/* ---------- the record anatomy (readiness) ---------- */
function anatomy(big, cls = '') {
  const tag = (d, i) => `<button type="button" class="an-t g${d.g}" style="--i:${i}" data-dim="${i}" aria-haspopup="dialog"><i></i>${esc(d.s)}</button>`;
  const L = [6, 7, 8, 9], Rr = [0, 1, 2, 10], Bt = [3, 4, 5, 11, 12];
  return `<div class="anatomy ${big ? 'an-big' : ''} ${cls}" aria-label="A research finding at the centre, with the thirteen kinds of context it needs attached around it one by one.">
    <div class="an-col an-l">${L.map(i => tag(DIMS[i], i)).join('')}</div>
    <div class="an-card"><span class="an-k">A finding</span><p>“Setup stalls when admins lack the required permissions.”</p><span class="an-meter"><i></i></span><span class="an-cap">Context attached</span></div>
    <div class="an-col an-r">${Rr.map(i => tag(DIMS[i], i)).join('')}</div>
    <div class="an-row">${Bt.map(i => tag(DIMS[i], i)).join('')}</div>
  </div>`;
}

const B = {};
B.lede = b => `<section class="blk guide-intro"><h2 class="rv">${esc(b.h || '')}</h2><p class="rv" style="--i:1">${esc(b.text)}</p></section>`;
B.pull = b => `<section class="blk pull rv"><p>${esc(b.text)}</p></section>`;
B.matrix = b => `<section class="blk matrix"><div class="blk-h"><h2 class="rv">${esc(b.h || '')}</h2>${b.intro ? `<p class="rv">${esc(b.intro)}</p>` : ''}</div>
  <div class="mx" role="table">
    <div class="mx-r mx-h" role="row"><span role="columnheader">Step</span>${b.cols.map((c, i) => `<span role="columnheader" class="mx-c${i}">${esc(c)}</span>`).join('')}</div>
    ${b.rows.map(([t, c, n], i) => `<div class="mx-r rv" role="row" style="--i:${i % 5}"><span class="mx-t" role="cell"><b>${esc(t)}</b><em>${esc(n)}</em></span>${b.cols.map((_, j) => `<span role="cell" class="mx-cell ${j === c ? 'on mx-c' + j : ''}">${j === c ? `<i></i><small>${esc(b.cols[j])}</small>` : ''}</span>`).join('')}</div>`).join('')}
  </div></section>`;
B.tests = b => `<section class="blk tests"><h2 class="rv">${esc(b.h || '')}</h2><ol>${b.items.map(([h, p], i) => `<li class="rv" style="--i:${i}"><span class="tn">${i + 1}</span><b>${esc(h)}</b><p>${esc(p)}</p></li>`).join('')}</ol></section>`;
B.pitfalls = b => `<section class="blk pitfalls"><h2 class="rv">${esc(b.h || '')}</h2><ul>${b.items.map(([h, p], i) => `<li class="rv" style="--i:${i % 3}"><span class="pf" aria-hidden="true"></span><b>${esc(h)}</b><p>${esc(p)}</p></li>`).join('')}</ul></section>`;
B.pair = b => `<section class="blk pair"><h2 class="rv">${esc(b.h || '')}</h2><dl>${b.items.map(([h, p], i) => `<div class="rv" style="--i:${i % 3}"><dt>${esc(h)}</dt><dd>${esc(p)}</dd></div>`).join('')}</dl></section>`;
B.checklist = b => `<section class="blk checklist"><h2 class="rv">${esc(b.h || '')}</h2><ol>${b.items.map((t, i) => `<li class="rv" style="--i:${i}"><span class="ck" aria-hidden="true"></span><span>${q(t)}</span></li>`).join('')}</ol></section>`;
B.workflow = b => { const w = WFM[b.id]; return `<section class="blk wfblk"><div class="blk-h"><h2 class="rv">${esc(b.h || '')}</h2><p class="rv">${esc(b.intro)} <span class="wf-q">${q(w.d)}</span></p></div>
  <ol class="wfs">${w.s.map((s, i) => `<li class="rv" style="--i:${i}"><span class="wfs-n">${i + 1}</span><b>${esc(s.t)}</b><span class="wfs-ai"><small>AI can help with</small>${taskLink(s)}</span><span class="wfs-ck"><small>The person checks</small>${esc(s.check)}</span><span class="wfs-io"><small>In</small>${esc(s.input)}<small>Out</small>${esc(s.output)}</span><span class="wfs-h"><small>Hand-off</small>${esc(s.hand)}</span></li>`).join('')}</ol></section>`; };
B.scale = b => `<section class="blk scale"><h2 class="rv">${esc(b.h || '')}</h2><div class="sc-grid rv">
  <div class="sc-col sc-more"><h3>Scales easily with AI</h3><div class="sc-bars">${b.more.map((t, i) => `<div class="sc-b" style="--h:${62 + i * 9}%;--i:${i}"><i></i><span>${esc(t)}</span></div>`).join('')}</div></div>
  <div class="sc-col sc-better"><h3>Does not scale by itself</h3><div class="sc-bars">${b.better.map((t, i) => `<div class="sc-b" style="--h:${18 + (i % 2) * 4}%;--i:${i}"><i></i><span>${esc(t)}</span></div>`).join('')}</div></div>
  </div><p class="sc-note rv">AI can increase how much a study produces. What the study can support still depends on who took part and what the team learned from them.</p></section>`;
B.sources = b => `<section class="blk sources"><h2 class="rv">${esc(b.h || '')}</h2><div class="src-grid">${b.items.map((s, i) => `<article class="src rv" style="--i:${i}"><h3>${esc(s.n)}</h3><dl><dt>Good for</dt><dd>${esc(s.good)}</dd><dt>Misleads when used for</dt><dd>${esc(s.bad)}</dd><dt>How to check</dt><dd>${esc(s.check)}</dd></dl></article>`).join('')}</div></section>`;
B.chain = b => `<section class="blk chain"><div class="blk-h"><h2 class="rv">${esc(b.h || '')}</h2><p class="rv">${esc(b.intro)}</p></div><ol class="ch rv">${b.nodes.map(([n, s], i) => `<li class="${b.breaks.includes(i) ? 'brk' : ''}" style="--i:${i}"><b>${esc(n)}</b><span>${esc(s)}</span></li>`).join('')}</ol><p class="ch-note rv"><span class="ch-k"></span>Where research most often finds the break: the system’s interpretation of the request, and what cannot be undone.</p></section>`;
B.study = b => `<section class="blk study"><h2 class="rv">${esc(b.h || '')}</h2>${b.intro ? `<p class="blk-p rv">${esc(b.intro)}</p>` : ''}<ol>${b.items.map(([h, p, sk], i) => `<li class="rv" style="--i:${i}"><span class="tn">${String(i + 1).padStart(2, '0')}</span><b>${esc(h)}</b><p>${esc(p)}</p>${skillChip(sk)}</li>`).join('')}</ol></section>`;
B.adapt = b => `<section class="blk adapt"><h2 class="rv">${esc(b.h || '')}</h2><ul>${b.items.map(([a, z], i) => `<li class="rv" style="--i:${i}"><span class="ad-a">${esc(a)}</span><span class="ad-ar" aria-hidden="true">${ARROW}</span><span class="ad-z">${esc(z)}</span></li>`).join('')}</ul></section>`;
B.symptoms = b => `<section class="blk symptoms"><div class="blk-h"><h2 class="rv">${esc(b.h || '')}</h2><p class="rv">${esc(b.intro)}</p></div><div class="sy-grid">${b.items.map(([t, d], i) => `<button type="button" class="sy rv" style="--i:${i % 4}" data-dim="${d}"><span class="sy-b">${esc(t)}</span><span class="sy-w"><small>Usually starts with</small>${esc(DIMS[d].n)}${ARROW}</span></button>`).join('')}</div></section>`;
B.dims = b => `<section class="blk dims"><div class="blk-h"><h2 class="rv">${esc(b.h || '')}</h2><p class="rv">${esc(b.intro)}</p></div><div class="dm-grid">${DIM_GROUPS.map(([g, gs], gi) => `<div class="dm-g g${gi}"><h3 class="rv"><b>${esc(g)}</b><span>${esc(gs)}</span></h3>${DIMS.map((d, i) => d.g === gi ? `<button type="button" class="dm rv" style="--i:${i % 4}" data-dim="${i}"><span class="dm-n">${String(i + 1).padStart(2, '0')}</span><b>${esc(d.n)}</b><em>${esc(d.line)}</em><span class="dm-go">${ARROW}</span></button>` : '').join('')}</div>`).join('')}</div></section>`;
/* Data readiness grid. Columns always follow the published property order,
   including the properties outside a given task's minimum requirements. */
function readout(row,di){
  const d=DIMS[di], [task,needs]=LADDER[row], necessary=needs.includes(di);
  return `<p class="property-meta"><span class="g${d.g}"></span>${DIM_GROUPS[d.g][0]} · ${labelNumber(di)} of ${DIMS.length}</p>
    <h3>${esc(d.n)}</h3><p class="property-note">${esc(d.line)}</p>
    <p class="property-status"><b>${necessary?'Required for task':'Optional for task'} ${row+1}</b><span>${esc(task)}</span></p>`;
}
B.ladder = b => `<section class="blk ladder" aria-labelledby="ladder-h">
  <div class="blk-h"><h2 id="ladder-h" class="rv">Ready enough <strong>for what?</strong></h2>
  <p class="rv">${esc(b.intro)}</p></div>
  <div class="readiness-map">
    <div class="ld">
      <div class="ld-r ld-h" aria-hidden="true">
       <span>Research task</span><span class="ld-dots">
       ${DIM_GROUPS.map(([g],gi)=>`<span class="ld-g g${gi}">${esc(g)}</span>`).join('')}</span><span>Needs</span>
      </div>
      ${LADDER.map(([task,need],i)=>`<div class="ld-r ld-job rv" style="--i:${i}" data-task="${i}">
        <span class="ld-t"><span class="ld-n">${i+1}</span>${esc(task)}</span>
        <div class="ld-dots" role="group" aria-label="${esc(task)}">
          ${DIM_GROUPS.map(([name],gi)=>`<div class="ld-gg">
            ${DIMS.map((d,di)=>{
              if(d.g!==gi)return '';
              const required=need.includes(di),chosen=i===0&&di===2;
              return `<button type="button" class="property-cell g${gi} ${required?'required':''} ${chosen?'cur':''}" data-dim="${di}" data-row="${i}"
               aria-label="Task ${i+1}. ${esc(task)}. ${esc(name)}. ${esc(d.n)}. ${required?'Required':'Optional'}."
               aria-controls="property-preview" aria-pressed="${chosen}" tabindex="${chosen?0:-1}" style="--j:${di}"><i class="${required?'on ':''}g${gi}" aria-hidden="true"></i></button>`;
            }).join('')}</div>`).join('')}
        </div>
        <span class="ld-c">${need.length}<small>of 13</small></span>
      </div>`).join('')}
      <div class="ld-key"><span><i></i>Required</span><span><i></i>Optional</span>
        <span class="mouse-help">Hover to preview. Select a square for details.</span>
        <span class="tap-help">Tap a square to preview.</span>
      </div>
    </div>
    <aside class="property-card">
      <div id="property-preview" aria-live="polite" aria-atomic="true">${readout(0,2)}</div>
      <button class="property-link xl" type="button" data-dim="2" aria-haspopup="dialog">View property ${ARROW}</button>
    </aside>
  </div></section>`;
function setupLadder(root){
  const map=$('.readiness-map',root);if(!map)return;
  const buttons=$$('.property-cell',map),link=$('.property-link',map),preview=$('#property-preview',map);
  let selected=$('.property-cell.cur',map),pointer='';
  link.setAttribute('aria-label','View property, '+DIMS[2].n);
  // On a narrow screen the readout precedes the buttons. Reserve the
  // longest description at this width so a tap can't move the next row.
  let measured=0;
  function sizePreview(){
    if(!map.isConnected)return;
    const width=preview.getBoundingClientRect().width;
    if(width===measured)return;
    measured=width;
    if(innerWidth>760){preview.style.minHeight='';return}
    const sample=document.createElement('div');
    sample.setAttribute('aria-hidden','true');
    sample.style.cssText='position:absolute;top:0;left:0;visibility:hidden;pointer-events:none;display:grid;width:'+width+'px';
    sample.innerHTML=DIMS.map((_,i)=>'<div style="grid-area:1/1">'+readout(0,i)+'</div>').join('');
    preview.after(sample);
    preview.style.minHeight=Math.ceil(sample.getBoundingClientRect().height)+'px';
    sample.remove();
  }
  // Updating a child changes the map's height. Defer writes until after
  // observer delivery so narrowing the window cannot cause a resize loop.
  if(window.ResizeObserver)new ResizeObserver(()=>requestAnimationFrame(sizePreview)).observe(map);
  document.fonts.ready.then(()=>{measured=0;sizePreview()});
  function pick(cell){
    if(!cell||cell===selected)return;
    selected.classList.remove('cur');selected.setAttribute('aria-pressed','false');selected.tabIndex=-1;
    selected=cell;
    cell.classList.add('cur');cell.setAttribute('aria-pressed','true');cell.tabIndex=0;
    const di=Number(cell.dataset.dim);
    preview.innerHTML=readout(+cell.dataset.row,di);
    link.dataset.dim=di;
    link.setAttribute('aria-label','View property, '+DIMS[di].n);
  }
  for(const cell of buttons){
    cell.addEventListener('mouseenter',()=>pick(cell));
    cell.addEventListener('focus',()=>pick(cell));
    cell.addEventListener('pointerdown',e=>{pointer=e.pointerType;pick(cell)});
    cell.addEventListener('click',e=>{
      pick(cell);
      if(e.detail && (e.pointerType==='touch'||pointer==='touch')){
        e.stopPropagation();
        const card=$('.property-card',map);
        const r=card.getBoundingClientRect();
        if(r.bottom>innerHeight-8 || r.top<0)card.scrollIntoView({block:'nearest',behavior:reduce.matches?'auto':'smooth'});
      }
      pointer='';
    });
    cell.addEventListener('keydown',e=>{
      let i=+cell.dataset.row,j=+cell.dataset.dim;
      switch(e.key){
        case 'ArrowRight':j++;break;
        case 'ArrowLeft':j--;break;
        case 'ArrowDown':i++;break;
        case 'ArrowUp':i--;break;
        case 'Home':j=0;break;
        case 'End':j=DIMS.length-1;break;
        default:return;
      }
      e.preventDefault();
      if(i>=0&&i<LADDER.length&&j>=0&&j<DIMS.length)buttons[i*DIMS.length+j].focus();
    });
  }
}

B.rdmModel = b => `<section class="blk rdmm"><div class="blk-h"><h2 class="rv">${esc(b.h || '')}</h2><p class="rv">${esc(b.intro)}</p></div>${fig('rdmModel', 'wide rv')}
  <ol class="rm-l">${RDM.model.map((m, i) => `<li class="rv" style="--i:${i}"><span class="rm-n">${i + 1}</span><b>${esc(m.n)}</b><em>${esc(m.q)}</em><span>${m.recs.map(esc).join(' · ')}</span></li>`).join('')}</ol>
  <p class="rm-loop rv">Decisions, outcomes and new questions return to Direction. ${xa('/rdm/', 'Research data management on the site')}</p></section>`;
B.rules = b => `<section class="blk rules"><h2 class="rv">${esc(b.h || '')}</h2><div class="ru-grid">${RDM.rules.map(([h, p], i) => `<div class="ru rv" style="--i:${i % 3}"><b>${esc(h)}</b><p>${esc(p)}</p></div>`).join('')}</div></section>`;
B.stages = b => `<section class="blk stages"><div class="blk-h"><h2 class="rv">${esc(b.h || '')}</h2><p class="rv">${esc(b.intro)}</p></div>${fig('rdmBuild', 'wide rv')}
  <ol class="sg">${RDM.stages.map((s, i) => `<li class="rv" style="--i:${i};--k:${i}"><span class="sg-n">Stage ${i + 1}</span><b>${esc(s.n)}</b><p>${esc(s.adds)}</p>${s.next ? `<span class="sg-next"><small>Move on when</small>${esc(s.next)}</span>` : ''}</li>`).join('')}</ol>
  <p class="rv">${xa('/rdm/build/', 'The full path from workbook to system')}</p></section>`;
B.methods = b => `<section class="blk methods"><div class="blk-h"><h2 class="rv">${esc(b.h || '')}</h2><p class="rv">${esc(b.intro)}</p></div><ol class="method-list">${RDM.methods.map((m, i) => `<li class="rv" style="--i:${i % 4}"><span class="me-n">${i + 1}</span><b>${esc(m.n)}</b><p>${esc(m.l)}</p><span class="me-ck"><small>Check</small>${esc(m.check)}</span><span class="me-sk">${m.sk.map(skillChip).join('')}</span></li>`).join('')}</ol><p class="rv">${xa('/rdm/methods/', 'Every method with its inputs, steps and outputs')}</p></section>`;
B.kit = b => `<section class="blk kitb"><h2 class="rv">${esc(b.h || '')}</h2><div class="kb-grid">
  ${[['/rdm/kit/', 'The starter kit', 'A workbook and templates for nine linked datasets, ready to copy for your own research.', 'rdmKit'], ['/rdm/example/', 'A worked example', 'Prioritize research questions, trace their evidence and see contradictions in a linked, synthetic workbook.', 'rdmHero'], ['/rdm/methods/', 'Methods and skills', 'Eight methods for structuring, assessing, connecting and maintaining research data.', 'rdmMethods']].map(([u, t, d, f2], i) => `<a class="kb rv" style="--i:${i}" href="${u}">${fig(f2)}<b>${esc(t)}</b><em>${esc(d)}</em><span class="rc-go">Open on the site${ARROW}</span></a>`).join('')}
  </div></section>`;
B.retrieval = b => `<section class="blk retrieval"><h2 class="rv">${esc(b.h || '')}</h2>
  <p class="rt-ask rv"><small>The question</small><span>${q('What do we know about why administrators abandon setup?')}</span></p>
  <div class="rt-grid">
    <div class="rt rv" style="--i:0"><h3><span>1</span>A shared folder</h3><p class="rt-d">Returns files whose names match.</p><ul class="rt-files"><li>Onboarding study, final v2.pptx</li><li>Admin interviews, notes.docx</li><li>Setup survey export.csv</li><li>Onboarding study, final v3.pptx</li></ul><p class="rt-v">You still have to read everything, and decide which version is right.</p></div>
    <div class="rt rv" style="--i:1"><h3><span>2</span>A repository</h3><p class="rt-d">Returns tagged highlights.</p><ul class="rt-hl"><li>“I gave up when it asked for permissions I didn’t have.”<small>setup · admin</small></li><li>“We needed IT to finish it for us.”<small>setup</small></li><li>“The wizard was fine until the last step.”<small>setup · wizard</small></li></ul><p class="rt-v">Better. But no scope, no sense of how strong the pattern is, no contradictions.</p></div>
    <div class="rt rt-k rv" style="--i:2"><h3><span>3</span>A knowledge system</h3><p class="rt-d">Returns a finding, with what it rests on.</p>
      <div class="rt-ans"><b>Setup stalls when admins lack the required permissions.</b>
      <dl><dt>Scope</dt><dd>Administrators in mid-size accounts, two studies</dd><dt>Sources</dt><dd>Linked passages in both studies</dd><dt>Challenged by</dt><dd>One study where setup was delegated to IT</dd><dt>Access</dt><dd>Research and product teams</dd><dt>Status</dt><dd>Current, next review in spring</dd></dl></div>
      <p class="rt-v">An answer someone can check, and act on.</p></div>
  </div></section>`;
B.drift = b => `<section class="blk drift"><h2 class="rv">${esc(b.h || '')}</h2><ol class="dr-l">${b.steps.map(([s, t], i) => `<li class="rv" style="--i:${i}"><span class="dr-s">${esc(s)}</span><span class="dr-t" style="--w:${100 - i * 18}%">${esc(t)}</span>${b.notes[i] ? `<span class="dr-lost">${esc(b.notes[i])}</span>` : ''}</li>`).join('')}</ol><p class="dr-n rv">Each step is a reasonable compression. Together they turn an observation about three administrators into a product decision about every user.</p></section>`;
B.record = b => `<section class="blk record"><h2 class="rv">${esc(b.h || '')}</h2><ol class="rcd">${b.items.map(([s, k], i) => `<li class="rv" style="--i:${i}"><b>${esc(s)}</b><span>${esc(k)}</span></li>`).join('')}</ol></section>`;
B.window = b => `<section class="blk window"><h2 class="rv">${esc(b.h || '')}</h2>
  <div class="dw rv"><div class="dw-zones"><span>Options open</span><span>The choice narrows</span><span>Committed</span></div>
  <div class="dw-track"><i class="dw-gate"></i><i class="pk p1"></i><i class="pk p2"></i><i class="pk p3"></i></div>
  <div class="dw-lab"><span style="--x:12%"><b>Shapes the options</b>Evidence that arrives early changes which options exist.</span><span style="--x:48%"><b>Changes the choice</b>Evidence that arrives in time selects between them.</span><span style="--x:84%"><b>Explains it afterwards</b>Evidence that arrives late can only justify, or be set aside.</span></div></div></section>`;
B.contract = b => `<section class="blk contract"><h2 class="rv">${esc(b.h || '')}</h2><div class="ct-grid">${b.items.map(([h, p], i) => `<div class="ct rv" style="--i:${i}"><span class="ct-i ct-${i}" aria-hidden="true"></span><b>${esc(h)}</b><p>${esc(p)}</p></div>`).join('')}</div></section>`;
B.support = b => { const bets = [['A new customer segment', [3, 'Three studies, current'], 'ok'], ['A change to pricing', [2, 'Two sources, one external'], 'ok'], ['An AI assistant in the product', [1, 'One survey, two years old'], 'thin'], ['A platform rebuild', [0, 'Assumed, never tested'], 'none']];
  return `<section class="blk support"><h2 class="rv">${esc(b.h || '')}</h2><div class="sp rv">${bets.map(([n, [c, l], st], i) => `<div class="sp-c sp-${st}" style="--i:${i}"><span class="sp-bet"><small>Bet</small>${esc(n)}</span><span class="sp-col"></span><span class="sp-ev">${Array.from({ length: Math.max(c, 1) }, () => `<i class="${c ? '' : 'ghost'}"></i>`).join('')}</span><span class="sp-l">${esc(l)}</span></div>`).join('')}</div><p class="sp-n rv">Written in a strategy document, all four bets sound equally certain. Mapped to their evidence, two of them are carrying far more weight than they can bear.</p></section>`; };
B.influence = b => `<section class="blk influence"><h2 class="rv">${esc(b.h || '')}</h2><ol class="if rv">${[['Recommended', 'What research proposed'], ['Decided', 'What the owner chose'], ['Done', 'What actually happened'], ['Outcome', 'What changed as a result']].map(([n, s], i) => `<li style="--i:${i}"><b>${n}</b><span>${s}</span></li>`).join('')}</ol><p class="if-n rv">Proposed is not approved. Approved is not done. Done is not the outcome. Each is its own record.</p></section>`;


/* readiness: the four groups, each with its symptoms and the properties behind them */
B.groups = b => `<section class="blk groups"><div class="blk-h"><h2 class="rv">${esc(b.h)}</h2><p class="rv">Choose a symptom you recognize or open a property to see what can go wrong and how to address it.</p></div>
  <div class="gp-grid">${DIM_GROUPS.map(([n, s], gi) => `<div class="gp g${gi} rv" style="--i:${gi}">
    <div class="ready-head"><span class="ready-number">${gi + 1}</span><b>${esc(n)}</b><span>${esc(s)}</span></div>
    <div class="gp-sy"><small>You may have seen</small>${GROUP_SYMPTOMS[gi].map(([t, d]) => `<button type="button" class="gp-s" data-dim="${d}">“${esc(t)}”</button>`).join('')}</div>
    <div class="ready-practice"><small>What it takes</small>${DIMS.map((d, i) => d.g === gi ? `<button type="button" class="gp-d" data-dim="${i}"><span>${esc(d.n)}</span>${ARROW}</button>` : '').join('')}</div>
  </div>`).join('')}</div></section>`;
B.start = b => `<section class="blk start"><h2 class="rv">${esc(b.h)}</h2><ol class="sx">${READY_START.map(([g, t, sk], i) => `<li class="g${g} rv" style="--i:${i}"><span class="sx-n">${i + 1}</span><span class="sx-g">${esc(DIM_GROUPS[g][0])}</span><p>${esc(t)}</p>${skillChip(sk)}</li>`).join('')}</ol></section>`;

/* ============================================================
   HOME
   ============================================================ */
/* Home and the working library */
const FEATURED_SKILLS = ['R001','R046','R010','R016','R059','R072','R047','R065'];
const READING_ORDER = ['thursday-decision','interview-measures','process-provenance','brief-changes','decision-in-summary','software-acts','map-handoff','connected-evidence','label-correction','before-budget','unsupported-rollout'];
function forceCard(k) {
  const F = FORCES[k];
  return `<article class="fc c-${F.c}">
    <div class="fc-top">
      <h3><a href="/${k}/">${F.n}</a></h3>
      <p class="fc-gain">${esc(F.home)}</p>
    </div>
    <div class="fc-base">
      <p class="fc-catch"><small>The catch</small>${esc(F.catch)}</p>
      <a class="fc-go" href="/${k}/">More on ${F.n.toLowerCase()} ${ARROW}</a>
    </div>
  </article>`;
}

function skillSample(id) {
  const s=SKM[id];
  return `<button type="button" class="sample" data-skill="${id}" aria-haspopup="dialog">${skillArt(id)}<span>${esc(s.n)}</span></button>`;
}
function toolReel() {
  return `<div class="reel">
    <div class="marquee" aria-label="Selected tools in the atlas">
      ${[0,1,2].map(r=>{
        const ids=Object.keys(TOOLS).filter((_,i)=>i%3===r);
        const row=ids.map(toolTile).join('');
        return `<div class="mq-row ${r===1?'rev':''}"><div class="mq-in"><div class="mq-set">${row}</div><div class="mq-set clone" aria-hidden="true">${row.replace(/data-tool=/g,'tabindex="-1" data-tool=')}</div></div></div>`;
      }).join('')}
    </div>
    <button class="reel-control" type="button" data-pause aria-label="Pause scrolling tools"><svg viewBox="0 0 16 16" width="14" height="14" fill="currentColor" aria-hidden="true"><path d="M3 2h3v12H3zm7 0h3v12h-3z"/></svg></button>
  </div>`;
}
function workItem(w,full=false) {
  return `<button type="button" class="list-item" data-wf="${w.id}" aria-haspopup="dialog">
    <span><b>${esc(w.t)}</b>${full?`<span class="list-desc">${q(w.d)}</span>`:''}</span><small>${w.s.length} steps</small>${ARROW}</button>`;
}
function readingItem(id,full=false){
  const r=READING[id];
  return `<a class="list-item" href="${esc(r.url)}"><span><b>${esc(r.t)}</b>${full?`<span class="list-desc">${esc(r.d)}</span>`:''}</span><small>${esc(r.k)}</small>${ARROW}</a>`;
}
function kit(){
  return `<section class="kit" aria-labelledby="kit-title">
    <header class="guide-heading kit-h">
      <p class="eyebrow">Put it to work</p>
      <h2 id="kit-title">Behind every question, <strong>something you can use.</strong></h2>
    </header>
    <div class="kit-sk">
      <div class="kit-txt">
        <h3><span class="kit-n">76</span>Research skills</h3>
        <p>Each skill gives an AI assistant a research method to follow. It spells out what to provide, what to expect back and which judgments stay with you.</p>
        <p>All 76 skills have a written specification. You can download 36 of them for Claude, ChatGPT and Codex.</p>
        <div class="kit-links">${libraryLink()}${repoButton()}</div>
      </div>
      <div class="kit-grid">${FEATURED_SKILLS.map(skillSample).join('')}</div>
    </div>
    <div class="kit-tl">
      <div class="kit-txt">
        <h3><span class="kit-n">245</span>Tools, by the job they do</h3>
        <p>Find tools for a research task and compare what they do, what they cost and what they need from you.</p>
        <div class="kit-links">${xa('/tools/','Open the tools atlas','btn')}${xa('/tools/compare/','Compare two tools')}</div>
      </div>
      ${toolReel()}
    </div>
    <div class="kit-lists">
      <section class="kit-wf">
        <h3><span class="kit-n">7</span>Workflows</h3>
        <p>Follow a research task step by step, with a check for the researcher at each handoff.</p>
        <div class="quick-list">${[WF[0], WF[1], WF[2]].map(w=>workItem(w)).join('')}</div>
        <button type="button" class="xl" data-collection="workflows" aria-haspopup="dialog">Browse all 7 workflows ${ARROW}</button>
      </section>
      <section class="kit-rd">
        <h3><span class="kit-n">11</span>Perspectives</h3>
        <p>Explore one question in depth through an investigation, a method note or a worksheet.</p>
        <div class="quick-list">${READING_ORDER.slice(0,3).map(id=>readingItem(id)).join('')}</div>
        <button type="button" class="xl" data-collection="perspectives" aria-haspopup="dialog">Browse 11 featured perspectives ${ARROW}</button>
      </section>
    </div>
  </section>`;
}
function captionWithEmphasis(k){
  const phrase={speed:'getting shorter',scale:'unprecedented volumes of information',reach:'shape what an organization builds'}[k];
  const line=esc(CAPTIONS[k]);
  return line.replace(phrase, '<strong>'+phrase+'</strong>');
}

function home() {
  const row = FORCE_ORDER.map((k,i) => `<a class="qf-i c-${FORCES[k].c}" href="/${k}/">
       <span class="rs-stage" aria-hidden="true">${plate(k,true)}</span>
       <span class="qf-description rv" style="--i:${i+3}"><span class="qf-label">${esc(FORCES[k].n)}</span>
       <span class="qf-caption">${captionWithEmphasis(k)}</span></span>
    </a>`).join('');
  return `
  <div class="home-opening">
    <section class="q-hero" aria-labelledby="home-heading">
      <div class="q-top"><p class="eyebrow rv">An independent field guide into product research in the age of AI</p>
        <button type="button" class="q-motion" aria-label="Pause animations" title="Pause animations" hidden>
          <svg viewBox="0 0 20 20" fill="currentColor" aria-hidden="true"><path class="q-pause" d="M5 3.5h3.5v13H5zm6.5 0H15v13h-3.5z"/><path class="q-play" d="M5 2.5l12 7.5-12 7.5z"/></svg>
        </button></div>
      <h1 id="home-heading" class="rv" style="--i:1">How is <strong class="q-ai">AI</strong> <strong>changing research?</strong></h1>
      <p class="q-p rv" style="--i:2">Research teams are gaining <span class="trio"><a class="hw c-y" href="/speed/">speed</a>, <a class="hw c-b" href="/scale/">scale</a> and <a class="hw c-r" href="/reach/">reach</a></span>.</p>
      <nav class="qf-row" aria-label="Explore the guide">${row}</nav>
      <section class="rs-foundation rv" aria-label="Your research data" style="--i:6">
         <div class="rs-join" aria-hidden="true"><b></b><b></b><b></b></div>
         <a class="rs-band" href="/ready/">
           ${rsSlips()}
           <div><h2>Is your research data ready for AI?</h2><p>${esc(CAPTIONS.ready)}</p></div>
           <span class="rs-button">Start here</span>
         </a>
      </section>
    </section>
    <section class="forces hc-forces" aria-labelledby="changes">
      <div class="guide-heading"><p class="eyebrow">What is changing</p><h2 id="changes">Understanding <strong>each change</strong></h2></div>
      <div class="fc-grid">${FORCE_ORDER.map(forceCard).join('')}</div>
    </section>
  </div>
  <section class="found" aria-labelledby="data-heading">
    <div class="fd">
      <div class="fd-t">
        <p class="kick">Underneath all three</p>
        <h2 class="fd-q" id="data-heading"><a href="/ready/">Is your <strong>research data</strong> ready for AI?</a></h2>
        <p class="fd-d">A finding can guide a new decision only if people can trace it to its sources, understand its limits and know when they can reuse it. Check your records in four areas.</p>
        <div class="fd-g">${DIM_GROUPS.map(([n],i)=>`<span class="g${i}"><i></i>${esc(n)}</span>`).join('')}</div>
        <a class="fd-go btn" href="/ready/">Read the quick start ${ARROW}</a>
      </div>
      <div class="fd-v">${anatomy(false)}</div>
    </div>
  </section>
  ${kit()}
  <section class="about" aria-labelledby="about-label">
    <h2 id="about-label" class="eyebrow">About the guide</h2>
    <p class="ab-big">Created and managed by <strong>Emil Alex</strong>, a product researcher and design strategist. For more than a decade, he’s helped teams use customer insights to shape strategy for complex enterprise products.</p>
    <div class="ab-aside">${xa('/about/','About the project')}${xa('/sources/','Sources and scope')}</div>
  </section>`;
}

/* ============================================================
   SPEED, SCALE, REACH
   ============================================================ */
/* Upright display typography. Keep emphasis attached to the meaning of each question. */
const emphases = new Map([
 [FORCES.speed.gain,'explore more questions'],
 [FORCES.scale.gain,'a much larger body of evidence.'],
 [FORCES.reach.gain,'the direction of an organization.'],
 [TOPICS.delegate.q,'safely hand to AI?'],
 [TOPICS.timing.q,'before the decision,'],
 [TOPICS.evidence.q,'better,'],
 [TOPICS.findable.q,'find what it already knows?'],
 [TOPICS.provenance.q,'trace a claim'],
 [TOPICS.strategy.q,'the thinnest evidence?'],
 [TOPICS.impact.q,'research changed anything?'],
 [TOPICS.readiness.q,'research data']
]);
function displayTitle(title){
  const phrase=emphases.get(title);
  return phrase?esc(title).replace(esc(phrase),'<strong>'+esc(phrase)+'</strong>'):esc(title);
}
function force(k) {
  const F = FORCES[k], i = FORCE_ORDER.indexOf(k), N = FORCES[FORCE_ORDER[(i + 1) % 3]];
  return `
  <section class="ahero c-${F.c}">
    <div class="ah-in">
      ${crumbs([['Home', '/'], [F.n, '/' + k + '/']])}
      <div class="ah-grid">
        <div class="ah-t">
          <p class="ah-k rv">${glyph(k, true)}${F.n}</p>
          <h1 class="rv" style="--i:1">${displayTitle(F.gain)}</h1>
          <p class="ah-c rv" style="--i:2"><small>The catch</small>${esc(F.catch)}</p>
        </div>
        <div class="ah-f rv" style="--i:1">${plate(k)}</div>
      </div>
    </div>
  </section>
  <section class="shifts c-${F.c}">
    <div class="guide-heading"><p class="eyebrow rv">What has changed</p><h2 class="rv" style="--i:1">Then and <strong>now</strong></h2></div>
    <ol class="sh-list">${F.shifts.map(([l, t, n], j) => `<li class="sh rv" style="--i:${j}"><span class="sh-l">${esc(l)}</span><span class="sh-then"><small>Then</small>${esc(t)}</span><span class="sh-ar" aria-hidden="true"><i></i></span><span class="sh-now"><small>Now</small>${esc(n)}</span></li>`).join('')}</ol>
  </section>
  <section class="fq c-${F.c}">
    <div class="guide-heading"><p class="eyebrow rv">Questions to work through</p><h2 class="rv" style="--i:1">Start with <strong>one of these</strong></h2></div>
    <div class="fq-list n${F.topics.length}">${F.topics.map((id, j) => `<div class="rv" style="--i:${j}">${entrance(id)}</div>`).join('')}</div>
  </section>
  <section class="fput c-${F.c}">
    <div class="guide-heading"><p class="eyebrow rv">Put it to work</p><h2 class="rv" style="--i:1">Skills and tools for <strong>${F.n.toLowerCase()}</strong></h2></div>
    <div class="put-sk">${F.skills.map((id, j) => `<div class="rv" style="--i:${j}">${skillTile(id)}</div>`).join('')}</div>
    <div class="fput-tl rv">${F.tools.map(toolTile).join('')}</div>
    <p class="put-x rv">${libraryLink('All 76 skills')}${repoButton()}${xa('/tools/', 'All 245 tools')}${xa('/tools/compare/', 'Compare two tools')}</p>
  </section>
  <nav class="fnext" aria-label="Where next">
    <a class="fn c-${N.c}" href="/${N.k}/"><span class="fn-g">${plate(N.k)}</span><span class="fn-t"><small>Next</small><b>${N.n}</b><em>${esc(N.gain)}</em></span>${ARROW}</a>
    <a class="fn c-k" href="/ready/"><span class="fn-g fn-ready">${anatomyMini()}</span><span class="fn-t"><small>Underneath all three</small><b>Is your research data ready for AI?</b></span>${ARROW}</a>
  </nav>`;
}
function anatomyMini() {
  return `<span class="am">${DIMS.map((d, i) => `<i class="g${d.g}" style="--i:${i}"></i>`).join('')}</span>`;
}

/* ============================================================
   QUESTION PAGES
   ============================================================ */
function deepItem(t, d, i) {
  if (d.read) { const r = READING[d.read]; return `<a class="dp" href="${esc(r.url)}"><small>${esc(r.k)}</small><b>${esc(r.t)}</b><span class="dp-i">${ARROW}</span></a>`; }
  if (d.ext) return `<a class="dp" href="${esc(d.ext)}"><small>${esc(d.k)}</small><b>${esc(d.t)}</b><span class="dp-i">${ARROW}</span></a>`;
  if (d.wf) return `<button type="button" class="dp" data-wf="${d.wf}"><small>${esc(d.k)}</small><b>${esc(d.t)}</b><span class="dp-i">${PANEL_IC}</span></button>`;
  return `<button type="button" class="dp" data-deep="${t}.${i}"><small>${esc(d.k)}</small><b>${esc(d.t)}</b><span class="dp-i">${PANEL_IC}</span></button>`;
}
function topic(id) {
  const t = TOPICS[id], F = FOF(id), [pos, of] = posOf(id);
  const list = F.topics || [], prev = list[pos - 2], nxt = list[pos];
  const blocks = [t.sig, ...t.support].map(b => (B[b.type] ? B[b.type](b) : '')).join('');
  const nextForce = F.k === 'ready' ? FORCES.speed : FORCES[FORCE_ORDER[(FORCE_ORDER.indexOf(F.k) + 1) % 3]];
  const where = F.k === 'ready' ? [['Home', '/'], ['Data ready', '/ready/']] : [['Home', '/'], [F.n, '/' + F.k + '/'], ['Question ' + pos + ' of ' + of, topicHref(id)]];
  return `
  <article class="topic c-${F.c} ${t.flagship ? 'flag' : ''}">
    <header class="thero">
      <div class="th-in">
        ${crumbs(where)}
        <div class="th-grid">
          <div class="th-t">
            <p class="th-k rv">${glyph(F.k, false)}${F.k === 'ready' ? 'Underneath speed, scale and reach' : esc(F.n) + ' · Question ' + pos + ' of ' + of}<span class="th-min">${minutes(id)} min read</span></p>
            <h1 class="rv" style="--i:1">${displayTitle(t.q)}</h1>
            <div class="th-short rv" style="--i:2"><small>The short answer</small><p>${esc(t.short)}</p></div>
            <p class="th-take rv" style="--i:3"><small>You will come away with</small>${esc(t.take)}</p>
          </div>
          <div class="th-f rv" style="--i:1">${t.fig === 'anatomy' ? anatomy(true) : fig(t.fig, 'on-dark')}</div>
        </div>
      </div>
    </header>
    <div class="t-body">${blocks}</div>
    <section class="deep">
      <div class="guide-heading"><p class="eyebrow rv">Go deeper</p><h2 class="rv" style="--i:1">More on this question</h2></div>
      <div class="dp-grid">${t.deep.map((d, i) => `<div class="rv" style="--i:${i}">${deepItem(id, d, i)}</div>`).join('')}</div>
    </section>
    <section class="put">
      <div class="guide-heading"><p class="eyebrow rv">Put it to work</p><h2 class="rv" style="--i:1">Skills and tools for this question</h2></div>
      <div class="put-sk">${t.skills.map((sid, i) => `<div class="rv" style="--i:${i}">${skillTile(sid)}</div>`).join('')}</div>
      <div class="put-x">${libraryLink("All 76 skills")}${repoButton()}</div>
    <div class="put-tl">${t.tools.map(([g, n, ids], i) => `<div class="tgp rv" style="--i:${i}"><div class="tgp-t"><b>${esc(g)}</b><p>${esc(n)}</p></div><div class="tgp-l">${ids.map(toolTile).join('')}</div></div>`).join('')}
        <p class="put-x rv">${xa('/tools/', 'All 245 tools in the atlas', 'btn')}${xa('/tools/compare/', 'Compare two tools')}</p></div>
    </section>
    <nav class="pn" aria-label="Where next">
      ${prev ? `<a class="pn-a" href="${topicHref(prev)}"><small>Previous question</small><span>${q(TOPICS[prev].q)}</span></a>` : `<a class="pn-a" href="${F.k === 'ready' ? '/' : '/' + F.k + '/'}"><small>Back to</small>${F.k === 'ready' ? 'Home' : esc(F.n)}</a>`}
      ${nxt ? `<a class="pn-a pn-n" href="${topicHref(nxt)}"><small>Next question</small><span>${q(TOPICS[nxt].q)}</span></a>` : `<a class="pn-a pn-n c-${nextForce.c}" href="/${nextForce.k}/"><small>${F.k === 'ready' ? 'Where it matters' : 'Next change'}</small><span>${esc(nextForce.n)}: ${esc(nextForce.gain)}</span></a>`}
    </nav>
  </article>`;
}
/* the slim bar that keeps your place on long pages */
function ctxBar(id) {
  const t = TOPICS[id], F = FOF(id), [pos, of] = posOf(id);
  const nxt = F.topics && F.topics[pos];
  return `<div class="nc-in c-${F.c}"><span class="dot"></span>${F.k === 'ready' ? '<a href="/ready/">Data ready</a>' : `<a href="/${F.k}/">${esc(F.n)}</a><span class="nc-s">/</span>`}
    <span class="nc-q">${q(t.q)}</span>
    ${F.k !== 'ready' ? `<span class="nc-pos">${pos} of ${of}</span>` : ''}
    ${nxt ? `<a class="nc-next" href="${topicHref(nxt)}">Next question ${ARROW}</a>` : ''}</div>`;
}
