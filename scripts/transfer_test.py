import pathlib,threading,http.server,functools,json,csv,io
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
    for width,height in [(320,640),(390,844),(1280,720)]:
        page=browser.new_page(viewport={'width':width,'height':height})
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.route('https://**/*',lambda route:route.abort())
        page.goto(url);page.wait_for_selector('.track')
        page.locator('#collection').click()
        page.locator('#transferButton').click()
        assert page.locator('#playlistExport').is_disabled()
        original={'1950':data['1950'][0][2],'1999':data['1999'][0][2]}
        backup={'format':'salve1-selection','version':1,'year':1950,'selection':original}
        def upload(obj):
            page.locator('#backupFile').set_input_files({'name':'test.json','mimeType':'application/json','buffer':json.dumps(obj).encode()})
        upload(backup)
        page.wait_for_selector('#restoreOptions:not([hidden])')
        assert '2 escolhas válidas' in page.locator('#restoreSummary').inner_text()
        assert page.evaluate("localStorage.getItem('salve1:v2')")=='{}'
        page.locator('#applyRestore').click()
        assert not page.locator('#playlistExport').is_disabled()
        assert json.loads(page.evaluate("localStorage.getItem('salve1:v2')"))==original
        exports={}
        for button in ['backupExport','playlistExport','youtubeExport','textExport']:
            with page.expect_download() as d:page.locator('#'+button).click()
            exports[button]=pathlib.Path(d.value.path()).read_text(encoding='utf-8')
        assert json.loads(exports['backupExport'])['selection']==original
        rows=list(csv.reader(io.StringIO(exports['playlistExport'])))
        assert rows[0]==['Title','Artist'] and len(rows)==3
        assert len(exports['youtubeExport'].splitlines())==2
        assert len(exports['textExport'].splitlines())==2
        newer={'1950':data['1950'][1][2],'2026':data['2026'][0][2]}
        backup['selection']=newer
        upload(backup);page.wait_for_selector('#restoreOptions:not([hidden])')
        assert '1 escolhas diferentes' in page.locator('#restoreSummary').inner_text()
        page.locator('#applyRestore').click()
        merged={**original,'2026':newer['2026']}
        assert json.loads(page.evaluate("localStorage.getItem('salve1:v2')"))==merged
        upload(backup);page.wait_for_selector('#restoreOptions:not([hidden])')
        page.locator('[name=restoreMode][value=replace]').check();page.locator('#applyRestore').click()
        merged['1950']=newer['1950']
        assert json.loads(page.evaluate("localStorage.getItem('salve1:v2')"))==merged
        upload({**backup,'selection':{'1900':'fake'}})
        page.wait_for_function("document.querySelector('#restoreSummary').textContent.includes('desconhecidos')")
        assert page.locator('#restoreOptions').is_hidden()
        assert json.loads(page.evaluate("localStorage.getItem('salve1:v2')"))==merged
        page.locator('#closeTransfer').click()
        page.reload();page.wait_for_selector('.track')
        assert json.loads(page.evaluate("localStorage.getItem('salve1:v2')"))==merged
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        assert not errors,errors
        print('PASS',width,'four exports, preview, merge, explicit replacement, invalid rejection, reload',flush=True)
        page.close()
    browser.close()
server.shutdown()
