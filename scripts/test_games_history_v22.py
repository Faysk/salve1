from pathlib import Path
import json,functools,threading,urllib.request,io
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
from PIL import Image
root=Path("data/games/curation")
batch=json.loads((root/"media-batch-2026-12-10.json").read_text(encoding="utf-8"))
media=json.loads((root/"reviewed-preview-media.json").read_text(encoding="utf-8"))
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Handler,directory=str(Path("public").resolve())))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f"http://127.0.0.1:{server.server_port}/games/"
with sync_playwright() as p:
 browser=p.chromium.launch(headless=True)
 for w,h in [(390,844),(1440,900)]:
  page=browser.new_page(viewport={"width":w,"height":h},reduced_motion="reduce");page.set_default_timeout(12000);errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
  page.goto(url);page.locator("#cards .cover").first.wait_for()
  for y,title,kind in [(1985,"Gauntlet","Foto"),(1986,"Bubble Bobble","Foto"),(1983,"Game & Watch: Mario Bros.","Foto"),(1986,"The Legend of Zelda","Foto"),(1982,"Dig Dug","Foto"),(1981,"Frogger","Foto")]:
   page.locator("#yearSelect").select_option(str(y))
   b=page.get_by_role("button",name=f"Salvar {title} \u2014 {y}",exact=True)
   b.wait_for();b.scroll_into_view_if_needed()
   b.locator(".media-kind").wait_for()
   assert b.locator(".media-kind").inner_text()==kind
   assert b.locator(".artwork").evaluate("(e)=>e.naturalWidth>0&&getComputedStyle(e).objectFit==='contain'")
   b.locator(".fallback").wait_for(state="hidden")
   assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
  assert not errors,errors
  print(f"PASS {w}x{h}: real network image load, labels, contain, fallback hidden, no overflow")
  page.close()
 browser.close()
server.shutdown()

