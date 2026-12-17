/* ============================================================
   MOTION
   ============================================================ */
/* Motion is attached to the information it describes. Reading and navigation
   never wait for a timeline. The same final composition works without motion. */
const reduce = matchMedia('(prefers-reduced-motion: reduce)');
const activeDrawings = new WeakMap();
let io;
function drawPlate(plate, start = 0) {
  if(!plate || reduce.matches || !plate.animate)return;
  const before=activeDrawings.get(plate);
  if(before) before.forEach(a=>a.cancel());
  const motions=[];
  const cue=(sel,frames,span,gap=0,delay=0)=>{
    $$(sel,plate).forEach(el=>{
      const n=Number(el.style.getPropertyValue('--i'))||0;
      motions.push(el.animate(frames,{duration:span,delay:start+delay+n*gap,
        easing:'cubic-bezier(.29,.06,.24,1)',iterations:1}));
    });
  };
  // Travel along the local isometric axis, add a row, relay outwards, record.
  cue('.fast',[{transform:'translateX(0)'},{transform:'translateX(10px)',offset:.42},{transform:'translateX(0)'}],635,92);
  cue('.multiple',[{transform:'translateY(0)'},{transform:'translateY(-10px)',offset:.46},{transform:'translateY(0)'}],620,82);
  cue('.wave',[{opacity:0,transform:'scale(.19)'},{opacity:1,offset:.3},{opacity:0,transform:'scale(1.2)'}],920);
  cue('.satellite',[{transform:'translateY(0)'},{transform:'translateY(-7px)',offset:.42},{transform:'translateY(0)'}],520,42,225);
  cue('.record',[{opacity:1,transform:'translateX(0)'},{opacity:.24,transform:'translateX(-7px)',offset:.32},{opacity:1,transform:'translateX(0)'}],600,112);
  activeDrawings.set(plate,motions);
}
// At narrow widths the captions determine the row heights. Anchor the rails
// and the initial stack to the actual plate centers as the type reflows.
let layerObserver;
function alignLayers(scene, links) {
  const bounds = scene.getBoundingClientRect();
  const centers = links.map(link => {
    const box = link.getBoundingClientRect();
    return box.top + box.height / 2 - bounds.top;
  });
  scene.style.setProperty('--rail-top', centers[0] + 'px');
  scene.style.setProperty('--rail-bottom', (bounds.height - centers.at(-1)) + 'px');
  const middle = (centers[0] + centers.at(-1)) / 2;
  // The approved opening stack spans 26% of the expanded diagram.
  links.forEach((link,i) => link.style.setProperty('--travel', (middle - centers[i]) * .74 + 'px'));
}
function connectDiagram(hero){
  if(!hero)return;
  const scene=$('.scene',hero);
  const links=$$('.layer-link',scene);
  alignLayers(scene, links);
  if ('ResizeObserver' in window) {
    layerObserver = new ResizeObserver(() => alignLayers(scene, links));
    layerObserver.observe(scene);
    links.forEach(link => layerObserver.observe(link));
  }
  links.forEach(link=>{
    const key=link.dataset.layer;
    const fromText=key==='ready' ? $('.hero-feat',scene) : $('.hero-t [href="/'+key+'/"]',hero);
    const sources=[link,fromText].filter(Boolean);
    const plate=$('.plate',link);
    const setActive=active=>{
      if(link.classList.contains('tracing')===active)return;
      sources.forEach(node=>node.classList.toggle('tracing',active));
      if(active&&scene.classList.contains('in')) drawPlate(plate);
    };
    const update=()=>setActive(sources.some(n=>n.matches(':focus-visible') || (matchMedia('(hover:hover)').matches&&n.matches(':hover'))));
    for(const source of sources){
      for(const type of ['pointerenter','pointerleave','focus','blur'])source.addEventListener(type,update);
    }
  });
}
function attachContext(an){
  // Keep every property visible as its connection to the central finding forms.
  if(!an || an.dataset.attached)return;
  an.dataset.attached='1';
  const order=[6,0,7,1,8,2,9,10,3,4,5,11,12];
  $$('.an-t',an).forEach(tag=>{
    const idx=order.indexOf(Number(tag.dataset.dim));
    tag.style.setProperty('--step',idx);
    tag.classList.add('on');
  });
  $('.an-meter i',an).style.width='100%';
}
/* Preserve the three phases in the Atlas source. Off-screen miniature
   stages sleep, including the library underneath an open drawer. */
