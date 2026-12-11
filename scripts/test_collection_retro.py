"""Isolated browser tests for retrospective, no public API writes."""
import argparse,json,threading
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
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
   ctx=b.new_context(viewport={'width':w,'height':h},reduced_motion='reduce')
   ctx.route('**/*',lambda route:route.continue_() if route.request.url.startswith(base) and route.request.method=='GET' else route.abort())
   page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(base+'/')
   page.wait_for_selector('.collection-group.anime')
   page.locator('#collection-retro').click();page.locator('.retro-stat').first.wait_for()
   capacity=page.evaluate('77+55+window.SALVE_ANIME_CATALOG.years.length')
   assert page.locator('.retro-stat strong').all_inner_texts()==[f'0 / {capacity}','0','—','—']
   assert page.locator('.retro-action:enabled').count()==0
   page.keyboard.press('Escape');page.wait_for_function("document.activeElement.id==='collection-retro'")
   page.evaluate("([m,g])=>{localStorage.setItem('salve1:v2',JSON.stringify({1950:m}));localStorage.setItem('salve1:games:v1',JSON.stringify({2004:g}));localStorage.setItem('salve1:animes:preview:v1',JSON.stringify({1986:'dragon-ball-1986',1999:'one-piece-1999'}))}",[m[2],g['id']]);page.reload()
   before=page.evaluate('keys=>keys.map(k=>localStorage.getItem(k))',keys)
   page.locator('#collection-category').select_option('anime');page.locator('#collection-decade').select_option('1980')
   page.locator('#collection-retro').click();page.locator('.retro-stat').first.wait_for()
   assert page.locator('.retro-stat strong').all_inner_texts()==[f'4 / {capacity}','4','1950–2004','Anos 1950 · Anos 1980 · Anos 1990 · Anos 2000']
   assert page.locator('.retro-action:enabled').count()==4
   assert page.locator('.retro-bar').count()==8
   assert page.locator('#collection-retro-dialog').evaluate('e=>e.getBoundingClientRect().width<=innerWidth && e.scrollWidth<=e.clientWidth')
   page.locator('.retro-row').filter(has_text='Anos 2000').locator('button').click()
   page.wait_for_function("!document.getElementById('collection-retro-dialog').open && document.activeElement.id==='collection-category'")
   assert page.locator('#collection-category').input_value()=='all' and page.locator('#collection-decade').input_value()=='2000'
   page.locator('.collection-group.games .collection-item strong').wait_for()
   assert page.locator('.collection-group.games .collection-item strong').inner_text()==g['title']
   assert before==page.evaluate('keys=>keys.map(k=>localStorage.getItem(k))',keys)
   assert page.evaluate('document.documentElement.scrollWidth<=innerWidth') and not errors
   print('PASS retrospective empty/ties/filter/keyboard',w,h,flush=True);ctx.close()
  b.close()
finally:s.shutdown()
