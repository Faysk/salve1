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
  page.goto(url);page.locator("#cards .cover").first.wait_for();assert not page.locator("#gamesRankButton").is_visible()
  page.evaluate("localStorage.setItem('salve1:games:v1',JSON.stringify({2004:'Q83265'}));localStorage.setItem('salve1:year','1950');localStorage.setItem('salve1:games:year','2004');localStorage.setItem('salve1:voter','music-token')")
  page.route("**/games/catalog-index.json",lambda r:r.fulfill(json={**index,"prototype":False,"rankingEnabled":True}))
  votes={};requests=[]
  def api(r):
   if "/ranking?" in r.request.url:r.fulfill(json={"category":"games","year":2004,"total":len(votes),"counts":{q:list(votes.values()).count(q) for q in votes.values()}})
   else:
    b=r.request.post_data_json;requests.append(b)
    if b.get("remove"):votes.pop(b["token"],None)
    else:votes[b["token"]]=b["game"]
    r.fulfill(json={"ok":True})
  page.route("**/api/games/**",api);page.reload();page.locator("#cards .cover").first.wait_for()
  page.locator("#gamesRankButton").click();page.locator("#gamesRankPublish").wait_for();page.wait_for_function("!document.getElementById('gamesRankPublish').disabled")
  assert len(requests)==0
  page.locator("#gamesRankPublish").click();page.wait_for_function("document.getElementById('gamesRankStatus').textContent.startsWith('Voto publicado!')")
  assert list(votes.values())==["Q83265"];assert page.locator("#gamesRankList li").count()==1
  page.locator("#gamesRankRemove").click();page.wait_for_function("document.getElementById('gamesRankStatus').textContent.startsWith('Voto retirado.')");assert not votes
  assert page.evaluate("localStorage.getItem('salve1:voter')")=="music-token";assert page.evaluate("JSON.parse(localStorage.getItem('salve1:games:v1'))") == {"2004":"Q83265"}
  page.keyboard.press("Escape");assert not page.locator("#gamesRankDialog").is_visible()
  page.unroute("**/api/games/**");page.route("**/api/games/**",lambda r:r.fulfill(status=503,body="unavailable"));page.locator("#gamesRankButton").click();page.wait_for_function("document.getElementById('gamesRankStatus').textContent.includes('continua salva')");assert page.locator("#gamesRankPublish").is_disabled()
  assert not errors,errors;print(f"PASS {w}x{h}: hidden in prototype, opt-in, publish, remove, error, music separation")
  page.close()
 browser.close()
server.shutdown()

