let skillInstance=0;
function skillArt(id,cls=''){
  const prefix='study'+(++skillInstance)+'-';
  const art=FIG[id].replace(/\big(\d+)\b/g,prefix+'$1');
  return `<div class="figw sk-art ${cls}" aria-hidden="true">${art}</div>`;
}
const downloadArrow=`<svg viewBox="0 0 24 24" fill="none" width="19" height="19" aria-hidden="true">
  <path d="M12 4.75V18.5m-6.1-6.1 6.1 6.1 6.1-6.1" stroke="currentColor" stroke-width="2.15" stroke-linecap="round" stroke-linejoin="round"/>
</svg>`;
function libraryRow(s){
  const file=PACKAGE[s.id], kind=file?'Download available':'Specification only';
  return `<article class="directory-entry" data-id="${s.id}">
    <a class="details-link" href="/skills/#/skills/${s.id}" data-skill="${s.id}" aria-haspopup="dialog"
        aria-label="${s.id}, ${esc(s.n)}. ${kind}. ${esc(s.d)}">
      <span class="entry-number">${s.id}</span>
      <div class="entry-visual">${skillArt(s.id)}</div>
      <h3>${esc(s.n)}</h3>
    </a>
    ${file?`<button type="button" class="skill-download" data-skill="${s.id}" aria-haspopup="dialog" aria-controls="drawer"
        title="Download options" aria-label="Download options for ${esc(s.n)}">${downloadArrow}</button>`:''}
  </article>`;
}
function relatedTile(id){
  const s=SKM[id];
  return `<button type="button" class="skc illustrated c-${CLR_OF_DOM[s.dom]}" data-skill="${id}">
     ${skillArt(id)}<span>${esc(s.n)}</span>
   </button>`;
}
const motionControl=`<button class="scene-control" type="button" aria-label="Pause animations">
  <svg width="16" height="16" viewBox="0 0 16 16" fill="currentColor" aria-hidden="true"><path d="M4 3h2.75v10H4zM9.25 3H12v10H9.25z"/><path d="M4 2.4 13 8l-9 5.6Z"/></svg>
  <span>Pause motion</span></button>`;
function openArt(s){
  return `<button type="button" class="open-model" data-model="${s.id}" aria-expanded="false"
        aria-label="Enlarge illustration" title="Enlarge illustration" aria-controls="assembly-${s.id}">
      ${skillArt(s.id)}
      <svg class="expand-sign" viewBox="0 0 16 16" aria-hidden="true"><path d="M2 6V2H6M10 2h4v4m0 4v4h-4m-4 0H2v-4" stroke="currentColor" fill="none" stroke-width="1.6"/></svg>
      <span>View illustration</span>
    </button>`;
}
function setupModel(root){
  const button=$('.open-model',root);if(!button)return;
  const id=button.dataset.model, region=$('.model-detail',root);
  button.addEventListener('click',()=>{
    const opening=region.hidden;
    button.setAttribute('aria-expanded',opening);
    button.title=opening?'Collapse illustration':'Enlarge illustration';
    button.setAttribute('aria-label',button.title);
    $('span',button).textContent=opening?'Hide illustration':'View illustration';
    if(!opening){forgetScenes(region);region.replaceChildren();region.hidden=true;return}
    region.hidden=false;
    region.innerHTML=`${skillArt(id)}
      <p class="model-note"></p><div class="model-actions">
        <button type="button" class="play-model">↻&nbsp; Replay</button>
        <button type="button" class="close-model">Close illustration</button>
      </div>`;
    const figure=$('.skill-fig',region);
    $('.model-note',region).textContent=figure.getAttribute('aria-label');
    setupScenes(region);
    $('.play-model',region).addEventListener('click',()=>{
      figure.classList.remove('on');void figure.offsetWidth;figure.classList.add('on','playing');
    });
    $('.close-model',region).addEventListener('click',()=>{button.click();button.focus({preventScroll:true})});
  });
}

