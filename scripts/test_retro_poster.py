"""Verify both poster modes and formats, no public API writes."""
import argparse,json,threading
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
from PIL import Image
p=argparse.ArgumentParser();p.add_argument('--stage',type=Path,required=True);p.add_argument('--live',action='store_true');a=p.parse_args()
root=a.stage/'public'
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
s=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root)));threading.Thread(target=s.serve_forever,daemon=True).start()
base='https://salve1.faysk.dev' if a.live else f'http://127.0.0.1:{s.server_port}'
m=json.loads((root/'catalog.json').read_bytes())['1950'][0];v=json.loads((root/'games/catalog-index.json').read_bytes())['version'];g=json.loads((root/'games/catalog'/v/'2004.json').read_bytes())[0]
keys=['salve1:v2','salve1:games:v1','salve1:animes:preview:v1']
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch()
  for w,h in [(320,740),(390,844),(1280,720),(1440,900)]:
   ctx=b.new_context(viewport={'width':w,'height':h},accept_downloads=True,reduced_motion='reduce')
   ctx.route('**/*',lambda route:route.continue_() if route.request.url.startswith(base) and route.request.method=='GET' else route.abort())
   page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(base+'/')
   page.wait_for_selector('.collection-group.anime');assert page.locator('#collection-poster').is_disabled()
   capacity=page.evaluate('132+window.SALVE_ANIME_CATALOG.years.length')
   page.evaluate("([m,g])=>{localStorage.setItem('salve1:v2',JSON.stringify({1950:m}));localStorage.setItem('salve1:games:v1',JSON.stringify({2004:g}));localStorage.setItem('salve1:animes:preview:v1',JSON.stringify({1986:'dragon-ball-1986',1999:'one-piece-1999'}))}",[m[2],g['id']]);page.reload()
   before=page.evaluate('keys=>keys.map(k=>localStorage.getItem(k))',keys)
   page.locator('#collection-category').select_option('anime');page.locator('#collection-decade').select_option('1980')
   if w==320:page.route('**/home/panorama.webp',lambda route:route.abort())
   page.locator('#collection-poster').click()
   for mode in ['retro','collection']:
    page.locator('#collection-poster-type').select_option(mode)
    for fmt,size in [('feed',(1080,1350)),('story',(1080,1920))]:
     page.locator('#collection-poster-format').select_option(fmt)
     page.locator('#collection-poster-save:enabled').wait_for(timeout=20000)
     c=page.locator('#collection-poster-preview canvas')
     assert c.evaluate('e=>[e.width,e.height]')==list(size)
     label=c.get_attribute('aria-label')
     if mode=='retro':assert f'Minha retrospectiva: 4 de {capacity} escolhas; 4 anos distintos' in label and '1950: 1 de 10' in label
     else:assert 'Músicas 1 de 77' in label and 'Games 1 de 55' in label and 'Animes 2 de ' in label
     with page.expect_download() as downloaded:page.locator('#collection-poster-save').click()
     assert downloaded.value.suggested_filename=='salve1-'+('retrospectiva' if mode=='retro' else 'colecao')+'-'+fmt+'.png'
     with Image.open(downloaded.value.path()) as im:
      assert im.size==size and im.format=='PNG'
      assert len(im.getcolors(10000000))>1000
     assert page.locator('#collection-poster-dialog').evaluate('e=>e.getBoundingClientRect().width<=innerWidth && e.scrollWidth<=e.clientWidth')
   page.keyboard.press('Escape');page.wait_for_function("document.activeElement.id==='collection-poster'")
   assert before==page.evaluate('keys=>keys.map(k=>localStorage.getItem(k))',keys) and not errors
   print('PASS both poster models and formats',w,h,flush=True);ctx.close()
  b.close()
finally:s.shutdown()
