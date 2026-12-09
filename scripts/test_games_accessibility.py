"""Games accessibility regression using pinned axe-core already provisioned locally."""
import functools,json,threading,os
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path("public");axe=Path(os.environ["TEMP"])/"salve1-axe-4.10.3"/"package"/"axe.min.js"
assert axe.is_file(),"Provision pinned axe-core 4.10.3 before running"
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
class Server(ThreadingHTTPServer):
 def handle_error(self,*a):pass
server=Server(("127.0.0.1",0),functools.partial(Handler,directory=str(ROOT.resolve())))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f"http://127.0.0.1:{server.server_port}/games/"
index=json.loads((ROOT/"games/catalog-index.json").read_text(encoding="utf-8"))
reports=[]
with sync_playwright() as p:
 browser=p.chromium.launch(headless=True)
 for w,h in [(390,844),(1440,900)]:
  page=browser.new_page(viewport={"width":w,"height":h},reduced_motion="reduce");page.set_default_timeout(10000)
  page.route("https://**/*",lambda r:r.abort())
  page.route("**/games/catalog-index.json",lambda r:r.fulfill(json={**index,"prototype":False,"rankingEnabled":True,"analyticsEnabled":True}))
  page.route("**/api/games/ranking?*",lambda r:r.fulfill(json={"category":"games","year":2004,"total":1,"counts":{"Q83265":1}}))
  page.goto(url);page.locator("#cards .cover").first.wait_for()
  page.add_script_tag(path=str(axe))
  def audit(state):
   result=page.evaluate("async()=>await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}})")
   violations=[{"id":v["id"],"nodes":[{"target":n["target"],"summary":n["failureSummary"]} for n in v["nodes"]]} for v in result["violations"]]
   reports.append({"viewport":f"{w}x{h}","state":state,"violations":violations})
   print(w,state,[(v["id"],len(v["nodes"])) for v in violations],flush=True)
  audit("1972")
  page.locator("#yearSelect").select_option("2004");page.get_by_role("button",name="Salvar Grand Theft Auto: San Andreas \u2014 2004").wait_for();audit("2004")
  page.locator("#gamesRankButton").click();page.locator("#gamesRankList li").first.wait_for();audit("ranking");page.keyboard.press("Escape")
  page.locator("#analyticsButton").click();audit("privacy");page.keyboard.press("Escape")
  page.get_by_role("button",name="Salvar Grand Theft Auto: San Andreas \u2014 2004").click();page.locator("#cards .cover").first.wait_for();page.locator("#collection").click();page.locator("#saved .cover").first.wait_for();audit("collection")
  page.locator("#posterButton").click();audit("poster");page.keyboard.press("Escape")
  page.evaluate("location.hash='#mix=2004%3AQ193581'");page.locator("#compareButton").wait_for();page.locator("#compareButton").click();page.locator("#compareRows p").first.wait_for();audit("comparison")
  page.close()
 browser.close()
server.shutdown()
Path("data/games/accessibility-audit-v7.json").write_text(json.dumps(reports,indent=2)+"\n",encoding="utf-8")
assert not any(r["violations"] for r in reports),"Accessibility violations"
print("PASS",len(reports),"automated WCAG 2.0/2.1 A/AA screen audits")

