"""Collection export and share tests: isolated browser, no public API writes."""
import argparse,json,threading
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser();p.add_argument('--stage',required=True,type=Path);p.add_argument('--live',action='store_true');a=p.parse_args()
root=a.stage/'public'
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
s=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root)));threading.Thread(target=s.serve_forever,daemon=True).start()
base='https://salve1.faysk.dev' if a.live else f'http://127.0.0.1:{s.server_port}'
m=json.loads((root/'catalog.json').read_bytes())['1950'][0];version=json.loads((root/'games/catalog-index.json').read_bytes())['version'];g=json.loads((root/'games/catalog'/version/'2004.json').read_bytes())[0]
keys=['salve1:v2','salve1:games:v1','salve1:animes:preview:v1']
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch()
  for w,h in [(320,740),(390,844),(1280,720),(1440,900)]:
   ctx=b.new_context(viewport={'width':w,'height':h},accept_downloads=True,reduced_motion='reduce')
   ctx.route('**/*',lambda route:route.continue_() if route.request.url.startswith(base) and route.request.method=='GET' else route.abort())
   page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(base+'/')
   page.wait_for_selector('.collection-group.anime');assert page.locator('#collection-export').is_disabled() and page.locator('#collection-share').is_disabled()
   page.evaluate("([m,g])=>{localStorage.setItem('salve1:v2',JSON.stringify({1950:m}));localStorage.setItem('salve1:games:v1',JSON.stringify({2004:g}));localStorage.setItem('salve1:animes:preview:v1',JSON.stringify({1986:'dragon-ball-1986',2002:'one-piece-1999'}))}",[m[2],g['id']]);page.reload()
   before=page.evaluate('keys=>keys.map(k=>localStorage.getItem(k))',keys)
   page.locator('#collection-category').select_option('anime');page.locator('#collection-decade').select_option('1980')
   with page.expect_download() as downloaded:page.locator('#collection-export').click()
   data=json.loads(Path(downloaded.value.path()).read_bytes());assert data['format']=='salve1.collection' and data['version']==1
   assert data['categories']['music']['choices']=={'1950':m[2]}
   assert data['categories']['games']['choices']=={'2004':g['id']}
   assert data['categories']['anime']['choices']=={'1986':'dragon-ball-1986'}
   page.locator('#collection-share').click();page.locator('#collection-copy:enabled').wait_for()
   text=page.locator('#collection-share-text').input_value()
   assert '3 escolhas salvas' in text and 'Dragon Ball' in text and g['title'] in text and '1950 — ' in text
   assert page.locator('#collection-share-dialog').evaluate('e=>e.getBoundingClientRect().width<=innerWidth')
   page.evaluate("()=>Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async t=>{window.__testCopied=t}}})")
   page.locator('#collection-copy').click();page.wait_for_function("document.getElementById('collection-share-status').textContent==='Texto copiado.'")
   assert page.evaluate('window.__testCopied')==text
   page.evaluate("()=>Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async()=>{throw Error('denied')}}})")
   page.locator('#collection-copy').click();page.wait_for_function("document.getElementById('collection-share-status').textContent.includes('Ctrl+C')")
   assert page.locator('#collection-share-text').evaluate('e=>e.selectionStart===0 && e.selectionEnd===e.value.length')
   page.keyboard.press('Escape');assert not page.locator('#collection-share-dialog').is_visible()
   assert page.locator('#collection-share').evaluate('e=>document.activeElement===e')
   assert before==page.evaluate('keys=>keys.map(k=>localStorage.getItem(k))',keys)
   assert page.evaluate('document.documentElement.scrollWidth<=innerWidth') and not errors
   print('PASS collection export/share',w,h,flush=True);ctx.close()
  b.close()
finally:s.shutdown()
