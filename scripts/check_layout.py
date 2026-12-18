"""Rendered component checks for the guide, retained pages and skill shelves."""
import argparse
from contextlib import nullcontext
from hashlib import sha256
import json
import re

from playwright.sync_api import expect, sync_playwright
from check_browser import local_site, ROOT
from check_home import check_sizes

WIDTHS = (320, 390, 565, 680, 721, 768, 821, 980, 981, 1001, 1280, 1512, 1920)
LENSES = ('/craft/', '/systems/', '/influence/')
PAGES = ['/tools/', '/perspectives/', *LENSES, '/rdm/', '/rdm/methods/', '/rdm/kit/',
         '/rdm/example/', '/rdm/build/']
MEASURE = """async () => {
  await document.fonts.ready;
  const box=e=>e.getBoundingClientRect(), errors=[];
  const all=selector=>[...document.querySelectorAll(selector)];
  const check=(ok,msg)=>{ if(!ok) errors.push(msg) };
  check(document.documentElement.scrollWidth<=innerWidth+1,'horizontal page overflow');
  const gutter=box(document.querySelector('.nav-in'));
  const paras=all('p.lede');
  for (const p of paras) {
    const style=getComputedStyle(p), range=document.createRange();
    range.selectNodeContents(p);
    const parts=[...range.getClientRects()].filter(r=>r.width>0);
    const lines=Math.round(p.clientHeight/parseFloat(style.lineHeight));
    check(style.display==='block' && style.float==='none','lede text flow');
    check(p.clientWidth>=Math.min(225,p.parentElement.clientWidth*.32),'narrow paragraph');
    if(p.innerText.length>55 && lines>1)
      check(parts.some(r=>r.width>p.clientWidth*.55) || p.querySelector('a'),'narrow line boxes');
    for(const a of p.querySelectorAll('a')) {
      check(getComputedStyle(a).display==='inline','split link');
      const t=a.nextSibling;
      if(t?.nodeType===3 && /^[.,]/.test(t.data)) {
        range.setStart(t,0); range.setEnd(t,1);
        check(Math.abs(range.getBoundingClientRect().top-[...a.getClientRects()].at(-1).top)<3,'isolated punctuation');
      }
    }
    if(innerWidth===1512 && p.matches('.pg-h > .lede, .ar-h .lede')){
      if(p.closest('.tl-h')) check(lines===3,'tools intro '+lines);
      if(p.nextElementSibling?.matches('.collection-links'))check(lines===1,'collection intro '+lines);
      if(location.hash==='#article/software-acts')check(lines===2,'article intro '+lines);
    }
  }
  for(const el of all('main > .crumbs,.site > .sec-h,.sec > .sec-h,.site > .pg-h,.art-page > article,.site > .lb,.gp-h')) {
    const r=box(el);
    check(Math.abs(r.left-gutter.left)<2 && Math.abs(r.right-gutter.right)<2,'gutter '+el.className);
  }
  for(const h of all('main h1,.lb-t,.directory-entry h3,.fs-s,.fs-s .tchip,.wl-bar .seg button')) {
    check(h.scrollWidth<=h.clientWidth+2,'clipping '+h.innerText.slice(0,45));
    if(h.matches('h1')) {
      const range=document.createRange();range.selectNodeContents(h);
      for(const r of range.getClientRects())
        check(r.right<=box(h).right+2 && r.left>=box(h).left-2,'heading bounds '+h.innerText);
    }
  }
  for(const card of all('.directory-entry:not([hidden])')) {
    const link=card.querySelector('.details-link'), art=card.querySelector('svg');
    check(box(link).width>=box(card).width-2 && box(art).width>=box(link).width*.55,'tile '+card.dataset.id);
    check(!link.querySelector('a,button'),'nested controls');
  }
  for(const el of all('.essay-index .p-c')) {
    const frame=box(el.firstElementChild);
    check(Math.abs(frame.height-frame.width*10/16)<2,'cover '+el.hash);
    check(Math.abs(box(el.querySelector('.meta')).top-frame.bottom-16)<2,'metadata row '+el.hash);
  }
  function color(s) {return s.match(/[0-9.]+/g).map(Number)}
  function lum(rgb) {
    return rgb.slice(0,3).map(v=>v/255).map(v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4)
      .reduce((sum,v,i)=>sum+v*[.2126,.7152,.0722][i],0);
  }
  let minRatio=100;
  const textSelectors=[
    '.gp-h :is(h1,p,dt,dd,a,.ltag)',
    '.home-opening :is(.eyebrow,h1,h2,h3,.q-p,.qf-caption,.qf-label,.rs-band p,.rs-button)',
    '.home-opening :is(.fc-gain,.fc-catch,.fc-catch small,.fc-go)'
  ];
  for(const item of all(textSelectors.join(','))){
    let node=item, bg, opacity=1;
    for(;node;node=node.parentElement) {
      const s=getComputedStyle(node);opacity*=Number(s.opacity);
      const fill=color(s.backgroundColor);
      if(!bg && (fill[3]??1)===1)bg=fill;
    }
    const fg=color(getComputedStyle(item).color);
    const a=lum(fg.map((v,i)=>v*opacity+bg[i]*(1-opacity))), b=lum(bg);
    const ratio=(Math.max(a,b)+.05)/(Math.min(a,b)+.05);
    if(item.closest('.gp-h'))minRatio=Math.min(minRatio,ratio);
    check(ratio>=4.5 && box(item).height>0,'contrast '+item.innerText+' '+ratio);
  }
  if(document.querySelector('.q-hero')){
    const start=document.querySelector('.rs-band');
    check(start?.pathname==='/ready/' && all('.rs-band').length===1 &&
      !start.parentElement.closest('a') && !start.querySelector('a,button'),'single paper link');
    check(box(start).left>=gutter.left-1 && box(start).right<=gutter.right+1,'paper gutters');
  }
  return {errors, ledes:paras.length, minRatio};
}"""


