import pathlib,threading,http.server,functools,json
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parents[1]
cat=json.loads((root/'public/catalog.json').read_text(encoding='utf-8'))
pool=json.loads((root/'public/pool.json').read_text(encoding='utf-8'))
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root/'public')))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}'
full={y:(pool[y][-1] if pool[y] else cat[y][-1])[2] for y in cat}
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    for w,h in [(390,844),(1280,720)]:
        page=browser.new_page(viewport={'width':w,'height':h},reduced_motion='reduce')
        page.set_default_timeout(5000);errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.route('https://**/*',lambda route:route.abort())
        page.add_init_script("if(!localStorage.getItem('test-started')){localStorage.setItem('test-started','1');localStorage.setItem('salve1:v2',"+json.dumps(json.dumps(full)) +");}")
        page.goto(url);page.wait_for_selector('.track')
        assert page.evaluate('Object.keys(selected).length')==77
        assert page.locator('.track.selected').get_attribute('data-vid')==full['1950']
        page.locator('#collection').click()
        assert page.locator('#journeyPercent').inner_text()=='100%'
        page.locator('#shareMix').click()
        assert page.locator('.mix-row').count()==77
        shared=page.evaluate('mixLink(shownMix)')
        page.locator('#closeShare').click()
        page.locator('#transferButton').click()
        with page.expect_download() as d:page.locator('#backupExport').click()
        backup=pathlib.Path(d.value.path()).read_bytes()
        assert json.loads(backup)['selection']==full
        with page.expect_download() as d:page.locator('#linkbookExport').click()
        assert pathlib.Path(d.value.path()).read_text(encoding='utf-8').count('<article>')==77
        page.locator('#closeTransfer').click()
        page.locator('#back').click()
        page.route('**/api/ranking?*',lambda route:route.fulfill(json={'year':1950,'total':1,'counts':{full['1950']:1}}))
        page.locator('#rankButton').click();page.wait_for_selector('.rank-row')
        assert page.locator('.rank-row').count()==len(cat['1950'])+len(pool['1950'])
        assert page.locator('.rank-row').first.inner_text().find(pool['1950'][-1][0])>=0
        guest=browser.new_page(viewport={'width':w,'height':h},reduced_motion='reduce')
        guest.route('https://**/*',lambda route:route.abort())
        guest.goto(shared);guest.wait_for_selector('#shareDialog[open]')
        assert guest.locator('.mix-row').count()==77 and guest.evaluate('Object.keys(selected).length')==0
        guest.locator('#closeShare').click();guest.locator('#collection').click();guest.locator('#transferButton').click()
        guest.locator('#backupFile').set_input_files({'name':'test.json','mimeType':'application/json','buffer':backup})
        guest.wait_for_selector('#restoreOptions:not([hidden])')
        guest.locator('#applyRestore').click()
        assert guest.evaluate('selected')==full
        guest.close()
        # Unavailable pool must never erase a previously saved expanded choice.
        page.close()
        failure=browser.new_page()
        failure.route('https://**/*',lambda route:route.abort())
        failure.route('**/pool.json',lambda route:route.fulfill(status=503,body='unavailable'))
        failure.add_init_script("localStorage.setItem('salve1:v2',"+json.dumps(json.dumps(full))+")")
        failure.goto(url)
        failure.wait_for_function("document.getElementById('status').textContent.includes('Não foi possível carregar')")
        assert json.loads(failure.evaluate("localStorage.getItem('salve1:v2')"))==full
        failure.close()
        failure=browser.new_page()
        failure.route('https://**/*',lambda route:route.abort())
        failure.route('**/pool-media-status.json',lambda route:route.fulfill(status=503,body='unavailable'))
        failure.add_init_script("localStorage.setItem('salve1:v2',"+json.dumps(json.dumps(full))+")")
        failure.goto(url)
        failure.wait_for_function("document.getElementById('status').textContent.includes('Não foi possível carregar')")
        assert json.loads(failure.evaluate("localStorage.getItem('salve1:v2')"))==full
        failure.close()
        assert not errors,errors
        print('PASS',w,'77 expanded choices, share, backup/restore, HTML, ranking, failed catalogue load preserves selection',flush=True)
    browser.close()
server.shutdown()