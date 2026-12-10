"""Add films to universal home collection on an isolated portal stage.
No deployment. Do not edit the source. Refuse unfamiliar collection contracts.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil

def one(text,old,new):
    if text.count(old)!=1:
        raise ValueError("Unexpected home contract: "+old[:100])
    return text.replace(old,new,1)

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def inventory(path):
    return {f.relative_to(path).as_posix():digest(f) for f in path.rglob("*")
            if f.is_file() and ".wrangler" not in f.relative_to(path).parts}

def adapt(js):
    js=js.replace("\r\n","\n")
    js=one(js,"(() => {","(async () => {")
    js=one(js," ];\n const el=",''' ];
 // Use the canonical film catalog and storage validator; a failed film load
 // leaves the existing music/games collection available.
 let movieCatalog=null,movieEngine=null;
 try{
  [movieCatalog,movieEngine]=await Promise.all([
   import('/filmes/catalog.mjs?v=2'),import('/filmes/engine.mjs')
  ]);
  movieCatalog=movieCatalog.catalog;
  const years=Object.keys(movieCatalog).sort();
  if(!years.length)throw Error('empty movie catalog');
  categories.push({id:'movies',name:'Filmes',href:'/filmes/',key:movieEngine.STORAGE_KEY,years,capacity:years.length});
 }catch{movieCatalog=null;movieEngine=null}
 const capacity=c=>c.capacity??(c.last-c.first+1);
 const el=''')
    js=one(js,"if(!raw||Array.isArray(raw)||typeof raw!=='object')return [];return Object.entries(raw)",'''if(!raw||Array.isArray(raw)||typeof raw!=='object')return [];
 if(c.id==='movies')return Object.entries(movieEngine.sanitize(movieCatalog,raw).choices).sort((a,b)=>+a[0]-+b[0]);
 return Object.entries(raw)''')
    js=one(js,"categories.reduce((s,c)=>s+c.last-c.first+1,0)","categories.reduce((s,c)=>s+capacity(c),0)")
    old="(c.last-c.first+1)"
    # The helper itself must retain the original arithmetic.
    marker="const capacity=c=>c.capacity??(c.last-c.first+1);"
    js=one(js,marker,"const capacity=c=>c.capacity??CAPACITY_EXPR;")
    js=one(js,"String(c.last-c.first+1)","String(capacity(c))")
    if js.count(old)!=3: raise ValueError("Unexpected denominator count: "+str(js.count(old)))
    js=js.replace(old,"capacity(c)")
    js=one(js,"CAPACITY_EXPR","(c.last-c.first+1)")
    js=one(js,"else{const index=await request('/games/catalog-index.json');",'''else if(c.id==='movies'){
      for(const [y,id] of rows){const film=movieCatalog[y]?.films.find(f=>f.id===id);if(film)names.set(y,{title:film.title,sub:film.original})}
    }else{const index=await request('/games/catalog-index.json');''')
    return js

def prepare(base,target):
    base,target=base.resolve(),target.resolve()
    if target.exists() or base in target.parents or target in base.parents or base==target:
        raise ValueError("Target must be a new independent directory")
    public=base/"public"
    for f in ["filmes/catalog.mjs","filmes/engine.mjs","home/collection.js","index.html"]:
        if not (public/f).is_file(): raise ValueError("Missing "+f)
    html=(public/"index.html").read_bytes().decode("utf-8")
    html=one(html,'<i class="music"></i><i class="games"></i>','<i class="music"></i><i class="games"></i><i class="movies"></i>')
    html=one(html,'/home/collection.js?v=3','/home/collection.js?v=movies1')
    html=one(html,"Músicas e games neste navegador. A prévia de animes mantém suas escolhas separadas.","Músicas, games e filmes neste navegador. A prévia de animes mantém suas escolhas separadas.")
    js=adapt((public/"home/collection.js").read_bytes().decode("utf-8"))
    before=inventory(base)
    shutil.copytree(base,target,ignore=shutil.ignore_patterns(".wrangler"))
    (target/"public/index.html").write_bytes(html.encode("utf-8"))
    (target/"public/home/collection.js").write_bytes(js.encode("utf-8"))
    after=inventory(target)
    changed={k for k in before.keys() & after.keys() if before[k]!=after[k]}
    if changed!={"public/index.html","public/home/collection.js"} or before.keys()!=after.keys() or inventory(base)!=before:
        raise ValueError("Unexpected stage diff")
    result={"changed":sorted(changed),"unchanged":len(before)-len(changed),"added":0,"removed":0,"baseHashes":before,"stageHashes":after}
    (target/"movies-collection-report.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    return {k:v for k,v in result.items() if not k.endswith("Hashes")}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--base",type=Path,required=True)
    p.add_argument("--target",type=Path,required=True)
    a=p.parse_args()
    print(json.dumps(prepare(a.base,a.target)))
