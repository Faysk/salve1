"""Reproduce the mobile home lab measurements. Not field Web Vitals or a certification."""
import argparse,json,statistics
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser();p.add_argument('--url',default='https://salve1.faysk.dev/');p.add_argument('--runs',type=int,default=3);a=p.parse_args()
assert 1<=a.runs<=10
results=[]
with sync_playwright() as pw:
 b=pw.chromium.launch()
 for i in range(a.runs):
  ctx=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,reduced_motion='reduce')
  page=ctx.new_page();cdp=ctx.new_cdp_session(page)
  cdp.send('Network.enable');cdp.send('Network.setCacheDisabled',{'cacheDisabled':True})
  cdp.send('Network.emulateNetworkConditions',{'offline':False,'latency':150,'downloadThroughput':200000,'uploadThroughput':93750})
  cdp.send('Emulation.setCPUThrottlingRate',{'rate':4})
  page.add_init_script("""window.audit={lcp:0,cls:0};new PerformanceObserver(l=>{for(const e of l.getEntries())window.audit.lcp=e.startTime}).observe({type:'largest-contentful-paint',buffered:true});new PerformanceObserver(l=>{for(const e of l.getEntries())if(!e.hadRecentInput)window.audit.cls+=e.value}).observe({type:'layout-shift',buffered:true})""")
  page.goto(a.url,wait_until='load');page.wait_for_timeout(800)
  metrics=page.evaluate("""()=>({lcp:Math.round(audit.lcp),cls:audit.cls,load:Math.round(performance.getEntriesByType('navigation')[0].loadEventEnd),bytes:performance.getEntriesByType('resource').reduce((n,r)=>n+r.transferSize,0)})""")
  assert metrics['lcp']>0,'Missing LCP sample'
  results.append(metrics);print(json.dumps(metrics),flush=True);ctx.close()
 b.close()
print('MEDIAN',json.dumps({k:statistics.median(r[k] for r in results) for k in results[0]}))
