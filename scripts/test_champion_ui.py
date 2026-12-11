import argparse,json,threading,functools,http.server,os
from pathlib import Path
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser();p.add_argument('--stage',type=Path,required=True);a=p.parse_args()
root=a.stage/'public'
class Quiet(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root)))
threading.Thread(target=s.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{s.server_port}'
cat=json.loads((root/'catalog.json').read_bytes());choices={str(y):cat[str(y)][0][2] for y in (1950,1951,1952)}
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch()
  for w,h in [(320,740),(390,844),(1280,720),(1440,900)]:
   page=b.new_page(viewport={'width':w,'height':h});page.set_default_timeout(6000)
   requests=[];votes={};errors=[];mode={'status':200}
   page.on('pageerror',lambda e:errors.append(str(e)))
   def api(route):
    req=route.request;requests.append((req.method,req.url))
    if mode['status']!=200:return route.fulfill(status=mode['status'],json={'error':'unavailable'})
    if req.method=='POST':
     data=req.post_data_json
     assert set(data)==({'token','remove'} if data.get('remove') else {'token','year','id'})
     if data.get('remove'):votes.pop(data['token'],None)
     else:votes[data['token']]={'year':data['year'],'id':data['id'],'votes':1}
     return route.fulfill(json={'ok':True})
    return route.fulfill(json={'edition':'music','rows':list(votes.values())})
   page.route('https://**/*',lambda route:route.abort())
   page.route('**/api/champions/**',api)
   page.goto(base+'/battle/');page.wait_for_function("document.getElementById('status').textContent.includes('0 escolhas')")
   page.evaluate("(c)=>localStorage.setItem('salve1:v2',JSON.stringify(c))",choices);page.reload()
   page.wait_for_function("!document.getElementById('start').disabled")
   assert not requests
   page.locator('#championRanking-intro').click()
   page.wait_for_function("document.getElementById('championRankStatus').textContent.includes('Nenhum voto')")
   assert page.locator('#championRankPublish').is_disabled()
   page.locator('#championRankClose').click()
   page.locator('#start').click()
   for _ in range(2):page.locator('.pick').first.click()
   assert page.locator('#victory').is_visible() and all(m=='GET' for m,u in requests)
   page.locator('#championRanking-victory').click()
   page.wait_for_function("!document.getElementById('championRankPublish').disabled")
   assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
   if w in (390,1280):
    axe=Path(os.environ['TEMP'])/'salve1-axe-4.10.3'/'package'/'axe.min.js'
    page.add_script_tag(path=str(axe))
    result=page.evaluate("async()=>{const r=await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}});return r.violations.map(v=>({id:v.id,nodes:v.nodes.map(n=>n.target)}))}")
    assert not result,result
    print('PASS champion ranking accessibility',w,flush=True)

   page.locator('#championRankPublish').click()
   page.wait_for_function("document.getElementById('championRankList').children.length===1")
   assert len(votes)==1 and len([m for m,u in requests if m=='POST'])==1
   page.locator('#championRankClose').click();page.reload();page.locator('#resume').click()
   page.locator('#championRanking-victory').click()
   page.wait_for_function("!document.getElementById('championRankRemove').disabled")
   page.locator('#championRankRemove').click()
   page.wait_for_function("document.getElementById('championRankStatus').textContent.includes('Voto retirado')")
   assert not votes and len([m for m,u in requests if m=='POST'])==2
   mode['status']=503;page.locator('#championRankRefresh').click()
   page.wait_for_function("document.getElementById('championRankStatus').textContent.includes('indispon')")
   assert page.locator('#championRankPublish').is_disabled()
   page.locator('#championRankClose').click()
   assert page.evaluate("JSON.parse(localStorage.getItem('salve1:v2'))")==choices
   for edition in ('games','anime'):
    page.goto(base+'/battle/?edition='+edition)
    assert page.locator('#championRanking-intro').count()==0
   assert not errors,errors
   print('PASS champion UI',w,h,'explicit opt-in, publish, remove after reload, unavailable gate, collection isolation',flush=True)
   page.close()
  b.close()
finally:s.shutdown()