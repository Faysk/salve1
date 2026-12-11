"""Check cinematic card interactions, reduced motion and semantic battle link."""
import argparse,threading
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
  for motion in ('no-preference','reduce'):
   for w,h in [(390,844),(1440,900),(2560,1080)]:
    ctx=b.new_context(viewport={'width':w,'height':h},reduced_motion=motion)
    ctx.route('**/*',lambda route:route.continue_() if route.request.url.startswith(base) and route.request.method=='GET' else route.abort())
    page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(base+'/')
    page.wait_for_selector('.collection-group.anime')
    assert page.locator('#categories a[href="/battle/"] svg').count()==1
    assert page.locator('article.movies').count()==1 and page.locator('article.movies a').count()==0
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    assert page.evaluate('Array.from(document.querySelectorAll(".art img")).every(i=>i.complete&&i.naturalWidth>0)')
    page.wait_for_timeout(700)
    for name in ('music','games','anime'):
     tile=page.locator('a.tile.'+name);tile.hover()
     art=tile.locator('.art')
     expected='salve-light-sweep' if motion=='no-preference' else 'none'
     assert art.evaluate("e=>getComputedStyle(e,'::before').animationName")==expected
     page.mouse.move(0,0)
    page.locator('article.movies').hover()
    assert page.locator('.movies .art').evaluate("e=>getComputedStyle(e,'::before').animationName")=='none'
    assert page.locator('.movies .art').evaluate("e=>getComputedStyle(e,'::after').animationName")=='none'
    assert not errors,errors
    print('PASS cinematic',motion,w,h,flush=True);ctx.close()
  b.close()
finally:s.shutdown()
