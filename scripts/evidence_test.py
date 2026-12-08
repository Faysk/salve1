import pathlib,threading,http.server,functools,json
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parents[1]/'public'
e=json.loads((root/'evidence.json').read_text(encoding='utf-8'))
assert len(e)==77 and sum(x['matched'] for x in e.values())==711
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}'
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    for width,height in [(390,844),(1280,720)]:
        page=browser.new_page(viewport={'width':width,'height':height},reduced_motion='reduce')
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.route('https://**/*',lambda route:route.abort())
        page.goto(url);page.wait_for_selector('.track')
        page.wait_for_function('Object.keys(annualEvidence).length===77')
        page.locator('#yearDetailsLabel').click()
        for y in (1950,1962,1984,1999,2015,2026):
            page.locator('#yearSelect').select_option(str(y))
            assert page.locator('#evidenceList li').count()==len(e[str(y)]['sources'])
            if e[str(y)]['sources']:assert str(e[str(y)]['matched'])+' de 10' in page.locator('#evidenceSummary').inner_text()
            else:assert 'Ainda sem' in page.locator('#evidenceSummary').inner_text()
        page.locator('#yearSelect').select_option('1962')
        page.locator('#playTab').click()
        page.evaluate("sampleRound(1962,true,'7EnICSVYZSk');render()")
        card=page.locator('.track[data-vid="7EnICSVYZSk"]')
        assert card.locator('.original-art').count()==1
        assert 'ARTE EDITORIAL' in card.locator('.art-caption').inner_text()
        assert card.locator('.play').is_disabled()
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        assert not errors,errors
        print('PASS',width,'source counts, year switch, absent evidence, editorial fallback',flush=True)
        page.close()
    browser.close()
server.shutdown()
