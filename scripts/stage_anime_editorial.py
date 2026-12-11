"""Overlay anime editorial pilot on the exact live combined release."""
import argparse, shutil, json
from pathlib import Path
from verify_multicategory import fetch,load,digest,write
from build_shared_nav import decorate
ROOT=Path(__file__).resolve().parents[1]
def stage(baseline,out):
 assert not out.exists() and baseline.is_dir()
 old=baseline/'public'
 manifests={n:load(old/n) for n in ('portal-release.json','release.json','games/release.json')}
 for n,m in manifests.items():assert m==json.loads(fetch('/'+n)),n+' live changed'
 portal=manifests['portal-release.json']
 assert portal['version']=='home-11-battle-collection'
 assert 'battle/index.html' in portal['files'],'expected live battle integration'
 for n,h in portal['files'].items():assert digest((old/n).read_bytes())==h,n
 for n,h in manifests['games/release.json']['files'].items():assert digest((old/'games'/n).read_bytes())==h,n
 for n,h in manifests['release.json']['files'].items():
  if n not in ('index.html','escolha.html','trilha.html'):assert digest((old/n).read_bytes())==h,n
 shutil.copytree(baseline,out,ignore=shutil.ignore_patterns('.wrangler'))
 p=out/'public'
 html=(p/'index.html').read_text(encoding='utf-8')
 assert html.count('<script defer src="/home/collection.js?v=10">')==1
 html=html.replace('<script defer src="/home/collection.js?v=10">','<script defer src="/animes/catalog.js?v=1"></script><script defer src="/home/collection.js?v=11">').replace('3 anos na prévia','21 anos na prévia')
 (p/'index.html').write_text(html,encoding='utf-8',newline='\n')
 shutil.copyfile(ROOT/'public/home/collection.js',p/'home/collection.js')
 changed={'index.html','home/collection.js'}
 for name in ('app.js','style.css','catalog.js','engine.mjs','index.html'):
  src=ROOT/'public/animes'/name;dst=p/'animes'/name
  if name=='index.html':
   page=decorate(src.read_text(encoding='utf-8'),'anime')
   page=page.replace('</head>','<link rel="stylesheet" href="/battle/entry.css?v=1"></head>',1).replace('<ul id="saved"></ul>','<ul id="saved"></ul><a class="battle-entry" href="/battle/?edition=anime">Batalha Final &#8599;</a>',1)
   dst.write_text(page,encoding='utf-8',newline='\n')
  else:shutil.copyfile(src,dst)
  changed.add('animes/'+name)
 catalog=json.loads((p/'animes/catalog.js').read_text(encoding='utf-8').strip().removeprefix('window.SALVE_ANIME_CATALOG = ').removesuffix(';'))
 battle={str(y):[[r['storageId'],r['title'],'Filme' if r['format']=='film' else 'Série de TV'] for r in catalog['items'] if r['year']==y] for y in catalog['years']}
 previous=load(old/'battle/anime-catalog.json')
 for year,rows in previous.items():
  for r in rows:
   match=next((new for new in battle[year] if new[0]==r[0]),None)
   assert match,('missing legacy identity',year,r[0])
   # Old generated battle JSON contains known CP850-decoded UTF-8 strings.
   if match[1]!=r[1]:
    assert r[1].encode('cp850').decode('utf-8')==match[1],('unexpected title change',year,r[0])
 write(p/'battle/anime-catalog.json',battle)
 changed.add('battle/anime-catalog.json')
 for name in changed:portal['files'][name]=digest((p/name).read_bytes())
 portal['version']='home-12-anime-editorial';write(p/'portal-release.json',portal)
 changed.add('portal-release.json')
 for f in baseline.rglob('*'):
  if f.is_file() and '.wrangler' not in f.relative_to(baseline).parts:
   rel=f.relative_to(baseline)
   if rel.as_posix().removeprefix('public/') not in changed:assert digest(f.read_bytes())==digest((out/rel).read_bytes()),str(rel)
 print('PASS exact live baseline; anime, collection and battle catalog overlay only',flush=True)
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--baseline',type=Path,required=True);a.add_argument('--out',type=Path,required=True);args=a.parse_args();stage(args.baseline,args.out)
