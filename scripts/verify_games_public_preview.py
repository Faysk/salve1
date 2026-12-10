import argparse,json,hashlib,urllib.request,urllib.error,concurrent.futures
from pathlib import Path
from playwright.sync_api import sync_playwright
parser=argparse.ArgumentParser();parser.add_argument("--stage",type=Path,required=True);args=parser.parse_args()
base="https://salve1.faysk.dev";stage=args.stage/"public"
def fetch(path):
 req=urllib.request.Request(base+path,headers={"Accept-Encoding":"identity","Cache-Control":"no-cache","User-Agent":"Salve1 release verifier"})
 with urllib.request.urlopen(req,timeout=12) as r:return r.read()
manifest=json.loads((stage/"games/release.json").read_text(encoding="utf-8"))
assert json.loads(fetch("/games/release.json"))==manifest
music=json.loads((stage/"release.json").read_text(encoding="utf-8"))
assert json.loads(fetch("/release.json"))==music
def check(pair):
 name,sha=pair
 if name=="index.html":
  html=fetch("/games/").decode("utf-8");assert "Pr\u00e9via p\u00fablica" in html and "noindex" in html and "/games/app.mjs" in html
 else:assert hashlib.sha256(fetch("/games/"+name)).hexdigest()==sha,name
 return name
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
 names=list(pool.map(check,manifest["files"].items()))
print("PASS live Games assets",len(names),"including all 55 year files",flush=True)
def music_check(pair):
 name,expected=pair
 if name in ("index.html","escolha.html","trilha.html"):
  html=fetch("/" if name=="index.html" else "/"+name).decode("utf-8")
  assert 'name="salve1-release" content="'+music["version"]+'"' in html
 elif name=="privacy.html":
  import re
  pattern=rb'<main class="privacy-page">.*?</main>'
  actual=re.search(pattern,fetch("/"+name),re.S);local=re.search(pattern,(stage/name).read_bytes(),re.S)
  assert actual and local and actual.group()==local.group()
 else:assert hashlib.sha256(fetch("/"+name)).hexdigest()==expected,name
 return name
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
 musical=list(pool.map(music_check,music["files"].items()))
print("PASS live music release",music["version"],len(musical),"asset hashes or HTML checks",flush=True)

for path in ["/api/games/ranking?year=2004","/api/games/analytics/round"]:
 try:fetch(path);raise AssertionError(path)
 except urllib.error.HTTPError as e:assert e.code==503,(path,e.code)
for year in (1950,2004,2026):
 r=json.loads(fetch("/api/ranking?year="+str(year)));assert r["year"]==year and r["total"]==sum(r["counts"].values())
print("PASS music rankings and disabled games APIs",flush=True)
with sync_playwright() as p:
 browser=p.chromium.launch(headless=True)
 for w,h in [(390,844),(1440,900)]:
  page=browser.new_page(viewport={"width":w,"height":h},reduced_motion="reduce");page.set_default_timeout(12000);errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
  page.goto(base+"/games/",wait_until="domcontentloaded");page.locator("#cards .cover").first.wait_for()
  assert page.locator("#demo").is_visible() and "Pr\u00e9via" in page.locator("#demo").inner_text()
  assert page.locator("#analyticsButton").is_hidden() and page.locator("#gamesRankButton").is_hidden()
  page.locator("#timelineButton").click();assert page.locator(".timeline-year").count()==55;page.locator(".timeline-year[aria-label^='2004,']").click()
  page.get_by_role("button",name="Salvar Grand Theft Auto: San Andreas \u2014 2004").click();page.wait_for_function("document.getElementById('year').textContent==='2005'")
  page.locator("#collection").click();page.locator("#saved .cover").wait_for();page.locator("#posterButton").click();page.locator("#posterStory").click();assert page.locator("#posterCanvas").evaluate("(c)=>c.width===1080&&c.height===1920")
  assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
  assert not errors,errors
  print("PASS live browser",w,h,"timeline, selection, collection, story",flush=True)
  page.close()
 browser.close()

