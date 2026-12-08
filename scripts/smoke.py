import pathlib,threading,http.server,functools,json
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parents[1]/'public'
data=json.loads((root/'catalog.json').read_text(encoding='utf-8'))
assert set(map(int,data))==set(range(1950,2027))
assert all(len(rows)==10 and len(set(r[2] for r in rows))==10 for rows in data.values())
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}'
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    for width,height in [(390,844),(1280,720),(1440,900),(1920,900)]:
        page=browser.new_page(viewport={'width':width,'height':height})
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.route('https://**/*',lambda route:route.abort());page.add_init_script("window.YT={Player:function(frame,config){window.__ytTest=config.events;this.destroy=()=>{};}}");page.goto(url,wait_until='domcontentloaded')
        page.wait_for_selector('.track')
        assert page.locator('.track').count()==10
        assert page.locator('#yearSelect option').count()==77
        assert page.locator('#year').inner_text()=='1950'; boxes=[c.bounding_box() for c in page.locator('.track').all()]; print('LAYOUT',width,height,'top',round(boxes[0]['y']),'fully visible',sum(b['y']+b['height']<=height for b in boxes),flush=True); assert boxes[0]['y']<300; assert sum(b['y']+b['height']<=height for b in boxes)>= (10 if width>=1440 else 5 if width>=1280 else 2)
        page.locator('#next').click()
        assert page.locator('#year').inner_text()=='1951'
        page.locator('#yearSelect').select_option('1999')
        page.locator('.play').nth(0).click()
        assert page.locator('iframe').count()==1
        page.wait_for_function('window.__ytTest!==undefined')
        page.evaluate("window.__ytTest.onAutoplayBlocked()")
        assert 'Pressione play' in page.locator('.preview-status').inner_text()
        page.evaluate("window.__ytTest.onStateChange({data:1})")
        assert 'Tocando' in page.locator('.preview-status').inner_text()
        page.evaluate("window.__ytTest.onError({data:150})")
        assert 'restrita' in page.locator('.preview-status').inner_text()
        assert page.locator('.track.playing .media iframe').count()==1
        first=page.locator('iframe').get_attribute('src')
        page.locator('.play').nth(1).click()
        assert page.locator('iframe').count()==1
        assert page.locator('iframe').get_attribute('src')!=first
        assert 'enablejsapi=1' in page.locator('iframe').get_attribute('src')
        assert page.locator('.track.playing').count()==1
        page.locator('.choose').nth(1).click()
        assert page.locator('#year').inner_text()=='2000'
        assert page.locator('iframe').count()==0
        page.reload(wait_until='domcontentloaded')
        page.wait_for_selector('.track')
        assert page.locator('#year').inner_text()=='2000'
        page.locator('#prev').click(); assert page.locator('.selected').count()==1
        page.locator('#yearSelect').select_option('1962'); page.evaluate("sampleRound(1962,true,'7EnICSVYZSk');render()"); assert page.locator('.track[data-vid="7EnICSVYZSk"] .play').is_disabled(); page.locator('#yearSelect').select_option('2002'); page.evaluate("sampleRound(2002,true,'dDQZrIb4kFw');render()"); page.locator('.track[data-vid=dDQZrIb4kFw] .play').click(); assert 'fJ4a7JHZNG4' in page.locator('iframe').get_attribute('src'); page.locator('.track[data-vid=dDQZrIb4kFw] .choose').click(); assert page.locator('#year').inner_text()=='2003'; page.locator('#prev').click(); assert page.locator('.track.selected[data-vid=dDQZrIb4kFw]').count()==1; page.locator('#yearSelect').select_option('2026')
        assert page.locator('.track').count()==10
        assert page.locator('.play:disabled').count()==0; assert 'Spotify' in page.locator('#source').text_content()
        page.locator('#yearSelect').select_option('2000'); page.route('**/api/ranking?*',lambda route:route.fulfill(json={'year':2000,'total':0,'counts':{}})); page.locator('#rankButton').click(); page.wait_for_selector('.rank-row'); assert page.locator('.rank-row').count()==page.evaluate('data[2000].length'); assert page.locator('#publishVote').is_disabled(); page.locator('#closeRank').click(); page.locator('#soundButton').click(); assert page.locator('#soundButton').get_attribute('aria-pressed')=='true'
        assert page.locator('iframe').count()==0
        assert page.locator('.privacy-link').get_attribute('href')=='/privacy.html'
        page.locator('.play').nth(0).click()
        page.keyboard.press('Escape')
        assert page.locator('iframe').count()==0
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        assert not errors,errors
        print('PASS',width,'year navigation, media switch, persistence, 2026, ranking UI, sound, no overflow',flush=True)
        page.close()
    browser.close()
server.shutdown()
