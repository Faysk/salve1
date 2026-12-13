"""Exercise full-year browse without changing the ordinary rotation or saving accidentally."""
import json,functools,threading,subprocess
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
class Server(ThreadingHTTPServer):
 def handle_error(self,*a):pass
server=Server(('127.0.0.1',0),functools.partial(Handler,directory=str(ROOT/'public')))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/games/'
with sync_playwright() as p:
 b=p.chromium.launch(headless=True)
 for w,h in [(320,720),(390,844),(1280,720),(1440,900)]:
  page=b.new_page(viewport={'width':w,'height':h},reduced_motion='reduce')
  page.set_default_timeout(12000);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.route('https://**/*',lambda r:r.abort())
  page.goto(url);page.locator('#cards .game').first.wait_for()
  page.locator('#yearSelect').select_option('2009')
  page.get_by_role('button',name='Todos (45)',exact=True).wait_for()
  assert page.locator('#cards .game').count()==10
  before=page.evaluate("localStorage.getItem('salve1:games:v1')")
  page.get_by_role('button',name='Todos (45)',exact=True).click()
  assert page.locator('#cards .game').count()==45
  search=page.get_by_role('searchbox',name='Buscar jogo neste ano')
  search.fill('League of Legends')
  assert page.locator('#cards .game').count()==1
  assert 'League of Legends' in page.locator('#cards').inner_text()
  assert page.evaluate("localStorage.getItem('salve1:games:v1')")==before
  search.fill('no-matching-game-xyz')
  assert page.locator('#cards .game').count()==0
  search.fill('');assert page.locator('#cards .game').count()==45
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  page.get_by_role('button',name='Voltar aos 10',exact=True).click()
  page.get_by_role('button',name='Todos (45)',exact=True).wait_for()
  assert page.locator('#cards .game').count()==10
  page.get_by_role('button',name='Todos (45)',exact=True).click();search.fill('League of Legends')
  page.get_by_role('button',name='Salvar este jogo: League of Legends',exact=True).click()
  page.wait_for_function("document.getElementById('year').textContent==='2010'")
  assert json.loads(page.evaluate("localStorage.getItem('salve1:games:v1')"))['2009']=='Q223341'
  page.locator('#yearSelect').select_option('2026')
  page.get_by_role('button',name='Salvar este jogo: Grand Theft Auto VI',exact=True).wait_for()
  assert page.locator('#cards .game').count()==10
  page.locator('#yearSelect').select_option('1973')
  page.get_by_role('button',name='Todos (10)',exact=True).wait_for()
  assert page.locator('#cards .game').count()==10
  assert not errors,errors
  print(f'PASS {w}x{h}: browse all, filtering, no accidental save, save new game, fixed GTA VI, early year, no overflow',flush=True)
  page.close()
 b.close()
server.shutdown()

