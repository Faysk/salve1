import pathlib,threading,http.server,functools,base64
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parents[1]/'public'
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    page=browser.new_page(viewport={'width':1280,'height':720},reduced_motion='reduce')
    page.goto(f'http://127.0.0.1:{server.server_port}',wait_until='domcontentloaded')
    page.wait_for_selector('.track')
    page.locator('.track img').first.evaluate("(e)=>e.decode().catch(()=>{})")
    print(base64.b64encode(page.locator('.track').first.screenshot(type='jpeg',quality=48)).decode(),flush=True)
    browser.close()
server.shutdown()