let sceneObserver, pausedScenes=false;
function syncSceneMotion(){
  const off=pausedScenes||reduce.matches;
  document.body.classList.toggle('still-skills',off);
  for(const button of $$('.scene-control')){
    button.hidden=reduce.matches;
    button.title=pausedScenes?'Play animations':'Pause animations';
    button.setAttribute('aria-label',button.title);
    button.dataset.paused=String(pausedScenes);
    $('span',button).textContent=pausedScenes?'Play motion':'Pause motion';
  }
  for(const f of $$('.skill-fig')){
    f.classList.toggle('static',off);
    if(off)f.classList.add('on');
  }
}
function forgetScenes(root){
  if(sceneObserver)for(const f of $$('.skill-fig',root))sceneObserver.unobserve(f);
}
function setupScenes(root){
  const figures=$$('.skill-fig',root);
  if(!figures.length)return;
  const control=$('.scene-control',root);
  if(control)control.addEventListener('click',()=>{pausedScenes=!pausedScenes;syncSceneMotion()});
  if(!sceneObserver&&'IntersectionObserver' in window){
    sceneObserver=new IntersectionObserver(changes=>{
      let stage=0;
      for(const {target:f,isIntersecting,intersectionRatio} of changes){
        if(!f.isConnected){sceneObserver.unobserve(f);continue}
        const visible=isIntersecting&&intersectionRatio>.03;
        if(visible&&!f.classList.contains('on')){
          f.style.setProperty('--queue',Math.min(5,stage++)*56+'ms');
          f.classList.add('on');
        }
        f.classList.toggle('playing',visible);
      }
    },{threshold:[0,.04,.16]});
  }
  for(const f of figures){
    const host=f.closest('.directory-entry,.illustrated,.open-model,.skt,.sample,[data-hover-host]')||f;
    function engage(){
      if(reduce.matches||pausedScenes)return;
      if(f.classList.contains('hot'))return;
      f.classList.add('hot');
      for(const a of f.getAnimations({subtree:true})){
        if(!a.animationName)continue;
        if(a.animationName.startsWith('lv'))a.updatePlaybackRate(1.95);
        else if(a.playState==='finished'&&['kMove','kGy','kGx','kDraw'].includes(a.animationName)){
          const start=a.effect.getTiming().delay;
          a.currentTime=start;
          a.playbackRate=.85;
          a.play();
        }
      }
    }
    function leave(){
      f.classList.remove('hot');
      for(const a of f.getAnimations({subtree:true})){
        if(a.animationName?.startsWith('lv'))a.updatePlaybackRate(1);
      }
    }
    host.addEventListener('pointerenter',e=>{if(e.pointerType!=='touch')engage()});
    host.addEventListener('pointerleave',leave);
    host.addEventListener('focusin',engage);host.addEventListener('focusout',leave);
    if(sceneObserver)sceneObserver.observe(f);else f.classList.add('on','playing');
    if(reduce.matches||pausedScenes)f.classList.add('on','static');
  }
  if(control)syncSceneMotion();
}
reduce.addEventListener('change',syncSceneMotion);

