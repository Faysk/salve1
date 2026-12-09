import functools,json,threading
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from pathlib import Path
from playwright.sync_api import sync_playwright
class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
server=ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Handler,directory=str(Path("public").resolve())))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f"http://127.0.0.1:{server.server_port}/games/"
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    for width,height in [(320,720),(390,844),(768,1024),(1280,720),(1440,900)]:
        page=browser.new_page(viewport={"width":width,"height":height})
        errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
        page.goto(url);page.locator("#cards .cover").first.wait_for()
        assert page.locator("#demo").is_visible()
        assert page.locator("#cards .cover").count()==10
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.evaluate("localStorage.setItem('salve1:v2','{\"2004\":\"music-test\"}')")
        page.locator("#yearSelect").select_option("2004");page.get_by_role("button",name="Salvar GTA San Andreas",exact=False).count()
        page.get_by_role("button",name="Salvar Grand Theft Auto: San Andreas — 2004").wait_for()
        old=page.locator("#cards .cover").evaluate_all("(els)=>els.map(e=>e.getAttribute('aria-label'))")
        page.locator("#shuffle").click()
        page.wait_for_function("(old)=>JSON.stringify([...document.querySelectorAll('#cards .cover')].map(e=>e.getAttribute('aria-label'))) !== JSON.stringify(old)",arg=old)
        assert page.locator("#cards .cover").count()==10
        page.get_by_role("button",name="Salvar Grand Theft Auto: San Andreas — 2004").focus()
        page.keyboard.press("Enter")
        page.wait_for_function("document.getElementById('year').textContent==='2005'")
        assert page.locator("#count").inner_text()=="1 / 55"
        page.reload();page.wait_for_function("document.getElementById('year').textContent==='2005'")
        assert page.locator("#count").inner_text()=="1 / 55"
        page.locator("#collection").click();page.locator("#saved .cover").wait_for()
        assert "San Andreas" in page.locator("#saved").inner_text()
        assert page.evaluate("localStorage.getItem('salve1:v2')")=='{"2004":"music-test"}'
        page.goto(url+"#mix=2004%3AQ193581");page.reload();page.locator("#saved .cover").wait_for()
        assert "Half-Life 2" in page.locator("#saved").inner_text()
        assert page.evaluate("JSON.parse(localStorage.getItem('salve1:games:v1'))['2004']")=="Q83265"
        assert page.locator("#export").is_disabled()
        page.locator("#back").click();page.locator("#yearSelect").select_option("2004")
        page.locator("#cards .cover[aria-pressed=true]").wait_for()
        page.locator("#undo").click();page.wait_for_function("document.getElementById('count').textContent==='0 / 55'")
        page.locator("#yearSelect").select_option("1973");page.wait_for_function("document.querySelectorAll('#cards .cover').length===9")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert not errors,errors
        print(f"PASS {width}x{height}: selection, shuffle, keyboard, reload, guest isolation, undo, short year, music isolation, overflow")
        page.close()
    browser.close()
server.shutdown()


