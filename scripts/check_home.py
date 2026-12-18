"""Homepage V4 regression checks shared by the guide and layout journeys."""
import re

from playwright.sync_api import expect

VIEWPORTS = [(320,640),(360,780),(375,812),(390,844),(430,932),(540,820),
             (768,1024),(820,1100),(1024,768),(1280,720),(1280,800),
             (1366,768),(1440,900),(1512,982),(1536,864),(1920,1080),
             (844,390),(667,375),(730,870),(731,870),(1080,900),(1081,900)]
# Check every responsive transition on both sides, including the height constraints.
BOUNDARIES = [(w,900) for limit in (365,380,470,620,680,730,775,820,955,959,980,1080)
              for w in (limit-1,limit,limit+1)] + [(1440,h) for h in (875,876,985,986)]

# Map the entire bounding box of every path back to the rounded square in the
# top face's local coordinates. A convex face containing all four corners
# contains the curved path and every point of its extrusion as well.
CLEARANCE = """() => {
  const svg=document.querySelector('.qf-i .plate-speed');
  const face=svg.querySelector('.object > g:first-child > rect[fill="#ffc516"]');
  const inverse=face.getScreenCTM().inverse(), r=face.rx.baseVal.value;
  if(face.width.baseVal.value!==142 || face.height.baseVal.value!==142 || r!==12)
    throw Error('Unexpected Speed face');
  const arrows=[...svg.querySelectorAll('.fast')];
  if(arrows.length!==3 || svg.querySelector('clipPath,mask')) throw Error('Speed artwork');
  return arrows.map(a=>{
    const paths=[...a.querySelectorAll('path')];
    if(paths.length!==10) throw Error('Missing chevron surfaces');
    let min=Infinity;
    for(const p of paths){
      const matrix=inverse.multiply(p.getScreenCTM()), b=p.getBBox();
      for(const x of [b.x,b.x+b.width])for(const y of [b.y,b.y+b.height]){
        const v=new DOMPoint(x,y).matrixTransform(matrix);
        const dx=Math.abs(v.x)-71+r, dy=Math.abs(v.y)-71+r;
        const d=Math.hypot(Math.max(dx,0),Math.max(dy,0))+Math.min(Math.max(dx,dy),0)-r;
        min=Math.min(min,-d);
      }
    }
    return min;
  });
}"""

GEOMETRY = """async () => {
  await document.fonts.ready;
  await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
  const get=s=>document.querySelector(s), all=s=>[...document.querySelectorAll(s)];
  const b=e=>e.getBoundingClientRect(), mid=e=>b(e).left+b(e).width/2;
  const near=(x,y)=>Math.abs(x-y)<1.5;
  const problems=[], check=(ok,msg)=>{if(!ok)problems.push(msg)};
  const h=get('.q-hero h1'), ai=get('.q-ai'), heavy=h.lastElementChild;
  const mobile=innerWidth<=730;
  check(document.documentElement.scrollWidth<=innerWidth+1,'page overflow');
  check([h,ai,heavy].map(e=>getComputedStyle(e).fontWeight).join()==='200,975,975','headline weights');
  check([h,ai,heavy].every(e=>getComputedStyle(e).fontFamily.includes('DM Sans')),'typeface');
  check([200,975].every(w=>document.fonts.check(w+' 48px "DM Sans"')),'loaded weights');
  const aiStyle=getComputedStyle(ai);
  check(Math.abs(parseFloat(aiStyle.letterSpacing)/parseFloat(aiStyle.fontSize)+.012)<.001,'AI tracking');
  check(near(b(h).height,2*parseFloat(getComputedStyle(h).lineHeight))&&
    getComputedStyle(ai).display==='inline'&&getComputedStyle(heavy).display==='block','two lines');
  check(near(mid(h),innerWidth/2),'heading center');
  const links=all('.qf-i'), lines=all('.rs-join b'), band=get('.rs-band');
  check(links.length===3 && lines.length===3 && all('.rs-band').length===1,'link count');
  check(b(band).top>=b(get('.qf-row')).bottom-1 && near(mid(band),innerWidth/2),'paper position');
  check(b(get('.rs-button')).height>=44 && b(get('.rs-button')).right<=b(band).right,'paper button');
  const pitch=innerWidth<=620?10:innerWidth<=775?12:15;
  for(const [i,a] of links.entries()){
    const art=a.querySelector('.plate'), txt=a.querySelector('.qf-description'), cap=a.querySelector('.qf-caption');
    const dots=getComputedStyle(a.querySelector('.rs-stage'),'::before');
    check(dots.backgroundSize.split(' ')[0]===pitch+'px' && dots.backgroundImage.includes('119, 111, 98') &&
      dots.backgroundImage.includes('0.8px') && dots.backgroundImage.includes('1px') &&
      dots.maskImage.includes('36%') && dots.maskImage.includes('98%'),'dots '+i);
    check(Math.abs(b(art).width/b(art).height-310/172)<.01 && b(art).left>=0 && b(art).right<=innerWidth,'art '+i);
    check(b(cap).width>0 && cap.scrollWidth<=cap.clientWidth+1 && cap.scrollHeight<=cap.clientHeight+1 &&
      parseFloat(getComputedStyle(cap).fontSize)>=15 && getComputedStyle(cap).visibility==='visible','caption '+i);
    if(innerWidth>=1280 && innerHeight>=720)
      check(Math.round(b(cap).height/parseFloat(getComputedStyle(cap).lineHeight))===3,'line count '+i);
    if(mobile){
      check(!b(lines[i]).width && b(art).right<b(txt).left &&
        (!i || b(a).top>b(links[i-1]).bottom),'mobile rows '+i);
    }else{
      check(near(mid(art),mid(lines[i])) && near(b(lines[i]).bottom,b(band).top) &&
        near(mid(art),mid(txt)) && b(art).bottom<b(txt).top && b(lines[i]).top>b(cap).bottom,'leader '+i);
    }
  }
  for(const sel of ['.fc-top','.fc-base','.fc-go']){
    const els=all('.hc-forces '+sel);
    check(els.length===3 && els.every(e=>b(e).width>0 && e.scrollWidth<=e.clientWidth+1 &&
      (mobile || near(b(e).top,b(els[0]).top))),'cards '+sel);
  }
  check(all('.fc-base').every(e=>getComputedStyle(e).backgroundColor==='rgba(0, 0, 0, 0)' &&
    getComputedStyle(e.parentElement).backgroundColor==='rgb(255, 255, 255)'),'white card base');
  check(all('.fc-top').every(e=>getComputedStyle(e).backgroundColor===getComputedStyle(e.parentElement).borderTopColor),'outline');
  return problems;
}"""


