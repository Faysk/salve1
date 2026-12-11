"""Navigation design checks across real pages and viewport sizes, no writes to public APIs."""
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
  for w,h in [(320,740),(390,844),(768,1024),(1280,720),(1440,900)]:
   ctx=b.new_context(viewport={'width':w,'height':h},reduced_motion='reduce')
   ctx.route('**/*',lambda route:route.continue_() if route.request.url.startswith(base) and route.request.method=='GET' else route.abort())
   page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
   for route,active in [('/','/'),('/musicas/','/musicas/'),('/games/','/games/'),('/animes/','/animes/'),('/battle/?edition=games','/battle/?edition=games'),('/battle/?edition=anime','/battle/?edition=anime')]:
    page.goto(base+route);nav=page.locator('.salve-edition-nav' if route.startswith('/battle') else '.salve-nav')
    nav.locator('[aria-current=page]').wait_for()
    assert nav.locator('[aria-current=page]').count()==1
    assert nav.locator('[aria-current=page]').get_attribute('href')==active
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(w,route)
    assert nav.evaluate("n=>Array.from(n.querySelectorAll('a')).every(a=>{let b=a.getBoundingClientRect();return b.width>=24&&b.height>=24&&b.left>=0&&b.right<=innerWidth+1})"),(w,route)
    page.keyboard.press('Tab');nav.locator('a').first.focus()
    assert nav.locator('a').first.evaluate("a=>getComputedStyle(a).outlineStyle!='none'")
    assert nav.locator('a').first.evaluate("a=>getComputedStyle(a).transitionDuration=='0s'")
    if route in ('/','/games/'):
     # Switch only page-local presentation; test actual button and visible active state.
     page.locator('#theme' if route=='/' else '#themeButton').click()
     assert page.locator('html').get_attribute('data-theme')=='light'
     assert nav.locator('[aria-current=page]').evaluate("e=>getComputedStyle(e).color")=='rgb(25, 20, 12)'
     page.locator('#theme' if route=='/' else '#themeButton').click()
   assert not errors,errors
   print('PASS design system',w,h,'6 routes',flush=True);ctx.close()
  b.close()
finally:s.shutdown()
