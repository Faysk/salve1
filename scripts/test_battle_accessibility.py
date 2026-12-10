import json,threading,functools,http.server,argparse,os
from pathlib import Path
from playwright.sync_api import sync_playwright
a=argparse.ArgumentParser();a.add_argument('--stage',type=Path,required=True);a=a.parse_args()
p=a.stage/'public';axe=Path(os.environ['TEMP'])/'salve1-axe-4.10.3'/'package'/'axe.min.js'
class Quiet(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(p)))
threading.Thread(target=s.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{s.server_port}'
cat=json.loads((p/'catalog.json').read_bytes());choices={str(y):cat[str(y)][0][2] for y in (1950,1951,1952)}
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch()
  for w,h in [(390,844),(1280,720)]:
   page=b.new_page(viewport={'width':w,'height':h});page.route('https://**/*',lambda route:route.abort())
   page.goto(base+'/battle/');page.wait_for_function("document.getElementById('status').textContent.includes('0 escolhas')")
   page.evaluate("(c)=>localStorage.setItem('salve1:v2',JSON.stringify(c))",choices);page.reload();page.wait_for_function("!document.getElementById('start').disabled")
   page.add_script_tag(path=str(axe))
   def audit(state):
    v=page.evaluate("async()=>{const r=await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}});return r.violations.map(v=>({id:v.id,nodes:v.nodes.map(n=>n.target)}))}")
    assert not v,(w,state,v)
    print('PASS accessibility',w,state,flush=True)
   audit('intro');page.locator('#start').click();audit('duel')
   page.locator('.pick').first.click();page.locator('.pick').first.click();audit('victory')
   page.locator('#again').click();audit('restart confirmation');page.close()
  b.close()
finally:s.shutdown()