import pathlib,threading,http.server,functools,json,os
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parents[1]
axe=pathlib.Path(os.environ['TEMP'])/'salve1-axe-4.10.3'/'package'/'axe.min.js'
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root/'public')))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}'
report=[]
with sync_playwright() as p:
    browser=p.chromium.launch()
    for w,h in [(390,844),(1280,720)]:
        page=browser.new_page(viewport={'width':w,'height':h},reduced_motion='reduce')
        page.set_default_timeout(6000)
        page.route('https://**/*',lambda route:route.abort())
        page.goto(url);page.wait_for_selector('.track');page.add_script_tag(path=str(axe))
        def check(state):
            result=page.evaluate("async()=>await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}})")
            violations=[{'id':v['id'],'nodes':[{'target':n['target'],'summary':n['failureSummary']} for n in v['nodes']]} for v in result['violations']]
            report.append({'width':w,'state':state,'violations':violations})
            print(w,state,json.dumps(violations,ensure_ascii=True),flush=True)
        page.locator('#yearSelect').select_option('1999')
        page.locator('#yearDetailsLabel').click()
        page.locator('#poolPanel summary').click();page.wait_for_selector('.pool-row')
        check('expanded catalogue')
        page.locator('#poolPanel summary').click()
        page.locator('#trackEvidencePanel summary').click()
        check('track evidence')
        page.locator('#playTab').click();page.locator('.choose').first.click()
        page.locator('#collection').click();page.get_by_role('button',name='Compartilhar escolha de 1999').click()
        check('single choice share')
        page.locator('#closeShare').click()
        page.locator('#transferButton').click()
        check('backup')
        page.goto(url+'/privacy.html');page.add_script_tag(path=str(axe));check('privacy')
        page.close()
    browser.close()
server.shutdown()
(root/'docs/accessibility-expanded-audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
assert not any(r['violations'] for r in report),'Accessibility issues found'