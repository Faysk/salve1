"""Targeted home accessibility/performance regression, not WCAG certification."""
import argparse,threading,json
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser();p.add_argument('--stage',type=Path,required=True);p.add_argument('--live',action='store_true');a=p.parse_args()
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
s=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(a.stage/'public')));threading.Thread(target=s.serve_forever,daemon=True).start()
base='https://salve1.faysk.dev' if a.live else f'http://127.0.0.1:{s.server_port}'
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch()
  for w,h in [(320,740),(390,844),(768,1024),(1280,720),(1440,900),(1920,1080),(2560,1080)]:
   ctx=b.new_context(viewport={'width':w,'height':h},reduced_motion='reduce')
   ctx.route('**/*',lambda route:route.continue_() if route.request.url.startswith(base) and route.request.method=='GET' else route.abort())
   page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(base+'/')
   page.wait_for_selector('.collection-group.anime')
   assert page.locator('#categories').get_attribute('tabindex')=='-1'
   page.keyboard.press('Tab');assert page.locator('.skip').evaluate('e=>document.activeElement===e')
   page.keyboard.press('Enter');assert page.locator('#categories').evaluate('e=>document.activeElement===e')
   for theme in ['dark','light']:
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(w,theme)
    assert page.evaluate("Array.from(document.querySelectorAll('.home-tools a,#theme,.salve-nav a,.collection-jump,.collection-filters select,.collection-export button,.collection-link')).filter(e=>e.getBoundingClientRect().width>0).every(e=>e.getBoundingClientRect().height>=44)"),(w,theme)
    assert page.evaluate("Array.from(document.querySelectorAll('.collection-export button')).every(e=>e.textContent.trim() && e.querySelector('svg[aria-hidden=true]'))")
    assert page.evaluate("Array.from(document.querySelectorAll('.tile')).every(e=>getComputedStyle(e).animationName==='none')")
    page.keyboard.press('Tab');page.locator('#collection-retro').focus();assert page.locator('#collection-retro').evaluate("e=>getComputedStyle(e).outlineStyle==='solid'")
    page.locator('#collection-retro').click();page.locator('.retro-stat').first.wait_for()
    assert page.locator('#collection-retro-dialog').evaluate('e=>e.scrollWidth<=e.clientWidth')
    page.keyboard.press('Escape');page.wait_for_function("document.activeElement.id==='collection-retro'")
    page.locator('#theme').click()
   assert page.evaluate('Array.from(document.images).every(i=>i.complete&&i.naturalWidth>0)')
   assert not errors,errors
   metrics=page.evaluate("()=>({bytes:performance.getEntriesByType('resource').reduce((n,r)=>n+r.transferSize,0),load:Math.round(performance.getEntriesByType('navigation')[0].loadEventEnd)})")
   print('PASS home audit',w,h,json.dumps(metrics),flush=True);ctx.close()
  ctx=b.new_context(viewport={'width':320,'height':740},forced_colors='active',reduced_motion='reduce')
  page=ctx.new_page();page.goto(base+'/');page.wait_for_selector('.collection-group.anime');page.keyboard.press('Tab');page.locator('#collection-retro').focus();assert page.locator('#collection-retro').evaluate("e=>getComputedStyle(e).outlineStyle==='solid'")
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');print('PASS forced colors focus and reflow',flush=True);ctx.close();b.close()
finally:s.shutdown()