function reveal(el){
  if(!el.isConnected)return;
  if(el.classList.contains('fig')){el.classList.add('on');return;}
  el.classList.add('in');
  if(el.classList.contains('anatomy'))attachContext(el);
  if(el.classList.contains('scene')){
    $$('.plate',el).forEach((p,i)=>drawPlate(p,850+i*375));
  }
  if(el.classList.contains('ah-f'))drawPlate($('.plate',el),380);
}
function watch(root=document){
  const elems=$$('.rv:not(.in),.fig:not(.on):not(.skill-fig),.anatomy:not(.in),.timeline:not(.in),.dw:not(.in),.scene:not(.in),.build:not(.in)',root);
  if(reduce.matches || !('IntersectionObserver' in window)){elems.forEach(reveal);return;}
  if(!io) io = new IntersectionObserver((changes,obs)=>{
    for(const entry of changes){
      if(!entry.isIntersecting)continue;
      obs.unobserve(entry.target);
      reveal(entry.target);
    }
  },{threshold:0,rootMargin:'0px 0px -2% 0px'});
  elems.forEach(el=>io.observe(el));
}
function stage(el,rank=0){
  if(!el)return;
  el.classList.add('build');
  el.style.setProperty('--rank',rank);
}
function indexEntries(area){
  const list=area.closest('.directory');
  const first=!list.dataset.shown;
  list.dataset.shown='1';
  if(first)$$('.skill-area',area).forEach(el=>stage(el));
  else area.classList.add('filtered');
}
function setupPage(root){
  connectDiagram($('.hero',root));
  setupScenes(root);
  setupLadder(root);
  $$('.guide-heading,.fd,.kit-sk,.kit-tl,.kit-lists,.about,.directory-lead,.fnext,.library-filter',root).forEach(el=>stage(el));
  $$('.fc',root).forEach((el,i)=>stage(el,i));
  $$('.sample',root).forEach((el,i)=>stage(el,i%4+Math.floor(i/4)));
  $$('.quick-list',root).forEach(list=>$$('.list-item',list).forEach((el,i)=>stage(el,i)));
  $$('.dp-grid',root).forEach(row=>$$('.dp',row).forEach((el,i)=>stage(el,i%4)));
  $$('.fn',root).forEach(el=>el.addEventListener('pointerenter',e=>{
    if(e.pointerType==='mouse')drawPlate($('.plate',el));
  }));
  const art=$('.ah-f',root);
  if(art)art.addEventListener('pointerenter',e=>{
    if(e.pointerType==='mouse')drawPlate($('.plate',art));
  });
}
document.addEventListener('focusin',e=>{
  for(let el=e.target;el&&el!==document.body;el=el.parentElement){
    if(el.matches('.rv:not(.in),.build:not(.in),.anatomy:not(.in),.scene:not(.in)')){
      io?.unobserve(el);reveal(el);
    }
  }
});
function finishMotion(){
  if(!reduce.matches)return;
  io?.disconnect();
  $$('.plate').forEach(el=>activeDrawings.get(el)?.forEach(a=>a.cancel()));
  watch(document);
}
reduce.addEventListener?.('change',finishMotion);

function setupReel(root) {
  const reel=$('.reel',root); if(!reel)return;
  const control=$('[data-pause]',reel);
  control.addEventListener('click',()=>{
    const paused=reel.classList.toggle('paused');
    control.setAttribute('aria-label',paused?'Resume scrolling tools':'Pause scrolling tools');
    $('path',control).setAttribute('d',paused?'M3 1L14 8L3 15Z':'M3 2h3v12H3zm7 0h3v12h-3z');
  });
  reel.addEventListener('focusin',e=>{
    if(e.target.matches('.tl:focus-visible')) e.target.scrollIntoView({block:'nearest',inline:'center'});
  });
  reel.addEventListener('focusout',()=>requestAnimationFrame(()=>{
    if(!reel.querySelector('.tl:focus-visible')) $$('.mq-row',reel).forEach(row=>row.scrollLeft=0);
  }));
}
/* reading progress, and the slim bar that keeps your place */
let ticking = false;
function onScroll() {
  if(document.body.dataset.lv==='skills') trackDirectory();
  const h = document.documentElement, p = h.scrollTop / Math.max(1, h.scrollHeight - h.clientHeight);
  $('.nav-progress i').style.transform = `scaleX(${p})`;
  $('#nav').classList.toggle('scrolled', h.scrollTop > 8);
  const hero = $('.thero');
  const on = !!(hero && $('.nav-ctx').innerHTML && h.scrollTop > hero.offsetHeight - 60);
  if (on !== ctxOn) { ctxOn = on; $('#nav').classList.toggle('ctx', on); }
}
addEventListener('scroll', () => {
  if (ticking) return; ticking = true;
  requestAnimationFrame(() => { onScroll(); ticking = false; });
}, { passive: true });
