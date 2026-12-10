"""Test the universal collection on an isolated local stage."""
import argparse
import functools
import http.server
import json
from pathlib import Path
import threading
from playwright.sync_api import sync_playwright

class Quiet(http.server.SimpleHTTPRequestHandler):
    extensions_map={**http.server.SimpleHTTPRequestHandler.extensions_map,".mjs":"text/javascript"}
    def log_message(self,*args): pass

class Server(http.server.ThreadingHTTPServer):
    def handle_error(self,request,address):
        import sys
        if not isinstance(sys.exc_info()[1],(ConnectionAbortedError,ConnectionResetError,BrokenPipeError)):
            super().handle_error(request,address)

def smoke(root):
    server=Server(("127.0.0.1",0),functools.partial(Quiet,directory=str(root)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    base=f"http://127.0.0.1:{server.server_port}"
    results=[]
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(headless=True)
            for width,height in [(390,844),(1440,900)]:
                context=browser.new_context(viewport={"width":width,"height":height})
                page=context.new_page()
                errs=[]
                page.on("pageerror",lambda e:errs.append(str(e)))
                page.route("**/*",lambda route:route.continue_() if route.request.url.startswith(base) else route.abort())
                page.goto(base+"/filmes/")
                page.locator("#yearSelect").select_option("1994")
                page.locator(".movie button").first.click()
                page.locator("#yearSelect").select_option("1999")
                page.locator(".movie button").first.click()
                # Invalid year and cross-year ID must not inflate the film count.
                page.evaluate("""() => {const s=JSON.parse(localStorage.getItem('salve1:movies:v1'));s.choices['2020']='film-2020-fake';s.choices['1921']=s.choices['1994'];localStorage.setItem('salve1:movies:v1',JSON.stringify(s));localStorage.setItem('salve1:v2',JSON.stringify({'1950':'abcdefghijk'}));localStorage.setItem('salve1:games:v1',JSON.stringify({'1972':'Q123'}));}""")
                page.goto(base+"/")
                section=page.locator(".collection-group.movies")
                section.wait_for()
                assert section.locator(".collection-count").inner_text().startswith("2 / 8")
                assert page.locator("#universal-total").inner_text()=="4 de 140 escolhas possíveis"
                assert page.locator("#started-count").inner_text()=="3 de 3 universos iniciados"
                assert page.locator(".collection-group.music .collection-count").inner_text().startswith("1 / 77")
                assert page.locator(".collection-group.games .collection-count").inner_text().startswith("1 / 55")
                section.locator("summary").click()
                section.get_by_text("Forrest Gump: O Contador de Histórias",exact=True).wait_for()
                section.get_by_text("Matrix",exact=True).first.wait_for()
                assert section.locator(".collection-item").count()==2
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                # Live update in another tab via local storage event.
                peer=page.context.new_page()
                peer.goto(base+"/filmes/")
                peer.locator("#yearSelect").select_option("1999")
                peer.locator("#clear").click()
                page.wait_for_function("document.querySelector('.collection-group.movies .collection-count')?.textContent.startsWith('1 / 8')")
                peer.close()
                assert not errs,errs
                results.append({"viewport":f"{width}x{height}","filmCapacity":8,"combinedCapacity":140,"validPicks":2,"crossYearRejected":True,"titles":True,"musicGamesPreserved":True,"crossTabUpdate":True,"noOverflow":True,"pageErrors":errs})
                context.close()
            # Simulate failure of the movie module: old collection must still work.
            page=browser.new_page()
            page.route("**/filmes/catalog.mjs*",lambda route:route.abort())
            page.goto(base+"/")
            page.locator(".collection-group.music").wait_for()
            assert page.locator(".collection-group.games").count()==1
            assert page.locator(".collection-group.movies").count()==0
            assert page.locator("#universal-total").inner_text()=="0 de 132 escolhas possíveis"
            results.append({"movieModuleFailureFallback":True})
            browser.close()
    finally: server.shutdown()
    return results

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage",type=Path)
    a=p.parse_args()
    print(json.dumps(smoke(a.stage.resolve()/"public")))