def visit(page, url):
    page.goto(url)
    page.locator('main h1').first.wait_for()
    page.evaluate('document.fonts.ready')


def layouts(page, origin):
    visit(page, origin + '/perspectives/')
    articles = page.locator('.essay-index a.p-c').evaluate_all('links=>links.map(a=>a.pathname+a.hash)')
    visit(page, origin + '/tools/')
    groups = page.locator('.wl-h[href*="#tools/"]').evaluate_all('links=>links.map(a=>a.pathname+a.hash)')
    assert len(set(groups)) == 12 and len(set(articles)) == 11
    errors, counts, ratios = [], {}, []
    for path in ['/', '/skills/', '/ready/', *PAGES, *articles, *groups]:
        visit(page, origin + path)
        if path == '/':
            expect(page.locator('.q-hero')).to_have_count(1)
            check_sizes(page)
        if path in groups:
            expect(page.locator('.gp-h dd')).to_have_count(3)
        if path in articles:
            expect(page.locator('.ar-h .lede')).to_have_count(1)
        if path == '/ready/':
            assert page.locator('.ready-head').evaluate_all(
                "hs=>new Set(hs.map(h=>getComputedStyle(h).backgroundColor)).size===4")
        for width in WIDTHS:
            page.set_viewport_size(dict(width=width, height=850))
            result = page.evaluate(MEASURE)
            if result['errors']:
                errors.append((path, width, result['errors'][:3]))
            if path in PAGES + articles:
                counts[path] = result['ledes']
            if path in groups:
                ratios.append(result['minRatio'])
    print('Paragraphs', sum(counts.values()), 'on', len(counts), 'views. Minimum group contrast', min(ratios))
    assert len(counts) == 21 and min(counts.values()) and sum(counts.values()) == 38, counts
    assert not errors, (len(errors), errors[:20])
    print('All 11 articles, 12 groups, lens and data pages, skills and CTA passed at', WIDTHS)