def check_sizes(page):
    for width,height in dict.fromkeys(VIEWPORTS + BOUNDARIES):
        page.set_viewport_size(dict(width=width, height=height))
        problems=page.evaluate(GEOMETRY)
        assert not problems,(width,height,problems)
        margins=page.evaluate(CLEARANCE)
        assert min(margins)>8,(width,margins)
    print('Opening typography, captions, dots, connectors, Speed margins and cards passed at',
          len(set(VIEWPORTS + BOUNDARIES)), 'viewport sizes.',flush=True)


def check_extremes(page):
    # Seek the actual Web Animations effects, including the delayed entry of
    # each arrow. The travel curves are monotone between their keyframes.
    result=page.evaluate('''() => {
      const measure='''+CLEARANCE+''';
      const svg=document.querySelector('.plate-speed');
      const moves=svg.getAnimations({subtree:true}).filter(a=>a.id.endsWith('-speed'));
      const arrows=moves.filter(a=>a.effect.target.matches('.fast'));
      const bounds=[], states=moves.map(a=>[a.currentTime,a.playState]);
      const loop=arrows.filter(a=>a.id==='repeat-speed');
      const entrance=arrows.filter(a=>a.id==='intro-speed');
      if(loop.length!==3||entrance.length!==3)throw Error('Expected three entries and loops');
      moves.forEach(a=>a.pause());
      for(const ms of [0,145,350,468,586,735,900,1156]){
        moves.forEach(a=>a.currentTime=ms); bounds.push(measure());
      }
      for(const offset of [0,.137,.355,.513,.67,.836,1]){
        loop.forEach(a=>a.currentTime=a.effect.getTiming().delay+3620*offset);
        bounds.push(measure());
      }
      moves.forEach((a,i)=>{a.currentTime=states[i][0];if(states[i][1]==='running')a.play()});
      return {margin:Math.min(...bounds.flat()),entry:entrance.map(a=>a.effect.getKeyframes()[0].transform)};
    }''')
    assert result['margin']>8 and result['entry']==['translateX(-4px)','translateX(-6px)','translateX(-8px)'],result
    return result['margin']


