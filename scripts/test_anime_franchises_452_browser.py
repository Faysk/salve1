"""Browser regression gate for the final 10 anime additions."""
import argparse,json,threading,functools,http.server
from pathlib import Path
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser();p.add_argument('--stage',type=Path,required=True);a=p.parse_args()
root=a.stage/'public'
cat=json.loads((root/'animes/catalog.js').read_text(encoding='utf-8').split('=',1)[1].strip().rstrip(';'))
media=json.loads((root/'animes/edition-media.mjs').read_text(encoding='utf-8').split('export const editionMedia = ',1)[1].strip().rstrip(';'))
new=cat['items'][416:]; assert len(new)==36
class Quiet(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}'
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch()
  c=b.new_context(viewport={'width':1440,'height':900})
  page=c.new_page();page.goto(base+'/animes/');page.wait_for_selector('.card')
  results=page.evaluate("""async (items)=>await Promise.all(items.map(([id,url])=>new Promise(resolve=>{const i=new Image();i.referrerPolicy='no-referrer';const timer=setTimeout(()=>resolve([id,false,'timeout']),20000);i.onload=()=>{clearTimeout(timer);resolve([id,i.naturalWidth>=120,i.naturalWidth])};i.onerror=()=>{clearTimeout(timer);resolve([id,false,'error'])};i.src=url})))""",[[r['id'],media[r['id']]['cover']] for r in new])
  assert all(r[1] for r in results),results
  print('PASS actual browser image fetch: 36/36',flush=True);c.close()
  for w,h in [(320,740),(390,844),(1280,720),(1440,900)]:
   c=b.new_context(viewport={'width':w,'height':h},reduced_motion='reduce')
   c.route('**/embed/**',lambda route:route.abort())
   page=c.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
   page.goto(base+'/animes/');page.wait_for_selector('.card')
   page.evaluate("""()=>localStorage.setItem('salve1:animes:preview:v1',JSON.stringify({1986:'dragon-ball-1986',1999:'one-piece-1999'}))""")
   page.reload();page.wait_for_selector('.card')
   assert page.locator('#year option').count()==64
   assert '452 obras' in page.locator('#catalog-summary').inner_text()
   assert page.locator('[data-id="dragon-ball-1986"] .save').get_attribute('aria-pressed')=='true'
   for r in new:
    page.locator('#year').select_option(str(r['year']))
    card=page.locator(f'[data-id="{r["storageId"]}"]')
    for attempt in range(40):
     if card.count(): break
     assert page.locator('#shuffle').is_enabled(), r['id']
     page.locator('#shuffle').click()
    assert card.count()==1, r['id']
    card.scroll_into_view_if_needed()
    if r['storageId']=='Q426650': assert 'Especial de TV' in card.inner_text()
    card.locator('.cover.has-still').wait_for(timeout=12000)
    assert card.locator('.official-still').evaluate('(img)=>img.naturalWidth>=120')
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(w,r['year'])
   page.locator('#year').select_option('1995')
   card=page.locator('[data-id="Q711148"]');card.locator('.save').click()
   assert card.locator('.save').get_attribute('aria-pressed')=='true'
   card.locator('.listen').click()
   assert '_PtBzdjaHWo' in page.locator('#player-slot iframe').get_attribute('src')
   page.locator('[data-close="player-dialog"]').click()
   page.wait_for_function("document.querySelectorAll('#player-slot iframe').length===0")
   page.reload();page.locator('#year').select_option('1995')
   assert page.locator('[data-id="Q711148"] .save').get_attribute('aria-pressed')=='true'
   assert page.evaluate("""()=>JSON.parse(localStorage.getItem('salve1:animes:preview:v1'))['1986']""")=='dragon-ball-1986'
   page.goto(base+'/');page.wait_for_selector('#anime-progress')
   assert '3 de 64' in page.locator('#anime-progress').inner_text()
   assert not errors,errors
   print(f'PASS {w}x{h}: cards, save, player lifecycle, collection, no overflow',flush=True)
   c.close()
  b.close()
finally:server.shutdown()
