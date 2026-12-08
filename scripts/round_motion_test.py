import pathlib,threading,http.server,functools,json,sys
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parents[1]/'public'
cat=json.loads((root/'catalog.json').read_text(encoding='utf-8'))
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}'
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    for width,height in [(320,640),(390,844),(1280,720),(1920,900)]:
        if len(sys.argv)>1 and width!=int(sys.argv[1]):continue
        page=browser.new_page(viewport={'width':width,'height':height},reduced_motion='reduce')
        page.set_default_timeout(5000); errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.route('https://**/*',lambda route:route.abort())
        page.goto(url);page.wait_for_selector('.track')
        for y in range(1950,2027):
            r=page.evaluate("""y=>{const s=$('yearSelect');s.value=String(y);s.dispatchEvent(new Event('change'));const cards=[...document.querySelectorAll('.track')];cards[0].querySelector('.choose').click();move(years.indexOf(y));const reviewed=[...$('tracks').children];return {stamps:document.querySelectorAll('.choice-stamp').length,stamp:reviewed[0].querySelector('.choice-stamp')?.textContent,anim:$('year').getAnimations().length,visible:reviewed.filter(c=>c.getBoundingClientRect().bottom<=innerHeight+1).length,overflow:document.documentElement.scrollWidth>innerWidth}}""",y)
            assert r['stamps']==1 and 'SALVA' in r['stamp'] and r['anim']==0 and not r['overflow'],(width,y,r)
            if width>=1280:assert r['visible']==10,(width,y,r)
            assert page.evaluate('Object.keys(selected).length')==y-1949
        page.locator('#collection').click();assert page.locator('#journeyPercent').inner_text()=='100%';page.locator('#back').click()
        assert len(json.loads(page.evaluate("localStorage.getItem('salve1:v2')")))==77
        page.locator('.choose').nth(1).click()
        page.locator('#yearSelect').select_option('2026')
        assert page.locator('.track:nth-child(2) .choice-stamp').count()==1
        assert page.locator('.choice-stamp').count()==1
        page.locator('#undoChoice').click()
        assert page.locator('.choice-stamp').count()==0
        page.reload();page.wait_for_selector('.track')
        assert page.locator('.choice-stamp').count()==0
        page.locator('#yearSelect').select_option('1950')
        assert page.locator('.choice-stamp').count()==1
        page.emulate_media(reduced_motion='no-preference')
        page.evaluate("move(1)")
        assert page.evaluate("$('year').getAnimations().length")>=1
        page.evaluate("move(10)")
        assert page.evaluate("$('eraMotif').getAnimations().length")>=1
        assert not errors,errors
        print('PASS',width,'77 years, one stamp, milestone, final completion, undo/reload, reduced motion and transition',flush=True)
        page.close()
    browser.close()
server.shutdown()
