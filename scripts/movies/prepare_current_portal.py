"""Stage movies on the current four-category portal without replacing other modules."""
import argparse,json,re
from pathlib import Path
from prepare_portal_stage import prepare,inventory,replace_one

def patch_collection(js,version):
    js=replace_one(js,"(() => {","(async () => {")
    js=replace_one(js," ];\n const el=",''' ];
 let movies=null,engine=null;
 try{
  const [m,e]=await Promise.all([import('/filmes/catalog.mjs?v=VERSION'),import('/filmes/engine.mjs')]);
  movies=m.catalog;engine=e;
  const years=Object.keys(movies).map(Number);
  if(!years.length)throw Error('empty movie catalog');
  categories.push({id:'movies',name:'Filmes',href:'/filmes/',key:engine.STORAGE_KEY,years});
 }catch{movies=null;engine=null}
 const el='''.replace("VERSION",version))
    js=replace_one(js,"return Object.entries(raw).filter", "if(c.id==='movies')return Object.entries(engine.sanitize(movies,raw).choices).sort((a,b)=>+a[0]-+b[0]);return Object.entries(raw).filter")
    js=replace_one(js,"async function resolve(c,rows){const names=new Map();",'''async function resolve(c,rows){const names=new Map();
  if(c.id==='movies'){for(const [y,id] of rows){const film=movies[y]?.films.find(f=>f.id===id);if(film)names.set(y,{title:film.title,sub:film.original})}return names}
  ''')
    js=replace_one(js,"const anime=picks(categories[2]).length;","const anime=picks(categories.find(c=>c.id==='anime')).length;")
    return js

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("base","movies","target"):p.add_argument("--"+name,type=Path,required=True)
    a=p.parse_args()
    version=re.search(r"catalog\.mjs\?v=([a-zA-Z0-9-]+)",(a.movies/"app.mjs").read_text(encoding="utf-8"))
    if not version:raise ValueError("Missing versioned movie catalog")
    html=(a.base/"public/index.html").read_text(encoding="utf-8")
    js=(a.base/"public/home/collection.js").read_text(encoding="utf-8")
    patched=patch_collection(js,version.group(1))
    # Fail before copying if the expected home contract changed.
    for marker in ('<i class="anime"></i>','<option value="anime">Animes</option>','<option value="1950">1950s</option>'):
        if html.count(marker)!=1:raise ValueError("Unexpected home contract: "+marker)
    report=prepare(a.base,a.movies,a.target)
    path=a.target/"public/index.html"
    html=path.read_text(encoding="utf-8")
    html=replace_one(html,'<i class="anime"></i>','<i class="anime"></i><i class="movies"></i>')
    html=replace_one(html,'<option value="anime">Animes</option>','<option value="anime">Animes</option><option value="movies">Filmes</option>')
    html=replace_one(html,'<option value="1950">1950s</option>','<option value="1920">1920s</option><option value="1930">1930s</option><option value="1940">1940s</option><option value="1950">1950s</option>')
    html,n=re.subn(r'/home/collection\.js\?v=[a-zA-Z0-9-]+','/home/collection.js?v=movies-'+version.group(1),html)
    if n!=1:raise ValueError("Unexpected collection script")
    path.write_bytes(html.encode("utf-8"))
    (a.target/"public/home/collection.js").write_bytes(patched.encode("utf-8"))
    after=inventory(a.target)
    before=report["baseHashes"]
    changed={k for k in before.keys() & after.keys() if before[k]!=after[k]}
    if changed!=set(report["changed"])|{"public/home/collection.js"} or set(after)-set(before)!=set(report["added"]) or set(before)-set(after):
        raise ValueError("Unexpected diff")
    if inventory(a.base)!=before:raise ValueError("Source stage changed")
    report.update(changed=sorted(changed),unchanged=len(before)-len(changed),stageHashes=after)
    (a.target/"movies-integration-report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    print(json.dumps({k:v for k,v in report.items() if not k.endswith("Hashes")},ensure_ascii=True))
if __name__=="__main__":main()
