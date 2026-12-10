import json,threading,functools,http.server,argparse
from PIL import Image
from pathlib import Path
from playwright.sync_api import sync_playwright
parser=argparse.ArgumentParser();parser.add_argument('--stage',required=True,type=Path);args=parser.parse_args()
p=args.stage/'public'
class Quiet(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(p)))
threading.Thread(target=s.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{s.server_port}'
cat=json.loads((p/'catalog.json').read_bytes());idx=json.loads((p/'games/catalog-index.json').read_bytes())
music={str(y):cat[str(y)][0][2] for y in range(1950,2027)}
games={str(y):json.loads((p/'games/catalog'/idx['version']/f'{y}.json').read_bytes())[0]['id'] for y in idx['years']}
anime={str(y):rows[0][0] for y,rows in json.loads((p/'battle/anime-catalog.json').read_bytes()).items()}
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch()
  for w,h in [(320,740),(390,844),(1280,720),(1440,900)]:
   page=b.new_page(viewport={'width':w,'height':h});page.set_default_timeout(6000);errors=[];posts=[]
   page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:posts.append(r.url) if r.method=='POST' else None)
   page.route('https://**/*',lambda route:route.abort())
   page.goto(base+'/battle/');page.wait_for_function("document.getElementById('status').textContent.includes('0 escolhas')")
   assert page.locator('#start').is_disabled()
   page.evaluate("([m,g,a])=>{localStorage.setItem('salve1:v2',JSON.stringify(m));localStorage.setItem('salve1:games:v1',JSON.stringify(g));localStorage.setItem('salve1:animes:preview:v1',JSON.stringify(a))}",[music,games,anime])
   snapshot=page.evaluate("()=>[localStorage.getItem('salve1:v2'),localStorage.getItem('salve1:games:v1'),localStorage.getItem('salve1:animes:preview:v1')]")
   for edition,source in [('music',music),('games',games),('anime',anime)]:
    page.goto(base+'/battle/?edition='+edition);page.wait_for_function("!document.getElementById('start').disabled")
    page.locator('#start').click();page.locator('.pick').first.wait_for()
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    assert page.locator('#counter').inner_text()==f'0 / {len(source)-1} duelos'
    page.locator('.pick').last.click()
    assert page.locator('#counter').inner_text()==f'1 / {len(source)-1} duelos'
    page.locator('#pause').click();page.reload();page.locator('#resume').click()
    assert page.locator('#counter').inner_text()==f'1 / {len(source)-1} duelos'
    page.locator('#undo').click();assert page.locator('#counter').inner_text()==f'0 / {len(source)-1} duelos'
    if w==390:
     if edition=='music' and page.locator('.listen').count():
      page.locator('.listen').first.click();assert page.locator('iframe').count()==1
      if page.locator('.listen').count()>1:page.locator('.listen').last.click();assert page.locator('iframe').count()==1
     for i in range(len(source)-1):page.locator('.pick').first.click()
     assert page.locator('#victory').is_visible() and page.locator('#log li').count()==len(source)-1
     assert page.locator('iframe').count()==0
     with page.expect_download() as downloaded:page.locator('#downloadPoster').click()
     with Image.open(downloaded.value.path()) as im:assert im.size==(1080,1350)
     page.reload();page.locator('#resume').click();assert page.locator('#victory').is_visible()
     page.locator('#again').click();page.locator('#cancelReset').click();assert page.locator('#victory').is_visible()
     page.locator('#again').click();page.locator('#confirmReset').click();assert page.locator('#counter').inner_text()==f'0 / {len(source)-1} duelos'
    assert snapshot==page.evaluate("()=>[localStorage.getItem('salve1:v2'),localStorage.getItem('salve1:games:v1'),localStorage.getItem('salve1:animes:preview:v1')]")
   assert not errors and not posts,(errors,posts)
   print('PASS battle',w,h,'music, games, anime, isolated storage, resume, undo, no overflow',flush=True);page.close()
  b.close()
finally:s.shutdown()