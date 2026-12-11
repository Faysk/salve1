"""Prepare an isolated shared portal stage with the verified movie module.
No deploy, no edits to the source stage. Fail closed on unexpected markup.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil

NAV = '<a href="/#filmes" class="pending" aria-label="Filmes, em breve">'
NEW_NAV = '<a href="/filmes/" aria-label="Filmes">'
PAGES = ("index.html","musicas/index.html","games/index.html","animes/index.html")
MOVIE_FILES = ("index.html","style.css","app.mjs","engine.mjs","catalog.mjs","icon.svg",
               "posters/film-1921-the-kid.webp",
               "posters/film-1921-orphans.webp",
               "posters/film-1921-tolable-david.webp")

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def inventory(path):
    return {p.relative_to(path).as_posix():sha(p) for p in path.rglob("*")
            if p.is_file() and ".wrangler" not in p.relative_to(path).parts}

def replace_one(s, old, new):
    if s.count(old)!=1:
        raise ValueError(f"Expected exactly one occurrence: {old[:80]}")
    return s.replace(old,new,1)

def update_nav(s):
    if NAV not in s:
        if s.count('<a href="/filmes/" aria-label="Filmes">')==1:
            return s
        raise ValueError("Unrecognized shared film navigation")
    pattern=re.escape(NAV)+r".*?</a>"
    matches=list(re.finditer(pattern,s,re.S))
    if len(matches)!=1: raise ValueError("Ambiguous film navigation")
    old=matches[0].group()
    new=replace_one(old,NAV,NEW_NAV)
    new=replace_one(new,"<small>em breve</small>","")
    return replace_one(s,old,new)

def update_home(s, years):
    pattern=r'<article class="tile movies" id="filmes">.*?</article>'
    matches=list(re.finditer(pattern,s,re.S))
    if len(matches)!=1: raise ValueError("Unrecognized film tile")
    old=matches[0].group()
    new=replace_one(old,'<article class="tile movies" id="filmes">','<a class="tile movies" id="filmes" href="/filmes/">')
    new=replace_one(new,"</article>","</a>")
    new=replace_one(new,'<span class="pending-label">Em breve</span>',f'<div class="tile-bottom"><span>{years} anos na prévia</span><span class="arrow" aria-hidden="true">↗</span></div><span class="pending-label">Prévia jogável</span>')
    s=replace_one(s,old,new)
    s=s.replace("Reviva músicas, games e animes. Filmes em breve.","Reviva músicas, games, filmes e animes.")
    return s

def module_years(path):
    text=path.read_text(encoding="utf-8")
    match=re.search(r"export const catalog = (\{.*\});\s*$",text,re.S)
    if not match: raise ValueError("Unexpected movie catalog structure")
    catalog=json.loads(match.group(1))
    if not catalog or any(not re.fullmatch(r"\d{4}",y) or not v.get("films") for y,v in catalog.items()):
        raise ValueError("Invalid movie years")
    return len(catalog)

def prepare(base, movies, target):
    base,movies,target=[p.resolve() for p in (base,movies,target)]
    if target.exists() or base==target or base in target.parents or target in base.parents:
        raise ValueError("Target must be a new independent directory")
    if (base/"public/filmes").exists(): raise ValueError("Base already has films; use a reviewed upgrade")
    if not all((movies/f).is_file() for f in MOVIE_FILES): raise ValueError("Incomplete films module")
    if any((movies/f).is_symlink() for f in MOVIE_FILES): raise ValueError("Unexpected movie symlink")
    for p in ("worker.js","wrangler.json",*(f"public/{f}" for f in PAGES)):
        if not (base/p).is_file(): raise ValueError("Incomplete stage: "+p)
    years=module_years(movies/"catalog.mjs")
    planned={}
    for rel in PAGES:
        original=(base/"public"/rel).read_bytes().decode("utf-8")
        new=update_nav(original)
        if rel=="index.html": new=update_home(new,years)
        planned["public/"+rel]=new.encode("utf-8")
    before=inventory(base)
    # Copy only the stage assets and known Worker sources; no .wrangler state.
    target.mkdir()
    shutil.copytree(base/"public",target/"public")
    for name in ("worker.js","wrangler.json","games-analytics.mjs","games-ranking.mjs"):
        if (base/name).is_file(): shutil.copy2(base/name,target/name)
    for rel,data in planned.items(): (target/rel).write_bytes(data)
    (target/"public/filmes").mkdir()
    for name in MOVIE_FILES:
        dest=target/"public/filmes"/name
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(movies/name,dest)
    after=inventory(target)
    changed={k for k in before.keys() & after.keys() if before[k]!=after[k]}
    added=after.keys()-before.keys()
    removed=before.keys()-after.keys()
    if changed-set(planned) or added!={f"public/filmes/{f}" for f in MOVIE_FILES} or removed:
        raise ValueError("Unexpected stage diff: "+str((changed,added,removed)))
    if inventory(base)!=before: raise ValueError("Source stage changed during preparation")
    return {"baseline":str(base),"stage":str(target),"years":years,"changed":sorted(changed),
            "added":sorted(added),"unchanged":len(before)-len(changed),"baseHashes":before,
            "stageHashes":after}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--base",required=True,type=Path)
    p.add_argument("--movies",required=True,type=Path)
    p.add_argument("--target",required=True,type=Path)
    a=p.parse_args()
    report=prepare(a.base,a.movies,a.target)
    (a.target/"movies-integration-report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    print(json.dumps({k:v for k,v in report.items() if not k.endswith("Hashes")},ensure_ascii=True))

if __name__=="__main__": main()
