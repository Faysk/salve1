"""Check original cover rendering, privacy opt-in, preview click and graceful failure."""
import argparse,threading,base64
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
a=argparse.ArgumentParser();a.add_argument('--stage',required=True,type=Path);v=a.parse_args()
p=v.stage/'public'
s=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(p)))
threading.Thread(target=s.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{s.server_port}'
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch()
  for w,h in [(320,740),(390,844),(1280,720),(1440,900)]:
   c=b.new_context(viewport={'width':w,'height':h},reduced_motion='reduce')
   requests=[];errors=[]
   def route(r):
    u=r.request.url
    if u.startswith(base):r.continue_()
    elif u.startswith('https://i.ytimg.com/'):
     requests.append(u)
     if 'q1aq9GEHR8Q' in u:r.abort()
     else:r.fulfill(status=200,content_type='image/webp',body=(p/'animes/laputa.webp').read_bytes())
    else:r.abort()
   c.route('**/*',route);page=c.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
   page.goto(base+'/animes/');page.wait_for_selector('.editorial-art')
   page.wait_for_function("Array.from(document.querySelectorAll('.editorial-art')).every(i=>i.complete&&i.naturalWidth>0)")
   assert page.locator('.editorial-art').count()==7
   assert len(set(page.locator('.editorial-art').evaluate_all('(nodes)=>nodes.map(n=>n.src)')))==7
   assert page.locator('[data-id="dragon-ball-1986"] .editorial-art').get_attribute('data-motif')=='dragon'
   assert page.locator('.video-preview').count()==0 and not requests
   page.locator('#preview-toggle').click()
   page.wait_for_selector('.video-preview:not([hidden])')
   assert any('QAndvJTHnjs' in u for u in requests)
   page.locator('.video-preview:not([hidden])').first.click()
   assert page.locator('#player-slot iframe').count()==1
   page.locator('[data-close="player-dialog"]').click()
   page.wait_for_function("document.querySelectorAll('#player-slot iframe').length===0")
   page.locator('#year').select_option('2002')
   # Naruto preview is deliberately failed; its original cover must remain.
   page.wait_for_function("document.querySelector('[data-id=naruto-2002] .video-preview')===null")
   assert page.locator('[data-id="naruto-2002"] .editorial-art').is_visible()
   page.locator('#preview-toggle').click()
   assert page.locator('.video-preview').count()==0
   count=len(requests)
   page.locator('#year').select_option('2019');assert len(requests)==count
   for y in ('1963','1972','1986','1996','2002','2019','2023'):
    page.locator('#year').select_option(y)
    page.wait_for_function("Array.from(document.querySelectorAll('.editorial-art')).every(i=>i.complete&&i.naturalWidth>0)")
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(w,y)
   assert not errors,errors
   print('PASS visual cards, opt-in and simulated preview failures',w,h,flush=True)
   c.close()
  b.close()
finally:s.shutdown()
