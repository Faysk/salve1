import functools,json,threading
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from pathlib import Path
from playwright.sync_api import sync_playwright
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
class Server(ThreadingHTTPServer):
 def handle_error(self,*a):pass
server=Server(("127.0.0.1",0),functools.partial(Handler,directory=str(Path("public").resolve())))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f"http://127.0.0.1:{server.server_port}/games/"
index=json.loads(Path("public/games/catalog-index.json").read_text(encoding="utf-8"))
with sync_playwright() as p:
 browser=p.chromium.launch(headless=True)
 for w,h in [(390,844),(1440,900)]:
  page=browser.new_page(viewport={"width":w,"height":h});page.set_default_timeout(10000);errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
  page.route("https://thumb.wikimedia.org/**",lambda r:r.abort())
  events=[]
  def api(r):
   events.append((r.request.url.rsplit("/",1)[-1],r.request.post_data_json));r.fulfill(json={"ok":True})
  page.route("**/api/games/analytics/**",api)
  page.goto(url);page.locator("#cards .cover").first.wait_for();assert not page.locator("#analyticsButton").is_visible()
  page.locator("#yearSelect").select_option("2004");page.get_by_role("button",name="Salvar Grand Theft Auto: San Andreas \u2014 2004").wait_for();assert not events
  page.route("**/games/catalog-index.json",lambda r:r.fulfill(json={**index,"prototype":False,"analyticsEnabled":True}))
  page.reload();page.locator("#cards .cover").first.wait_for()
  page.locator("#shuffle").click();page.locator("#cards .cover").first.wait_for();assert not events
  page.locator("#analyticsButton").click();page.locator("#analyticsConsent").check();page.locator("#analyticsClose").click()
  page.locator("#yearSelect").select_option("2003");page.locator("#cards .cover").first.wait_for()
  assert not events
  page.locator("#yearSelect").select_option("2004");page.get_by_role("button",name="Salvar Grand Theft Auto: San Andreas \u2014 2004").wait_for()
  page.wait_for_timeout(300);assert len(events)==1 and events[0][1]["year"]==2003 and events[0][1]["chosen"] is None
  page.get_by_role("button",name="Salvar Grand Theft Auto: San Andreas \u2014 2004").click()
  page.wait_for_function("document.getElementById('year').textContent==='2005'");page.locator("#cards .cover").first.wait_for();page.wait_for_timeout(300)
  assert len(events)==2 and events[1][1]["chosen"]=="Q83265" and len(set(events[1][1]["candidates"]))==10
  assert page.evaluate("JSON.parse(localStorage.getItem('salve1:games:v1'))") == {"2004":"Q83265"}
  page.locator("#analyticsButton").click();page.locator("#analyticsErase").click();page.wait_for_function("document.getElementById('analyticsStatus').textContent==='Dados removidos.'")
  assert len(events)==3 and events[2][0]=="erase" and events[2][1]["token"]==events[1][1]["token"]
  assert not page.locator("#analyticsConsent").is_checked();assert page.evaluate("localStorage.getItem('salve1:games:analytics:token')") is None
  page.locator("#analyticsClose").click();page.locator("#next").click();page.locator("#cards .cover").first.wait_for();assert len(events)==3
  assert not errors,errors;print(f"PASS {w}x{h}: hidden in prototype, no default tracking, opt-in next round, skip, choice, erase, no local choice mutation")
  page.close()
 browser.close()
server.shutdown()

