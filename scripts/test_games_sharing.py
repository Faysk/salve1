import functools,json,threading,struct
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from pathlib import Path
from playwright.sync_api import sync_playwright
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
class Server(ThreadingHTTPServer):
 def handle_error(self,*args):pass
server=Server(("127.0.0.1",0),functools.partial(Handler,directory=str(Path("public").resolve())))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f"http://127.0.0.1:{server.server_port}/games/"
with sync_playwright() as p:
 browser=p.chromium.launch(headless=True)
 for w,h in [(390,844),(1440,900)]:
  page=browser.new_page(viewport={"width":w,"height":h},accept_downloads=True)
  page.set_default_timeout(10000);errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
  page.route("https://thumb.wikimedia.org/**",lambda r:r.abort())
  page.goto(url);page.locator("#cards .cover").first.wait_for()
  page.evaluate("localStorage.setItem('salve1:games:v1',JSON.stringify({2004:'Q83265',2018:'Q27438121'}));localStorage.setItem('salve1:v2','music-sentinel')")
  page.reload();page.locator("#cards .cover").first.wait_for();page.locator("#collection").click();page.locator("#saved .cover").first.wait_for()
  page.locator("#posterButton").click();assert page.locator("#posterDialog").is_visible()
  assert page.locator("#posterCanvas").evaluate("(c)=>c.width===1080&&c.height===1350&&c.getContext('2d').getImageData(0,0,1,1).data[3]===255")
  with page.expect_download() as d:page.locator("#posterDownload").click()
  b=Path(d.value.path()).read_bytes();assert b[:8]==b"\x89PNG\r\n\x1a\n" and struct.unpack(">II",b[16:24])==(1080,1350) and len(b)>10000
  page.locator("#posterStory").click()
  assert page.locator("#posterStory").get_attribute("aria-pressed")=="true"
  assert page.locator("#posterCanvas").evaluate("(c)=>c.width===1080&&c.height===1920")
  with page.expect_download() as story:page.locator("#posterDownload").click()
  sb=Path(story.value.path()).read_bytes();assert sb[:8]==b"\x89PNG\r\n\x1a\n" and struct.unpack(">II",sb[16:24])==(1080,1920)
  assert story.value.suggested_filename=="salve1-games-story.png"
  page.locator("#posterPortrait").click();assert page.locator("#posterCanvas").evaluate("(c)=>c.height===1350")
  assert page.locator('meta[property="og:image"]').get_attribute("content").endswith("/games/og-games.png")
  og=page.request.get(url+"og-games.png");assert og.ok and struct.unpack(">II",og.body()[16:24])==(1200,630)
  assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
  page.keyboard.press("Escape");assert not page.locator("#posterDialog").is_visible()
  page.get_by_role("button",name="Compartilhar escolha de 2004").click()
  assert page.locator("#posterCanvas").get_attribute("aria-label")=="Cartão da escolha de 2004"
  page.locator("#posterClose").click()
  page.evaluate("location.hash='#mix=2004%3AQ193581%2C2018%3AQ27438121'")
  page.get_by_role("heading",name="Coleção compartilhada").wait_for()
  page.locator("#compareButton").wait_for()
  page.locator("#compareButton").click()
  page.wait_for_function("document.getElementById('compareSummary').textContent.startsWith('1 iguais') && document.getElementById('compareSummary').textContent.includes('1 diferentes')")
  page.locator("#compareRows p").nth(1).wait_for()
  assert "Half-Life 2" in page.locator("#compareRows").inner_text()
  assert page.evaluate("JSON.parse(localStorage.getItem('salve1:games:v1'))")=={"2004":"Q83265","2018":"Q27438121"}
  assert page.evaluate("localStorage.getItem('salve1:v2')")=="music-sentinel"
  assert page.locator("#posterButton").is_disabled()
  assert not errors,errors
  print(f"PASS {w}x{h}: PNG 1080x1350 ({len(b)} bytes), Story 1080x1920, OG 1200x630, single poster, dialog Escape, guest comparison and storage isolation")
  page.close()
 browser.close()
server.shutdown()


