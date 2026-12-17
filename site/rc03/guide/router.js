/* One navigation model for the guide, Atlas, journal, data and permanent pages.
   Real documents use native navigation. Only interactive fragments and dialogs
   need client history. A permanent document's own anchors always take priority. */
const permanent = document.body.dataset.route === 'permanent';
const app = $('main');
const pageTitle = document.title;
let activeView, activeRoute, ctxOn = false, indexOpener;
const layer = { stack: [], opener: null, returns: [] };
Object.assign(PANELS, PANEL);

const routes = new Set(['home','skills','ready', ...FORCE_ORDER, ...Object.keys(VIEWS)]);
function fragmentRoute() {
  const fragment = location.hash.replace(/^#\/?/, '');
  if (fragment && document.getElementById(fragment)) return '';
  if (location.hash === '#/') return 'home';
  const [name] = fragment.split('/');
  return routes.has(name) ? fragment : '';
}
function guideLink(href) {
  if (!href.startsWith('#') || href === '#') return href;
  const route = href.slice(1), [name, arg] = route.split('/');
  if (name === 'home') return '/';
  if (name === 'article') return '/perspectives/' + href;
  if (name === 'compare' || (name === 'tools' && arg)) return '/tools/' + href;
  if (routes.has(name)) return '/' + route + '/';
  return href;
}
function normalizeLinks(root) {
  for (const link of $$('a[href^="#"]:not([data-panel])', root)) {
    link.setAttribute('href', guideLink(link.getAttribute('href')));
  }
}

const legacyIndex = buildIndex;
buildIndex = () => [
  ...legacyIndex().map(row => row.go ? {...row, go:guideLink(row.go)} : row),
  ...FORCE_ORDER.map(k => {
    const chapter=FORCES[k];
    return {type:'Guide', label:chapter.n, sub:chapter.gain, go:'/'+k+'/',
      hay:[chapter.cap,chapter.home,chapter.catch,...chapter.shifts.flat()].join(' ')};
  }),
  ...[...TOPIC_ORDER,'readiness'].map(k => {
    const t=TOPICS[k];
    return {type:'Question', label:t.q, sub:FOF(k).n, go:topicHref(k), hay:[t.short,t.take,t.hook,...t.sub].join(' ')};
  }),
  ...DIMS.map((d,i) => ({type:'Data ready', label:d.n, sub:d.line, hay:d.start, panel:'dim:'+i})),
  ...Object.values(READING).map(r => ({type:r.k, label:r.t, sub:r.d, go:r.url, hay:r.f})),
  ...[['Perspectives','perspectives'],['Methods','methods'],['Field notes','field-notes'],
      ['Sources and scope','sources'],['About','about'],['The rollout rehearsal','lab/rollout-rehearsal'],
      ['Research data management methods','rdm/methods'],['Compare two tools','tools/compare']].map(([label,path]) =>
        ({type:'Page', label, sub:'AI Research Strategy', go:'/'+path+'/', hay:path})),
];

function setNav(name) {
  const section = name === 'permanent' ? location.pathname.split('/')[1] : name;
  const current = ({rdm:'ready', article:'perspectives', compare:'tools', methods:'perspectives',
    'field-notes':'perspectives',lab:'perspectives'})[section] || section;
  document.body.dataset.lv = current;
  for (const a of $$('.nav-levels a, .nav-lib a')) {
    const selected = a.pathname === '/'+current+'/';
    a.classList.toggle('cur',selected);
    if (selected) a.setAttribute('aria-current', a.pathname === location.pathname && !fragmentRoute() ? 'page':'location');
    else a.removeAttribute('aria-current');
  }
}
function trail(name, title, nested) {
  const items = [['Home','/']];
  if (nested || name==='article' || name==='compare') {
    if (name==='tools'||name==='compare') items.push(['Tools','/tools/']);
    if (name==='article'||name==='perspectives') items.push(['Perspectives','/perspectives/']);
    if (name==='rdm') items.push(['Research data management','/rdm/']);
    if (name==='methods') items.push(['Methods','/methods/']);
    if (name==='field-notes') items.push(['Field notes','/field-notes/']);
    if (name==='lab') items.push(['Intervention Lab','/lab/']);
  }
  items.push([title.replace(/\.$/, '')]);
  return crumbs(items);
}

function pageState() {
  return {...history.state, filters:{...libraryState}, y:scrollY, panels:[...layer.stack],
    returns:layer.returns, optionsFor:layer.optionsFor, route:activeRoute, selection:[...CMP.ids]};
}
function rememberPage() {
  history.replaceState(pageState(),'');
}
function focusPoint(opener) {
  if (!opener) return null;
  const d = $('.drawer');
  const controls = $$('a,button,input,select,summary',d);
  return {
    index:controls.indexOf(opener), scroll:d.scrollTop,
    expanded:!!$('.model-detail:not([hidden])',d),
    query:$('[data-gq]',d)?.value, details:$$('details',d).map(el=>el.open),
  };
}
function openPanel(key, opener, record=true) {
  const el = drawer();
  if (el.hidden) {
    layer.stack=[]; layer.returns=[]; layer.opener=opener || document.activeElement;
    layer.optionsFor=opener?.matches('.skill-download') ? opener.dataset.skill : null;
  }
  if (key === layer.stack.at(-1)) return;
  if (record) rememberPage();
  if (layer.stack.length) layer.returns.push(focusPoint(opener));
  layer.stack.push(key);
  if (record) {
    const url = new URL(location.href);
    if (activeView==='skills' && /^(skill|reader):/.test(key)) url.hash='/skills/'+key.split(':')[1];
    history.pushState({...pageState(), depth:(history.state?.depth||0)+1},'',url);
  }
  renderPanel();
}
function renderPanel(back) {
  const el=drawer(), d=$('.drawer',el), body=$('.dr-b',d);
  const [kind,id] = layer.stack.at(-1).split(':');
  $('.dr-back',el).hidden=layer.stack.length<2;
  d.classList.toggle('retained', !Object.hasOwn(PANEL,kind));
  forgetScenes(body);
  body.innerHTML=PANELS[kind](id);
  normalizeLinks(body);
  el.hidden=false;
  requestAnimationFrame(()=>{ if(!el.hidden)el.classList.add('open'); });
  document.documentElement.classList.add('locked');
  const heading=$('h2',body);
  if (heading) heading.id='dr-h';
  d.setAttribute('aria-label',heading?.textContent || 'Details');
  if (activeView==='skills' && SKM[id]) document.title=SKM[id].n+' · Research skills library';
  setupModel(body); setupScenes(body);
  if (d.classList.contains('retained')) Motion.observe(body);
  else watch(body);
  if(back?.expanded) $('.open-model',body)?.click();
  if (back?.query) {
    const filter=$('[data-gq]',body);
    filter.value=back.query;
    filter.dispatchEvent(new Event('input',{bubbles:true}));
  }
  if (back?.details) $$('details',body).forEach((el,index)=>{el.open=!!back.details[index]});
  // Use the same skill and history entry for either trigger. Returning from a
  // child panel takes precedence over the initial download shortcut.
  if (!back && layer.stack.length===1 && kind==='skill' && layer.optionsFor===id) {
    const section=$('.package',body);
    if (section) {
      section.focus({preventScroll:true});
      const bar=$('.dr-top',d);
      d.scrollTop+=section.getBoundingClientRect().top-bar.getBoundingClientRect().bottom-10;
      return;
    }
  }
  d.scrollTop=back?.scroll || 0;
  const focus = back && $$('a,button,input,select,summary',d)[back.index];
  (focus || d).focus({preventScroll:true});
}
function dismissPanel(restore=true) {
  if (drawer().hidden) return;
  const el=drawer();
  el.classList.remove('open'); el.hidden=true; forgetScenes(el);
  $('.dr-b',el).replaceChildren();
  layer.stack=[];layer.returns=[];layer.optionsFor=null;
  document.documentElement.classList.remove('locked');
  if (activeView==='skills') document.title='Research skills library · AI Research Strategy';
  if (restore && layer.opener?.isConnected) layer.opener.focus({preventScroll:true});
}
function closePanel() {
  const depth=history.state?.depth || 0;
  if(depth) {
    // An initial skill or task deep link may itself be a dialog. Close
    // dismisses that base dialog too, while Back returns one level.
    layer.closing = true;
    history.go(-depth);
    return;
  }
  dismissPanel();
  if(activeView==='skills' && fragmentRoute().startsWith('skills/')) history.replaceState(null,'','/skills/');
  else if(activeView==='tools' && location.search) history.replaceState(null,'',location.pathname+location.hash);
  rememberPage();
}
function restoreLayer(state) {
  const old=layer.stack.length;
  if (!state?.panels?.length) { dismissPanel(); return; }
  const back = old>state.panels.length ? layer.returns.at(-1) : null;
  layer.stack=[...state.panels]; layer.returns=[...state.returns];
  layer.optionsFor=state.optionsFor;
  if (!layer.opener?.isConnected && layer.stack[0].startsWith('skill:')) {
    const id=layer.stack[0].split(':')[1];
    const trigger=layer.optionsFor ? '.skill-download' : '.details-link';
    layer.opener=$(trigger+'[data-skill="'+CSS.escape(id)+'"]',app);
  }
  renderPanel(back);
}
function renderRoute() {
  const hash=fragmentRoute();
  if (permanent) {
    if (location.pathname==='/tools/compare/' && /^compare\/[a-z0-9-]+$/.test(hash)) {
      const id=hash.split('/')[1];
      if(Object.hasOwn(TT.pById,id)) {
        location.replace(compareUrl(id).replace('&amp;', '&'));
        return;
      }
    }
    if (hash) { location.replace(hash.startsWith('skills/') ? '/skills/#/'+hash : guideLink('#'+hash)); return; }
    activeView=activeRoute='permanent';
    const path=location.pathname.split('/').filter(Boolean);
    if (!$('.crumbs',app)) app.insertAdjacentHTML('afterbegin',trail(path[0],$('h1',app).textContent,path.length>1));
    setNav(activeView);
    renderTray();
    return;
  }
  const requested=hash || document.body.dataset.route;
  const [v,arg]=requested.split(/\/(.*)/s);
  activeView=v;
  activeRoute=v==='skills'?'skills':requested;
  closeSearch(false); closeIndex(); dismissPanel(false);
  io?.disconnect(); layerObserver?.disconnect(); forgetScenes(app);
  const retained=Object.hasOwn(VIEWS,v);
  app.classList.toggle('retained',retained);
  const question=v==='ready'?'readiness':Object.hasOwn(TOPICS,arg)&&TOPICS[arg].f===v?arg:null;
  if (retained) app.innerHTML=VIEWS[v](arg);
  else if (v==='skills') app.innerHTML=directoryPage();
  else if (question) app.innerHTML=topic(question);
  else if (FORCE_ORDER.includes(v)) app.innerHTML=force(v);
  else app.innerHTML=home();
  $('.nav-ctx').innerHTML=question?ctxBar(question):'';
  const title=$('h1',app)?.textContent.trim() || 'AI Research Strategy';
  document.title=hash?title+' · AI Research Strategy':pageTitle;
  setNav(v);
  if (retained) {
    app.insertAdjacentHTML('afterbegin',trail(v,title,!!arg));
    normalizeLinks(app);
    Motion.observe(app);
    setupScenes(app);
  } else {
    setupReel(app); setupDirectory($('.directory',app));
    setupPage(app); watch(app);
  }
  renderTray();
  WIRE[v]?.(app);
  onScroll();
  if (v==='skills' && Object.hasOwn(SKM,arg) && !history.state?.panels?.length) {
    openPanel('skill:'+arg,$(`.details-link[data-skill="${arg}"]`),false);
  }
}
function restorePage() {
  const state=history.state;
  if (layer.closing) {
    layer.closing = false;
    closePanel();
    renderTray();
    return;
  }
  if (state?.selection && state.route !== activeRoute) CMP.ids=savedComparison(state.selection);
  if (state?.filters) Object.assign(libraryState,state.filters);
  const route=fragmentRoute() || document.body.dataset.route;
  if (activeRoute && state?.route===activeRoute && (route===activeRoute || route.startsWith('skills/'))) {
    restoreLayer(state);
    if (!state.panels?.length) rememberPage();
    renderTray();
    return;
  }
  renderRoute();
  if (state?.panels?.length) restoreLayer(state);
  if (state?.y!=null) scrollTo(0,state.y);
  else if (!permanent && location.hash && !fragmentRoute()) document.getElementById(location.hash.slice(1))?.scrollIntoView();
  else if (!permanent) scrollTo(0,0);
}

document.addEventListener('click',e=>{
  if(e.defaultPrevented || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
  const t=e.target.closest('[data-skill],[data-tool],[data-reader],[data-wf],[data-collection],[data-dim],[data-deep],[data-close],[data-index],[data-menu],.dr-back,[data-skip]');
  if (!t) {
    const a=e.target.closest('a[href]');
    if (a && !a.download && a.origin===location.origin) {
      if (a.closest('#search')) closeSearch(false);
      if (a.closest('#index')) closeIndex();
      if (a.closest('#drawer') && a.href===location.href) { e.preventDefault(); closePanel(); }
      else rememberPage();
    }
    return;
  }
  e.preventDefault();
  if(t.matches('[data-skip]')) {app.focus();return;}
  if(t.matches('[data-close]')) return t.closest('#index') ? closeIndex() : closePanel();
  if(t.matches('.dr-back')) {if(layer.stack.length>1) history.back();return;}
  if(t.matches('[data-index],[data-menu]')) return openIndex();
  for(const key of ['skill','tool','reader','wf','collection','dim','deep']){
    if(t.dataset[key]!==undefined) return openPanel((key==='tool'?'preview':key)+':'+t.dataset[key],t);
  }
});
document.addEventListener('keydown',e=>{
  const dialog=$('.layer:not([hidden]) [role="dialog"]');
  if(!dialog) return;
  if(e.key==='Escape') {
    if(!searchBox().hidden) closeSearch();
    else if(!drawer().hidden) closePanel();
    else closeIndex();
  }
  if(e.key!=='Tab')return;
  const controls=$$('a[href],button,input,select,summary',dialog).filter(el=>!el.disabled && el.getClientRects().length);
  const first=controls[0], last=controls.at(-1);
  if(!first)return;
  if(e.shiftKey&&(document.activeElement===first||document.activeElement===dialog)){e.preventDefault();last.focus();}
  if(!e.shiftKey&&document.activeElement===last){e.preventDefault();first.focus();}
});
addEventListener('popstate', restorePage);
addEventListener('pageshow', e => {
  if (!e.persisted || activeView==='compare') return;
  CMP.ids=savedComparison(CMP.ids);
  renderTray();
});
$('#foot').innerHTML=footer();
$$('.nav-levels a').forEach(a=>$('.nav-stack',a).innerHTML=navGlyph(a.dataset.lv));
restorePage();
