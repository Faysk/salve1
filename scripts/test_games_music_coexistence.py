"""Verify music and games coexist on the same origin after integrating main."""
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
url=f"http://127.0.0.1:{server.server_port}"
with sync_playwright() as p:
 browser=p.chromium.launch(headless=True)
 for w,h in [(390,844),(1440,900)]:
  page=browser.new_page(viewport={"width":w,"height":h},reduced_motion="reduce");page.set_default_timeout(10000);errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
  page.route("https://**/*",lambda r:r.abort())
  page.goto(url);page.locator(".track .choose").first.wait_for()
  page.locator("#yearSelect").select_option("2004");page.locator(".track .choose").first.click()
  page.wait_for_function("document.getElementById('year').textContent==='2005'")
  music=page.evaluate("localStorage.getItem('salve1:v2')");assert "2004" in json.loads(music)
  page.goto(url+"/games/");page.locator("#cards .cover").first.wait_for()
  page.locator("#yearSelect").select_option("2004");page.get_by_role("button",name="Salvar Grand Theft Auto: San Andreas \u2014 2004").click()
  page.wait_for_function("document.getElementById('year').textContent==='2005'")
  assert page.evaluate("JSON.parse(localStorage.getItem('salve1:games:v1'))")["2004"]=="Q83265"
  assert page.evaluate("localStorage.getItem('salve1:v2')")==music
  page.goto(url);page.locator(".track .choose").first.wait_for()
  page.locator("#yearSelect").select_option("2004")
  page.locator(".track.selected").wait_for()
  assert page.evaluate("localStorage.getItem('salve1:v2')")==music
  assert page.evaluate("JSON.parse(localStorage.getItem('salve1:games:v1'))")["2004"]=="Q83265"
  assert not errors,errors
  print(f"PASS {w}x{h}: real music round -> games round -> music, both selections preserved")
  page.close()
 browser.close()
server.shutdown()

