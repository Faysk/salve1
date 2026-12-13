from pathlib import Path
import functools,threading,json
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
class Server(ThreadingHTTPServer):
 def handle_error(self,*a):pass
server=Server(('127.0.0.1',0),functools.partial(Handler,directory=str(ROOT/'public')))
threading.Thread(target=server.serve_forever,daemon=True).start()
index=json.loads((ROOT/'public/games/catalog-index.json').read_bytes())
with sync_playwright() as p:
 b=p.chromium.launch(headless=True)
 for w,h in [(390,844),(1440,900)]:
  page=b.new_page(viewport={'width':w,'height':h},reduced_motion='reduce')
  page.set_default_timeout(10000);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.route('https://**/*',lambda r:r.abort())
  page.goto(f'http://127.0.0.1:{server.server_port}/games/')
  page.locator('#cards .game').first.wait_for()
  for y in index['years']:
   page.locator('#yearSelect').select_option(str(y))
   page.get_by_role('button',name=f'Todos ({index["counts"][str(y)]})',exact=True).wait_for()
   assert page.locator('#cards .game').count()==10,y
   assert page.locator('#year').inner_text()==str(y),y
   assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),y
  assert not errors,errors
  print(f'PASS {w}x{h}: all 55 years, ten cards, annual count, no overflow or JS exceptions',flush=True)
  page.close()
 b.close()
server.shutdown()

