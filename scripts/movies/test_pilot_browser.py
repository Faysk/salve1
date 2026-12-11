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
                page.route("https://www.youtube-nocookie.com/**",lambda r:r.fulfill(status=200,content_type="text/html",body="<html>Player fixture</html>"))
                page.goto(url)
                page.locator(".movie").first.wait_for()
                assert page.locator(".movie").count()==8
                assert page.locator("#shuffle").is_disabled()
                page.locator("#yearSelect").select_option("1994")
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
                page.locator("#yearSelect").select_option("1994")
                assert page.locator(".movie[data-selected=true] .art strong").inner_text()==saved
                page.locator("#next").click()
                assert page.locator("#yearTitle").inner_text()=="1999"
                page.locator(".movie button").first.click()
                assert page.locator("#count").inner_text()=="2/16"
                page.locator("#collection").click()
                assert page.locator("#savedList li").count()==2
                page.locator("#back").click()
                page.locator("#clear").click()
                assert page.locator("#count").inner_text()=="1/16"
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                for year in ["1921","1939","1942","1957","1968","1977","1982","1985","1993","1994","1999","2002","2008","2010","2019","2022"]:
                    page.locator("#yearSelect").select_option(year)
                    assert page.locator(".movie").count()==(8 if year=="1921" else 10)
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                page.locator("#decadeSelect").select_option("1980")
                assert page.locator("#yearTitle").inner_text()=="1982"
                page.locator("#yearSelect").select_option("1985")
                assert page.locator("body").get_attribute("data-era")=="1980"
                page.locator("#soundFrame iframe").wait_for(state="detached")
                page.get_by_role("button",name="Ouvir trilha de De Volta para o Futuro").click()
                assert page.locator("#soundDialog").is_visible()
                assert page.locator("#soundFrame iframe").get_attribute("src")=="https://www.youtube-nocookie.com/embed/AG4Za5MOcgw"
                assert page.locator("#trackSource").get_attribute("href")=="https://www.youtube.com/watch?v=AG4Za5MOcgw"
                page.keyboard.press("Escape")
                assert not page.locator("#soundDialog").is_visible()
                page.locator("#soundFrame iframe").wait_for(state="detached")
                assert page.locator(".sound-button").first.evaluate("e=>e===document.activeElement")
                for y,title,video,genre in [
                    ("1939","O Mágico de Oz","XW5nIlIfR5s","fantasy"),
                    ("1968","Era Uma Vez no Oeste","QLnW6IBGINI","western"),
                    ("1977","Os Embalos de Sábado à Noite","fNFzfwLM72c","music"),
                ]:
                    page.locator("#yearSelect").select_option(y)
                    card=page.locator(".movie").filter(has=page.get_by_role("button",name="Salvar "+title,exact=True))
                    assert card.locator(".art").get_attribute("data-genre")==genre
                    assert card.locator(".genre-motif").count()==1
                    assert page.locator("#soundCount").inner_text().startswith("1 trilha ")
                    card.get_by_role("button",name="Ouvir trilha de "+title,exact=True).click()
                    assert page.locator("#soundFrame iframe").get_attribute("src")=="https://www.youtube-nocookie.com/embed/"+video
                    page.keyboard.press("Escape")
                    page.locator("#soundFrame iframe").wait_for(state="detached")
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                assert not errs,errs
                results.append({"viewport":f"{width}x{height}","cards":10,"rotation":True,"persistence":True,"collection":True,"undo":True,"noOverflow":True,"soundtrackLifecycle":True,"decadeSelector":True,"newSoundtracks":3,"genreArt":True,"pageErrors":errs})
                page.close()
            browser.close()
    finally: server.shutdown()
    print(json.dumps(results))

if __name__=="__main__": main()