def check_motion(page, origin):
    page.set_viewport_size(dict(width=1440, height=900))
    page.emulate_media(reduced_motion='no-preference')
    page.goto(origin+'/', wait_until='domcontentloaded')
    page.locator('.q-motion').wait_for()
    margin = check_extremes(page)
    print('All 30 Speed paths cleared the face at eight entry times and seven travel keys. Minimum margin', margin, flush=True)
    page.evaluate('document.fonts.ready')
    page.wait_for_timeout(2100)
    # Measure the live DOM long enough for the longest animation to loop three times.
    sample = page.evaluate('''async () => {
      const measure='''+CLEARANCE+''';
      const get=s=>[...document.querySelectorAll(s)];
      const groups=['.fast','.multiple','.satellite','.wave','.wave + ellipse'].map(s=>get('.qf-i '+s));
      const loops=document.getAnimations().filter(a=>a.id.startsWith('repeat-'));
      const timings=loops.map(a=>a.effect.getTiming().duration).sort((a,b)=>a-b);
      const fixed=get('.qf-i .object > g:first-child, .qf-caption, .rs-band, .q-hero h1');
      const positions=()=>fixed.map(el=>{const r=el.getBoundingClientRect();return [r.x,r.y,r.width,r.height]});
      const start=performance.now(), anchor=JSON.stringify(positions());
      const state=groups.map(()=>({last:'',changes:0,still:0,longest:0}));
      let samples=0,min=Infinity;
      while(performance.now()-start<15500){
        await new Promise(r=>setTimeout(r,145));
        if(JSON.stringify(positions())!==anchor)throw Error('Platform or content shifted');
        min=Math.min(min,...measure()); samples++;
        groups.forEach((els,i)=>{
          const value=els.map(el=>{const s=getComputedStyle(el);return [s.transform,s.opacity,s.strokeDashoffset]}).join();
          const st=state[i];
          if(value===st.last){st.still++;st.longest=Math.max(st.still,st.longest)}
          else{st.last=value;st.changes++;st.still=0}
        });
      }
      return [samples,min,timings,state.map(s=>[s.changes,s.longest])];
    }''')
    samples, minimum, timings, changes = sample
    assert timings == [1400]+[3620]*3+[4390]*9+[4540]*7, timings
    assert samples >= 50 and minimum > 8 and all(c > samples*.85 and gap < 4 for c,gap in changes), sample
    print('15.5 seconds of movement after entrance. Samples, minimum, timings, changes and longest rests',sample,flush=True)
    link = page.locator('.qf-i').first
    control = page.locator('.q-motion')
    loops = "()=>document.getAnimations().filter(a=>a.id.startsWith('repeat-'))"
    def playing(value):
        state='running' if value else 'paused'
        page.wait_for_function(f"()=>{{const a=({loops})();return a.length===20 && a.every(x=>x.playState==='{state}')}}")
    playing(True)
    for width,height in VIEWPORTS:
        page.set_viewport_size(dict(width=width,height=height))
        assert min(page.evaluate(CLEARANCE))>8, width
    page.set_viewport_size(dict(width=1440,height=900))
    for selector in ['.q-p a','.qf-i']:
        for i in range(3):
            page.locator(selector).nth(i).hover()
            expect(page.locator('.qf-i').nth(i)).to_have_class(re.compile('tracing'))
            playing(True)
            assert min(page.evaluate(CLEARANCE))>8
    page.mouse.move(1,1)
    page.locator('.q-p a').last.focus()
    page.keyboard.press('Tab')
    expect(link).to_be_focused()
    assert link.evaluate("e=>e.matches(':focus-visible') && getComputedStyle(e).outlineStyle!=='none'")
    assert min(page.evaluate(CLEARANCE))>8
    control.click()
    expect(control).to_have_accessible_name('Play animations')
    playing(False)
    page.wait_for_timeout(100)
    times = '()=>('+loops+')().map(a=>a.currentTime)'
    stopped=page.evaluate(times)
    page.wait_for_timeout(260)
    assert page.evaluate(times)==stopped and min(page.evaluate(CLEARANCE))>8
    page.keyboard.press('Space')
    playing(True)
    page.wait_for_timeout(200)
    assert all(a>b for a,b in zip(page.evaluate(times),stopped))
    page.evaluate('scrollTo(0,document.body.scrollHeight)')
    playing(False)
    page.evaluate('scrollTo(0,0)')
    playing(True)
    page.emulate_media(reduced_motion='reduce')
    expect(control).to_be_hidden()
    page.wait_for_function('()=>('+loops+')().length===0')
    assert min(page.evaluate(CLEARANCE))>8
    page.emulate_media(reduced_motion='no-preference')
    playing(True)
    for _ in range(4):
        page.evaluate("location.hash='/speed'")
        expect(page.locator('.ahero')).to_be_visible()
        assert not page.evaluate(times)
        page.evaluate("location.hash='/home'")
        playing(True)
        expect(page.locator('.draw-rim')).to_have_count(3)
    print('Hover, focus, pause/resume, offscreen, media changes and four route cycles passed.',flush=True)
