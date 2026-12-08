import pathlib,threading,http.server,functools,json
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parents[1]/'public'
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}'
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    for width,height in [(320,640),(390,844),(1280,720),(1920,900)]:
        page=browser.new_page(viewport={'width':width,'height':height},reduced_motion='reduce')
        page.set_default_timeout(3000); errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.route('https://**/*',lambda route:route.abort())
        page.add_init_script("window.YT={Player:function(frame,config){window.ytEvents=config.events;this.destroy=()=>{}}}")
        page.goto(url);page.wait_for_selector('.track')
        page.locator('#yearSelect').select_option('1962')
        first=page.locator('.play:enabled').first
        first.click()
        page.wait_for_function('window.ytEvents!==undefined')
        dock=page.locator('.player-dock')
        assert dock.count()==1 and page.locator('iframe').count()==1
        assert dock.get_by_role('button',name='Anterior').is_disabled()
        src=page.locator('iframe').get_attribute('src')
        page.evaluate('window.ytEvents.onError({data:153})')
        assert 'origem' in dock.locator('.preview-status').inner_text()
        page.evaluate('window.ytEvents.onError({data:100})')
        assert 'privado' in dock.locator('.preview-status').inner_text()
        dock.get_by_role('button',name='Repetir prévia',exact=False).click()
        assert page.locator('iframe').count()==1
        assert page.locator('iframe').get_attribute('src')==src
        dock.locator('.preview-save').click()
        assert dock.locator('.preview-save').get_attribute('aria-pressed')=='true'
        assert page.locator('.track.selected').count()==1
        dock.get_by_role('button',name='Próxima').click()
        assert page.locator('iframe').count()==1
        assert page.locator('iframe').get_attribute('src')!=src
        assert dock.locator('.preview-save').get_attribute('aria-pressed')=='false'
        dock.locator('.preview-save').click()
        assert page.locator('.track.selected').count()==1
        dock.get_by_role('button',name='Anterior').click()
        assert page.locator('iframe').get_attribute('src')==src
        assert dock.locator('.preview-save').get_attribute('aria-pressed')=='false'
        for i in range(9):
            b=dock.get_by_role('button',name='Próxima')
            if b.is_disabled():break
            b.click()
            assert page.locator('iframe').count()==1
        assert dock.get_by_role('button',name='Próxima').is_disabled()
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        box=dock.bounding_box()
        assert box['x']>=-1 and box['x']+box['width']<=width+1,(width,box)
        page.keyboard.press('Escape')
        assert page.locator('iframe').count()==0
        assert page.locator('.track.selected').count()==1
        assert not errors,errors
        print('PASS',width,'retry, errors 100/153, adjacent playable tracks, save, one iframe, keyboard',flush=True)
        page.close()
    browser.close()
server.shutdown()
