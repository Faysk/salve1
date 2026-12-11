"""Browser and manifest checks for the combined staged portal."""
import argparse,hashlib,json,threading
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from pathlib import Path
from playwright.sync_api import sync_playwright
parser=argparse.ArgumentParser();parser.add_argument("--stage",type=Path,required=True);a=parser.parse_args()
p=a.stage/"public"
m=json.loads((p/"portal-release.json").read_text(encoding="utf-8"))
for name,digest in m["files"].items():assert hashlib.sha256((p/name).read_bytes()).hexdigest()==digest,name
assert (p/"escolha.html").is_file() and (p/"trilha.html").is_file()
music=json.loads((p/"release.json").read_text(encoding="utf-8"))
for name,digest in music["files"].items():
 if name not in ("index.html","escolha.html","trilha.html"):assert hashlib.sha256((p/name).read_bytes()).hexdigest()==digest,name
assert (p/"musicas/index.html").read_text(encoding="utf-8").split("<body",1)[1]==(p/"trilha.html").read_text(encoding="utf-8").split("<body",1)[1]
server=ThreadingHTTPServer(("127.0.0.1",0),partial(SimpleHTTPRequestHandler,directory=str(p)))
threading.Thread(target=server.serve_forever,daemon=True).start();base=f"http://127.0.0.1:{server.server_port}"
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch(headless=True)
  for width,height in [(320,740),(390,844),(1280,720),(1440,900)]:
   page=b.new_page(viewport={"width":width,"height":height},reduced_motion="reduce");errors=[];page.set_default_timeout(6000);page.on("pageerror",lambda e:errors.append(str(e)))
   page.route("**/*",lambda route:route.continue_() if route.request.url.startswith(base) else route.abort())
   page.goto(base+"/");assert page.locator("h1").inner_text().replace("\n"," ")=="Escolha o que salvar"
   assert page.locator(".tile").count()==4 and page.locator("a.tile").count()==3 and page.locator("a.anime h3").inner_text()=="Animes"
   assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
   assert page.locator(".art img").count()==4 and page.locator(".hero-artwork img").count()==1
   page.wait_for_function("document.querySelector(\'.hero-artwork img\').complete && document.querySelector(\'.hero-artwork img\').naturalWidth>0")
   assert page.locator(".hero-artwork img").evaluate("i=>i.currentSrc").endswith("panorama-small.webp" if width<=720 else "panorama.webp")
   assert page.locator(".number").count()==0
   assert page.locator('.home-tools a[href="#universal-collection"]').count()==1
   if width>=1440:assert page.locator(".collection-groups").bounding_box()["y"]+page.locator(".collection-groups").bounding_box()["height"]<=height
   page.wait_for_function("Array.from(document.querySelectorAll(\'.art img\')).every(i=>i.complete&&i.naturalWidth>0)")
   assert page.evaluate("getComputedStyle(document.querySelector(\'.tile\')).animationName")=="none"
   if width>=1280:assert page.evaluate("Array.from(document.querySelectorAll(\'.tile\')).every(e=>e.getBoundingClientRect().bottom<=innerHeight)")
   page.evaluate("localStorage.setItem('salve1:v2',JSON.stringify({1950:'abcdefghijk'}));localStorage.setItem('salve1:games:v1',JSON.stringify({2004:'Q123'}))");page.reload()
   assert page.locator("#music-progress").inner_text()=="1 de 77 anos salvos"
   assert page.locator("#games-progress").inner_text()=="1 de 55 anos salvos"
   assert page.locator("#universal-total").inner_text()=="2 de 177 escolhas possíveis"
   assert page.locator("#overall-percent").inner_text()=="1,1%"
   assert page.locator("#started-count").inner_text()=="2 de 3 universos iniciados"
   music_row=json.loads((p/"catalog.json").read_text(encoding="utf-8"))["1950"][0]
   game_index=json.loads((p/"games/catalog-index.json").read_text(encoding="utf-8"))
   game_row=json.loads((p/"games/catalog"/game_index["version"]/"2004.json").read_text(encoding="utf-8"))[0]
   page.evaluate("([m,g])=>{localStorage.setItem('salve1:v2',JSON.stringify({1950:m}));localStorage.setItem('salve1:games:v1',JSON.stringify({2004:g}))}",[music_row[2],game_row["id"]]);page.reload()
   before=page.evaluate("()=>[localStorage.getItem('salve1:v2'),localStorage.getItem('salve1:games:v1')]")
   page.locator(".collection-group.music summary").click();page.locator(".collection-group.music .collection-item strong").wait_for()
   assert page.locator(".collection-group.music .collection-item strong").inner_text()!="Título indisponível"
   page.locator(".collection-group.games summary").click();page.locator(".collection-group.games .collection-item strong").wait_for()
   assert page.locator(".collection-group.games .collection-item strong").inner_text()==game_row["title"]
   assert before==page.evaluate("()=>[localStorage.getItem('salve1:v2'),localStorage.getItem('salve1:games:v1')]")
   page.locator("#theme").click();assert page.locator("html").get_attribute("data-theme")=="light"
   page.reload();assert page.locator("html").get_attribute("data-theme")=="light"
   assert page.locator('.salve-nav a[aria-current="page"]').inner_text().strip()=='In\u00edcio'
   assert page.locator('.salve-nav a').count()==5
   for dest in ['filmes']:
    page.locator(f'.salve-nav a[href="/#{dest}"]').click()
    assert page.locator('#'+dest).count()==1
   page.locator('.salve-nav a[href="/musicas/"]').click();page.wait_for_url('**/musicas/')
   page.wait_for_selector('.track')
   assert page.locator('.salve-nav a[aria-current="page"]').inner_text().strip()=='M\u00fasicas'
   assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
   if width>=1280:assert page.locator('#tracks .track').count()==10 and page.evaluate("Array.from(document.querySelectorAll('#tracks .track')).every(e=>e.getBoundingClientRect().bottom<=innerHeight)")
   page.locator('.salve-nav a[href="/games/"]').click();page.wait_for_url('**/games/')
   page.locator('#cards .cover').first.wait_for()
   assert page.locator('.salve-nav a[aria-current="page"]').inner_text().strip()=='Games'
   assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
   page.locator('.salve-nav a[href="/"]').click();page.wait_for_url(base+'/')
   assert before==page.evaluate("()=>[localStorage.getItem('salve1:v2'),localStorage.getItem('salve1:games:v1')]")
   page.locator("a.music").click();page.wait_for_url("**/musicas/");assert page.locator("#year").count()==1
   page.locator("a.brand").click();page.wait_for_url(base+"/")
   page.locator("a.games").click();page.wait_for_url("**/games/");page.locator("#cards .cover").first.wait_for(state="visible",timeout=10000)
   assert page.get_by_role("link",name="Músicas",exact=True).get_attribute("href")=="/musicas/"
   page.locator("a.brand").click();page.wait_for_url(base+"/")
   page.locator("a.anime").click();page.wait_for_url("**/animes/")
   assert page.locator(".salve-nav a[aria-current=page]").get_attribute("href")=="/animes/"
   assert page.locator(".card").count()==7 and page.evaluate("document.documentElement.scrollWidth <= innerWidth")
   page.locator(".card .save").first.click();assert page.locator("#count").inner_text()=="1 / 45";page.reload();assert page.locator(".card .save").first.get_attribute("aria-pressed")=="true"
   page.locator("#next").click();assert page.locator("#round").inner_text()=="1987";page.locator(".card .save").first.click();page.locator("#undo").click();assert page.locator("#count").inner_text()=="1 / 45"
   assert before==page.evaluate("()=>[localStorage.getItem('salve1:v2'),localStorage.getItem('salve1:games:v1')]")
   page.goto(base+"/#mix=1950%3Aabcdefghijk");page.wait_for_url("**/musicas/#mix=*")
   for kind in ('escolha','trilha'):
    page.goto(base+'/'+kind+'.html#mix=1950%3A'+music_row[2])
    page.wait_for_selector('#shareDialog[open]')
    assert page.locator('.salve-nav a[aria-current="page"]').get_attribute('href')=='/musicas/'
    page.locator('#closeShare').click()
    assert page.get_by_role('link',name='Games',exact=True).is_visible()
    assert before==page.evaluate("()=>[localStorage.getItem('salve1:v2'),localStorage.getItem('salve1:games:v1')]")
   assert not errors,errors
   print("PASS portal",width,height,flush=True);page.close()
  b.close()
finally:server.shutdown()
