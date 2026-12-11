"""Browser smoke test of the isolated movie pilot; requires Python Playwright + Chromium."""
import functools
import re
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
    source=(root/"filmes/catalog.mjs").read_text(encoding="utf-8")
    catalog=json.loads(re.search(r"export const catalog = (\{.*\});\s*$",source,re.S).group(1))
    years=sorted(catalog)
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
                assert page.locator(".historical-poster").count()==3
                for image in page.locator(".historical-poster").all():
                    image.scroll_into_view_if_needed()
                    page.wait_for_function("src => document.querySelector(\'img[src=\\\"\'+src+\'\\\"]\')?.parentElement.dataset.posterReady===\'true\'",arg=image.get_attribute("src"))
                    assert image.evaluate("el=>el.complete && el.naturalWidth===260")
                    assert image.evaluate("el=>getComputedStyle(el).objectFit==='contain'")
                assert page.locator(".poster-credit").count()==3
                page.route("**/filmes/posters/*.webp",lambda r:r.abort())
                page.reload()
                page.locator(".movie").first.wait_for()
                page.wait_for_function("document.querySelectorAll('.historical-poster').length===0")
                assert page.locator(".movie .art strong").count()==8
                page.unroute("**/filmes/posters/*.webp")
                page.reload()
                page.locator(".movie").first.wait_for()
                assert page.locator(".historical-poster").count()==3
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
                assert page.locator("#yearTitle").inner_text()==years[years.index("1994")+1]
                page.locator(".movie button").first.click()
                assert page.locator("#count").inner_text()==f"2/{len(years)}"
                page.locator("#collection").click()
                assert page.locator("#savedList li").count()==2
                page.locator("#back").click()
                page.locator("#clear").click()
                assert page.locator("#count").inner_text()==f"1/{len(years)}"
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                for year in years:
                    page.locator("#yearSelect").select_option(year)
                    assert page.locator(".movie").count()==min(10,len(catalog[year]["films"]))
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                page.locator("#decadeSelect").select_option("1980")
                assert page.locator("#yearTitle").inner_text()==next(y for y in years if y.startswith("198"))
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
                for y,title,video in [
                    ("2014","Interestelar","2LqzF5WauAw"),
                    ("2022","Top Gun: Maverick","g4U4BQW9OEk"),
                    ("2022","Avatar: O Caminho da Água","d9MyW72ELq0"),
                    ("2022","Tudo em Todo o Lugar ao Mesmo Tempo","wxN1T1uxQ2g"),
                ]:
                    page.locator("#yearSelect").select_option(y)
                    trigger=page.get_by_role("button",name="Ver trailer de "+title,exact=True)
                    trigger.click()
                    assert page.locator("#mediaKind").inner_text()=="TRAILER OFICIAL"
                    assert page.locator("#soundFrame iframe").count()==1
                    assert page.locator("#soundFrame iframe").get_attribute("src")=="https://www.youtube-nocookie.com/embed/"+video
                    page.keyboard.press("Escape")
                    page.locator("#soundFrame iframe").wait_for(state="detached")
                    assert trigger.evaluate("e=>e===document.activeElement")
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                assert not errs,errs
                results.append({"viewport":f"{width}x{height}","yearsTested":len(years),"trailersTested":4,"historicalPosters":3,"posterFallback":True,"cards":10,"rotation":True,"persistence":True,"collection":True,"undo":True,"noOverflow":True,"soundtrackLifecycle":True,"decadeSelector":True,"newSoundtracks":3,"genreArt":True,"pageErrors":errs})
                page.close()
            browser.close()
    finally: server.shutdown()
    print(json.dumps(results))

if __name__=="__main__": main()
