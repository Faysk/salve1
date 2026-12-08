import pathlib,threading,http.server,functools,json
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parents[1]/'public'
data=json.loads((root/'catalog.json').read_text(encoding='utf-8'))
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}'
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    for width,height in [(320,640),(390,844),(1280,720)]:
        page=browser.new_page(viewport={'width':width,'height':height},reduced_motion='reduce')
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.route('https://**/*',lambda route:route.abort())
        page.goto(url)
        page.wait_for_selector('.track')
        page.locator('#collection').click()
        assert page.locator('#shareMix').is_disabled()
        page.locator('#back').click()
        for y in [1950,1960,1999,2026]:
            page.locator('#yearSelect').select_option(str(y))
            page.locator('.choose').nth(1).click()
            assert '✓' in page.locator('#yearSelect option[value="'+str(y)+'"]').inner_text()
        page.locator('#yearSelect').select_option('2026')
        page.locator('#undoChoice').click()
        assert page.locator('.selected').count()==0
        assert '✓' not in page.locator('#yearSelect option:checked').inner_text()
        page.locator('.choose').nth(2).click()
        local=page.evaluate("localStorage.getItem('salve1:v2')")
        page.locator('#collection').click()
        page.locator('#shareMix').click()
        assert page.locator('#shareDialog').is_visible()
        assert page.locator('.mix-row').count()==4
        assert page.evaluate("document.querySelector('#mixPoster').width===1080")
        with page.expect_download() as download:
            page.locator('#downloadMix').click()
        png=pathlib.Path(download.value.path()).read_bytes()
        assert png[:8]==b'\x89PNG\r\n\x1a\n' and len(png)>10000
        shared=page.evaluate("mixLink(shownMix)")
        page.goto(shared)
        page.wait_for_selector('#shareDialog[open]')
        assert page.locator('.mix-row').count()==4
        assert page.evaluate("localStorage.getItem('salve1:v2')")==local
        page.locator('#closeShare').click()
        guest=browser.new_page(viewport={'width':width,'height':height})
        guest.route('https://**/*',lambda route:route.abort())
        guest.goto(shared)
        guest.wait_for_selector('#shareDialog[open]')
        assert guest.locator('.mix-row').count()==4
        assert guest.evaluate("localStorage.getItem('salve1:v2')")=='{}'
        assert guest.evaluate("document.documentElement.scrollWidth <= innerWidth")
        guest.goto(url+'/#mix='+ '%E0%A4%A')
        guest.wait_for_selector('#shareDialog[open]')
        assert guest.locator('#copyMix').is_disabled()
        guest.close()
        assert not errors,errors
        print('PASS',width,'PNG, share link, undo, empty state, malformed link, guest preservation',flush=True)
        page.close()
    browser.close()
server.shutdown()
