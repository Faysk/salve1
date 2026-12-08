import pathlib,threading,http.server,functools,json,csv,io,os
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parents[1]
cat=json.loads((root/'public/catalog.json').read_text(encoding='utf-8'))
full={y:rows[0][2] for y,rows in cat.items()}
full['1962']='7EnICSVYZSk'
backup={'format':'salve1-selection','version':1,'year':1950,'selection':full}
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root/'public')))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}'
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    for width,height in [(390,844),(1280,720)]:
        page=browser.new_page(viewport={'width':width,'height':height})
        page.route('https://**/*',lambda route:route.abort())
        page.goto(url);page.wait_for_selector('.track')
        page.locator('#collection').click();page.locator('#transferButton').click()
        page.locator('#backupFile').set_input_files({'name':'full.json','mimeType':'application/json','buffer':json.dumps(backup).encode()})
        page.wait_for_selector('#restoreOptions:not([hidden])')
        page.locator('#applyRestore').click()
        assert json.loads(page.evaluate("localStorage.getItem('salve1:v2')"))==full
        for button in ['backupExport','playlistExport','youtubeExport','textExport']:
            with page.expect_download() as d:page.locator('#'+button).click()
            content=pathlib.Path(d.value.path()).read_text(encoding='utf-8')
            if button=='backupExport':assert json.loads(content)['selection']==full
            if button=='playlistExport':assert len(list(csv.reader(io.StringIO(content))))==78
            if button=='youtubeExport':
                expected=0
                for y,rows in cat.items():
                    r=next(r for r in rows if r[2]==full[y])
                    v=r[4].get('video',r[2]) if len(r)>4 and isinstance(r[4],dict) else r[2]
                    expected+=bool(v)
                assert len(content.splitlines())==expected
            if button=='textExport':assert len(content.splitlines())==77
        axe=pathlib.Path(os.environ['TEMP'])/'salve1-axe-4.10.3'/'package'/'axe.min.js'
        page.add_script_tag(path=str(axe))
        result=page.evaluate("async()=>await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}})")
        assert not result['violations'],[(v['id'],v['nodes'][0]['target']) for v in result['violations']]
        print('PASS',width,'77-year backup, playlist files, omitted missing media, axe checks',flush=True)
        page.close()
    browser.close()
server.shutdown()
