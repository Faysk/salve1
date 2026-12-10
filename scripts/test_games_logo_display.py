import functools,threading
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from pathlib import Path
from playwright.sync_api import sync_playwright
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Handler,directory=str(Path("public").resolve())))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f"http://127.0.0.1:{server.server_port}/games/"
with sync_playwright() as p:
 browser=p.chromium.launch(headless=True)
 for w,h in [(390,844),(1440,900)]:
  page=browser.new_page(viewport={"width":w,"height":h},reduced_motion="reduce");page.set_default_timeout(15000)
  errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
  page.goto(url);page.locator("#cards .cover").first.wait_for()
  page.locator("#yearSelect").select_option("2004")
  for title in ["Grand Theft Auto: San Andreas","Half-Life 2","Need for Speed: Underground 2"]:
   card=page.get_by_role("button",name=f"Salvar {title} \u2014 2004",exact=True)
   card.wait_for();card.scroll_into_view_if_needed();card.locator(".media-kind").wait_for()
   assert card.locator(".media-kind").inner_text()=="Logo"
   assert card.get_attribute("data-media")=="logo"
   assert card.get_attribute("data-logo-background") in ("light","dark")
   assert card.locator(".fallback").is_hidden()
   assert card.locator(".artwork").evaluate("(e)=>e.naturalWidth>0&&getComputedStyle(e).objectFit==='contain'")
  page.locator("#themeButton").click();assert page.locator("html").get_attribute("data-theme")=="light"
  assert page.locator("[data-media=logo]").count()>=3
  assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
  assert not errors,errors
  print(f"PASS {w}x{h}: 3 fixed game logo images load over network, correct labels, light/dark backgrounds, no overflow")
  page.close()
 browser.close()
server.shutdown()

