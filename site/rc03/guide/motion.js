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
// Each opening illustration has its own clock and visibility. Only the
// visitor's pause choice survives a change of route.
let pauseOpening=false, releaseOpening;
function setupOpening(root){
  const hero=$('.q-hero',root);
  if(!hero)return;
  const button=$('.q-motion',hero);
  if(!Element.prototype.animate)return;
  const groups=[];
  const rise='cubic-bezier(.19,.77,.25,1)';
  const life=new AbortController();
  const listen=(el,type,callback)=>el.addEventListener(type,callback,{signal:life.signal});
  const origin='translate(0px,0px)';
  const introMotion=(item,el,frames,delay,duration,easing=rise)=>{
    const a=el.animate(frames,{delay,duration,easing,fill:'backwards'});
    a.id='intro-'+item.key;
    item.entrances.push(a);
  };
  const loop=(item,el,frames,offset,duration)=>{
    const a=el.animate(frames,{delay:offset,duration,iterations:Infinity,easing:'linear'});
    a.id='repeat-'+item.key;
    item.loops.push(a);
  };
  const travel=(item,el,axis,delay,duration,keys)=>{
    const frames=keys.map(([offset,value])=>({
      offset,transform:'translate'+axis+'('+value+'px)',
      easing:'cubic-bezier(.39,0,.46,1)'
    }));
    loop(item,el,frames,delay,duration);
  };
  function trace(item,path,at,ms){
    const len = path.getTotalLength();
    introMotion(item,path,[
      {strokeDasharray:len+' '+len,strokeDashoffset:len},
      {strokeDasharray:len+' '+len,strokeDashoffset:0}
    ],at,ms,'cubic-bezier(.42,0,.34,1)');
  }
  function build(item){
    const {svg,rank,key}=item;
    const start=145+rank*126;
    const object=$('.object',svg);
    const base=object.firstElementChild;
    // Keep the arrows in the plate's local coordinates while it rises.
    introMotion(item,key==='speed'?object:base,[{opacity:.02,transform:'translateY(13px)'},{opacity:1,transform:origin}],start,590);
    // Trace the same rounded, isometric contour as the face.
    const face=base.lastElementChild;
    const edge=face.cloneNode(false);
    edge.setAttribute('fill','none');
    edge.setAttribute('stroke','#fffff7');
    edge.setAttribute('stroke-linecap','round');
    edge.setAttribute('stroke-width','1.75');
    edge.setAttribute('opacity','0');
    edge.setAttribute('class','draw-rim');
    base.append(edge);item.edge=edge;
    trace(item,edge,start+45,750);
    introMotion(item,edge,[{opacity:.98},{opacity:.92,offset:.65},{opacity:0}],start+45,910,'linear');
    if(key==='speed'){
      $$('.fast',svg).forEach((arrow,i)=>{
        const from=-4-2*i;
        introMotion(item,arrow,[{transform:'translateX('+from+'px)',opacity:0},{transform:'translateX(2px)',opacity:1,offset:.75},{transform:'translateX(0)',opacity:1}],start+205+i*118,570);
        // Each chevron runs along its own ground-plane axis.
        travel(item,arrow,'X',start+775+i*174,3620,[
          [0,0],[.137,9.4],[.355,-1.65],[.513,4.25],[.67,-1.3],[.836,4.95],[1,0]
        ]);
      });
    }else if(key==='scale'){
      $$('.multiple',svg).forEach((cube,i)=>{
        const diagonal=Number(cube.style.getPropertyValue('--i'));
        const center=i===4;
        const at=start+136+diagonal*91;
        introMotion(item,cube.previousElementSibling,[{opacity:0},{opacity:1}],start+24,510);
        introMotion(item,cube,[{transform:'translateY(-18px)',opacity:0},{transform:'translateY(1.5px)',opacity:1,offset:.76},{transform:origin,opacity:1}],at,520);
        const strength=center?1.28:1;
        travel(item,cube,'Y',start+656+diagonal*152,4390,[
          [0,0],[.167,-3.7*strength],[.326,0],[.49,-7.65*strength],
          [.66,0],[.825,-4.3*strength],[1,0]
        ]);
      });
    }else{
      const ring=$('.wave',svg);
      const network=ring.parentElement;
      const dashed=ring.nextElementSibling;
      const nodes=$$('.satellite',svg);
      const lines=$$('path',network);
      [...object.children].slice(-2).forEach((el,i)=>introMotion(item,el,[{opacity:0,transform:'translateY(-6px)'},{opacity:1,transform:origin}],start+80+i*85,400));
      introMotion(item,dashed,[{opacity:0},{opacity:.6}],start+375,500);
      lines.forEach((path,i)=>trace(item,path,start+230+i*44,388));
      nodes.forEach((node,i)=>{
        introMotion(item,node,[{opacity:0,transform:'translateY(-10px)'},{opacity:1,transform:origin}],start+468+i*44,398);
        travel(item,node,'Y',start+866+i*118,4540,[
          [0,0],[.125,-2.7],[.25,0],[.379,-3.2],[.5,0],
          [.625,-2.6],[.745,0],[.87,-5.35],[1,0]
        ]);
      });
      // The dashed orbit moves by one full 3+5 dash period so it wraps cleanly.
      loop(item,dashed,[{strokeDashoffset:'0px'},{strokeDashoffset:'-8px'}],start+875,1400);
      loop(item,ring,[
        {transform:'scale(.21)',opacity:0,offset:0},
        {transform:'scale(.39)',opacity:.58,offset:.085},
        {transform:'scale(.85)',opacity:.34,offset:.319},
        {transform:'scale(1.09)',opacity:0,offset:.487},
        {transform:'scale(.21)',opacity:0,offset:.5},
        {transform:'scale(.42)',opacity:.93,offset:.594},
        {transform:'scale(.94)',opacity:.56,offset:.81},
        {transform:'scale(1.12)',opacity:0,offset:1}
      ],start+835,4540);
    }
  }
  function sync(item){
    const on=item.visible&&!document.hidden&&!pauseOpening&&!reduce.matches;
    for(const a of item.entrances){
      if(a.playState==='finished'||a.playState==='idle')continue;
      if(pauseOpening||reduce.matches)a.finish();
      else if(on&&a.playState==='paused')a.play();
      else if(!on&&a.playState==='running')a.pause();
    }
    for(const a of item.loops){
      if(on&&a.playState==='paused')a.play();
      else if(!on&&a.playState==='running')a.pause();
    }
    if(!on)activeDrawings.get(item.svg)?.forEach(a=>a.cancel());
  }
  function clear(item){
    [...item.loops,...item.entrances,...(activeDrawings.get(item.svg)||[])].forEach(a=>a.cancel());
    item.edge?.remove();
    activeDrawings.delete(item.svg);
    item.entrances=[];item.loops=[];
  }
  function update(){
    button.hidden=reduce.matches;
    button.dataset.paused=String(pauseOpening);
    button.title=pauseOpening?'Play animations':'Pause animations';
    button.setAttribute('aria-label',button.title);
    hero.classList.toggle('motion-stopped',pauseOpening||reduce.matches);
    for(const item of groups){
      if(reduce.matches)clear(item);
      else if(!item.loops.length){
        build(item);
        if(pauseOpening||item.seen)item.entrances.forEach(a=>a.finish());
      }
      sync(item);
    }
  }
  const observer='IntersectionObserver' in window?new IntersectionObserver(entries=>{
    if(life.signal.aborted)return;
    for(const entry of entries){
      const item=groups.find(g=>g.svg===entry.target);
      if(!item)continue;
      item.visible=entry.isIntersecting;
      if(item.visible)item.seen=true;
      sync(item);
    }
  }):null;
  $$('.qf-i',hero).forEach((link,rank)=>{
    const svg=$('.plate',link);
    const item={svg,rank,key:FORCE_ORDER[rank],visible:!observer,seen:false,entrances:[],loops:[]};
    groups.push(item); observer?.observe(svg);
    const sources=[link,$('.q-p [href="'+link.getAttribute('href')+'"]',hero)].filter(Boolean);
    const adjust=()=>{
      const engaged=sources.some(node=>node.matches(':focus-visible')||matchMedia('(hover:hover)').matches&&node.matches(':hover'));
      if(link.classList.contains('tracing')===engaged)return;
      link.classList.toggle('tracing',engaged);
      // Trace the rim on hover or focus without replacing a moving object.
      if(engaged&&item.visible&&!document.hidden&&!pauseOpening&&!reduce.matches&&item.edge&&item.entrances.every(a=>a.playState==='finished')){
        const edge=item.edge,len=edge.getTotalLength();
        activeDrawings.get(svg)?.forEach(a=>a.cancel());
        activeDrawings.set(svg,[edge.animate([
          {strokeDasharray:len+' '+len,strokeDashoffset:len,opacity:.89},
          {strokeDasharray:len+' '+len,strokeDashoffset:0,opacity:.84,offset:.76},
          {strokeDasharray:len+' '+len,strokeDashoffset:0,opacity:0}
        ],{duration:860,easing:'ease-out'})]);
      }
    };
    for(const src of sources)for(const type of ['pointerenter','pointerleave','focus','blur'])listen(src,type,adjust);
  });
  listen(button,'click',()=>{pauseOpening=!pauseOpening;update()});
  listen(document,'visibilitychange',()=>groups.forEach(sync));
  listen(reduce,'change',update);
  update();
  releaseOpening=()=>{life.abort();observer?.disconnect();groups.forEach(clear);releaseOpening=null};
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
  if(el.classList.contains('ah-f'))drawPlate($('.plate',el),380);
}
function watch(root=document){
  const elems=$$('.rv:not(.in),.fig:not(.on):not(.skill-fig),.anatomy:not(.in),.timeline:not(.in),.dw:not(.in),.build:not(.in)',root);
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
  setupOpening(root);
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
    if(el.matches('.rv:not(.in),.build:not(.in),.anatomy:not(.in)')){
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
