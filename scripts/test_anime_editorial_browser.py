"""Browser regression of expanded anime edition and universal collection."""
import argparse, threading, json, hashlib
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
a=argparse.ArgumentParser();a.add_argument('--stage',type=Path,required=True);args=a.parse_args()
p=args.stage/'public';m=json.loads((p/'portal-release.json').read_text(encoding='utf-8'))
for name,sha in m['files'].items():assert hashlib.sha256((p/name).read_bytes()).hexdigest()==sha,name
s=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(p)))
threading.Thread(target=s.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{s.server_port}'
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch()
  for w,h in [(320,740),(390,844),(1280,720),(1440,900)]:
   ctx=b.new_context(viewport={'width':w,'height':h},reduced_motion='reduce')
   ctx.route('**/*',lambda route:route.continue_() if route.request.url.startswith(base) else route.abort())
   page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
   page.goto(base+'/');page.wait_for_selector('.collection-group.anime')
   assert page.locator('#anime-progress').inner_text()=='35 anos na prévia'
   page.evaluate("""()=>{localStorage.setItem('salve1:v2','{"1950":"abcdefghijk"}');localStorage.setItem('salve1:games:v1','{"2004":"Q123"}');localStorage.setItem('salve1:animes:preview:v1','{"1986":"dragon-ball-1986","1999":"one-piece-1999","2026":"future-id"}')}""")
   page.reload();assert page.locator('#anime-progress').inner_text()=='2 de 35 anos salvos'
   assert page.locator('#universal-total').inner_text()=='4 de 167 escolhas possíveis'
   page.locator('a.anime').click();page.wait_for_url('**/animes/')
   page.wait_for_selector('.card');assert page.locator('#year option').count()==35
   assert page.locator('[data-id="dragon-ball-1986"] .save').get_attribute('aria-pressed')=='true'
   assert page.locator('#count').inner_text()=='2 / 35'
   assert page.locator('#catalog-summary').inner_text()=='89 obras · 35 anos · edição editorial'
   assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
   page.locator('#year').select_option('2023');assert page.locator('.card').filter(has_text='Frieren e a Jornada para o Além').count()==1
   page.locator('.card').filter(has_text='Frieren e a Jornada para o Além').locator('.save').click();assert page.locator('#count').inner_text()=='3 / 35'
   page.reload();page.locator('#year').select_option('2023');assert page.locator('.card').filter(has_text='Frieren e a Jornada para o Além').locator('.save').get_attribute('aria-pressed')=='true'
   assert page.locator('iframe').count()==0
   page.locator('.card').filter(has_text='Frieren e a Jornada para o Além').locator('.listen').click()
   assert page.locator('#player-dialog').is_visible()
   assert page.locator('#player-slot iframe').count()==1
   assert 'OIBODIPC_8Y' in page.locator('#player-slot iframe').get_attribute('src')
   page.locator('[data-close="player-dialog"]').click()
   page.wait_for_function("document.querySelectorAll('#player-slot iframe').length===0")
   for y,era in [('1963','1960'),('1980','1980'),('1992','1990'),('2002','2000'),('2013','2010'),('2023','2020')]:
    page.locator('#year').select_option(y)
    assert page.locator('html').get_attribute('data-era')==era
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(w,y)
   page.locator('#year').select_option('1986')
   page.locator('.official-still').first.wait_for()
   page.wait_for_function("document.querySelector('.official-still').naturalWidth>0")
   assert page.locator('.image-credit').count()==1
   page.locator('#year').select_option('2002')
   assert page.locator('.card').count()==10
   before=set(page.locator('.card').evaluate_all("(nodes)=>nodes.map(n=>n.dataset.id)"))
   page.locator('#shuffle').click()
   after=set(page.locator('.card').evaluate_all("(nodes)=>nodes.map(n=>n.dataset.id)"))
   assert len(before)==len(after)==10 and len(before|after)==12
   assert 'naruto-2002' in before and 'naruto-2002' in after
   page.goto(base+'/');assert page.locator('#anime-progress').inner_text()=='3 de 35 anos salvos'
   page.locator('#collection-category').select_option('anime');page.locator('#collection-decade').select_option('2020')
   page.wait_for_selector('.collection-item strong');assert page.locator('.collection-item strong').inner_text()=='Frieren e a Jornada para o Além'
   page.locator('a.anime').click();page.wait_for_url('**/animes/');page.locator('#year').select_option('2023');page.locator('#undo').click()
   assert page.locator('#count').inner_text()=='2 / 35'
   assert page.evaluate("JSON.parse(localStorage.getItem('salve1:animes:preview:v1'))['2026']")=='future-id'
   assert page.evaluate("localStorage.getItem('salve1:v2')")=='{"1950":"abcdefghijk"}'
   assert page.evaluate("localStorage.getItem('salve1:games:v1')")=='{"2004":"Q123"}'
   assert not errors,errors
   print('PASS anime + collection',w,h,flush=True);ctx.close()
  b.close()
finally:s.shutdown()
