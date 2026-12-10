import functools,json,math,threading
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
class Server(ThreadingHTTPServer):
 def handle_error(self,*a):pass
server=Server(("127.0.0.1",0),functools.partial(Handler,directory=str(Path("public").resolve())))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f"http://127.0.0.1:{server.server_port}/games/"
index=json.loads(Path("public/games/catalog-index.json").read_text(encoding="utf-8"))
old=Path("public/games/catalog/v11-review");new=Path("public/games/catalog")/index["version"]
for year in index["years"]:
 a=json.loads((old/f"{year}.json").read_text(encoding="utf-8"));b=json.loads((new/f"{year}.json").read_text(encoding="utf-8"))
 assert {r["id"] for r in a}<={r["id"] for r in b}
 assert {r["id"] for r in a if r["tier"]=="fixed"}=={r["id"] for r in b if r["tier"]=="fixed"}
with sync_playwright() as p:
 browser=p.chromium.launch(headless=True)
 for w,h in [(390,844),(1440,900)]:
  page=browser.new_page(viewport={"width":w,"height":h},reduced_motion="reduce");page.set_default_timeout(12000)
  errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
  page.goto(url);page.locator("#cards .cover").first.wait_for()
  for y,title,q in [(2012,"Legend of Grimrock","Q1812427"),(2013,"Monaco: What's Yours Is Mine","Q3320085"),(2019,"Outer Wilds","Q19631660")]:
   pool=json.loads((new/f"{y}.json").read_text(encoding="utf-8"));fixed=sum(r["tier"]=="fixed" for r in pool)
   statejs=f"JSON.parse(localStorage.getItem('salve1:games:rotation:v1')).years['{y}']"
   page.locator("#yearSelect").select_option(str(y));page.wait_for_function(f"()=>{{try{{return !!({statejs})}}catch{{return false}}}}")
   card=page.get_by_role("button",name=f"Salvar {title} \u2014 {y}",exact=True)
   for _ in range(math.ceil((len(pool)-fixed)/(10-fixed))+1):
    if card.count():break
    oldstate=page.evaluate(statejs)["previous"]
    page.locator("#shuffle").click()
    page.wait_for_function("(old)=>JSON.stringify("+statejs+".previous)!==JSON.stringify(old)",arg=oldstate)
   card.wait_for();card.scroll_into_view_if_needed()
   card.locator(".artwork").wait_for()
   page.wait_for_function("(title)=>[...document.querySelectorAll('#cards .cover')].some(b=>b.getAttribute('aria-label')===title&&b.querySelector('.artwork')?.naturalWidth>0)",arg=f"Salvar {title} \u2014 {y}")
   card.locator(".fallback").wait_for(state="hidden")
   assert card.locator(".artwork").evaluate("(e)=>getComputedStyle(e).objectFit==='contain'")
   assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
  assert not errors,errors
  print(f"PASS {w}x{h}: all three real artwork files rendered after cycling; fixed IDs unchanged")
  page.close()
 browser.close()
server.shutdown()

