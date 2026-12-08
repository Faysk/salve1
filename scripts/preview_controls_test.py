import pathlib,threading,http.server,functools
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parents[1]/'public'
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}'
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    for w,h in [(320,640),(390,844),(1280,720),(1920,900)]:
        page=browser.new_page(viewport={'width':w,'height':h},reduced_motion='reduce')
        page.set_default_timeout(5000);errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.route('https://**/*',lambda route:route.abort())
        page.add_init_script("window.events=[];window.YT={Player:function(f,c){events.push(c.events);this.destroy=()=>{}}}")
        page.goto(url);page.wait_for_selector('.track')
        page.locator('#yearSelect').select_option('1962')
        page.locator('.play:enabled').first.click()
        page.wait_for_function('events.length===1')
        assert page.locator('.inline-controls button').first.is_disabled()
        page.evaluate('events[0].onError({data:150})')
        assert 'restrita' in page.locator('.preview-status').inner_text()
        page.locator('.inline-controls button').last.click()
        page.wait_for_function('events.length===2')
        assert page.locator('iframe').count()==1
        page.evaluate('events[0].onStateChange({data:0})')
        assert page.locator('iframe').count()==1
        page.evaluate('events[1].onAutoplayBlocked()')
        assert 'Pressione play' in page.locator('.preview-status').inner_text()
        page.locator('.inline-controls button').first.click()
        page.wait_for_function('events.length===3')
        assert page.locator('.inline-controls button').first.is_disabled()
        for i in range(8):
            b=page.locator('.inline-controls button').last
            if b.is_disabled():break
            b.click()
            assert page.locator('iframe').count()==1
        assert page.locator('.inline-controls button').last.is_disabled()
        page.keyboard.press('Escape')
        assert page.locator('iframe').count()==0
        assert not errors,errors
        print('PASS',w,'errors, blocked autoplay, stale callbacks, skipped unavailable media, manual boundaries, Escape',flush=True)
        page.close()
    browser.close()
server.shutdown()