/* Skills library. Package versions are per skill. The release tag pins all source links. */
const REPOSITORY = 'https://github.com/emiljalex/ai-research-strategy';
const RELEASE_PAGE = RELEASE.release;
const isPackaged = s => Boolean(PACKAGE[s.id]);
function repoButton(url=REPOSITORY,description='AI Research Strategy'){
  return `<a class="repo-link" href="${esc(url)}" target="_blank" rel="noopener" aria-label="GitHub repo, ${esc(description)}">${ICON_GH}GitHub repo</a>`;
}
const libraryLink=(text='Open the skills library',cls='btn')=>`<a class="${cls}" href="/skills/">${text}${ARROW}</a>`;
const libraryState={text:'', availability:'all', domain:'all'};
/* A single catalogue grouped by the ten areas in the published library.
   A jump keeps neighboring areas in the document. A filter narrows the set. */
const AREAS=[
  'Strategy and framing','Collecting evidence','Making sense of evidence','Quantitative research',
  'Enterprise systems','Design evaluation','AI products','Knowledge and integrity',
  'Communication and influence','AI infrastructure'
];
const AREA_LABELS=['Framing','Collecting evidence','Sensemaking','Measurement','Enterprise systems','Design evaluation','AI products','Knowledge and integrity','Communication','AI infrastructure'];
const totalFiles=Object.keys(PACKAGE).length;
const searchText=t=>t.toLowerCase().normalize('NFKD').replace(/[^\p{L}\p{N}]+/gu,' ').trim();
const librarySearch=Object.fromEntries(SK.map(s=>[s.id,searchText([s.id,s.n,s.d,DOMAINS[s.dom],DOM_SHORT[s.dom],AREAS[s.dom],AREA_LABELS[s.dom],...s.ins,...s.outs].join(' '))]));
const labelNumber=i=>String(i+1).padStart(2,'0');

