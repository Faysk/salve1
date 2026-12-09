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
 browser=p.chromium.launch(headless=True);ctx=browser.new_context(viewport={"width":390,"height":844})
 ctx.route("https://thumb.wikimedia.org/**",lambda r:r.abort())
 ctx.route("**/games/catalog-index.json",lambda r:r.fulfill(json={**index,"prototype":False,"analyticsEnabled":True}))
 events=[];fail=[True]
 def api(r):
  path=r.request.url.rsplit("/",1)[-1];events.append((path,r.request.post_data_json))
  if path=="erase" and fail[0]:r.fulfill(status=503,body="temporary")
  else:r.fulfill(json={"ok":True})
 ctx.route("**/api/games/analytics/**",api)
 a=ctx.new_page();b=ctx.new_page()
 for page in (a,b):
  page.set_default_timeout(10000);page.goto(url);page.locator("#cards .cover").first.wait_for()
 a.locator("#analyticsButton").click();a.locator("#analyticsConsent").check();a.locator("#analyticsClose").click()
 token=a.evaluate("localStorage.getItem('salve1:games:analytics:token')");assert token
 b.locator("#analyticsButton").click();assert b.locator("#analyticsConsent").is_checked();b.locator("#analyticsClose").click()
 b.locator("#yearSelect").select_option("2004");b.get_by_role("button",name="Salvar Grand Theft Auto: San Andreas \u2014 2004").wait_for()
 a.locator("#analyticsButton").click();a.locator("#analyticsErase").click();a.wait_for_function("document.getElementById('analyticsStatus').textContent.includes('Tente novamente')")
 assert a.locator("#analyticsConsent").is_disabled()
 b.locator("#analyticsButton").click();assert not b.locator("#analyticsConsent").is_checked();assert b.locator("#analyticsConsent").is_disabled();b.locator("#analyticsClose").click()
 b.get_by_role("button",name="Salvar Grand Theft Auto: San Andreas \u2014 2004").click();b.wait_for_function("document.getElementById('year').textContent==='2005'")
 assert [x[0] for x in events]==["erase"]
 fail[0]=False;a.locator("#analyticsErase").click();a.wait_for_function("document.getElementById('analyticsStatus').textContent==='Dados removidos.'")
 assert a.evaluate("localStorage.getItem('salve1:games:analytics:token')") is None
 b.locator("#analyticsButton").click();assert not b.locator("#analyticsConsent").is_checked();assert not b.locator("#analyticsConsent").is_disabled()
 b.locator("#analyticsConsent").check();newtoken=b.evaluate("localStorage.getItem('salve1:games:analytics:token')");assert newtoken and newtoken!=token
 b.locator("#analyticsClose").click();b.locator("#yearSelect").select_option("2004");b.get_by_role("button",name="Salvar Grand Theft Auto: San Andreas \u2014 2004").wait_for();b.get_by_role("button",name="Salvar Grand Theft Auto: San Andreas \u2014 2004").click()
 b.wait_for_function("document.getElementById('year').textContent==='2005'");b.wait_for_timeout(300)
 assert [x[0] for x in events]==["erase","erase","round"] and events[-1][1]["token"]==newtoken
 assert events[0][1]["token"]==token and events[1][1]["token"]==token
 print("PASS two tabs: consent propagation, pending erase blocks old token, failure/retry, fresh consent creates fresh token, local selection preserved")
 ctx.close();browser.close()
server.shutdown()

