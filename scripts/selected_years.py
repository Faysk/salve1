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
    for width,height in [(320,640),(1280,720),(1440,900)]:
        page=browser.new_page(viewport={'width':width,'height':height},reduced_motion='reduce')
        page.route('https://**/*',lambda route:route.abort())
        page.goto(url);page.wait_for_selector('.track')
        failures=[]
        for y in range(1950,2027):
            r=page.evaluate("""y=>{const s=document.querySelector('#yearSelect');s.value=String(y);s.dispatchEvent(new Event('change'));const cards=[...document.querySelectorAll('.track')];const longest=cards.reduce((a,b)=>a.querySelector('h3').textContent.length>b.querySelector('h3').textContent.length?a:b);longest.querySelector('.choose').click();move(years.indexOf(y));return {visible:[...$('tracks').children].filter(c=>c.getBoundingClientRect().bottom<=innerHeight+1).length,overflow:document.documentElement.scrollWidth>innerWidth}}""",y)
            if r['overflow'] or (width>=1280 and r['visible']<10):failures.append((y,r))
        assert not failures,(width,failures)
        page.locator('#collection').click()
        page.locator('#shareMix').click()
        assert page.locator('.mix-row').count()==77
        share=page.evaluate("mixLink(shownMix)")
        assert len(share)<4000
        assert page.evaluate("Object.keys(readMix()||{}).length")==0
        page.goto(share);page.wait_for_selector('#shareDialog[open]')
        assert page.locator('.mix-row').count()==77
        print('PASS',width,'77 selected rounds, 77 shared tracks, link length',len(share),flush=True)
        page.close()
    browser.close()
server.shutdown()
