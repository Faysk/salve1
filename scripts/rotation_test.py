import pathlib,threading,http.server,functools,json
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parents[1]
cat=json.loads((root/'public/catalog.json').read_text(encoding='utf-8'))
pool=json.loads((root/'public/pool.json').read_text(encoding='utf-8'))
assert sum(map(len,pool.values()))==6833
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root/'public')))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}'
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    for w,h in [(320,640),(390,844),(1280,720),(1440,900),(1920,900)]:
        page=browser.new_page(viewport={'width':w,'height':h},reduced_motion='reduce')
        page.set_default_timeout(5000);errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.route('https://**/*',lambda route:route.abort())
        page.goto(url);page.wait_for_selector('.track')
        for y in range(1950,2027):
            r=page.evaluate("""y=>{move(years.indexOf(y));const a=[...$('tracks').children];return {ids:a.map(c=>c.dataset.vid),visible:a.filter(c=>c.getBoundingClientRect().bottom<=innerHeight+1).length,overflow:document.documentElement.scrollWidth>innerWidth}}""",y)
            ids=r['ids']
            assert len(ids)==len(set(ids))==10 and ids[:5]==[r[2] for r in cat[str(y)][:5]],(y,r)
            assert set(ids)<={r[2] for r in cat[str(y)]+pool[str(y)]} and not r['overflow'],(y,r)
            if w>=1280:assert r['visible']==10,(w,y,r)
        assert page.locator('#shuffleTracks').is_disabled()
        page.locator('#yearSelect').select_option('1999')
        original=page.locator('.track').evaluate_all('(a)=>a.map(e=>e.dataset.vid)')
        page.locator('#shuffleTracks').click()
        changed=page.locator('.track').evaluate_all('(a)=>a.map(e=>e.dataset.vid)')
        assert original[:5]==changed[:5] and set(original[5:])!=set(changed[5:])
        page.locator('#yearDetailsLabel').click();page.locator('#poolPanel summary').click();page.wait_for_selector('.pool-row')
        assert page.locator('.pool-row').count()==len(cat['1999'])+len(pool['1999'])
        candidate=pool['1999'][-1]
        page.locator('#poolSearch').fill(candidate[0])
        page.get_by_role('button',name='Ver no jogo: '+candidate[0]+' — '+candidate[1],exact=True).click()
        card=page.locator('.track[data-vid="'+candidate[2]+'"]')
        assert card.count()==1 and card.is_visible()
        card.locator('.choose').click()
        assert page.locator('#year').inner_text()=='2000'
        page.locator('#prev').click()
        assert card.locator('.choose').get_attribute('aria-pressed')=='true'
        for _ in range(5):
            page.locator('#shuffleTracks').click()
            assert card.count()==1
        page.reload();page.wait_for_selector('.track')
        assert card.count()==1 and card.locator('.choose').get_attribute('aria-pressed')=='true'
        page.locator('#collection').click()
        assert page.locator('#saved').get_by_text(candidate[0],exact=True).count()==1
        assert not errors,errors
        print('PASS',w,'77 rounds, five fixed, no duplicates, rotation, search, expanded selection and reload',flush=True)
        page.close()
    browser.close()
server.shutdown()