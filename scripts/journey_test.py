import pathlib,threading,http.server,functools,json
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parents[1]/'public'
cat=json.loads((root/'catalog.json').read_text(encoding='utf-8'))
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}'
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    for width,height in [(320,640),(390,844),(1280,720)]:
        page=browser.new_page(viewport={'width':width,'height':height},reduced_motion='reduce')
        page.set_default_timeout(5000)
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.route('https://**/*',lambda route:route.abort())
        page.goto(url);page.wait_for_selector('.track')
        page.locator('#collection').click()
        assert page.locator('#journeyPercent').inner_text()=='0%'
        assert page.locator('#journeyShare').is_hidden()
        page.locator('#back').click()
        for y in range(1950,1960):
            page.evaluate("""y=>{move(years.indexOf(y));document.querySelector('.choose').click()}""",y)
        page.locator('#collection').click()
        assert page.locator('#journeyCompleteDecades').inner_text()=='1/8'
        assert page.locator('#journeyRange').inner_text()=='1950–1959'
        assert page.locator('#journeyPercent').inner_text()=='13%'
        page.locator('#collectionEra').select_option('1960')
        assert page.locator('#journeyPercent').inner_text()=='13%'
        page.locator('#back').click()
        page.evaluate("""()=>{for(const y of years){move(years.indexOf(y));document.querySelector('.choose').click()}}""")
        assert page.locator('#results').is_visible()
        assert page.locator('#journeySummary').evaluate("(e)=>e.classList.contains('journey-finished')")
        assert page.locator('#journeyPercent').inner_text()=='100%'
        assert page.locator('#journeyCompleteDecades').inner_text()=='8/8'
        assert page.locator('#journeyRange').inner_text()=='1950–2026'
        assert page.locator('#journeyDecades .journey-decade').count()==8
        assert page.evaluate("summarizeJourney(selected).count")==77
        assert page.evaluate("summarizeJourney(selected).decades.at(-1).total")==7
        page.locator('#journeyShare').click()
        assert page.locator('#shareDialog').is_visible()
        assert page.locator('.mix-row').count()==77
        with page.expect_download() as d:page.locator('#downloadMix').click()
        assert pathlib.Path(d.value.path()).read_bytes()[:8]==b'\x89PNG\r\n\x1a\n'
        page.locator('#closeShare').click()
        page.locator('#back').click()
        page.locator('#undoChoice').click()
        page.locator('#collection').click()
        assert page.locator('#journeyShare').is_hidden()
        assert page.locator('#journeyCompleteDecades').inner_text()=='7/8'
        page.reload();page.wait_for_selector('.track')
        page.locator('#collection').click()
        assert page.locator('#journeyCompleteDecades').inner_text()=='7/8'
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        assert not errors,errors
        print('PASS',width,'empty, partial, filtered, complete, share PNG, undo and reload',flush=True)
        page.close()
    browser.close()
server.shutdown()
