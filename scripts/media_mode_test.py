import pathlib,threading,http.server,functools,json
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parents[1]
a=json.loads((root/'docs/thumbnail-audit.json').read_text(encoding='utf-8'))
assert len(a['results'])==770
assert sum(r['status']=='http_ok' for r in a['results'].values())==768
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root/'public')))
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
        page.locator('#yearSelect').select_option('1981')
        page.evaluate("sampleRound(1981,true,'pJj0e3thbkU');render()")
        card=page.locator('.track[data-vid="pJj0e3thbkU"]')
        assert 'EPOIS5taqA8' in card.locator('.links a').first.get_attribute('href')
        card.locator('.choose').click()
        page.locator('#yearSelect').select_option('1981')
        saved=page.evaluate("localStorage.getItem('salve1:v2')")
        page.locator('#yearDetailsLabel').click()
        page.locator('#imageMode').select_option('editorial')
        page.locator('#playTab').click()
        assert page.locator('.original-art').count()==10
        assert page.locator('.track img').count()==0
        assert page.locator('.selected').count()==1
        assert page.evaluate("localStorage.getItem('salve1:v2')")==saved
        page.reload();page.wait_for_selector('.track')
        assert page.locator('.original-art').count()==10
        assert page.locator('#imageMode').input_value()=='editorial'
        for y in range(1950,2027):
            r=page.evaluate("""y=>{const s=document.querySelector('#yearSelect');s.value=String(y);s.dispatchEvent(new Event('change'));return {arts:document.querySelectorAll('.original-art').length,imgs:document.querySelectorAll('.track img').length,visible:[...document.querySelectorAll('.track')].filter(c=>c.getBoundingClientRect().bottom<=innerHeight+1).length,overflow:document.documentElement.scrollWidth>innerWidth}}""",y)
            assert r['arts']==10 and r['imgs']==0 and not r['overflow'],(y,r)
            if width>=1280:assert r['visible']==10,(y,r)
        page.locator('.play').first.click()
        assert page.locator('iframe').count()==1
        page.evaluate("Object.defineProperty(document,'hidden',{value:true,configurable:true});document.dispatchEvent(new Event('visibilitychange'))")
        assert page.locator('iframe').count()==0
        page.locator('#yearDetailsLabel').click()
        page.locator('#imageMode').select_option('video')
        assert page.locator('.track img').count()==10
        assert not errors,errors
        print('PASS',width,'77 rounds editorial mode, persisted preference and selection, official link, preview stop',flush=True)
        page.close()
    browser.close()
server.shutdown()
