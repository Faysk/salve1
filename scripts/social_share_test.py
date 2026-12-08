import json,pathlib,threading,http.server,functools,io
from PIL import Image
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parents[1]
cat=json.loads((root/'public/catalog.json').read_text(encoding='utf-8'))
mine={'1950':cat['1950'][0][2],'1999':cat['1999'][0][2],'2026':cat['2026'][0][2]}
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root/'public')))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}'
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    for w,h in [(390,844),(1280,720)]:
        page=browser.new_page(viewport={'width':w,'height':h},reduced_motion='reduce')
        page.set_default_timeout(6000);errors=[];writes=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('request',lambda r:writes.append(r.url) if r.method=='POST' else None)
        page.route('https://**/*',lambda route:route.abort())
        page.add_init_script("if(!localStorage.getItem('salve1:v2'))localStorage.setItem('salve1:v2',"+json.dumps(json.dumps(mine))+");")
        page.add_init_script("""window.shareCalls=[];Object.defineProperty(navigator,'share',{value:async d=>shareCalls.push({title:d.title,url:d.url,file:d.files?.[0]?.name||null,type:d.files?.[0]?.type||null})});Object.defineProperty(navigator,'canShare',{value:d=>!!d.files?.length});""")
        page.goto(url);page.wait_for_selector('.track')
        assert page.locator('meta[property="og:image"]').get_attribute('content').endswith('og-salve1-v32.jpg')
        page.locator('#shareSite').click()
        assert page.evaluate('shareCalls[0].url')==url+'/'
        page.locator('#collection').click()
        page.get_by_role('button',name='Compartilhar escolha de 1950').click()
        assert page.locator('#shareTitle').inner_text()=='Compartilhar minha escolha'
        assert page.locator('.mix-row').count()==1
        page.wait_for_function("posterArt.escolha?.complete&&posterArt.escolha.naturalWidth&&posterFile")
        single=page.evaluate('mixLink(shownMix)')
        assert '/escolha.html#mix=' in single
        page.locator('#nativeMix').click()
        assert page.evaluate('shareCalls[1].url')==single
        page.locator('#sharePoster').click()
        assert page.evaluate('shareCalls[2].type')=='image/png'
        assert page.evaluate('shareCalls[2].url')==single
        with page.expect_download() as download:page.locator('#downloadMix').click()
        png=Image.open(download.value.path());assert png.size==(1080,1350)
        if w==1280:png.convert('RGB').resize((432,540)).save(root/'docs/social-single-sample.jpg',quality=84)
        page.locator('#closeShare').click()
        page.locator('#shareMix').click()
        assert page.locator('.mix-row').count()==3
        assert '3 músicas' in page.locator('#mixPoster').get_attribute('aria-label')
        page.wait_for_function("posterArt.trilha?.complete&&posterArt.trilha.naturalWidth&&posterFile")
        multi=page.evaluate('mixLink(shownMix)')
        assert '/trilha.html#mix=' in multi
        with page.expect_download() as download:page.locator('#downloadMix').click()
        png=Image.open(download.value.path());assert png.size==(1080,1350)
        if w==1280:png.convert('RGB').resize((432,540)).save(root/'docs/social-mix-sample.jpg',quality=84)
        guest=browser.new_page(viewport={'width':w,'height':h})
        guest.route('https://**/*',lambda route:route.abort())
        for link,n,kind in [(single,1,'escolha'),(multi,3,'trilha')]:
            guest.goto(link);guest.wait_for_selector('#shareDialog[open]')
            assert guest.locator('.mix-row').count()==n
            assert guest.locator('meta[property="og:image"]').get_attribute('content').endswith('og-'+kind+'-v32.jpg')
            assert guest.evaluate("localStorage.getItem('salve1:v2')")=='{}'
            assert guest.evaluate('document.documentElement.scrollWidth <= innerWidth')
        guest.close()
        assert page.evaluate('selected')==mine and not writes and not errors,(writes,errors)
        print('PASS',w,'native share mocked; distinct previews; single and collection PNG; read-only guests; no POST',flush=True)
        page.close()
    browser.close()
server.shutdown()