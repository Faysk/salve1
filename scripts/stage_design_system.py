"""Scope a design-system release to verified live navigation and battle presentation."""
import argparse,shutil
from pathlib import Path
from verify_multicategory import fetch,load,digest,write,norm
import json
ROOT=Path(__file__).resolve().parents[1]
def stage(baseline,out):
 assert not out.exists() and baseline.is_dir()
 old=baseline/'public'
 manifests={n:load(old/n) for n in ('portal-release.json','release.json','games/release.json')}
 for n,m in manifests.items():assert m==json.loads(fetch('/'+n)),n+' live changed'
 portal=manifests['portal-release.json'];assert portal['version']=='home-11-battle-collection'
 for n,h in portal['files'].items():assert digest((old/n).read_bytes())==h,n
 for n,h in manifests['games/release.json']['files'].items():assert digest((old/'games'/n).read_bytes())==h,n
 for n,h in manifests['release.json']['files'].items():
  if n not in ('index.html','escolha.html','trilha.html'):assert digest((old/n).read_bytes())==h,n
 pages=['index.html','musicas/index.html','games/index.html','animes/index.html','escolha.html','trilha.html']
 shutil.copytree(baseline,out,ignore=shutil.ignore_patterns('.wrangler'))
 p=out/'public'
 for n in pages:
  path=p/n;s=path.read_text(encoding='utf-8')
  assert s.count('/home/nav.css?v=1')==1 and s.count('/battle/entry.css?v=1')==1,n
  path.write_text(s.replace('/home/nav.css?v=1','/home/nav.css?v=2').replace('/battle/entry.css?v=1','/battle/entry.css?v=2'),encoding='utf-8',newline='\n')
 battle=(old/'battle/index.html').read_text(encoding='utf-8')
 new=(ROOT/'public/battle/index.html').read_text(encoding='utf-8')
 assert battle.replace('<header>','<header class="salve-battle-header">').replace('<nav aria-label="Batalhas por categoria">','<nav class="salve-edition-nav" aria-label="Batalhas por categoria">').replace('</head>','<link rel="stylesheet" href="/home/nav.css?v=2"></head>')==new
 (p/'battle/index.html').write_text(new.replace('/battle/app.mjs?v=1','/battle/app.mjs?v=2'),encoding='utf-8',newline='\n')
 app=(old/'battle/app.mjs').read_text(encoding='utf-8')
 marker="$('back').href=games?'/games/':anime?'/animes/':'/musicas/';"
 addition="""document.querySelector('.salve-edition-nav a[href="'+(games?'/battle/?edition=games':anime?'/battle/?edition=anime':'/battle/')+'"]').setAttribute('aria-current','page');"""
 assert app.replace(marker,marker+addition)==(ROOT/'public/battle/app.mjs').read_text(encoding='utf-8'),'unexpected battle engine change'
 for n in ('home/nav.css','battle/entry.css','battle/app.mjs'):shutil.copyfile(ROOT/'public'/n,p/n)
 g=manifests['games/release.json'];g['files']['index.html']=digest((p/'games/index.html').read_bytes());write(p/'games/release.json',g)
 changed=set(pages+['home/nav.css','battle/entry.css','battle/app.mjs','battle/index.html','games/release.json'])
 for n in changed:portal['files'][n]=digest((p/n).read_bytes())
 portal['version']='home-12-design-system';write(p/'portal-release.json',portal)
 changed.add('portal-release.json')
 for x in baseline.rglob('*'):
  if x.is_file() and '.wrangler' not in x.relative_to(baseline).parts:
   rel=x.relative_to(baseline)
   if rel.as_posix().removeprefix('public/') not in changed:assert digest(x.read_bytes())==digest((out/rel).read_bytes()),str(rel)
 print('PASS design-only stage; exact live catalogues, battle engine and data preserved',flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--baseline',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();stage(a.baseline,a.out)
