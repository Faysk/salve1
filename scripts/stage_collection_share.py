"""Overlay collection export controls on the exact live combined stage."""
import argparse,shutil,re,json
from pathlib import Path
from publish_combined import validate,live_matches,files,check_delta
from verify_multicategory import digest,write
ROOT=Path(__file__).resolve().parents[1]
def stage(baseline,out):
 assert not out.exists() and baseline.is_dir()
 portal=validate(baseline);live_matches(baseline)
 assert portal['version']=='home-13-anime-editorial'
 old=baseline/'public'
 for n in ('home/collection.js','home/home.css'):
  src=(ROOT/'public'/n).read_text(encoding='utf-8')
  prior=(old/n).read_text(encoding='utf-8')
  if n.endswith('.css'):assert src.startswith(prior),'CSS baseline changed'
  else:assert 'const animeCatalog=window.SALVE_ANIME_CATALOG' in prior and 'const animeCatalog=window.SALVE_ANIME_CATALOG' in src
 shutil.copytree(baseline,out,ignore=shutil.ignore_patterns('.wrangler'))
 p=out/'public';html=(old/'index.html').read_text(encoding='utf-8')
 source=(ROOT/'public/home/index.html').read_text(encoding='utf-8')
 controls=re.search(r'<div class="collection-export">.*?</dialog>',source).group(0)
 assert html.count('<p class="collection-note">')==1
 assert html.count('/home/home.css?v=10')==1 and html.count('/home/collection.js?v=11')==1
 html=html.replace('/home/home.css?v=10','/home/home.css?v=14').replace('/home/collection.js?v=11','/home/collection.js?v=14').replace('<p class="collection-note">',controls+'<p class="collection-note">').replace('Animes: três anos da prévia.','Animes: anos disponíveis na prévia.')
 (p/'index.html').write_text(html,encoding='utf-8',newline='\n')
 for n in ('home/collection.js','home/home.css'):shutil.copyfile(ROOT/'public'/n,p/n)
 changed=['index.html','home/collection.js','home/home.css']
 for n in changed:portal['files'][n]=digest((p/n).read_bytes())
 portal['version']='home-14-collection-share';write(p/'portal-release.json',portal)
 validate(out);check_delta(files(baseline),files(out),['public/'+n for n in changed+['portal-release.json']])
 print('PASS exact collection-only overlay',flush=True)
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--baseline',required=True,type=Path);a.add_argument('--out',required=True,type=Path);p=a.parse_args();stage(p.baseline,p.out)
