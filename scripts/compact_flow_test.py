import pathlib,threading,http.server,functools,json,sys
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parents[1]/'public'
cat=json.loads((root/'catalog.json').read_text(encoding='utf-8'))
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}'
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    for w,h in [(320,640),(390,844),(1280,720),(1440,900),(1920,900)]:
        if len(sys.argv)>1 and w!=int(sys.argv[1]):continue
        page=browser.new_page(viewport={'width':w,'height':h},reduced_motion='reduce')
        page.set_default_timeout(5000);errors=[];writes=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('request',lambda r:writes.append(r.url) if r.method=='POST' else None)
        page.route('https://**/*',lambda route:route.abort())
        page.add_init_script("window.YT={Player:function(f,c){window.ev=c.events;this.destroy=()=>{}}}")
        page.goto(url);page.wait_for_selector('.track')
        assert page.locator('#aboutYear').is_hidden()
        assert page.locator('iframe').count()==0
        minvis=10;bad=[]
        for y in range(1950,2027):
            r=page.evaluate("""y=>{move(years.indexOf(y));const c=[...$('tracks').children];return {vis:c.filter(e=>e.getBoundingClientRect().bottom<=innerHeight+1).length,overflow:document.documentElement.scrollWidth>innerWidth,media:c[0].querySelector('.media').getBoundingClientRect().height,scroll:document.documentElement.scrollHeight>innerHeight+1}}""",y)
            minvis=min(minvis,r['vis'])
            if r['overflow'] or (w>=1280 and (r['vis']<10 or r['scroll'])):bad.append((y,r))
        print('LAYOUT',w,'min visible',minvis,'failures',bad[:4],flush=True)
        print(page.evaluate("()=>[...document.querySelectorAll(\u0027header,main,.gamebar,.roundhead,.round-tabs,#tracks,.track,footer\u0027)].slice(0,9).map(e=>[e.id||e.className||e.tagName,e.getBoundingClientRect().y,e.getBoundingClientRect().height,getComputedStyle(e).gridTemplateRows])"),flush=True)
        assert not bad,bad[:1]
        page.locator('#yearSelect').select_option('1950')
        page.locator('.play').first.click()
        page.wait_for_function('window.ev!==undefined')
        frame=page.locator('.track.playing .media iframe')
        assert frame.count()==1 and page.locator('.player-dock').count()==0
        box=frame.bounding_box();assert box['width']>=200 and box['height']>=200,box
        assert 'end=' not in frame.get_attribute('src')
        page.locator('.inline-controls button').last.click()
        assert page.locator('iframe').count()==1
        assert page.locator('.track.playing').get_attribute('data-vid')==cat['1950'][1][2]
        page.wait_for_function('window.ev!==undefined')
        page.evaluate('window.ev.onStateChange({data:0})')
        assert page.locator('iframe').count()==0
        assert page.locator('.track.playing').count()==0
        page.locator('.play').first.click()
        page.locator('#yearDetailsLabel').click()
        assert page.locator('#tracks').is_hidden() and page.locator('#aboutYear').is_visible()
        assert page.locator('iframe').count()==0
        page.locator('#playTab').click()
        page.locator('.play').first.click()
        page.locator('.choose').first.click()
        assert page.locator('#year').inner_text()=='1951'
        assert page.locator('iframe').count()==0
        assert json.loads(page.evaluate("localStorage.getItem('salve1:v2')"))['1950']==cat['1950'][0][2]
        page.locator('#prev').click();assert page.locator('.selected').count()==1
        page.locator('.choose').nth(1).click()
        assert page.locator('#year').inner_text()=='1951'
        page.locator('.privacy-link').click()
        page.wait_for_url('**/privacy.html')
        assert page.locator('h1').inner_text()=='Privacidade e mídia'
        page.locator('main a').first.click();page.wait_for_selector('.track')
        assert page.locator('#year').inner_text()=='1951'
        page.locator('#yearSelect').select_option('2026')
        page.locator('.choose').first.click()
        assert page.locator('#results').is_visible()
        assert page.locator('#journeyShare').is_hidden()
        assert len(json.loads(page.evaluate("localStorage.getItem('salve1:v2')")))==2
        assert not errors and not writes,(errors,writes)
        print('PASS',w,'full track, manual navigation, ended stops, tabs, privacy, save/advance, final partial, no writes',flush=True)
        page.close()
    browser.close()
server.shutdown()