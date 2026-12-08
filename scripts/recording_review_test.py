import pathlib,threading,http.server,functools,json
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parents[1]
cat=json.loads((root/'public/catalog.json').read_text(encoding='utf-8'))
notes=json.loads((root/'public/recording-notes.json').read_text(encoding='utf-8'))
assert sum(map(len,notes.values()))==13
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root/'public')))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}'
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    for w,h in [(390,844),(1280,720)]:
        page=browser.new_page(viewport={'width':w,'height':h},reduced_motion='reduce')
        page.set_default_timeout(5000);errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.route('https://**/*',lambda route:route.abort())
        page.goto(url);page.wait_for_selector('.track')
        page.wait_for_function('Object.keys(recordingNotes).length===11')
        page.locator('#yearDetailsLabel').click()
        for year in range(1950,2027):
            page.evaluate("y=>move(years.indexOf(y))",year)
            assert page.locator('.recording-note').count()==len(notes.get(str(year),[])),year
            assert page.locator('#recordingReview').is_visible()==(str(year) in notes)
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        page.locator('#yearSelect').select_option('1962')
        assert page.get_by_role('link',name='Outra versão: Maysa',exact=False).count()==1
        page.locator('#yearSelect').select_option('1963')
        assert page.get_by_role('link',name='Outra versão: Wilson Simonal',exact=False).get_attribute('href')=='https://www.youtube.com/watch?v=JQf0kHP9dsY'
        page.locator('#playTab').click()
        page.evaluate("sampleRound(1963,true,'QxC4YDslf20');render()")
        assert page.locator('.track[data-vid=QxC4YDslf20] .play').is_disabled()
        page.locator('#yearSelect').select_option('1950')
        page.evaluate("()=>{window.realSet=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(k==='salve1:v2')throw Error('quota');return realSet.call(this,k,v)}}")
        page.locator('.choose').first.click()
        assert page.locator('#year').inner_text()=='1950'
        assert 'Não foi possível salvar' in page.locator('#status').inner_text()
        assert page.evaluate('Object.keys(selected).length')==0
        page.evaluate('()=>{Storage.prototype.setItem=realSet}')
        page.locator('.choose').first.click()
        assert page.locator('#year').inner_text()=='1951'
        page.locator('#prev').click()
        page.evaluate("()=>{Storage.prototype.setItem=function(k,v){if(k==='salve1:v2')throw Error('quota');return realSet.call(this,k,v)}}")
        page.locator('.choose').nth(1).click()
        assert page.evaluate("selected[1950]")==cat['1950'][0][2]
        page.locator('#undoChoice').click()
        assert page.evaluate("selected[1950]")==cat['1950'][0][2]
        assert page.locator('.selected').count()==1
        page.evaluate('()=>{Storage.prototype.setItem=realSet}')
        page.locator('#yearDetailsLabel').click()
        page.locator('#collection').click()
        page.locator('.collection-row button').first.click()
        assert page.locator('#tracks').is_visible() and page.locator('#aboutYear').is_hidden()
        page.locator('#undoChoice').click()
        assert page.evaluate('Object.keys(selected).length')==0
        assert not errors,errors
        print('PASS',w,'77 years of recording notes; external alternatives; storage failure rollback; collection returns to play',flush=True)
        page.close()
    browser.close()
server.shutdown()