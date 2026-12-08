import pathlib,threading,http.server,functools,json
from playwright.sync_api import sync_playwright
root=pathlib.Path(r'E:\Projects\salve1\public')
data=json.loads((root/'catalog.json').read_text(encoding='utf-8'))
assert set(map(int,data))==set(range(1950,2026))
assert all(len(rows)==6 and len(set(r[2] for r in rows))==6 for rows in data.values())
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}'
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    for width in [390,1440]:
        page=browser.new_page(viewport={'width':width,'height':900})
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(url,wait_until='domcontentloaded')
        page.wait_for_selector('.track')
        assert page.locator('.track').count()==6
        assert page.locator('#yearSelect option').count()==77
        assert page.locator('#year').inner_text()=='1950'
        page.locator('#next').click()
        assert page.locator('#year').inner_text()=='1951'
        page.locator('#yearSelect').select_option('1999')
        page.locator('.play').nth(0).click()
        assert page.locator('iframe').count()==1
        first=page.locator('iframe').get_attribute('src')
        page.locator('.play').nth(1).click()
        assert page.locator('iframe').count()==1
        assert page.locator('iframe').get_attribute('src')!=first
        page.locator('.choose').nth(1).click()
        assert page.locator('.selected').count()==1
        assert page.locator('iframe').count()==1
        page.reload(wait_until='domcontentloaded')
        page.wait_for_selector('.track')
        assert page.locator('#year').inner_text()=='1999'
        assert page.locator('.selected').count()==1
        page.locator('#yearSelect').select_option('2026')
        assert page.locator('.track').count()==0
        assert 'validada' in page.locator('#status').inner_text()
        page.locator('#yearSelect').select_option('2000')
        assert page.locator('iframe').count()==0
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        assert not errors,errors
        print('PASS',width,'year navigation, media switch, persistence, pending year, no overflow',flush=True)
        page.close()
    browser.close()
server.shutdown()
