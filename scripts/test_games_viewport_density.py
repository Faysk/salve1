import functools,json,threading,os
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
class Server(ThreadingHTTPServer):
 def handle_error(self,*a):pass
root=Path(os.environ.get("GAMES_TEST_PUBLIC","public")).resolve()
server=Server(("127.0.0.1",0),functools.partial(Handler,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f"http://127.0.0.1:{server.server_port}/games/"
with sync_playwright() as p:
 browser=p.chromium.launch(headless=True)
 for w,h in [(320,720),(390,844),(768,1024),(1280,720),(1440,900),(1920,1080)]:
  page=browser.new_page(viewport={"width":w,"height":h},reduced_motion="reduce");page.set_default_timeout(12000);errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
  page.route("https://**/*",lambda r:r.abort())
  page.goto(url);page.locator("#cards .cover").first.wait_for()
  page.locator("#yearSelect").select_option("2004");page.get_by_role("button",name="Salvar Grand Theft Auto: San Andreas \u2014 2004").wait_for()
  data=page.evaluate("""()=>{const r=e=>e.getBoundingClientRect();const cards=[...document.querySelectorAll('#cards .cover')];return {top:Math.round(r(document.querySelector('#cards')).top),width:Math.round(r(cards[0]).width),height:Math.round(r(cards[0]).height),visible:cards.filter(e=>r(e).bottom<=innerHeight).length,overflow:document.documentElement.scrollWidth>innerWidth,count:cards.length}}""")
  assert not data["overflow"] and data["count"]==10 and not errors
  print(f"{w}x{h}",json.dumps(data),flush=True)
  page.close()
 browser.close()
server.shutdown()

