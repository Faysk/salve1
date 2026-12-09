"""Exercise every annual pool, failure recovery, credits and backup isolation."""
import functools,json,threading,base64
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from pathlib import Path
from playwright.sync_api import sync_playwright
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
class Server(ThreadingHTTPServer):
 def handle_error(self,request,address):pass
server=Server(("127.0.0.1",0),functools.partial(Handler,directory=str(Path("public").resolve())))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f"http://127.0.0.1:{server.server_port}/games/"
index=json.loads(Path("public/games/catalog-index.json").read_text(encoding="utf-8"))
pixel=base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jf5sAAAAASUVORK5CYII=")
with sync_playwright() as p:
 browser=p.chromium.launch(headless=True)
 for width,height in [(390,844),(1440,900)]:
  page=browser.new_page(viewport={"width":width,"height":height})
  errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
  page.route("https://thumb.wikimedia.org/**",lambda r:r.fulfill(status=200,content_type="image/png",body=pixel))
  page.goto(url);page.locator("#cards .cover").first.wait_for()
  page.locator("#credits summary").click();assert "Chris Rand" in page.locator("#creditList").inner_text()
  assert page.locator("#creditList a").count()==2
  for y in index["years"]:
   page.locator("#yearSelect").select_option(str(y))
   count=min(10,index["counts"][str(y)])
   page.wait_for_function("(n)=>document.querySelectorAll('#cards .cover').length===n",arg=count)
   assert page.locator("#year").inner_text()==str(y)
   labels=page.locator("#cards .cover").evaluate_all("(a)=>a.map(x=>x.getAttribute('aria-label'))")
   assert len(set(labels))==count
   assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
   assert page.locator("iframe, audio, video").count()==0
  page.locator("#yearSelect").select_option("2004");page.get_by_role("button",name="Salvar Grand Theft Auto: San Andreas — 2004").click()
  page.wait_for_function("document.getElementById('year').textContent==='2005'")
  page.locator("#collection").click();page.locator("#saved .cover").wait_for()
  backup={"format":"salve1-games-selection","version":1,"category":"games","selection":{"2004":"Q193581","2018":"Q27438121"}}
  page.locator("#import").set_input_files({"name":"backup.json","mimeType":"application/json","buffer":json.dumps(backup).encode()})
  page.get_by_text("Backup mesclado, escolhas existentes preservadas.").wait_for()
  assert page.evaluate("JSON.parse(localStorage.getItem('salve1:games:v1'))")=={"2004":"Q83265","2018":"Q27438121"}
  page.locator("#import").set_input_files({"name":"music.json","mimeType":"application/json","buffer":json.dumps({"format":"salve1-selection","version":1,"selection":{"2004":"Q1"}}).encode()})
  page.get_by_text("Backup inválido ou jogos indisponíveis. Nenhuma alteração.").wait_for()
  assert page.evaluate("JSON.parse(localStorage.getItem('salve1:games:v1'))")=={"2004":"Q83265","2018":"Q27438121"}
  assert not errors,errors
  print(f"PASS {width}x{height}: all 55 years, round size, no embeds, credits, backup merge/rejection, no overflow")
  page.close()
 page=browser.new_page();page.route("**/games/catalog/v2-review/1972.json",lambda r:r.abort())
 page.goto(url);page.get_by_text("Não foi possível carregar os jogos.").wait_for();page.unroute("**/games/catalog/v2-review/1972.json")
 page.route("https://thumb.wikimedia.org/**",lambda r:r.abort());page.locator("#retry").click()
 page.get_by_role("button",name="Salvar Pong — 1972").wait_for()
 assert page.get_by_role("button",name="Salvar Pong — 1972").locator(".fallback").is_visible()
 assert page.locator("#credits").is_visible()
 print("PASS network failure/retry and image fallback")
 page.close();browser.close()
server.shutdown()

