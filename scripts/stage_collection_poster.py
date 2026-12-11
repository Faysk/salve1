"""Overlay visual collection sharing on exact live combined stage."""
import argparse,shutil,re
from pathlib import Path
from publish_combined import validate,live_matches,files,check_delta
from verify_multicategory import digest,write
ROOT=Path(__file__).resolve().parents[1]
def stage(baseline,out):
 assert not out.exists() and baseline.is_dir()
 portal=validate(baseline);live_matches(baseline)
 assert portal['version']=='home-15-anime-expansion'
 old=baseline/'public'
 for n in ('home/collection.js','home/home.css'):
  src=(ROOT/'public'/n).read_text(encoding='utf-8')
  prior=(old/n).read_text(encoding='utf-8')
  if n.endswith('.css'):assert src.startswith(prior),'CSS baseline changed'
  else:
   # Remove only the new poster integration to prove the remaining JS is unchanged.
   stripped=re.sub(r' const posterButton=.*?\n let shareGeneration=0;', ' let shareGeneration=0;',src,flags=re.S).replace('posterButton.disabled=shareButton.disabled=','shareButton.disabled=')
   assert stripped==prior,'collection baseline changed'
 shutil.copytree(baseline,out,ignore=shutil.ignore_patterns('.wrangler'))
 p=out/'public';html=(old/'index.html').read_text(encoding='utf-8')
 source=(ROOT/'public/home/index.html').read_text(encoding='utf-8')
 dialog=re.search(r'<dialog id="collection-poster-dialog".*?</dialog>',source).group(0)
 for marker in ('/home/home.css?v=14','/home/collection.js?v=14','<div class="collection-export">','</dialog><p class="collection-note">'):assert html.count(marker)==1,marker
 html=html.replace('/home/home.css?v=14','/home/home.css?v=16').replace('/home/collection.js?v=14','/home/collection.js?v=16').replace('<div class="collection-export">','<div class="collection-export"><button type="button" id="collection-poster" disabled>Criar cartão</button>').replace('</dialog><p class="collection-note">','</dialog>'+dialog+'<p class="collection-note">')
 (p/'index.html').write_text(html,encoding='utf-8',newline='\n')
 for n in ('home/collection.js','home/home.css','home/collection-poster.mjs'):shutil.copyfile(ROOT/'public'/n,p/n)
 changed=['index.html','home/collection.js','home/home.css','home/collection-poster.mjs']
 for n in changed:portal['files'][n]=digest((p/n).read_bytes())
 portal['version']='home-16-collection-poster';write(p/'portal-release.json',portal)
 validate(out);check_delta(files(baseline),files(out),['public/'+n for n in changed+['portal-release.json']])
 print('PASS exact poster-only overlay',flush=True)
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--baseline',required=True,type=Path);a.add_argument('--out',required=True,type=Path);p=a.parse_args();stage(p.baseline,p.out)
