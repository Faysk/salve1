"""Test collection integration against staged or public origin; storage stays isolated."""
import argparse,json,threading
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser();p.add_argument('--stage',type=Path,required=True);p.add_argument('--live',action='store_true');a=p.parse_args()
root=a.stage/'public';s=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(root)));threading.Thread(target=s.serve_forever,daemon=True).start()
base='https://salve1.faysk.dev' if a.live else f'http://127.0.0.1:{s.server_port}'
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch()
  for w,h in [(320,740),(390,844),(1280,720),(1440,900)]:
   ctx=b.new_context(viewport={'width':w,'height':h},reduced_motion='reduce')
   ctx.route('**/*',lambda route:route.continue_() if route.request.url.startswith(base) else route.abort())
   page=ctx.new_page();page.goto(base+'/');page.wait_for_selector('.collection-group.anime')
   assert page.locator('#universal-total').inner_text()=='0 de 167 escolhas possíveis'
   assert page.locator('#started-count').inner_text()=='0 de 3 universos iniciados'
   m=json.loads((root/'catalog.json').read_text(encoding='utf-8'))['1950'][0];version=json.loads((root/'games/catalog-index.json').read_text(encoding='utf-8'))['version'];g=json.loads((root/'games/catalog'/version/'2004.json').read_text(encoding='utf-8'))[0]
   page.evaluate("([m,g])=>{localStorage.setItem('salve1:v2',JSON.stringify({1950:m}));localStorage.setItem('salve1:games:v1',JSON.stringify({2004:g}));localStorage.setItem('salve1:animes:preview:v1',JSON.stringify({1986:'dragon-ball-1986',1999:'one-piece-1999',2002:'one-piece-1999'}))}",[m[2],g['id']]);page.reload()
   keys=['salve1:v2','salve1:games:v1','salve1:animes:preview:v1'];before=page.evaluate('keys=>keys.map(k=>localStorage.getItem(k))',keys)
   assert page.locator('#universal-total').inner_text()=='4 de 167 escolhas possíveis'
   assert page.locator('#overall-percent').inner_text()=='2,4%'
   assert page.locator('#anime-progress').inner_text()=='2 de 35 anos salvos'
   assert page.locator('#started-count').inner_text()=='3 de 3 universos iniciados'
   page.locator('#collection-category').select_option('anime');page.locator('#collection-decade').select_option('1980')
   assert page.locator('.collection-group').count()==1
   assert page.locator('.collection-item strong').inner_text()=='Dragon Ball'
   assert page.locator('#collection-filter-status').inner_text()=='1 escolha encontrada'
   assert page.locator('#universal-total').inner_text()=='4 de 167 escolhas possíveis'
   page.locator('#collection-decade').select_option('2020');assert page.locator('.collection-empty').is_visible()
   page.locator('#collection-reset').click();assert page.locator('.collection-group').count()==3
   page.locator('.collection-group.games summary').click();page.locator('.collection-group.games .collection-item strong').wait_for()
   assert page.locator('.collection-group.games .collection-item strong').inner_text()==g['title']
   assert page.locator('.collection-group.games .collection-thumb img').count()==1
   # Test reviewed-media success without relying on third-party network: mock only the known cover URL.
   if g.get('cover') and g['cover'].get('url'):
    page.route(g['cover']['url'],lambda route:route.fulfill(status=200,content_type='image/webp',body=(root/'home/games-art.webp').read_bytes()))
    page.locator('#collection-category').select_option('games')
    page.locator('.collection-thumb img[data-kind=reviewed]').wait_for()
    assert page.locator('.collection-credit').get_attribute('href')==g['cover']['source_page']
    page.locator('#collection-reset').click()
   assert before==page.evaluate('keys=>keys.map(k=>localStorage.getItem(k))',keys)
   page.locator('#theme').click();assert page.locator('html').get_attribute('data-theme')=='light'
   assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
   page.locator('a.anime').click();page.wait_for_url('**/animes/');page.locator('#year').select_option('2002');page.locator('.card .save').first.click()
   page.goto(base+'/');assert page.locator('#anime-progress').inner_text()=='3 de 35 anos salvos'
   assert page.locator('#universal-total').inner_text()=='5 de 167 escolhas possíveis'
   assert page.evaluate('keys=>keys.slice(0,2).map(k=>localStorage.getItem(k))',keys)==before[:2]
   print('PASS collection',w,h,flush=True);ctx.close()
  b.close()
finally:s.shutdown()