def atlas(page, origin):
    for width in (1512, 768, 390, 320):
        page.set_viewport_size(dict(width=width, height=850))
        visit(page, origin+'/tools/')
        for n, name in enumerate(('Affectiva', 'Aaru', 'Glean', 'Dovetail')):
            page.locator('[data-wq]').fill(name)
            page.locator(f'.wl-sug [data-wfocus="{name.lower()}"]').click()
            expect(page.locator('.fs-s')).to_have_count(n)
            expect(page.locator('.fs-me h3')).to_have_text(name)
            assert not page.evaluate(MEASURE)['errors'], (width, name, page.evaluate(MEASURE))
            assert page.evaluate("""()=>{
              const groups=[...document.querySelectorAll('.fs-s')], head=document.querySelector('.fs-me');
              const selected=[...document.querySelectorAll('.wl-t.me')];
              const box=e=>e.getBoundingClientRect();
              return (groups.length || document.querySelector('.fs .dr-note')) &&
                 groups.every(g=>box(g).top>=box(head).bottom && (innerWidth>1000 || Math.abs(box(g).width-box(head).width)<1)) &&
                 (!groups.length || Math.abs(box(groups.at(-1)).right-box(head).right)<2) &&
                 selected.length && selected.every(tile=>box(tile).height===box(tile.firstElementChild).height &&
                 getComputedStyle(tile).marginBottom==='0px');
            }"""), (width, name)
        for tab in page.locator('[data-axis]').all():
            tab.click()
            expect(tab).to_have_attribute('aria-pressed', 'true')
            assert page.locator('.wl-more').evaluate_all("buttons=>buttons.every(b=>getComputedStyle(b).textAlign==='center')")
        page.locator('.fs-x').click()
        expect(page.locator('.fs')).to_have_count(0)
        expect(page.locator('[data-wq]')).to_be_focused()
        page.locator('[data-axis]').first.click()
        toggle=page.locator('.wl-more').first
        toggle.click()
        expect(toggle).to_have_text('Show fewer')
        expect(toggle).to_be_focused()
        toggle.press('Enter')
        expect(toggle).to_have_attribute('aria-expanded','false')
    print('Atlas 0–3 relationships, switching, four axes, Clear and expansion passed')


