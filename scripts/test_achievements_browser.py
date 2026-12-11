import argparse,json,threading,functools,http.server,os
from pathlib import Path
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser();p.add_argument('--stage',type=Path,required=True);p.add_argument('--live',action='store_true');a=p.parse_args()
root=a.stage/'public'
class Quiet(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root)))
threading.Thread(target=s.serve_forever,daemon=True).start()
base='https://salve1.faysk.dev' if a.live else f'http://127.0.0.1:{s.server_port}'
cat=json.loads((root/'catalog.json').read_bytes());choices={str(y):cat[str(y)][0][2] for y in range(1950,1960)}
choices['1960']='___________'
version=json.loads((root/'games/catalog-index.json').read_bytes())['version']
game=json.loads((root/'games/catalog'/version/'2004.json').read_bytes())[0]['id']
seed=[{'year':1950,'id':choices['1950']},{'year':1951,'id':choices['1951']}]
battle={'version':1,'seed':seed,'decisions':['1950:'+choices['1950']]}
data={'salve1:v2':choices,'salve1:games:v1':{'2004':game},'salve1:animes:preview:v1':{'1986':'dragon-ball-1986'},'salve1:battle:v1:music':battle}
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch()
  for w,h in [(320,740),(390,844),(1280,720),(1440,900)]:
   page=b.new_page(viewport={'width':w,'height':h},reduced_motion='reduce')
   page.set_default_timeout(7000)
   errors=[];posts=[]
   page.on('pageerror',lambda e:errors.append(str(e)))
   page.on('request',lambda r:posts.append(r.url) if r.method=='POST' and '/cdn-cgi/' not in r.url else None)
   page.route('**/*',lambda route:route.continue_() if route.request.url.startswith(base) and route.request.method=='GET' else route.abort())
   page.goto(base+'/');page.wait_for_selector('#collection-achievements')
   page.locator('#collection-achievements').click()
   page.wait_for_selector('.achievement-card')
   assert page.locator('.achievement-card[data-earned=true]').count()==0
   page.keyboard.press('Escape')
   assert page.locator('#collection-achievements').evaluate('(e)=>document.activeElement===e')
   page.evaluate("(data)=>Object.entries(data).forEach(([k,v])=>localStorage.setItem(k,JSON.stringify(v)))",data)
   page.reload()
   before=page.evaluate("Object.fromEntries(Object.keys(localStorage).filter(k=>k.startsWith('salve1:')&&k!=='salve1:home:theme').map(k=>[k,localStorage.getItem(k)]))")
   page.locator('#collection-achievements').click()
   page.wait_for_selector('[data-achievement="music-battle"][data-earned="true"]')
   assert page.locator('[data-achievement="music-1950"]').get_attribute('data-earned')=='true'
   assert page.locator('[data-achievement="total-10"]').get_attribute('data-earned')=='true'
   assert page.locator('[data-achievement="universes"]').get_attribute('data-earned')=='true'
   assert page.locator('[data-achievement="games-battle"]').get_attribute('data-earned')=='false'
   assert page.locator('[data-achievement="music-2020"]').count()==0
   assert '1 registros' in page.locator('#achievement-status').inner_text()
   assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
   assert page.locator('#achievement-dialog').evaluate('(e)=>e.scrollWidth<=e.clientWidth+1')
   page.locator('#achievement-filter').select_option('games')
   assert page.locator('.achievement-card').count()>0 and page.locator('[data-achievement="music-battle"]').count()==0
   page.locator('#achievement-filter').select_option('all')
   if w in (390,1280):
    axe=Path(os.environ['TEMP'])/'salve1-axe-4.10.3'/'package'/'axe.min.js'
    page.add_script_tag(path=str(axe))
    def audit():
     v=page.evaluate("async()=>{const r=await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}});return r.violations.map(v=>({id:v.id,nodes:v.nodes.map(n=>n.target)}))}")
     assert not v,v
    audit()
    page.keyboard.press('Escape');page.locator('#theme').click();page.locator('#collection-achievements').click()
    page.wait_for_selector('[data-achievement="music-battle"][data-earned="true"]');audit()
    print('PASS dark/light accessibility',w,flush=True)
   assert page.evaluate("Object.fromEntries(Object.keys(localStorage).filter(k=>k.startsWith('salve1:')&&k!=='salve1:home:theme').map(k=>[k,localStorage.getItem(k)]))")==before
   page.evaluate("()=>{const c=JSON.parse(localStorage.getItem('salve1:v2'));delete c['1959'];localStorage.setItem('salve1:v2',JSON.stringify(c));localStorage.removeItem('salve1:battle:v1:music')}")
   page.locator('#achievement-refresh').click()
   page.wait_for_selector('[data-achievement="music-1950"][data-earned="false"]')
   assert page.locator('[data-achievement="music-battle"]').get_attribute('data-earned')=='false'
   page.keyboard.press('Escape');page.locator('#collection-retro').click();page.wait_for_selector('.retro-stat');page.keyboard.press('Escape')
   assert not posts and not errors,(posts,errors)
   print('PASS trophy cabinet',w,h,'catalog validation, battle replay, filters, refresh, no writes, retrospective',flush=True)
   page.close()
  b.close()
finally:s.shutdown()