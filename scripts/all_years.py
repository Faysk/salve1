import pathlib,threading,http.server,functools,json
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parents[1]/'public'
data=json.loads((root/'catalog.json').read_text(encoding='utf-8'))
assert len(data)==77 and all(len(r)==10 for r in data.values())
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}'
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    import sys
    sizes=[(320,640),(390,844),(1280,720),(1440,900),(1920,900)]
    for width,height in [v for v in sizes if len(sys.argv)==1 or v[0]==int(sys.argv[1])]:
        page=browser.new_page(viewport={'width':width,'height':height},reduced_motion='reduce')
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.route('https://**/*',lambda route:route.abort())
        page.goto(url,wait_until='domcontentloaded')
        page.wait_for_selector('.track')
        visible_min=10
        overflow=[]
        for y in range(1950,2027):
            result=page.evaluate("""y=>{const s=document.querySelector('#yearSelect');s.value=String(y);s.dispatchEvent(new Event('change'));const cards=[...document.querySelectorAll('.track')];return {count:cards.length,year:document.querySelector('#year').textContent,overflow:document.documentElement.scrollWidth>innerWidth,visible:cards.filter(c=>c.getBoundingClientRect().bottom<=innerHeight+1).length}}""",y)
            assert result['count']==10 and result['year']==str(y) and not result['overflow'],(width,y,result)
            visible=result['visible']
            visible_min=min(visible_min,visible)
            if width>=1280 and visible<10: overflow.append(y)
        for y in (1951,1999,2026):
            page.locator('#yearSelect').select_option(str(y))
            page.locator('.choose').nth(3).click()
        page.locator('#collection').click()
        assert page.locator('.collection-row').count()==3
        assert '3 de 77' in page.locator('#collectionSummary').inner_text()
        page.locator('#collectionEra').select_option('1950')
        assert page.locator('.collection-row').count()==1
        page.locator('#showMissing').check()
        assert page.locator('.collection-row').count()==10
        page.locator('#showMissing').uncheck()
        with page.expect_download() as download:
            page.locator('#exportCsv').click()
        f=download.value.path()
        assert '1951' in pathlib.Path(f).read_text(encoding='utf-8-sig')
        assert '1999' in pathlib.Path(f).read_text(encoding='utf-8-sig')
        assert '2026' in pathlib.Path(f).read_text(encoding='utf-8-sig')
        page.locator('.collection-row button').click()
        assert page.locator('#year').inner_text()=='1951'
        assert page.locator('.selected').count()==1
        page.locator('#collection').click()
        page.locator('#resume').click()
        assert page.locator('#year').inner_text()=='1952'
        assert not overflow,(width,overflow)
        assert not errors,errors
        print('PASS',width,height,'77 rounds; min full cards',visible_min,'desktop short rounds',overflow,'collection CSV and resume',flush=True)
        page.close()
    browser.close()
server.shutdown()
