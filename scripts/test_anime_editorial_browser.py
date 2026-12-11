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
   assert page.locator('#anime-progress').inner_text()=='64 anos na prévia'
   page.evaluate("""()=>{localStorage.setItem('salve1:v2','{"1950":"abcdefghijk"}');localStorage.setItem('salve1:games:v1','{"2004":"Q123"}');localStorage.setItem('salve1:animes:preview:v1','{"1986":"dragon-ball-1986","1999":"one-piece-1999","2026":"future-id"}')}""")
   page.reload();assert page.locator('#anime-progress').inner_text()=='2 de 64 anos salvos'
   assert page.locator('#universal-total').inner_text()=='4 de 196 escolhas possíveis'
   page.locator('a.anime').click();page.wait_for_url('**/animes/')
   page.wait_for_selector('.card');assert page.locator('#year option').count()==64
   assert page.locator('[data-id="dragon-ball-1986"] .save').get_attribute('aria-pressed')=='true'
   assert page.locator('#count').inner_text()=='2 / 64'
   assert page.locator('#year option').evaluate_all('(nodes)=>nodes.map(n=>Number(n.value))')==list(range(1963,2027))
   for y,title,video in [('2015','Dragon Ball Super','9Rbzj9ox_xw'),('2022','Spy','U_rWZK_8vUY'),('2022','Chainsaw Man','M2cckDmNLMI'),('2024','Dan Da Dan','tRwHpyOq4P4')]:
    page.locator('#year').select_option(y)
    page.locator('.card').filter(has_text=title).locator('.listen').click()
    assert video in page.locator('#player-slot iframe').get_attribute('src')
    page.locator('[data-close="player-dialog"]').click()
    page.wait_for_function("document.querySelectorAll('#player-slot iframe').length===0")
   page.locator('#year').select_option('1986')
   for y,title,video in [('1999','Digimon Adventure','bzLgbHY5xbs'),('2019','Demon Slayer','TqyfmFaZlqw')]:
    page.locator('#year').select_option(y)
    page.locator('.card').filter(has_text=title).locator('.listen').click()
    assert video in page.locator('#player-slot iframe').get_attribute('src')
    page.locator('[data-close="player-dialog"]').click()
    page.wait_for_function("document.querySelectorAll('#player-slot iframe').length===0")
   for y,title,artist in [('1996','Dragon Ball GT','Ricardo F'),('1998','Sakura Card Captors','Soraya Orenga')]:
    page.locator('#year').select_option(y)
    card=page.locator('.card').filter(has_text=title)
    assert card.locator('.theme-language').count()==1
    assert artist in card.inner_text()
    assert 'Brasil' in card.locator('.card-actions a').get_attribute('href')
    assert card.locator('.listen').count()==0
   page.locator('#year').select_option('1986')
   assert page.locator('#catalog-summary').inner_text()=='163 obras · 64 anos · edição editorial'
   assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
   page.locator('#year').select_option('2023');assert page.locator('.card').filter(has_text='Frieren e a Jornada para o Além').count()==1
   page.locator('.card').filter(has_text='Frieren e a Jornada para o Além').locator('.save').click();assert page.locator('#count').inner_text()=='3 / 64'
   page.reload();page.locator('#year').select_option('2023');assert page.locator('.card').filter(has_text='Frieren e a Jornada para o Além').locator('.save').get_attribute('aria-pressed')=='true'
   assert page.locator('iframe').count()==0
   page.locator('.card').filter(has_text='Frieren e a Jornada para o Além').locator('.listen').click()
   assert page.locator('#player-dialog').is_visible()
   assert page.locator('#player-slot iframe').count()==1
   assert 'OIBODIPC_8Y' in page.locator('#player-slot iframe').get_attribute('src')
   page.locator('[data-close="player-dialog"]').click()
   page.wait_for_function("document.querySelectorAll('#player-slot iframe').length===0")
   for y,era in [('1963','1960'),('1972','1970'),('1980','1980'),('1992','1990'),('2002','2000'),('2013','2010'),('2023','2020')]:
    page.locator('#year').select_option(y)
    assert page.locator('html').get_attribute('data-era')==era
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(w,y)
   for y in range(1970,1980):
    page.locator('#year').select_option(str(y))
    assert page.locator('.card').count()>0
    assert page.locator('html').get_attribute('data-era')=='1970'
   page.locator('#year').select_option('2001')
   page.locator('.card').filter(has_text='A Viagem de Chihiro').locator('.listen').click()
   assert 'TK1Ij_-mank' in page.locator('#player-slot iframe').get_attribute('src')
   page.locator('[data-close="player-dialog"]').click()
   page.wait_for_function("document.querySelectorAll('#player-slot iframe').length===0")
   for y in ['1994','1997','2001','2008','2013']:
    page.locator('#year').select_option(y)
    page.locator('.official-still').first.wait_for()
    page.wait_for_function("document.querySelector('.official-still').naturalWidth>0")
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
   page.goto(base+'/');assert page.locator('#anime-progress').inner_text()=='3 de 64 anos salvos'
   page.locator('#collection-category').select_option('anime');page.locator('#collection-decade').select_option('2020')
   page.wait_for_selector('.collection-item strong');assert page.locator('.collection-item strong').inner_text()=='Frieren e a Jornada para o Além'
   page.locator('a.anime').click();page.wait_for_url('**/animes/');page.locator('#year').select_option('2023');page.locator('#undo').click()
   assert page.locator('#count').inner_text()=='2 / 64'
   assert page.evaluate("JSON.parse(localStorage.getItem('salve1:animes:preview:v1'))['2026']")=='future-id'
   assert page.evaluate("localStorage.getItem('salve1:v2')")=='{"1950":"abcdefghijk"}'
   assert page.evaluate("localStorage.getItem('salve1:games:v1')")=='{"2004":"Q123"}'
   assert not errors,errors
   print('PASS anime + collection',w,h,flush=True);ctx.close()
  b.close()
finally:s.shutdown()