function directoryPage(){
  return `<section class="directory" aria-labelledby="library-title">
    ${crumbs([['Home','/'],['Skills library','/skills/']])}
    <header class="directory-lead">
      <div><h1 id="library-title">Research <strong>skills library</strong></h1>
      <p>${SK.length} skills across ${AREAS.length} research areas. Each includes a method, an example and checks for the results.</p></div>
      <div class="directory-source">${repoButton()}${xa(RELEASE_PAGE,'Release '+RELEASE.version)}${motionControl}</div>
    </header>
    <div class="library-filter">
      <div class="directory-controls">
        <label class="lib-search">${ICON_SEARCH}<input type="search" placeholder="Search by skill, output or ID" aria-label="Search skills" autocomplete="off" value="${esc(libraryState.text)}"></label>
        <select aria-label="Filter by research area" data-domain><option value="all">All areas</option>${AREAS.map((d,i)=>`<option value="${i}" ${String(i)===libraryState.domain?'selected':''}>${esc(d)}</option>`).join('')}</select>
      </div>
      <div class="library-formats" role="group" aria-label="Filter by format">
        ${[['all','All skills',SK.length],['zip','Downloads',totalFiles],['spec','Specs only',SK.length-totalFiles]].map(([k,l,n])=>`<button type="button" data-format="${k}" aria-pressed="${libraryState.availability===k}">${l} <span>${n}</span></button>`).join('')}
      </div>
    </div>
    <div class="directory-status" hidden><p aria-live="polite" id="result-count"></p><button type="button" data-reset>Clear filters</button></div>
    <div class="directory-body">
      <aside class="area-index">
        <nav aria-label="Jump to a research area"><p class="eyebrow">Research areas</p>
         ${AREA_LABELS.map((n,i)=>`<button type="button" data-jump="${i}" aria-controls="area-${i}">
          <span>${esc(n)}</span><b>${SK.filter(s=>s.dom===i).length}</b></button>`).join('')}
        </nav>
        <div class="skill-peek"></div>
      </aside>
      <div id="directory-results">
        ${AREAS.map((name,d)=>{
          const records=SK.filter(s=>s.dom===d);
          return `<section class="skill-area c-${CLR_OF_DOM[d]}" data-group="${d}" id="area-${d}" aria-labelledby="heading-${d}">
            <header class="area-title"><h2 id="heading-${d}" tabindex="-1">${esc(name)}</h2><span>${records.length}</span></header>
            <div class="area-cards">${records.map(libraryRow).join('')}</div>
          </section>`;
        }).join('')}
        <div class="empty-result" hidden><h2>No matching skills</h2><p>Try fewer words or clear the filters to see all ${SK.length} skills.</p></div>
      </div>
    </div>
  </section>`;
}
function previewSkill(root,id){
  const panel=$('.skill-peek',root);
  if(!id||panel.dataset.active===id)return;
  panel.dataset.active=id;
  const s=SKM[id],p=PACKAGE[id];
  panel.innerHTML=`<div class="peek-label">${id}<span>${p?'Available · v'+p.version:'Specification'}</span></div>
    <b>${esc(s.n)}</b><p>${esc(s.d)}</p>`;
}
function trackDirectory(){
  const root=$('.directory');
  if(!root || !root._sections || innerWidth<981)return;
  const bottom=$('.library-filter',root).getBoundingClientRect().bottom;
  const areas=root._sections.filter(g=>!g.hidden);
  let current=areas[0];
  for(const g of areas)if(g.getBoundingClientRect().top<=bottom+45)current=g;
  const active=current?.dataset.group||'';
  if(root.dataset.current===active)return;
  root.dataset.current=active;
  for(const b of root._jumps){
    if(b.dataset.jump===active)b.setAttribute('aria-current','location');
    else b.removeAttribute('aria-current');
  }
}
function renderResults(){
  const root=$('.directory'); if(!root)return;
  const S=libraryState, terms=searchText(S.text).split(' ').filter(Boolean);
  let count=0, ng=0, first='';
  const filtered=S.domain!=='all'||S.availability!=='all'||S.text!=='';
  for(const g of root._sections){
    const group=g.dataset.group;
    let n=0;
    for(const el of g._links){
      const id=el.dataset.id;
      const match=(S.domain==='all'||S.domain===group)&&
        (S.availability==='all'||(S.availability==='zip')===isPackaged(SKM[id]))&&
        terms.every(term=>librarySearch[id].includes(term));
      el.hidden=!match;
      if(match){n++;if(!first)first=id;}
    }
    if(n)ng++;
    count+=n;
    g.hidden=!n;
    g.dataset.n=n;
    $('.area-title span',g).textContent=n;
    const jump=root._jumps[Number(group)];
    jump.hidden=!n;
    $('b',jump).textContent=n;
  }
  $$('[data-format]',root).forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.format===S.availability)));
  $('.directory-status',root).hidden=!filtered;
  $('#result-count',root).textContent=`${count} ${count===1?'skill':'skills'} in ${ng} ${ng===1?'area':'areas'}`;
  $('.empty-result',root).hidden=!!count;
  $('.area-index',root).hidden=!count;
  if(first)previewSkill(root,first);
  onScroll();
}
function setupDirectory(root){
  if(!root)return;
  const input=$('input',root), domain=$('[data-domain]',root), filters=$('.library-filter',root),area=$('#directory-results',root);
  const searchHint=input.placeholder;
  if(window.ResizeObserver)new ResizeObserver(([entry])=>{
    input.placeholder=entry.contentRect.width<195?'Search skills':searchHint;
  }).observe(input);
  root._sections=$$('[data-group]',root);
  root._jumps=$$('[data-jump]',root);
  root._sections.forEach(g=>{g._links=$$('.directory-entry',g)});
  function refresh(){
    const stuck=filters.getBoundingClientRect().top<=$('#nav').getBoundingClientRect().bottom+2;
    area.classList.add('filtered');
    renderResults();
    rememberPage();
    if(stuck)filters.scrollIntoView({block:'start'});
  }
  input.addEventListener('input',()=>{libraryState.text=input.value;refresh()});
  domain.addEventListener('change',()=>{libraryState.domain=domain.value;refresh()});
  root.addEventListener('click',e=>{
    const b=e.target.closest('button');if(!b)return;
    if(b.hasAttribute('data-reset')){
      libraryState.text=input.value='';libraryState.domain=domain.value='all';libraryState.availability='all';
      refresh();input.focus({preventScroll:true});
    }else if(b.dataset.format){
      libraryState.availability=b.dataset.format;refresh();
    }else if(b.dataset.jump!=null){
      const g=root._sections[+b.dataset.jump];
      $('h2',g).focus({preventScroll:true});
      g.scrollIntoView({behavior:reduce.matches?'auto':'smooth',block:'start'});
      previewSkill(root,$('.directory-entry:not([hidden])',g).dataset.id);
    }
  });
  for(const evt of ['pointerover','focusin'])area.addEventListener(evt,e=>{
    const a=e.target.closest('.directory-entry');
    if(a && e.pointerType!=='touch')previewSkill(root,a.dataset.id);
  });
  indexEntries(area);
  renderResults();
}

