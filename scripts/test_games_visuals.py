import functools,json,threading,os,urllib.request,io
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
from PIL import Image
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
class Server(ThreadingHTTPServer):
 def handle_error(self,*a):pass
server=Server(("127.0.0.1",0),functools.partial(Handler,directory=str(Path("public").resolve())))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f"http://127.0.0.1:{server.server_port}/games/"
media=json.loads(Path("data/games/curation/reviewed-preview-media.json").read_text(encoding="utf-8-sig"))
pong=media["Q216293"];req=urllib.request.Request(pong["url"],headers={"User-Agent":"Salve1Catalog/1.0 (https://github.com/Faysk/salve1)"})
with urllib.request.urlopen(req,timeout=12) as res:
 assert res.status==200
 content_type=res.headers.get_content_type();b=res.read(1000001);assert len(b)<=1000000
im=Image.open(io.BytesIO(b));assert im.size==(pong["width"],pong["height"]);im.verify()
print("Verified real Pong image",len(b),content_type,flush=True)
axe=Path(os.environ["TEMP"])/"salve1-axe-4.10.3"/"package"/"axe.min.js"
reports=[]
with sync_playwright() as p:
 browser=p.chromium.launch(headless=True)
 for w,h in [(390,844),(1440,900)]:
  page=browser.new_page(viewport={"width":w,"height":h},reduced_motion="reduce",color_scheme="light");page.set_default_timeout(10000);errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
  page.route("https://**/*",lambda r:r.fulfill(body=b,content_type=content_type) if r.request.url==pong["url"] else r.abort())
  page.goto(url);page.locator("#cards .cover").first.wait_for()
  page.wait_for_function("document.querySelector('.artwork')?.naturalWidth>0")
  assert page.locator(".artwork").first.evaluate("(e)=>getComputedStyle(e).objectFit")=="contain"
  assert page.locator(".artwork").first.locator("..").locator(".fallback").is_hidden()
  page.add_script_tag(path=str(axe))
  def audit(name):
   violations=page.evaluate("async()=> (await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}})).violations.map(v=>({id:v.id,nodes:v.nodes.map(n=>n.target)}))")
   reports.append({"viewport":f"{w}x{h}","state":name,"violations":violations})
   print(w,name,violations,flush=True)
  audit("dark artwork")
  page.locator("#themeButton").click();assert page.locator("html").get_attribute("data-theme")=="light"
  audit("light artwork")
  page.locator("#timelineButton").click();assert page.locator(".timeline-year").count()==55
  audit("light timeline")
  page.locator(".timeline-year[aria-label^='2004,']").click();page.get_by_role("button",name="Salvar Grand Theft Auto: San Andreas \u2014 2004").wait_for()
  assert page.locator("html").get_attribute("data-era")=="2000"
  page.get_by_role("button",name="Salvar Grand Theft Auto: San Andreas \u2014 2004").click();page.wait_for_function("document.getElementById('year').textContent==='2005'")
  page.locator("#timelineButton").click();assert page.locator(".timeline-year[aria-label='2004, escolha salva']").count()==1
  page.locator("#resumeButton").click();page.get_by_role("button",name="Salvar Pong \u2014 1972").wait_for()
  page.get_by_role("button",name="Salvar Pong \u2014 1972").click();page.wait_for_function("document.getElementById('year').textContent==='1973'")
  page.locator("#collection").click();page.locator("#saved .cover").first.wait_for()
  assert page.locator("#collectionEras button").count()==3
  page.locator("#collectionEras [data-decade='2000']").click()
  assert page.locator("#saved .game:visible").count()==1
  assert "San Andreas" in page.locator("#saved .game:visible").inner_text()
  audit("light collection filtered")
  page.locator("#collectionEras [data-decade='all']").click();assert page.locator("#saved .game:visible").count()==2
  page.locator("#posterButton").click();audit("light poster");page.keyboard.press("Escape")
  page.locator("#themeButton").click();assert page.locator("#themeButton").get_attribute("data-mode")=="auto"
  page.emulate_media(color_scheme="dark");page.wait_for_function("document.documentElement.dataset.theme==='dark'")
  page.reload();page.locator("#cards .cover").first.wait_for()
  assert page.locator("#themeButton").get_attribute("data-mode")=="auto"
  assert page.evaluate("Object.keys(JSON.parse(localStorage.getItem('salve1:games:v1'))).length")==2
  assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
  assert not errors,errors
  page.close()
 browser.close()
server.shutdown()
Path("data/games/accessibility-audit-v11.json").write_text(json.dumps(reports,indent=2)+"\n",encoding="utf-8")
assert not any(r["violations"] for r in reports)
print("PASS theme persistence and auto, 55-year timeline, resume, saved markers, collection filtering, real image bytes, 10 axe checks")

