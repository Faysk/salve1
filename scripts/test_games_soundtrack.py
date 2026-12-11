"""Browser soundtrack lifecycle and decade treatments; fake provider, no audio downloads."""
import functools,json,threading,os
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
root=Path(os.environ.get("GAMES_TEST_PUBLIC","public")).resolve()
server=ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Handler,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f"http://127.0.0.1:{server.server_port}/games/"
with sync_playwright() as p:
 b=p.chromium.launch(headless=True)
 for w,h in [(320,720),(390,844),(1280,720),(1440,900)]:
  page=b.new_page(viewport={"width":w,"height":h},reduced_motion="reduce");page.set_default_timeout(12000)
  errors=[];requests=[];page.on("pageerror",lambda e:errors.append(str(e)))
  page.route("https://**/*",lambda r:r.abort())
  def embed(r):
   requests.append(r.request.url);r.fulfill(status=200,content_type="text/html",body="<html><body>Provider test</body></html>")
  page.route("https://www.youtube-nocookie.com/**",embed)
  page.goto(url);page.locator("#cards .cover").first.wait_for()
  assert not requests and page.locator("iframe").count()==0
  for y in (1972,1985,1995,2004,2011,2020):
   page.locator("#yearSelect").select_option(str(y));page.locator("#cards .cover").first.wait_for()
   assert page.locator("html").get_attribute("data-era")==str(y//10*10)
   assert page.locator("#round .round-banner").evaluate("e=>getComputedStyle(e).backgroundImage")!="none"
   assert page.locator("#round .round-banner").evaluate("e=>getComputedStyle(e).animationName")=="none"
   assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
  page.locator("#yearSelect").select_option("2011")
  minecraft=page.get_by_role("button",name="Ouvir tema de Minecraft",exact=True);minecraft.wait_for()
  before=page.evaluate("localStorage.getItem('salve1:games:v1')")
  minecraft.click();dialog=page.locator(".soundtrack-dialog");assert dialog.is_visible()
  assert dialog.locator("h2").inner_text()=="Sweden"
  assert page.locator("iframe").count()==0
  assert dialog.get_by_role("link",name="Abrir no YouTube").get_attribute("href")=="https://www.youtube.com/watch?v=5w3rRFWzjcM"
  dialog.get_by_role("button",name="Reproduzir no player").click()
  page.wait_for_function("document.querySelector('.soundtrack-slot iframe')!==null")
  assert page.locator("iframe").count()==1
  assert page.evaluate("localStorage.getItem('salve1:games:v1')")==before
  page.keyboard.press("Escape");page.locator("iframe").wait_for(state="detached")
  page.get_by_role("button",name="Ouvir tema de The Elder Scrolls V: Skyrim",exact=True).click()
  assert dialog.locator("h2").inner_text()=="Dragonborn"
  dialog.get_by_role("button",name="Reproduzir no player").click()
  page.wait_for_function("document.querySelector('.soundtrack-slot iframe')!==null")
  dialog.get_by_role("button",name="Fechar trilha sonora").click();page.locator("iframe").wait_for(state="detached")
  page.locator("#yearSelect").select_option("2015")
  page.get_by_role("button",name="Ouvir tema de The Witcher 3: Wild Hunt",exact=True).click()
  assert dialog.locator("h2").inner_text()=="The Trail"
  assert dialog.get_by_role("link",name="Ouvir no Spotify").get_attribute("href")=="https://open.spotify.com/track/3PTnvifdJ0MAjFNJXghuTY"
  assert dialog.get_by_role("button",name="Reproduzir no player").count()==0
  assert page.locator("iframe").count()==0
  page.keyboard.press("Escape")
  page.locator("#yearSelect").select_option("2016")
  page.get_by_role("button",name="Ouvir tema de Doom",exact=True).click()
  assert dialog.locator("h2").inner_text()=="BFG Division"
  assert dialog.get_by_role("link",name="Ouvir no Spotify").count()==0
  dialog.get_by_role("button",name="Reproduzir no player").click()
  assert "start=1988" in dialog.locator("iframe").get_attribute("src")
  assert "end=2494" in dialog.locator("iframe").get_attribute("src")
  page.keyboard.press("Escape")
  page.locator("iframe").wait_for(state="detached")
  page.locator("#yearSelect").select_option("2001")
  page.get_by_role("button",name="Ouvir tema de Halo: Combat Evolved",exact=True).click()
  assert dialog.get_by_role("link",name="Abrir album no Spotify").get_attribute("href").endswith("/2Zatj8FPmof2YCaUeSrYDt")
  page.keyboard.press("Escape")
  page.locator("#yearSelect").select_option("2011")
  page.get_by_role("button",name="Salvar este jogo: Minecraft",exact=True).click()
  page.wait_for_function("document.getElementById('year').textContent==='2012'")
  assert json.loads(page.evaluate("localStorage.getItem('salve1:games:v1')"))["2011"]=="Q49740"
  assert not errors,errors
  print(f"PASS {w}x{h}: six eras, no automatic player, track identity, single iframe, Escape, separate save",flush=True)
  page.close()
 b.close()
server.shutdown()

