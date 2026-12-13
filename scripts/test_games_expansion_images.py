"""Browser-level verification of every new external image with the same no-referrer policy as Games."""
from pathlib import Path
import functools,threading,json
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
report=json.loads((ROOT/'docs/media/games-expansion-image-review.json').read_bytes())
rows=report['records']
assert len(rows)==60 and len({r['id'] for r in rows})==60
class Handler(BaseHTTPRequestHandler):
 def do_GET(self):
  self.send_response(200);self.send_header('Content-Type','text/html');self.end_headers();self.wfile.write(b'<!doctype html><title>Games image audit</title><body></body>')
 def log_message(self,*a):pass
server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
threading.Thread(target=server.serve_forever,daemon=True).start()
results=[]
with sync_playwright() as p:
 browser=p.chromium.launch(headless=True)
 page=browser.new_page(viewport={'width':1440,'height':900})
 page.goto(f'http://127.0.0.1:{server.server_port}/')
 for start in range(0,len(rows),12):
  batch=rows[start:start+12]
  res=page.evaluate("""async rows=>Promise.all(rows.map(r=>new Promise(resolve=>{const img=new Image();let done=false;const finish=(status)=>{if(done)return;done=true;clearTimeout(timer);const result={id:r.id,status,width:img.naturalWidth,height:img.naturalHeight};img.remove();resolve(result)};const timer=setTimeout(()=>finish('timeout'),12000);img.referrerPolicy='no-referrer';img.decoding='async';img.onload=()=>finish('loaded');img.onerror=()=>finish('error');document.body.append(img);img.src=r.url;})))""",batch)
  results.extend(res)
  print('BATCH',start+1,[(r['id'],r['status'],r['width'],r['height']) for r in res],flush=True)
 browser.close()
server.shutdown()
byid={r['id']:r for r in rows}
bad=[x for x in results if x['status']!='loaded' or (x['width'],x['height'])!=(byid[x['id']]['width'],byid[x['id']]['height'])]
out={'results':results,'verified':len(results)-len(bad),'failed':bad,'note':'Browser image load and natural dimensions, not copyright clearance.'}
(ROOT/'docs/media/games-expansion-browser-audit.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print('BROWSER VERIFIED',out['verified'],'FAILED',bad,flush=True)
assert not bad,bad

