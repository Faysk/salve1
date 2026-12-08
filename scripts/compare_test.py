import pathlib,threading,http.server,functools,json,urllib.parse,os
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parents[1]
cat=json.loads((root/'public/catalog.json').read_text(encoding='utf-8'))
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root/'public')))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}'
def mix(m):return url+'/#mix='+urllib.parse.quote(','.join(y+':'+id for y,id in m.items()),safe='')
mine={'1950':cat['1950'][0][2],'1951':cat['1951'][0][2],'1952':cat['1952'][0][2]}
friend={'1950':mine['1950'],'1951':cat['1951'][1][2],'2026':cat['2026'][0][2]}
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    for width,height in [(320,640),(390,844),(1280,720)]:
        page=browser.new_page(viewport={'width':width,'height':height},reduced_motion='reduce')
        page.set_default_timeout(5000)
        errors=[];writes=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('request',lambda r:writes.append(r.url) if r.method=='POST' else None)
        page.route('https://**/*',lambda route:route.abort())
        page.add_init_script("localStorage.setItem('salve1:v2',"+json.dumps(json.dumps(mine))+")")
        page.goto(url);page.wait_for_selector('.track')
        page.locator('#collection').click();page.locator('#compareButton').click()
        def compare(link):
            page.locator('#friendLink').fill(link)
            page.locator('#compareForm button').click()
        compare(mix(friend))
        assert page.locator('#compareScore').inner_text()=='50%'
        assert page.locator('#compareMatches').inner_text()=='1'
        assert page.locator('#compareOverlap').inner_text()=='2'
        assert page.locator('.compare-row').count()==4
        for kind,n in [('same',1),('different',1),('missing',2),('all',4)]:
            page.locator('#compareFilter').select_option(kind)
            assert page.locator('.compare-row').count()==n
        compare(mix({'2026':friend['2026']}))
        assert page.locator('#compareScore').inner_text()=='—'
        assert page.locator('#compareOverlap').inner_text()=='0'
        compare(mix(mine))
        assert page.locator('#compareScore').inner_text()=='100%'
        for invalid in ['https://example.com/#mix=1950:'+mine['1950'],url+'/#mix=1950:invalid',url+'/#mix=%E0%A4%A',url+'/#mix=1950:'+mine['1950']+',1950:'+mine['1950']]:
            compare(invalid)
            assert page.locator('#compareResults').is_hidden()
            assert page.locator('#compareStatus').inner_text()
        compare(mix(friend))
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        assert json.loads(page.evaluate("localStorage.getItem('salve1:v2')"))==mine
        page.locator('#closeCompare').click()
        page.goto(mix(friend));page.wait_for_selector('#shareDialog[open]')
        page.locator('#compareGuest').click()
        assert page.locator('#compareDialog').is_visible()
        assert page.locator('#compareScore').inner_text()=='50%'
        page.locator('#compareInvite').click()
        assert page.locator('#shareDialog').is_visible()
        assert page.locator('.mix-row').count()==3
        assert json.loads(page.evaluate("localStorage.getItem('salve1:v2')"))==mine
        assert not errors and not writes,(errors,writes)
        print('PASS',width,'overlap, filters, invalid links, no overlap, 100%, guest, sharing, no writes',flush=True)
        page.close()
    browser.close()
server.shutdown()
