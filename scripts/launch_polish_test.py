import pathlib,threading,http.server,functools,json
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parents[1]
cat=json.loads((root/'public/catalog.json').read_text(encoding='utf-8'))
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root/'public')))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}'
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    for w,h in [(390,844),(1280,720)]:
        page=browser.new_page(viewport={'width':w,'height':h})
        page.set_default_timeout(5000);errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.route('https://**/*',lambda route:route.abort())
        full={y:rows[0][2] for y,rows in cat.items()}
        full['1962']='7EnICSVYZSk'
        page.add_init_script("localStorage.setItem('salve1:v2',"+json.dumps(json.dumps(full))+");")
        page.goto(url);page.wait_for_selector('.track')
        page.locator('#collection').click();page.locator('#transferButton').click()
        with page.expect_download() as d:page.locator('#linkbookExport').click()
        html=pathlib.Path(d.value.path()).read_text(encoding='utf-8')
        offline=browser.new_page(viewport={'width':w,'height':h},offline=True)
        offline.set_content(html)
        assert offline.locator('article').count()==77
        assert offline.locator('h2').count()==8
        assert offline.locator('script,iframe,img,link').count()==0
        assert offline.locator('article').nth(12).get_by_role('link',name='Buscar no YouTube').count()==1
        assert offline.locator('article').last.get_by_role('link',name='Spotify',exact=True).get_attribute('href').startswith('https://open.spotify.com/track/')
        assert offline.evaluate('document.documentElement.scrollWidth <= innerWidth')
        offline.close()
        page.locator('#closeTransfer').click();page.locator('#back').click()
        page.evaluate("""()=>{window.calls=[];window.pending=[];const f=window.fetch;window.fetch=(u,o)=>{if(String(u).startsWith('/api/vote')){calls.push(JSON.parse(o.body));return new Promise(resolve=>pending.push(resolve))}if(String(u).startsWith('/api/ranking'))return Promise.resolve(new Response(JSON.stringify({year:1950,total:0,counts:{}}),{status:200}));return f(u,o)}}""")
        page.locator('#rankButton').click();page.wait_for_selector('.rank-row')
        page.locator('#publishVote').click()
        assert page.locator('#publishVote').is_disabled() and page.locator('#removeVote').is_disabled()
        page.evaluate("()=>{submitVote(true);submitVote(false)}")
        assert page.evaluate('calls.length')==1
        page.locator('#closeRank').click();page.locator('#yearSelect').select_option('1951');page.locator('#rankButton').click()
        assert page.locator('#removeVote').is_disabled()
        page.evaluate("()=>{pending.shift()(new Response('{}',{status:200}))}")
        page.wait_for_function('!voteBusy')
        assert page.locator('#rankTitle').inner_text().endswith('1951')
        assert 'Voto publicado' not in page.locator('#rankMsg').inner_text()
        page.locator('#removeVote').click()
        assert page.evaluate('calls.length')==2
        assert page.evaluate('calls[1].remove') is True
        page.evaluate("()=>{pending.shift()(new Response('{}',{status:429}))}")
        page.wait_for_function('!voteBusy')
        assert 'Muitas solicitações' in page.locator('#rankMsg').inner_text()
        assert json.loads(page.evaluate("localStorage.getItem('salve1:v2')"))==full
        assert not errors,errors
        print('PASS',w,'77-track offline HTML; exact/search links; serial votes; stale dialog; failure recovery',flush=True)
        page.close()
    browser.close()
server.shutdown()