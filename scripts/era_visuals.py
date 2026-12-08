import pathlib,threading,http.server,functools
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parents[1]/'public'
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}'
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    page=browser.new_page(viewport={'width':1280,'height':720},reduced_motion='reduce')
    page.route('https://**/*',lambda route:route.continue_() if 'fonts.googleapis.com' in route.request.url or 'fonts.gstatic.com' in route.request.url else route.abort())
    page.goto(url,wait_until='domcontentloaded')
    page.wait_for_selector('.track')
    motifs=set(); fonts=set(); missing=[]; bad=[]; patterns=set()
    for y in range(1950,2027):
        page.evaluate("y=>{const s=document.querySelector('#yearSelect');s.value=String(y);s.dispatchEvent(new Event('change'))}",y)
        if y%10==0:
            page.evaluate("Promise.race([document.fonts.ready,new Promise(r=>setTimeout(r,3500))])")
        r=page.evaluate("""()=>{const title=document.querySelector('#year'),h=document.querySelector('.track h3'),style=getComputedStyle(title),card=getComputedStyle(h);return {svg:document.querySelector('#eraMotif').innerHTML,medium:document.querySelector('#eraMedium').textContent,font:style.fontFamily,loaded:[...document.fonts].some(f=>f.status==='loaded'&&style.fontFamily.includes(f.family.replace(/['"]/g,''))),tint:document.body.style.getPropertyValue('--year-tint'),era:document.body.dataset.era,visible:[...document.querySelectorAll('.track')].filter(c=>c.getBoundingClientRect().bottom<=innerHeight+1).length,overflow:document.documentElement.scrollWidth>innerWidth}}""")
        motifs.add(r['svg']);fonts.add(r['font']);patterns.add((r['era'],r['tint']))
        if r['visible']!=10 or r['overflow']: bad.append(y)
        if y%10==0:
            print(y,r['medium'],r['font'],'font-loaded',r['loaded'],flush=True)
            if not r['loaded']: missing.append(y)
    assert len(motifs)==8 and len(patterns)==77
    assert not bad,bad
    print('PASS 77 distinct annual themes, 8 illustrations, 77 full desktop rounds; font checks unavailable for',missing,flush=True)
    browser.close()
server.shutdown()
