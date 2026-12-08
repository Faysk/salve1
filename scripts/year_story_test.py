import pathlib,threading,http.server,functools,json
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parents[1]/'public'
cat=json.loads((root/'catalog.json').read_text(encoding='utf-8'))
events=json.loads((root/'milestones.json').read_text(encoding='utf-8'))
assert len(events)==77 and set(events)==set(cat)
assert all(len(e)==4 and e[3].startswith('https://') for e in events.values())
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}'
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    for width,height in [(320,640),(390,844),(1280,720)]:
        page=browser.new_page(viewport={'width':width,'height':height},reduced_motion='reduce')
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.route('https://**/*',lambda route:route.abort())
        page.goto(url);page.wait_for_selector('.track')
        page.wait_for_function('Object.keys(milestones).length===77')
        page.locator('#yearDetailsLabel').click()
        for y in range(1950,2027):
            r=page.evaluate("""y=>{const s=document.querySelector('#yearSelect');s.value=String(y);s.dispatchEvent(new Event('change'));return {title:$('annualTitle').textContent,first:$('annualFirst').textContent,credits:Number($('annualCredits').textContent),returning:Number($('annualReturning').textContent),top:$('annualTop').children.length,event:!$('annualMilestone').hidden,href:$('milestoneSource').getAttribute('href'),overflow:document.documentElement.scrollWidth>innerWidth}}""",y)
            assert r['title']==f'Retrato de {y}' and r['first']==' — '.join(cat[str(y)][0][:2]),(y,r)
            assert 1<=r['credits']<=10 and 0<=r['returning']<=r['credits'] and r['top']==3,(y,r)
            assert r['event']==(str(y) in events) and not r['overflow'],(width,y,r)
            if r['event']:assert r['href']==events[str(y)][3]
        page.locator('.milestone-index summary').click()
        assert page.locator('.milestone-jump').count()==7
        page.locator('#milestoneFilter').select_option('all')
        assert page.locator('.milestone-jump').count()==len(events)
        page.locator('.milestone-jump').filter(has_text='1959').click()
        assert page.locator('#year').inner_text()=='1959'
        assert page.locator('.milestone-jump[aria-current=date]').inner_text().startswith('1959')
        assert page.evaluate("document.activeElement.id")== 'yearDetailsLabel'
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        assert not errors,errors
        print('PASS',width,'77 annual snapshots, 77 sourced milestones, no overflow',flush=True)
        page.close()
    browser.close()
server.shutdown()
