import pathlib,threading,http.server,functools,json,os
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parents[1]
axe=pathlib.Path(os.environ['TEMP'])/'salve1-axe-4.10.3'/'package'/'axe.min.js'
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root/'public')))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}'
report=[]
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    for width,height in [(390,844),(1280,720)]:
        page=browser.new_page(viewport={'width':width,'height':height},reduced_motion='reduce')
        page.route('https://**/*',lambda route:route.abort())
        page.goto(url);page.wait_for_selector('.track')
        page.add_script_tag(path=str(axe))
        for y in range(1950,2021,10):
            page.locator('#yearSelect').select_option(str(y))
            page.locator('.choose').nth(0).click()
            result=page.evaluate("async()=>await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}})")
            report.append({'width':width,'state':str(y),'violations':[{'id':v['id'],'impact':v['impact'],'nodes':[{'target':n['target'],'summary':n['failureSummary']} for n in v['nodes']]} for v in result['violations']]})
            print(width,y,[(v['id'],len(v['nodes'])) for v in result['violations']],flush=True)
        page.route('**/api/ranking?*',lambda route:route.fulfill(json={'year':2020,'total':0,'counts':{}}))
        for state in ['ranking','collection','share']:
            if state=='ranking':
                page.locator('#rankButton').click()
                page.wait_for_selector('.rank-row')
            elif state=='collection':
                page.locator('#closeRank').click()
                page.locator('#collection').click()
            else:page.locator('#shareMix').click()
            result=page.evaluate("async()=>await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}})")
            report.append({'width':width,'state':state,'violations':[{'id':v['id'],'impact':v['impact'],'nodes':[{'target':n['target'],'summary':n['failureSummary']} for n in v['nodes']]} for v in result['violations']]})
            print(width,state,[(v['id'],len(v['nodes'])) for v in result['violations']],flush=True)
        page.close()
    browser.close()
server.shutdown()
(root/'docs/accessibility-audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')

assert not any(r['violations'] for r in report),'Accessibility issues found'
