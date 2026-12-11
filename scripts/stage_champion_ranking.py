"""Prepare champion ranking in an isolated combined stage; never migrate or deploy."""
import argparse,hashlib,json,shutil,subprocess
from pathlib import Path
from verify_multicategory import fetch,load,digest,write,norm
ROOT=Path(__file__).resolve().parents[1]
def stage(baseline,out,local_test=False):
 assert baseline.is_dir() and not out.exists()
 old=baseline/'public'
 manifests={n:load(old/n) for n in ('portal-release.json','release.json','games/release.json')}
 if not local_test:
  for n,m in manifests.items():assert m==json.loads(fetch('/'+n)),n+' live changed'
 portal=manifests['portal-release.json']
 for n,h in portal['files'].items():assert digest((old/n).read_bytes())==h,n
 for n,h in manifests['games/release.json']['files'].items():assert digest((old/'games'/n).read_bytes())==h,n
 for n,h in manifests['release.json']['files'].items():
  if n not in ('index.html','escolha.html','trilha.html'):assert digest((old/n).read_bytes())==h,n
 assert not (old/'battle/ranking.mjs').exists()
 # Never overwrite concurrent Battle or Worker changes. The reviewed source baseline is pinned.
 for n in ('public/battle/app.mjs','public/battle/battle.css','public/battle/index.html','worker.js'):
  original=subprocess.check_output(['git','show','f47ea35:'+n],cwd=ROOT)
  actual=norm((baseline/n).read_bytes())
  expected=norm(original)
  if n=='public/battle/index.html':expected=expected.replace('/battle/app.mjs?v=1','/battle/app.mjs?v=2')
  assert actual==expected,n+' differs from reviewed source'
 shutil.copytree(baseline,out,ignore=shutil.ignore_patterns('.wrangler'))
 p=out/'public'
 for n in ('app.mjs','battle.css','index.html','ranking.mjs','privacy.html'):
  dst=p/'battle'/n;shutil.copyfile(ROOT/'public/battle'/n,dst);portal['files']['battle/'+n]=digest(dst.read_bytes())
 for n in ('worker.js','champion-ranking.mjs'):shutil.copyfile(ROOT/n,out/n)
 cfg=load(out/'wrangler.json');cfg.setdefault('vars',{})['CHAMPION_RANKING_ENABLED']='0';write(out/'wrangler.json',cfg)
 portal['version']=portal['version']+'-champions-staged';write(p/'portal-release.json',portal)
 assert load(p/'release.json')==manifests['release.json'] and load(p/'games/release.json')==manifests['games/release.json']
 allowed={'public/portal-release.json','public/battle/app.mjs','public/battle/battle.css','public/battle/index.html','public/battle/ranking.mjs','public/battle/privacy.html','worker.js','champion-ranking.mjs','wrangler.json'}
 def files(root):return {f.relative_to(root).as_posix():digest(f.read_bytes()) for f in root.rglob('*') if f.is_file() and '.wrangler' not in f.parts}
 before,after=files(baseline),files(out)
 assert {n for n in before.keys()|after.keys() if before.get(n)!=after.get(n)}<=allowed
 print('PASS champion stage; isolated; gate OFF; no deployment or migration',flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--baseline',required=True,type=Path);p.add_argument('--out',required=True,type=Path);p.add_argument('--local-test',action='store_true');a=p.parse_args();stage(a.baseline,a.out,a.local_test)