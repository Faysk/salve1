import pathlib,threading,http.server,functools,json,statistics,time
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parents[1]
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root/'public')))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}'
report=[]
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    for width,height in [(390,844),(1280,720)]:
        page=browser.new_page(viewport={'width':width,'height':height},reduced_motion='reduce')
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.route('https://**/*',lambda route:route.abort())
        page.add_init_script("window.YT={Player:function(){this.destroy=()=>{}}}")
        t=time.perf_counter();page.goto(url,wait_until='domcontentloaded');page.wait_for_selector('.track');ready=round((time.perf_counter()-t)*1000)
        page.keyboard.press('Tab')
        assert page.evaluate("document.activeElement.classList.contains('skip-link')")
        page.keyboard.press('Enter')
        assert page.evaluate("document.activeElement.id")== 'mainContent'
        page.locator('.play').first.focus();page.keyboard.press('Enter')
        assert page.evaluate("document.activeElement.classList.contains('play')")
        page.keyboard.press('Escape')
        assert page.locator('iframe').count()==0 and page.evaluate("document.activeElement.classList.contains('play')")
        page.locator('.choose').first.focus();page.keyboard.press('Enter')
        assert page.locator('#year').inner_text()=='1951' and page.evaluate("document.activeElement.id")=='year'
        page.locator('#collection').focus();page.keyboard.press('Enter')
        assert page.evaluate("document.activeElement.id")=='collectionTitle'
        page.locator('#shareMix').focus();page.keyboard.press('Enter')
        page.locator('#mixList').focus()
        assert page.evaluate("document.activeElement.id")=='mixList'
        page.keyboard.press('Escape')
        assert not page.locator('#shareDialog').is_visible()
        page.locator('#back').focus();page.keyboard.press('Enter')
        assert page.evaluate("document.activeElement.id")=='year'
        times=[]
        for y in range(1950,2027):
            r=page.evaluate("""y=>{const t=performance.now(),s=document.querySelector('#yearSelect');s.value=String(y);s.dispatchEvent(new Event('change'));document.querySelector('#tracks').getBoundingClientRect();return performance.now()-t}""",y)
            times.append(r)
        assert not errors,errors
        info={'viewport':f'{width}x{height}','local_ready_ms':ready,'round_render_median_ms':round(statistics.median(times),2),'round_render_p95_ms':round(sorted(times)[int(.95*(len(times)-1))],2),'rounds':77,'external_media':'blocked','keyboard':'pass'}
        report.append(info);print(json.dumps(info),flush=True)
        page.close()
    browser.close()
server.shutdown()
(root/'docs/performance-audit.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
