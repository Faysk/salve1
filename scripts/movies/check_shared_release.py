"""Shared portal deployment gate: fail closed if an existing category vanishes.
Run on the actual deployment stage before uploading Worker assets.
Does not deploy or make network requests.
"""
import argparse,json,re
from pathlib import Path
from prepare_portal_stage import MOVIE_FILES,module_years

def check(stage):
    public=stage.resolve()/"public"
    errors=[]
    for category in ("musicas","games","animes","battle","filmes"):
        if not (public/category/"index.html").is_file():errors.append("Missing route: /"+category+"/")
    for name in MOVIE_FILES:
        if not (public/"filmes"/name).is_file():errors.append("Missing movie asset: "+name)
    for rel in ("index.html","musicas/index.html","games/index.html","animes/index.html"):
        p=public/rel
        if not p.is_file():errors.append("Missing "+rel);continue
        s=p.read_text(encoding="utf-8")
        if 'href="/filmes/"' not in s or 'href="/#filmes"' in s:errors.append("Stale movie navigation in "+rel)
    if (public/"index.html").is_file():
        html=(public/"index.html").read_text(encoding="utf-8")
        for marker in ('<i class="movies"></i>','<option value="movies">Filmes</option>'):
            if marker not in html:errors.append("Missing collection control: "+marker)
    js=public/"home/collection.js"
    if not js.is_file():errors.append("Missing universal collection")
    else:
        text=js.read_text(encoding="utf-8")
        for marker in ("id:'movies'","/filmes/catalog.mjs","/filmes/engine.mjs"):
            if marker not in text:errors.append("Collection does not include films: "+marker)
    years=None
    if (public/"filmes/catalog.mjs").is_file():
        try:
            years=module_years(public/"filmes/catalog.mjs")
            if years<12:errors.append("Film catalogue coverage below released baseline")
        except Exception as e:errors.append(str(e))
    return {"ok":not errors,"years":years,"errors":errors}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("stage",type=Path);a=p.parse_args()
    result=check(a.stage);print(json.dumps(result,ensure_ascii=True))
    raise SystemExit(0 if result["ok"] else 1)
