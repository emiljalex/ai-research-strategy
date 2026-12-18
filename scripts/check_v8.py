"""End-to-end guide journeys, old fragments, and every featured comparison."""
import argparse
from contextlib import nullcontext
import re
import json
from playwright.sync_api import expect, sync_playwright
from check_browser import local_site, ROOT
from check_home import check_motion


def check_guide(browser, origin, errors):
    chapters = json.loads((ROOT / 'tests/guide-copy.json').read_text())
    page = browser.new_page()
    page.on('pageerror', lambda exc: errors.append(str(exc)))
    page.set_default_timeout(10000)
    assert page.goto(origin+'/').ok
    find = page.locator
    expect(find('.q-top .eyebrow')).to_have_text('An independent field guide into product research in the age of AI')
    expect(find('main h1')).to_have_text('How is AI changing research?')
    expect(find('.q-p')).to_have_text('Research teams are gaining speed, scale and reach.')
    expect(find('.qf-caption')).to_have_text([c['cap'] for c in chapters.values()])
    expect(find('.qf-caption strong')).to_have_text(['getting shorter', 'unprecedented volumes of information',
                                                  'shape what an organization builds'])
    expect(find('.rs-band h2')).to_have_text('Is your research data ready for AI?')
    expect(find('.rs-band p')).to_have_text('AI relies on what your records preserve.')
    expect(find('.rs-band')).to_have_attribute('href','/ready/')
    expect(find('.rs-button')).to_have_text('Start here')
    expect(find('#changes')).to_have_text('Understanding each change')
    expect(find('#changes strong')).to_have_text('each change')
    expect(find('.fc-gain')).to_have_text([c['home'] for c in chapters.values()])
    expect(find('.fc-catch')).to_have_text(['The catch'+c['catch'] for c in chapters.values()])
    assert not find('.fc ul,.fc-q').count()
    for selector in ('.qf-i', '.q-p a', '.fc-top a', '.fc-go'):
        assert find(selector).evaluate_all('a=>a.map(n=>n.pathname)') == ['/'+k+'/' for k in chapters]
    check_motion(page,origin)
    page.emulate_media(reduced_motion='reduce')
    paths = ['/speed/delegate/','/speed/timing/','/scale/evidence/','/scale/findable/',
             '/reach/provenance/','/reach/strategy/','/reach/impact/']
    find('#nav [data-index]').click()
    assert find('#index .ix-c:not(:first-child) .ix-t > a').evaluate_all('a=>a.map(n=>n.pathname)') == paths
    for key,entry in chapters.items():
        expect(find(f'.ix-a[href="/{key}/"] em')).to_have_text(entry['gain'])
    page.keyboard.press('Escape')
    for key,query in [('speed','parallel investigations'),('scale','business performance'),('reach','where it invests')]:
        find('#nav [data-search]').click()
        find('#search input').fill(query)
        dest = find(f'#search a[href="/{key}/"]')
        expect(dest).to_contain_text(chapters[key]['gain'])
        dest.click()
        expect(find('.ahero h1')).to_have_text(chapters[key]['gain'])
        expect(find('.ahero h1 strong')).to_have_text(chapters[key]['emphasis'])
        expect(find('.sh-list .sh')).to_have_count(4)
        assert find('.fq-list a.qe').evaluate_all('a=>a.map(n=>n.pathname)') == [u for u in paths if u.startswith('/'+key+'/')]
        assert find('.ahero h1 strong').evaluate('el=>+getComputedStyle(el).fontWeight>+getComputedStyle(el.parentNode).fontWeight')
        assert find('.fn-t em').first.inner_text() in [c['gain'] for c in chapters.values()]
    page.close()
    print('Exact homepage copy, chapter emphasis, seven question links in both locations and search passed.',flush=True)


