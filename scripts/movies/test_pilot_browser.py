"""Browser smoke test of the isolated movie pilot; requires Python Playwright + Chromium."""
import functools
import http.server
import json
from pathlib import Path
import threading
from playwright.sync_api import sync_playwright

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
    extensions_map={**http.server.SimpleHTTPRequestHandler.extensions_map,".mjs":"text/javascript"}

def main():
    root=Path(__file__).resolve().parents[2]/"public"
    server=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Quiet,directory=str(root)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    url=f"http://127.0.0.1:{server.server_port}/filmes/"
    results=[]
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(headless=True)
            for width,height in [(390,844),(1440,900)]:
                page=browser.new_page(viewport={"width":width,"height":height})
                errs=[]
                page.on("pageerror",lambda e:errs.append(str(e)))
                page.goto(url)
                page.locator(".movie").first.wait_for()
                assert page.locator(".movie").count()==10
                before=page.locator(".movie .art strong").all_text_contents()
                page.locator("#shuffle").click()
                after=page.locator(".movie .art strong").all_text_contents()
                assert before!=after and before[:4]==after[:4]
                saved=after[-1]
                page.locator(".movie button").last.click()
                for _ in range(8):
                    page.locator("#shuffle").click()
                    assert page.locator(".movie[data-selected=true]").count()==1
                page.reload()
                page.locator(".movie").first.wait_for()
                assert page.locator(".movie[data-selected=true] .art strong").inner_text()==saved
                page.locator("#next").click()
                assert page.locator("#yearTitle").inner_text()=="1999"
                page.locator(".movie button").first.click()
                assert page.locator("#count").inner_text()=="2/3"
                page.locator("#collection").click()
                assert page.locator("#savedList li").count()==2
                page.locator("#back").click()
                page.locator("#clear").click()
                assert page.locator("#count").inner_text()=="1/3"
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                assert not errs,errs
                results.append({"viewport":f"{width}x{height}","cards":10,"rotation":True,"persistence":True,"collection":True,"undo":True,"noOverflow":True,"pageErrors":errs})
                page.close()
            browser.close()
    finally: server.shutdown()
    print(json.dumps(results))

if __name__=="__main__": main()
