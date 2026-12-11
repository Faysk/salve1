"""Smoke test of current integrated portal, including collection filters."""
import argparse,functools,http.server,json,re,threading
from pathlib import Path
from playwright.sync_api import sync_playwright
class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map={**http.server.SimpleHTTPRequestHandler.extensions_map,".mjs":"text/javascript"}
    def log_message(self,*a):pass
class Server(http.server.ThreadingHTTPServer):
    def handle_error(self,request,address):
        import sys
        if not isinstance(sys.exc_info()[1],(ConnectionAbortedError,ConnectionResetError,BrokenPipeError)):super().handle_error(request,address)
def smoke(root):
    source=(root/"filmes/catalog.mjs").read_text(encoding="utf-8")
    movie_years=len(json.loads(re.search(r"export const catalog = (\{.*\});\s*$",source,re.S).group(1)))
    server=Server(("127.0.0.1",0),functools.partial(Handler,directory=str(root)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    base=f"http://127.0.0.1:{server.server_port}"
    results=[]
    try:
        with sync_playwright() as p:
            b=p.chromium.launch(headless=True)
            for w,h in [(390,844),(1440,900)]:
                ctx=b.new_context(viewport={"width":w,"height":h})
                ctx.route("**/*",lambda r:r.continue_() if r.request.url.startswith(base) else r.abort())
                page=ctx.new_page();errs=[];page.on("pageerror",lambda e:errs.append(str(e)))
                assert page.goto(base+"/").status==200
                section=page.locator(".collection-group.movies");section.wait_for()
                capacity=page.evaluate("window.SALVE_ANIME_CATALOG.years.length")+132+movie_years
                assert page.locator("#universal-total").inner_text()==f"0 de {capacity} escolhas possíveis"
                page.locator('a.tile.movies').click();page.wait_for_url("**/filmes/")
                assert page.locator("#yearSelect option").count()==movie_years
                page.locator(".movie button").first.click()
                page.locator("#yearSelect").select_option("1994");page.locator(".movie button").first.click()
                assert page.locator("#count").inner_text()==f"2/{movie_years}"
                page.goto(base+"/");section.wait_for()
                assert section.locator(".collection-count").inner_text().startswith(f"2 / {movie_years}")
                page.locator("#collection-category").select_option("movies")
                page.locator("#collection-decade").select_option("1920")
                section.get_by_text("O Garoto",exact=True).wait_for()
                assert section.locator(".collection-item").count()==1
                page.locator("#collection-decade").select_option("1990")
                section.get_by_text("Forrest Gump: O Contador de Histórias",exact=True).wait_for()
                assert section.locator(".collection-item").count()==1
                page.locator("#collection-reset").click()
                assert page.locator(".collection-group").count()==4
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                share_ok=False
                if page.locator("#collection-share").count():
                    page.locator("#collection-share").click()
                    page.wait_for_function("document.querySelector('#collection-share-text').value.includes('Forrest Gump')")
                    assert "O Garoto" in page.locator("#collection-share-text").input_value()
                    page.keyboard.press("Escape")
                    with page.expect_download() as downloaded:
                        page.locator("#collection-export").click()
                    data=json.loads(Path(downloaded.value.path()).read_text(encoding="utf-8"))
                    assert len(data["categories"]["movies"]["choices"])==2
                    share_ok=True
                for path in ["/musicas/","/games/","/animes/"]:
                    assert page.goto(base+path).status==200
                    assert page.locator("nav a[href='/filmes/']").count()==1
                assert page.goto(base+"/battle/").status==200
                page.locator("#status").wait_for()
                assert page.locator("nav a[href='/battle/?edition=games']").count()==1
                assert not errs,errs
                results.append({"viewport":f"{w}x{h}","totalCapacity":capacity,"filmCapacity":movie_years,"collectionFilters":True,"categories":4,"battleRoute":True,"shareExport":share_ok,"errors":errs})
                ctx.close()
            b.close()
    finally:server.shutdown()
    return results
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("stage",type=Path);a=p.parse_args()
    print(json.dumps(smoke(a.stage.resolve()/"public")))
