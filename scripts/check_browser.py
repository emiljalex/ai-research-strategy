"""Optional browser QA: pip install playwright, then playwright install chromium."""
import argparse
from contextlib import contextmanager
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
ROUTES = ['/', '/perspectives/', '/perspectives/ai-moderated-interviews/', '/perspectives/delegated-actions/',
          '/perspectives/when-evidence-changes-a-decision/', '/perspectives/process-provenance/', '/methods/connected-evidence/',
          '/tools/', '/tools/dovetail/', '/tools/compare/', '/tools/monkeylearn/', '/tools/notably/', '/lab/',
          '/lab/rollout-rehearsal/', '/sources/', '/about/']


@contextmanager
def local_site():
    class Quiet(SimpleHTTPRequestHandler):
        def log_message(self, *_):
            pass
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(Quiet, directory=str(ROOT / 'dist')))
    Thread(target=server.serve_forever, daemon=True).start()
    try:
        yield f'http://127.0.0.1:{server.server_port}'
    finally:
        server.shutdown()
        server.server_close()


def verify(origin, browser_path=None, shots=None):
    failed = []
    with sync_playwright() as driver:
        options = {}
        if browser_path:
            options = dict(executable_path=str(Path(browser_path).resolve()), args=['--no-sandbox','--disable-dev-shm-usage','--no-zygote','--use-gl=angle','--use-angle=swiftshader'])
        browser = driver.chromium.launch(**options)
        context = browser.new_context(reduced_motion='reduce')
        page = context.new_page()
        page.on('pageerror', lambda error: failed.append(str(error)))
        page.on('response', lambda response: failed.append(f'{response.status} {response.url}') if response.url.startswith(origin+'/') and response.status >= 400 else None)
        def open_page(route):
            response = page.goto(origin + route, wait_until='load')
            assert response.ok, route
            page.evaluate('document.fonts.ready')
            assert page.locator('h1').count() == 1, route

        for width in [320,390,768,1440]:
            page.set_viewport_size({'width':width,'height':900})
            for route in ROUTES:
                open_page(route)
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), (route, width)
                if shots and route in ['/', '/tools/', '/tools/dovetail/', '/methods/connected-evidence/'] and width in [390,1440]:
                    filename=route.strip('/').replace('/','-') or 'home'
                    page.screenshot(path=str(shots / f'{filename}-{width}.png'))
            print(f'Layout checks passed at {width}px.', flush=True)

        open_page('/tools/')
        assert page.locator('.product-list li').count() == 245
        decoded=page.locator('.product-list img').evaluate_all("""async images => {
            return await Promise.all(images.map(async img => {
                img.loading='eager';
                try { await img.decode(); return img.naturalWidth && img.naturalHeight ? true : img.src; }
                catch { return img.src; }
            }));
        }""")
        assert len(decoded) == 223 and all(v is True for v in decoded), [v for v in decoded if v is not True]
        page.get_by_role('searchbox',name='Search the catalogue').fill('dovetail')
        assert page.locator('.product-line:visible').count()==1
        page.locator('.product-line:visible').click()
        assert page.locator('h1').inner_text() == 'Dovetail'
        page.go_back()
        assert page.locator('input[name=q]').input_value() == 'dovetail'
        page.get_by_role('button',name='Clear filters').click()
        page.locator('select[name=activity]').select_option('domain_collect')
        page.locator('#more-filters summary').click()
        page.locator('select[name=task]').select_option('ai_moderation')
        assert 0 < page.locator('.product-line:visible').count() < 245
        assert page.locator('.product-list li:visible').evaluate_all("els=>els.every(e=>e.dataset.task.split(' ').includes('ai_moderation'))")
        page.locator('input[name=q]').fill('zzzz-no-product-zzzz')
        assert page.locator('#no-tools').is_visible()
        page.get_by_role('button',name='Clear filters').click()
        assert page.locator('.product-line:visible').count()==245
        print('Search, combined filters, direct links, back navigation and all 223 image decodes passed.',flush=True)

        open_page('/tools/compare/?a=maze&b=dscout&view=m03_qualitative')
        views=json.loads((ROOT/'content/atlas/views.json').read_text())
        for key, view in views.items():
            page.locator('select[name=view]').select_option(key)
            page.get_by_text(view['title'],exact=True).filter(visible=True).first.wait_for()
            page.wait_for_function('(title)=>document.querySelector("caption")?.textContent===title',arg=view['title'])
            assert page.locator('.matrix thead a').count()==2
        page.locator('select[name=b]').select_option('maze')
        assert 'different products' in page.locator('#comparison-status').inner_text()
        open_page('/methods/connected-evidence/')
        page.locator('input[value=sample]').uncheck()
        assert 'frequency' in page.locator('#evidence-answer').inner_text()
        for box in page.locator('#evidence-records input').all():
            box.uncheck()
        assert 'No records' in page.locator('#evidence-answer').inner_text()
        assert page.evaluate("matchMedia('(prefers-reduced-motion: reduce)').matches")
        open_page('/')
        page.keyboard.press('Tab')
        assert page.locator('.skip').evaluate('el=>el===document.activeElement')
        page.keyboard.press('Enter')
        assert page.locator('#main').evaluate('el=>el===document.activeElement')
        page.set_viewport_size({'width':320,'height':700})
        menu=page.locator('.mobile-menu > summary');menu.focus();page.keyboard.press('Enter')
        assert page.get_by_role('navigation',name='Mobile navigation').get_by_role('link',name='Tools',exact=True).is_visible()
        assert not failed,failed
        print('All 30 comparisons, evidence revision, keyboard and reduced-motion checks passed.',flush=True)
        browser.close()


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url', help='Public origin, or omit to test the local dist build')
    parser.add_argument('--chromium',help='Optional Chromium executable')
    parser.add_argument('--screenshots',type=Path)
    args=parser.parse_args()
    if args.screenshots:
        args.screenshots.mkdir(parents=True,exist_ok=True)
    if args.url:
        verify(args.url.rstrip('/'), args.chromium, args.screenshots)
    else:
        with local_site() as host:
            verify(host,args.chromium,args.screenshots)