def run(origin, chrome):
    errors = []
    ids = json.loads((ROOT / 'site/rc03/guide/tools.json').read_text())
    products = {p.stem: json.loads(p.read_text())['name'] for p in (ROOT / 'content/atlas/products').glob('*.json')}
    with sync_playwright() as engine:
        browser = engine.chromium.launch(executable_path=chrome)
        check_guide(browser, origin, errors)
        page = browser.new_page(has_touch=True, viewport={'width': 390, 'height': 844})
        page.set_default_timeout(9000)
        page.on('pageerror', lambda exc: errors.append(str(exc)))
        page.on('response', lambda r: errors.append((r.status, r.url)) if r.status >= 400 and r.url.startswith(origin) else None)
        find = page.locator

        def visit(path):
            previous = page.url.split('#')[0]
            response = page.goto(origin + path)
            # A fragment change stays in the document and issues no HTTP request.
            assert (response is not None and response.ok) or (response is None and previous == page.url.split('#')[0]), path
            expect(find('main h1')).to_have_count(1)
            assert page.evaluate('document.fonts.ready.then(() => document.fonts.check(\'600 18px "DM Sans"\'))')
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), path

        visit('/')
        find('.qf-i[href="/speed/"]').tap()
        expect(find('.ahero h1 strong')).to_have_text('explore more questions')
        page.go_back()
        expect(find('.qf-row')).to_be_visible()
        visit('/skills/')
        expect(find('.skill-area')).to_have_count(10)
        find('[data-format="zip"]').tap()
        find('[data-domain]').select_option('0')
        find('.lib-search input').fill('R004')
        card = find('.details-link[data-skill="R004"]')
        expect(card).to_be_visible()
        card.tap()
        panel = find('#drawer')
        expect(panel.locator('#dr-h')).to_contain_text('Organizational Knowledge Gap')
        panel.locator('.open-model').tap()
        panel.locator('.play-model').tap()
        expect(panel.locator('.model-detail .skill-fig')).to_have_class(re.compile(r'playing'))
        tile = panel.locator('[data-skill="R019"]').first
        tile.scroll_into_view_if_needed()
        page.wait_for_timeout(400)
        before = tile.bounding_box()['y']
        tile.tap()
        expect(panel.locator('#dr-h')).to_have_text('Cross-Study Meta-Synthesis')
        panel.locator('.dr-back').tap()
        expect(tile).to_be_focused()
        assert abs(tile.bounding_box()['y'] - before) <= 3, (before, tile.bounding_box())
        panel.locator('.dr-x').tap()
        expect(card).to_be_focused()
        expect(find('.lib-search input')).to_have_value('R004')
        expect(find('[data-domain]')).to_have_value('0')
        expect(find('[data-format="zip"]')).to_have_attribute('aria-pressed','true')
        print('Touch, expansion, replay, R004 → R019 → Back, scroll, focus and all three filters passed.',flush=True)

        page.set_viewport_size({'width':1440,'height':900})
        visit('/skills/')
        find('.scene-control').click()
        expect(find('body')).to_have_class(re.compile('still-skills'))
        find('.scene-control').click()
        target = find('.directory-entry[data-id="R004"] .skill-fig')
        card.hover()
        page.wait_for_function("document.querySelector('[data-id=R004] .skill-fig').classList.contains('hot')")
        card.focus()
        page.keyboard.press('Enter')
        expect(panel.locator('#dr-h')).to_contain_text('Organizational Knowledge Gap')
        page.keyboard.press('Escape')
        expect(card).to_be_focused()
        page.emulate_media(reduced_motion='reduce')
        expect(find('.scene-control')).to_be_hidden()
        expect(target).to_have_class(re.compile(r'\bstatic\b'))
        visit('/#/skills/R004')
        page.reload()
        expect(find('.pn-skill')).to_contain_text('R004')
        panel.locator('[data-skill="R019"]').first.click()
        expect(panel.locator('#dr-h')).to_have_text('Cross-Study Meta-Synthesis')
        page.keyboard.press('Escape')
        expect(panel).to_be_hidden()
        assert page.url == origin + '/skills/'
        for path, selector in [('/#home','.q-hero'),('/#skills','.directory'),('/#craft','.lens-page'),
                               ('/#systems','.lens-page'),('/#influence','.lens-page'),
                               ('/#tools/interviews','.gp-t'),('/#compare/outset,maze','.ct-head'),
                               ('/#perspectives','.essay-index'),('/#article/intervention-lab','.ar .prose'),
                               ('/#rdm/kit','.rdm-dls'),('/sources/#tools','#tools'),
                               ('/lab/#workbench','#workbench'),('/methods/connected-evidence/#exercise','#exercise')]:
            visit(path)
            expect(find(selector).first).to_be_visible()
            assert page.url == origin + path
        group=page.evaluate('TGROUPS.find(group=>group.tools.length>12).k')
        visit('/tools/#tools/'+group)
        find('main [data-panel^="tgall:"]').first.click()
        product=panel.locator('[data-gl] .tchip').first
        query=product.inner_text().strip().split()[0]
        panel.locator('[data-gq]').fill(query)
        product.click()
        panel.locator('.dr-back').click()
        expect(panel.locator('[data-gq]')).to_have_value(query)
        expect(product).to_be_focused()
        page.keyboard.press('Escape')
        expect(panel).to_be_hidden()
        task=page.evaluate('TT.tasks.find(t=>TT.byTask[t.i].some(([,a])=>a[1]===1)).id')
        visit('/tools/?task='+task)
        panel.locator('details.srcs summary').click()
        partial=panel.locator('details.srcs .tchip').first
        partial.click()
        panel.locator('.dr-back').click()
        expect(partial).to_be_visible()
        expect(partial).to_be_focused()
        panel.locator('.dr-x').click()
        expect(panel).to_be_hidden()
        visit('/ready/')
        cells=find('.property-cell')
        assert cells.count() >= 13
        cells.first.focus()
        page.keyboard.press('ArrowRight')
        assert page.evaluate("document.activeElement.classList.contains('property-cell')")
        for i in range(13):
            find(f'.property-cell[data-dim="{i}"]').first.focus()
            expect(find('.property-link')).to_have_attribute('data-dim', str(i))
            find('.property-link').click()
            expect(panel.locator('.pn-dim h2')).to_have_text(page.evaluate('i => DIMS[i].n',i))
            page.keyboard.press('Escape')
            expect(panel).to_be_hidden()
        find('main a[href="/rdm/example/"]').first.click()
        expect(find('[data-rating]').first).to_be_visible()
        page.go_back()
        find('main a[href="/rdm/kit/"]').first.click()
        expect(find('.rdm-dls')).to_be_visible()
        print('Motion, keyboard, legacy entries, 13 readiness properties, example and kit passed.',flush=True)

        visit('/perspectives/the-thursday-decision/')
        find('#nav a[href="/speed/"]').click()
        expect(find('.ahero')).to_be_visible()
        for term, selector, result in [
                ('R004','[data-panel="skill:R004"]','.pn-skill'),
                ('Outset','[data-panel="tool:outset"]','.tp-h'),
                ('The Thursday decision','[href*="#article/thursday-decision"]','.ar-h'),
                ('research data starter kit','[href="/rdm/kit/"]','.rdm-dls')]:
            find('#nav [data-search]').click()
            find('#search input').fill(term)
            find('#search '+selector).first.click()
            expect(find(result).first).to_be_visible()
            if panel.is_visible():
                page.keyboard.press('Escape')
                expect(panel).to_be_hidden()
        visit('/')
        links=page.evaluate("""() => {
          const parser=new DOMParser();
          return Object.keys(TOOLS).map(id=>{
            const doc=parser.parseFromString(PANELS.preview(id),'text/html');
            const [profile,compare]=doc.querySelectorAll('.pk-act a');
            return [id,profile.getAttribute('href'),compare.getAttribute('href'),compare.target];
          });
        }""")
        assert [r[0] for r in links] == ids
        for key,profile,compare,target in links:
            other='maze' if key=='condens' else 'condens'
            assert not target and profile==f'/tools/{key}/' and compare==f'/tools/compare/?a={key}&b={other}'
            visit(compare)
            expect(find('.matrix thead a')).to_have_text([products[key],products[other]])
        visit('/tools/compare/#compare/outset')
        expect(find('.matrix thead a')).to_have_text([products['outset'], products['condens']])
        assert not errors, errors
        print('Four search journeys and all 67 featured comparisons rendered the intended product names.', flush=True)
        browser.close()


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url')
    parser.add_argument('--chromium',default='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
    args=parser.parse_args()
    with nullcontext(args.url.rstrip('/')) if args.url else local_site() as origin:
        run(origin,args.chromium)
