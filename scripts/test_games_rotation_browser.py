import functools,json,threading,math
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
pool=json.loads(Path("public/games/catalog",index["version"],"2004.json").read_text(encoding="utf-8"))
fixed={r["id"] for r in pool if r["tier"]=="fixed"}
statejs="JSON.parse(localStorage.getItem('salve1:games:rotation:v1')).years['2004']"
with sync_playwright() as p:
 browser=p.chromium.launch(headless=True)
 for w,h in [(390,844),(1440,900)]:
  page=browser.new_page(viewport={"width":w,"height":h});page.set_default_timeout(10000);errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
  page.route("https://**/*",lambda r:r.abort())
  page.goto(url);page.locator("#cards .cover").first.wait_for()
  page.locator("#yearSelect").select_option("2004");page.get_by_role("button",name="Salvar Grand Theft Auto: San Andreas \u2014 2004").wait_for()
  state=page.evaluate(statejs);seen=set(state["previous"])
  for i in range(math.ceil((len(pool)-len(fixed))/(10-len(fixed)))-1):
   if i==1:
    page.reload();page.get_by_role("button",name="Salvar Grand Theft Auto: San Andreas \u2014 2004").wait_for()
    assert page.evaluate(statejs)==state
   old=state["previous"]
   page.locator("#shuffle").click()
   page.wait_for_function("(old)=>JSON.stringify("+statejs+".previous)!==JSON.stringify(old)",arg=old)
   state=page.evaluate(statejs);assert fixed.issubset(state["previous"]);assert len(set(state["previous"]))==10
   seen.update(state["previous"])
  assert seen=={r["id"] for r in pool},(len(seen),len(pool))
  assert not errors,errors
  print(f"PASS {w}x{h}: all {len(pool)} candidates seen over cycle, fixed retained, reload preserves exact rotation state")
  page.close()
 browser.close()
server.shutdown()