function specLink(id,cls='resource-line'){
  return `<a class="${cls}" href="${esc(SKM[id].spec)}" data-file="md" data-id="${id}" download="${id}.md">${ICON_DL}Download specification</a>`;
}
function formatSpec(s) {
  // Published specifications use numbered steps, headings, bullet lists and paragraphs.
  const blocks=SPECIFICATIONS[s.id].trim().split(/\n\s*\n/).slice(2);
  const body=blocks.map(block=>{
    if(/^## /.test(block))return `<h3>${esc(block.substring(3))}</h3>`;
    if(/^[-*] /.test(block)||/^\d+\. /.test(block)){
      const tag=/^\d/.test(block)?'ol':'ul';
      return `<${tag}>${block.split('\n').map(x=>`<li>${esc(x.replace(/^(?:[-*]|\d+\.) /,''))}</li>`).join('')}</${tag}>`;
    }
    const label=block.match(/^(When to use it|Researcher judgment and authority|Implementation resources|Example|Maintenance)\. /);
    if(label)return `<h3>${esc(label[1])}</h3><p>${esc(block.slice(label[0].length))}</p>`;
    if(block.startsWith('Related:'))return '';
    return `<p>${esc(block)}</p>`;
  }).join('');
  return `<div class="spec-reader"><p class="eyebrow">${s.id} · Skill specification</p><h2>${esc(s.n)}</h2>
    <div class="package-buttons">${specLink(s.id,'file-action')}${repoButton(SPEC_URLS[s.id],s.n+' specification')}</div>
    ${body}<h3>Related skills</h3><div class="pk-rel">${s.rel.map(relatedTile).join('')}</div></div>`;
}
function useSkill(s){
  const p=PACKAGE[s.id];
  const reader=`<button type="button" class="resource-line" data-reader="${s.id}">Read specification ${ARROW}</button>`;
  if(!p) return `<section class="spec-only">
    <h3>Skill specification</h3>
    <p>Follow the written method or adapt it for your team. The specification includes the workflow, expected outputs and acceptance tests.</p>
    <div class="package-buttons"><button class="file-action" type="button" data-reader="${s.id}">Read specification ${ARROW}</button>${repoButton(SPEC_URLS[s.id],s.n+' specification')}</div>
    ${specLink(s.id)}</section>`;
  const host=(key,name,code,detail)=>`<article class="platform-card">
    <header><img alt="" src="${BRANDS[key]}" width="26" height="26"><h4>${name}</h4></header>
    <span class="test-status ${key==='codex'?'recognized':''}">${code}</span>
    <div class="setup">${detail}</div>
    <a class="file-action" href="${esc(s.dl)}" data-file="zip" data-id="${s.id}" download="${esc(p.file)}" aria-label="Download skill for ${name}, ${esc(s.n)}">${ICON_DL}Download skill</a>
  </article>`;
  return `<section class="package" tabindex="-1" aria-label="Download skill options for ${esc(s.n)}">
    <div class="package-id">${s.id} · ${esc(s.n)}</div>
    <div class="package-title"><h3>Download skill</h3><span>Version ${p.version}</span></div>
    <p>All three buttons download the same file with instructions, method notes and an example. The full collection includes shared Python tools.</p>
    <div class="platform-grid">
      ${host('claude','Claude','Execution unverified','<p><strong>Claude Code</strong> · Extract the skill folder into <code>.claude/skills/</code> in your project.</p><p><strong>Claude apps</strong> · Upload the downloaded file in Skills if your workspace allows it.</p>')}
      ${host('chatgpt','ChatGPT','Execution unverified','<p>In a workspace with custom skills, open <strong>Skills</strong>, choose <strong>Add</strong> and upload the downloaded file.</p>')}
      ${host('codex','Codex',p.instructionsRead?'Instructions read':'Skill recognized',`<p>Extract the skill folder into <code>.agents/skills/</code> in your project.</p><p>${p.instructionsRead?'Codex read the skill instructions during testing.':'Codex detected this skill in the collection.'} Execution is unverified.</p>`)}
      <article class="platform-card resources"><header><h4>Resources</h4></header>
        ${repoButton(s.src,s.n)}
        ${xa(RELEASE_PAGE,'Full collection','resource-line')}
        ${reader}
        ${specLink(s.id)}
        ${xa(p.example,'Example input','resource-line')}
        ${xa(RELEASE.evaluation,'Evaluation and limitations','resource-line')}
      </article>
    </div>
    <p class="install-guide">${xa(RELEASE.install,'Installation guide')}${xa(p.method,'Method notes')}</p>
  </section>`;
}
function skillPanel(s) {
  return `<article class="pn-skill c-${CLR_OF_DOM[s.dom]}">
    <header class="skill-heading"><div>
      <p class="entry-meta"><span>${s.id}</span><i></i>${esc(DOM_SHORT[s.dom])}</p>
      <h2>${esc(s.n)}</h2></div>${openArt(s)}</header>
    <div class="model-detail" id="assembly-${s.id}" hidden></div>
    <p class="pk-d">${esc(s.d)}</p>
    ${useSkill(s)}
    <section class="skill-example"><h3>Example</h3><p>${esc(EXAMPLES[s.id])}</p></section>
    <div class="pk-io"><div><h3>It needs</h3><ul>${s.ins.map(x=>`<li>${esc(x)}</li>`).join('')}</ul></div><div><h3>It produces</h3><ul>${s.outs.map(x=>`<li>${esc(x)}</li>`).join('')}</ul></div></div>
    ${s.about?`<h3>What it does</h3><p>${esc(s.about)}</p>`:''}
    ${s.when?`<h3>When to use it</h3><p>${esc(s.when)}</p>`:''}
    ${PACKAGE[s.id]?.deps.length?`<h3>Skills this method builds on</h3><div class="pk-rel">${PACKAGE[s.id].deps.map(relatedTile).join('')}</div>`:''}
    <h3>Works well with</h3><div class="pk-rel">${s.rel.filter(id=>!PACKAGE[s.id]?.deps.includes(id)).map(relatedTile).join('')}</div>
    ${workflowLinks(s.id)}
    ${appears('skill',s.id)}
    <div class="directory-return">${libraryLink('All 76 skills','xl')}${xa(RELEASE_PAGE,'Release '+RELEASE.version)}</div>
  </article>`;
}