def options(browser, origin, files=False):
    manifest = json.loads((ROOT/'research-skills/catalog/website-integration.json').read_text())
    skills = {s['id']: s for s in manifest['skills']}
    page = browser.new_page(has_touch=True, viewport={'width':390,'height':844}, accept_downloads=True)
    page.set_default_timeout(6000)
    received, requests, errors = [], [], []
    page.on('download', lambda item: received.append(item.suggested_filename))
    page.on('request', lambda req: requests.append(req.url) if req.url.split('?')[0].endswith(('.zip','.md')) else None)
    page.on('pageerror', lambda error: errors.append(str(error)))
    find = page.locator
    drawer = find('#drawer')
    arrow = find('.skill-download[data-skill=R003]')

    def check_panel(key):
        expect(drawer.locator('.package')).to_be_focused()
        expect(drawer.locator('#dr-h')).to_have_text(skills[key]['name'])
        expect(drawer.locator('.package-id')).to_contain_text(key)
        expect(drawer.locator('.platform-card h4')).to_have_text(['Claude','ChatGPT','Codex','Resources'])
        assert page.evaluate("""() => {
            const box=s=>document.querySelector(s).getBoundingClientRect();
            const d=document.querySelector('.drawer');
            return box('.dr-x').top>=0 && box('.dr-x').bottom<box('.package-title').top &&
              box('.platform-card').top<innerHeight && d.scrollWidth<=d.clientWidth+1;
        }""")
        assert not received and not requests, (received,requests)
        assert len(page.context.pages)==1

    visit(page, origin+'/')
    find('.rs-band').focus()
    expect(find('.rs-band')).to_be_focused()
    expect(find('.rs-band')).to_have_accessible_name(re.compile('Is your research data ready for AI.*Start here'))
    find('.rs-band').tap()
    expect(page).to_have_url(origin+'/ready/')
    visit(page, origin+'/skills/')
    find('[data-format=zip]').tap()
    find('.lib-search input').fill('R003')
    arrow.tap()
    check_panel('R003')
    page.go_back()
    expect(arrow).to_be_focused()
    page.go_forward()
    check_panel('R003')
    drawer.locator('[data-reader=R003]').click()
    expect(drawer.locator('.spec-reader')).to_be_visible()
    page.go_back()
    expect(drawer.locator('[data-reader=R003]')).to_be_focused()
    related = drawer.locator('.pk-rel [data-skill]').first
    key = related.get_attribute('data-skill')
    related.click()
    expect(drawer.locator('#dr-h')).to_have_text(skills[key]['name'])
    drawer.locator('.dr-back').click()
    expect(related).to_be_focused()
    drawer.locator('.dr-x').click()
    expect(arrow).to_be_focused()
    expect(find('.lib-search input')).to_have_value('R003')
    expect(find('[data-format=zip]')).to_have_attribute('aria-pressed','true')
    arrow.press('Enter')
    check_panel('R003')
    page.keyboard.press('Escape')
    expect(arrow).to_be_focused()
    find('.details-link[data-skill=R003]').click()
    expect(drawer.locator('.skill-heading')).to_be_in_viewport()
    assert drawer.locator('.drawer').evaluate('el=>el.scrollTop') == 0
    page.keyboard.press('Escape')
    expect(drawer).to_be_hidden()
    visit(page,origin+'/skills/#/skills/R003')
    expect(drawer.locator('#dr-h')).to_have_text('Assumption Excavator')
    expect(drawer.locator('.skill-heading')).to_be_in_viewport()
    drawer.locator('.dr-x').click()
    expect(drawer).to_be_hidden()
    expect(page).to_have_url(origin+'/skills/')
    for path in LENSES:
        visit(page, origin+path)
        assert find('.directory').count()==0
        trigger=find('main .skill-download').first
        skill=trigger.get_attribute('data-skill')
        trigger.tap()
        check_panel(skill)
        page.keyboard.press('Escape')
        expect(trigger).to_be_focused()
        assert page.url==origin+path
    print('Touch, Enter, Back/Forward, reader, related tile, filter restoration, overview, deep link and all three shelves passed')
    if files:
        visit(page,origin+'/skills/')
        find('[data-format=zip]').click()
        arrow.click()
        check_panel('R003')
        expected=skills['R003']['download']
        for index in range(3):
            action=drawer.locator('a[data-file=zip]').nth(index)
            with page.expect_download(timeout=45000) as event:
                action.click()
            item=event.value
            assert item.suggested_filename==expected['filename']
            assert sha256(item.path().read_bytes()).hexdigest()==expected['sha256']
            print('Deliberate download',index+1,item.suggested_filename,expected['sha256'])
        with page.expect_download() as event:
            drawer.locator('a[data-file=md]').click()
        item=event.value
        assert item.suggested_filename=='R003.md'
        assert item.path().read_bytes()==(ROOT/'dist/assets/rc03/skills/R003.md').read_bytes()
        assert len(received)==4
        print('Explicit Markdown verified byte for byte')
    assert not errors, errors
    page.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--url')
    parser.add_argument('--chromium')
    parser.add_argument('--webkit', action='store_true')
    parser.add_argument('--downloads', action='store_true', help='Exercise real, external release downloads')
    args = parser.parse_args()
    with (nullcontext(args.url.rstrip('/')) if args.url else local_site()) as origin, sync_playwright() as pw:
        browser = pw.webkit.launch() if args.webkit else pw.chromium.launch(executable_path=args.chromium)
        page = browser.new_page(reduced_motion='reduce')
        page.set_default_timeout(5000)
        failures = []
        page.on('pageerror', lambda error: failures.append((page.url,str(error))))
        options(browser, origin, args.downloads)
        atlas(page, origin)
        layouts(page, origin)
        assert not failures, failures
        browser.close()


if __name__ == '__main__':
    main()
