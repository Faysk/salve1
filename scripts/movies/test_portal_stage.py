"""Read-only browser smoke of a prepared shared portal stage."""
import argparse
import functools
import http.server
import json
from pathlib import Path
import threading
from playwright.sync_api import sync_playwright

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
    extensions_map={**http.server.SimpleHTTPRequestHandler.extensions_map,".mjs":"text/javascript"}

class LocalServer(http.server.ThreadingHTTPServer):
    def handle_error(self,request,address):
        import sys
        if not isinstance(sys.exc_info()[1],(ConnectionAbortedError,ConnectionResetError,BrokenPipeError)):
            super().handle_error(request,address)

def smoke(root):
    server=LocalServer(("127.0.0.1",0),functools.partial(Quiet,directory=str(root)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    base=f"http://127.0.0.1:{server.server_port}"
    results=[]
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(headless=True)
            for width,height in [(390,844),(1440,900)]:
                page=browser.new_page(viewport={"width":width,"height":height})
                errs=[]
                page.on("pageerror",lambda e:errs.append(str(e)))
                page.route("**/*",lambda route:route.continue_() if route.request.url.startswith(base) else route.abort())
                assert page.goto(base+"/").status==200
                tile=page.locator('a.tile.movies[href="/filmes/"]')
                assert tile.count()==1
                tile.click()
                page.wait_for_url("**/filmes/")
                page.locator(".movie").first.wait_for()
                assert page.locator(".movie").count()==8
                assert page.locator("#yearSelect option").count()==8
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                page.locator("#yearSelect").select_option("1994")
                page.locator(".movie button").first.click()
                assert page.locator("#count").inner_text()=="1/8"
                page.locator("nav a[href='/games/']").click()
                page.wait_for_url("**/games/")
                assert page.locator("nav a[href='/filmes/']").count()==1
                page.locator("nav a[href='/filmes/']").click()
                page.wait_for_url("**/filmes/")
                page.locator(".movie").first.wait_for()
                assert page.locator("#count").inner_text()=="1/8"
                for path in ["/musicas/","/animes/","/games/"]:
                    assert page.goto(base+path).status==200
                    assert page.locator("nav a[href='/filmes/']").count()==1
                assert not errs,errs
                results.append({"viewport":f"{width}x{height}","homeTile":True,"filmRound":True,"allCategoryLinks":True,"crossCategoryPersistence":True,"filmNoOverflow":True,"pageErrors":errs})
                page.close()
            browser.close()
    finally: server.shutdown()
    return results

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage",type=Path)
    a=p.parse_args()
    print(json.dumps(smoke(a.stage.resolve()/"public")))
