"""Browser restore regression: no public writes; isolated local storage."""
import argparse,json,threading
from pathlib import Path
from urllib.parse import urlsplit
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser();p.add_argument('--stage',type=Path,required=True);p.add_argument('--live',action='store_true');a=p.parse_args()
root=a.stage/'public'
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
s=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root)));threading.Thread(target=s.serve_forever,daemon=True).start()
base='https://salve1.faysk.dev' if a.live else f'http://127.0.0.1:{s.server_port}'
music=json.loads((root/'catalog.json').read_bytes());m=music['1950'][0];m2=music['1950'][1];m3=music['1951'][0]
version=json.loads((root/'games/catalog-index.json').read_bytes())['version'];g=json.loads((root/'games/catalog'/version/'2004.json').read_bytes())[0]
keys=['salve1:v2','salve1:games:v1','salve1:animes:preview:v1']
data={'format':'salve1.collection','version':1,'categories':{k:{'storageKey':key,'choices':rows} for k,key,rows in zip(['music','games','anime'],keys,[{'1950':m2[2],'1951':m3[2],'1900':m[2],'1952':'___________'},{'2004':g['id']},{'1986':'dragon-ball-1986','2002':'one-piece-1999'}])}}
def upload(page,obj):
 raw=obj if isinstance(obj,bytes) else json.dumps(obj).encode()
 page.locator('#collection-import-file').set_input_files({'name':'backup.json','mimeType':'application/json','buffer':raw})
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch()
  for w,h in [(320,740),(390,844),(1280,720),(1440,900)]:
   ctx=b.new_context(viewport={'width':w,'height':h},accept_downloads=True,reduced_motion='reduce')
   posts=[];ctx.route('**/*',lambda route:route.continue_() if route.request.url.startswith(base) and route.request.method=='GET' else route.abort())
   page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:posts.append(urlsplit(r.url).path) if r.method!='GET' and not (urlsplit(r.url).netloc==urlsplit(base).netloc and urlsplit(r.url).path.startswith('/cdn-cgi/challenge-platform/')) else None);page.goto(base+'/')
   page.wait_for_selector('.collection-group.anime');assert page.locator('#collection-import').is_enabled()
   page.evaluate("([m,g])=>{localStorage.setItem('salve1:v2',JSON.stringify({1950:m}));localStorage.setItem('salve1:games:v1',JSON.stringify({2004:g}));localStorage.setItem('salve1:test-preserve','unrelated')}",[m[2],g['id']]);page.reload()
   before=page.evaluate('keys=>keys.map(k=>localStorage.getItem(k))',keys)
   page.locator('#collection-import').click()
   upload(page,b'{');page.wait_for_function("document.getElementById('collection-import-status').textContent.includes('JSON inválido')")
   assert page.locator('#collection-import-apply').is_disabled()
   upload(page,data);page.locator('#collection-import-preview').wait_for()
   assert [page.locator('#import-'+k).inner_text() for k in ['add','same','conflict','invalid']]==['2','1','1','3']
   assert before==page.evaluate('keys=>keys.map(k=>localStorage.getItem(k))',keys)
   page.keyboard.press('Escape');assert before==page.evaluate('keys=>keys.map(k=>localStorage.getItem(k))',keys)
   page.locator('#collection-import').click();upload(page,data);page.locator('#collection-import-apply:enabled').wait_for()
   page.evaluate("localStorage.setItem('salve1:animes:preview:v1',JSON.stringify({1999:'one-piece-1999'}))")
   page.locator('#collection-import-apply').click();assert 'mudaram' in page.locator('#collection-import-status').inner_text()
   assert page.evaluate("JSON.parse(localStorage.getItem('salve1:v2'))")=={'1950':m[2]}
   page.keyboard.press('Escape');page.locator('#collection-import').click();upload(page,data);page.locator('#collection-import-apply:enabled').wait_for();page.locator('#collection-import-apply').click()
   assert '2 escolhas adicionadas' in page.locator('#collection-import-status').inner_text()
   assert page.evaluate("JSON.parse(localStorage.getItem('salve1:v2'))")=={'1950':m[2],'1951':m3[2]}
   assert page.evaluate("JSON.parse(localStorage.getItem('salve1:animes:preview:v1'))")=={'1999':'one-piece-1999','1986':'dragon-ball-1986'}
   assert page.evaluate("localStorage.getItem('salve1:test-preserve')")=='unrelated'
   page.keyboard.press('Escape');assert page.locator('#collection-import').evaluate('e=>document.activeElement===e')
   page.reload();assert page.locator('#universal-total').inner_text()=='5 de 167 escolhas possíveis'
   assert page.locator('#music-progress').inner_text()=='2 de 77 anos salvos'
   with page.expect_download() as downloaded:page.locator('#collection-export').click()
   exported=Path(downloaded.value.path()).read_bytes()
   page.evaluate('keys=>keys.forEach(k=>localStorage.removeItem(k))',keys);page.reload()
   page.locator('#collection-import').click();upload(page,exported);page.locator('#collection-import-apply:enabled').wait_for()
   assert page.locator('#import-add').inner_text()=='5'
   page.locator('#collection-import-apply').click();assert '5 escolhas adicionadas' in page.locator('#collection-import-status').inner_text()
   page.keyboard.press('Escape');assert page.locator('#universal-total').inner_text()=='5 de 167 escolhas possíveis'
   assert page.evaluate('document.documentElement.scrollWidth<=innerWidth') and not errors and not posts,(w,h,errors,posts)
   print('PASS restore preview, conflict, stale, cancel, roundtrip',w,h,flush=True);ctx.close()
  b.close()
finally:s.shutdown()
