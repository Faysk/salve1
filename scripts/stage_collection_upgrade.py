"""Build a home-only upgrade from a byte-verified, exact live combined stage."""
import argparse,hashlib,json,re,shutil
from pathlib import Path
from verify_multicategory import fetch,load,digest,write
from build_shared_nav import decorate
ROOT=Path(__file__).resolve().parents[1]
def stage(baseline,out):
 assert not out.exists() and baseline.is_dir()
 old=baseline/'public'
 manifests={n:load(old/n) for n in ('portal-release.json','release.json','games/release.json')}
 for n,m in manifests.items():assert m==json.loads(fetch('/'+n)),n+' live changed'
 portal=manifests['portal-release.json'];assert portal['version']=='home-8-panorama'
 assert re.fullmatch(r'v\d+-review',manifests['games/release.json']['catalog'])
 for n,h in portal['files'].items():assert digest((old/n).read_bytes())==h,n
 for n,h in manifests['games/release.json']['files'].items():assert digest((old/'games'/n).read_bytes())==h,n
 for n,h in manifests['release.json']['files'].items():
  if n not in ('index.html','escolha.html','trilha.html'):assert digest((old/n).read_bytes())==h,n
 # Exact source equality for anime preview data, including all IDs and available years.
 a=re.search(r'const data=(\{[^\n]+\});', (old/'animes/app.js').read_text(encoding='utf-8')).group(1)
 b=re.search(r'const animeData=(\{[^\n]+\});',(ROOT/'public/home/collection.js').read_text(encoding='utf-8')).group(1)
 assert a==b,'anime preview catalogue changed'
 shutil.copytree(baseline,out,ignore=shutil.ignore_patterns('.wrangler'))
 p=out/'public'
 html=decorate((ROOT/'public/home/index.html').read_text(encoding='utf-8'),'home')
 (p/'index.html').write_text(html,encoding='utf-8',newline='\n')
 for name in ('home.css','collection.js'):shutil.copyfile(ROOT/'public/home'/name,p/'home'/name)
 for name in ('index.html','home/home.css','home/collection.js'):portal['files'][name]=digest((p/name).read_bytes())
 portal['version']='home-10-collection';write(p/'portal-release.json',portal)
 changed={'index.html','home/home.css','home/collection.js','portal-release.json'}
 for x in baseline.rglob('*'):
  if x.is_file() and '.wrangler' not in x.relative_to(baseline).parts:
   rel=x.relative_to(baseline)
   if rel.as_posix().removeprefix('public/') not in changed:assert digest(x.read_bytes())==digest((out/rel).read_bytes()),str(rel)
 print('PASS home-only stage; exact live Games, music and anime preserved',flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--baseline',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();stage(a.baseline,a.out)
