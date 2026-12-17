"""Optional browser QA. Install Playwright, then pass --chromium or run playwright install chromium."""
import argparse
from contextlib import contextmanager
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from threading import Thread
from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
ROUTES = ['/', '/perspectives/', '/perspectives/ai-moderated-interviews/', '/perspectives/delegated-actions/',
          '/perspectives/when-evidence-changes-a-decision/', '/perspectives/process-provenance/',
          '/perspectives/the-missing-decision/', '/perspectives/the-thursday-decision/', '/methods/',
          '/methods/connected-evidence/', '/methods/before-the-budget-closes/', '/methods/map-a-handoff/',
          '/field-notes/', '/field-notes/two-clean-trials/', '/field-notes/when-one-label-moves/',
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
            expect(page.locator('h1')).to_have_count(1)

        for width in [320,390,768,1440]:
            page.set_viewport_size({'width':width,'height':900})
            for route in ROUTES:
                open_page(route)
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), (route, width)
                if shots and route in ['/', '/tools/', '/tools/dovetail/', '/methods/connected-evidence/'] and width in [390,1440]:
                    filename=route.strip('/').replace('/','-') or 'home'
                    page.screenshot(path=str(shots / f'{filename}-{width}.png'))
            print(f'Layout checks passed on {len(ROUTES)} routes at {width}px.', flush=True)

        open_page('/tools/')
        search = page.get_by_role('searchbox', name='Start from a tool you know')
        search.fill('zzzz-no-product-zzzz')
        expect(page.locator('[data-wsug] .sr-none')).to_be_visible()
        search.fill('Dovetail')
        page.locator('[data-wsug] [data-wfocus=dovetail]').click()
        expect(page.locator('[data-wfs] h3')).to_have_text('Dovetail')

        interview_route = '/perspectives/ai-moderated-interviews/'
        task_route = '/tools/?task=ai_moderation'
        open_page(interview_route)
        page.locator(f'a[href="{task_route}"]').click()
        assert page.url == origin + task_route
        expect(page.locator('#drawer #dr-h')).to_have_text('AI moderation')
        page.reload()
        expect(page.locator('#drawer #dr-h')).to_be_visible()
        page.go_back()
        assert page.url == origin + interview_route

        open_page('/tools/dovetail/')
        expect(page.locator('h1')).to_have_text('Dovetail')
        first_source = page.locator('.profile-head a.ref').first
        source_target = first_source.get_attribute('href')
        expect(page.locator(source_target)).to_have_count(1)
        first_source.click()
        assert page.url.endswith(source_target)
        page.get_by_role('link', name='Compare this product').click()
        expect(page.locator('select[name=a]')).to_have_value('dovetail')

        marks = sorted((ROOT / 'assets/brands').glob('*.*'))
        assert len(marks) == 223
        decoded = page.evaluate("""async paths => {
            const failures = [];
            for (let offset = 0; offset < paths.length; offset += 16) {
                const results = await Promise.all(paths.slice(offset, offset + 16).map(async path => {
                    const img = new Image();
                    img.src = '/assets/brands/' + encodeURIComponent(path);
                    try { await img.decode(); }
                    catch { return path; }
                    return img.naturalWidth && img.naturalHeight ? null : path;
                }));
                failures.push(...results.filter(Boolean));
            }
            return failures;
        }""", [path.name for path in marks])
        assert not decoded, decoded
        print('Tools search, legacy task links, profile citations and all 223 catalogue image decodes passed.', flush=True)

        open_page('/tools/compare?left=chatgpt&right=claude')
        assert page.url == origin + '/tools/compare/?left=chatgpt&right=claude'
        expect(page.locator('select[name=a]')).to_have_value('chatgpt')
        expect(page.locator('select[name=b]')).to_have_value('claude')

        open_page('/tools/compare/?a=maze&b=dscout&view=m03_qualitative')
        views=json.loads((ROOT/'content/atlas/views.json').read_text())
        expect(page.locator('select[name=a]')).to_have_value('maze')
        expect(page.locator('select[name=b]')).to_have_value('dscout')
        expect(page.locator('select[name=view]')).to_have_value('m03_qualitative')
        for key, view in views.items():
            page.locator('select[name=view]').select_option(key)
            expect(page.locator('.matrix caption')).to_have_text(view['title'])
            expect(page.locator('.matrix thead a')).to_have_count(2)
            csv_path = f'/data/comparisons/{key}.csv'
            expect(page.locator('#comparison-result a').last).to_have_attribute('href', origin + csv_path)
            assert context.request.get(origin + csv_path).ok, csv_path
        page.locator('select[name=b]').select_option('maze')
        assert 'different products' in page.locator('#comparison-status').inner_text()

        open_page('/methods/connected-evidence/')
        page.locator('input[value=sample]').uncheck()
        assert 'frequency' in page.locator('#evidence-answer').inner_text()
        for box in page.locator('#evidence-records input').all():
            box.uncheck()
        assert 'No records' in page.locator('#evidence-answer').inner_text()
        assert page.evaluate("matchMedia('(prefers-reduced-motion: reduce)').matches")

        open_page('/lab/#workbench')
        initial = page.locator('#lab-action').inner_text()
        page.locator('#interpretation').select_option('hours')
        page.locator('#apply').click()
        expect(page.locator('#lab-action')).to_contain_text('Collect another account')
        expect(page.locator('#history-list li')).to_have_count(1)
        page.locator('#undo').click()
        expect(page.locator('#lab-action')).to_have_text(initial)

        open_page('/lab/rollout-rehearsal/')
        outcome = page.locator('[data-outcome]')
        expect(outcome).to_have_attribute('data-route', 'collect')
        page.locator('[data-packet]').select_option('late')
        expect(outcome).to_have_attribute('data-route', 'revise')
        page.locator('[data-packet]').select_option('timely')
        expect(outcome).to_have_attribute('data-route', 'owner')
        page.locator('[data-sign]').click()
        expect(outcome).to_have_attribute('data-route', 'signed')
        page.locator('[data-scope=day]').click()
        expect(outcome).to_have_attribute('data-route', 'owner')

        open_page('/')
        page.keyboard.press('Tab')
        assert page.locator('.site-skip').evaluate('el=>el===document.activeElement')
        page.keyboard.press('Enter')
        assert page.locator('#app').evaluate('el=>el===document.activeElement')
        page.set_viewport_size({'width':320,'height':700})
        open_page('/methods/')
        page.locator('[data-menu]').focus()
        page.keyboard.press('Enter')
        assert page.locator('#index .ix-lib a[href="/tools/"]').is_visible()
        page.keyboard.press('Escape')
        expect(page.locator('[data-menu]')).to_be_focused()
        assert not failed,failed
        print('All 30 comparisons and CSVs, both Labs, evidence revision, keyboard and reduced-motion checks passed.', flush=True)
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
