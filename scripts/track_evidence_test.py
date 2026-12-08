import pathlib,threading,http.server,functools,json
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parents[1]
cat=json.loads((root/'public/catalog.json').read_text(encoding='utf-8'))
ev=json.loads((root/'public/evidence.json').read_text(encoding='utf-8'))
review=json.loads((root/'docs/chart-reviewed.json').read_text(encoding='utf-8'))
assert sum(map(len,review.values()))==98
assert sum(v['matched'] for v in ev.values())==711
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root/'public')))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}'
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    for w,h in [(320,640),(390,844),(1280,720)]:
        page=browser.new_page(viewport={'width':w,'height':h},reduced_motion='reduce')
        page.set_default_timeout(5000);errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.route('https://**/*',lambda route:route.abort())
        page.goto(url);page.wait_for_selector('.track')
        page.wait_for_function('Object.keys(annualEvidence).length===77')
        page.locator('#yearDetailsLabel').click()
        page.locator('#trackEvidencePanel summary').click()
        for y in range(1950,2027):
            r=page.evaluate("""y=>{move(years.indexOf(y));return {rows:document.querySelectorAll('.track-evidence-row').length,found:document.querySelectorAll('.evidence-found').length,pending:document.querySelectorAll('.evidence-pending').length,links:[...document.querySelectorAll('.track-evidence-refs a')].map(a=>a.href),overflow:document.documentElement.scrollWidth>innerWidth}}""",y)
            n=ev[str(y)]['matched']
            assert r['rows']==10 and r['found']==n and r['pending']==10-n and not r['overflow'],(y,r)
            assert all(a in [s['url'] for s in ev[str(y)]['sources']] for a in r['links']),(y,r)
        page.locator('#yearSelect').select_option('1963')
        assert page.get_by_role('link',name='Ouvir Tito Madi',exact=False).count()==1
        page.locator('#yearSelect').select_option('1962')
        assert page.get_by_role('link',name='Registro da coletânea',exact=False).count()==1
        page.locator('#playTab').click()
        assert page.locator('#trackEvidencePanel').is_hidden()
        assert page.locator('.track').count()==10
        assert not errors,errors
        print('PASS',w,'77 years, per-track evidence, reviewed counts, links, overflow, separate game tab',flush=True)
        page.close()
    browser.close()
server.shutdown()