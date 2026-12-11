"""Exact-live overlay for the two-model share card."""
import argparse,shutil,re,subprocess
from pathlib import Path
from publish_combined import validate,live_matches,files,check_delta
from verify_multicategory import digest,write
ROOT=Path(__file__).resolve().parents[1]
def stage(baseline,out):
 assert not out.exists() and baseline.is_dir()
 portal=validate(baseline);live_matches(baseline)
 assert portal['version']=='home-20-anime-seventies-media-trophies'
 old=baseline/'public'
 assets=['home/collection.js','home/home.css','home/collection-poster.mjs']
 for n in assets:
  prior=subprocess.check_output(['git','show','31892f3:public/'+n],cwd=ROOT).decode('utf-8').replace('\r\n','\n')
  assert prior==(old/n).read_text(encoding='utf-8'),n+' baseline changed'
 shutil.copytree(baseline,out,ignore=shutil.ignore_patterns('.wrangler'))
 p=out/'public';html=(old/'index.html').read_text(encoding='utf-8')
 source=(ROOT/'public/home/index.html').read_text(encoding='utf-8')
 new=re.search(r'<dialog id="collection-poster-dialog".*?</dialog>',source).group(0)
 for marker in ('/home/home.css?v=20','/home/collection.js?v=20','<dialog id="collection-poster-dialog"'):assert html.count(marker)==1,marker
 html=re.sub(r'<dialog id="collection-poster-dialog".*?</dialog>',lambda m:new,html,count=1)
 html=html.replace('/home/home.css?v=20','/home/home.css?v=21').replace('/home/collection.js?v=20','/home/collection.js?v=21')
 (p/'index.html').write_text(html,encoding='utf-8',newline='\n')
 for n in assets:shutil.copyfile(ROOT/'public'/n,p/n)
 changed=['index.html']+assets
 for n in changed:portal['files'][n]=digest((p/n).read_bytes())
 portal['version']='home-21-retro-poster';write(p/'portal-release.json',portal)
 validate(out);check_delta(files(baseline),files(out),['public/'+n for n in changed+['portal-release.json']])
 print('PASS exact retrospective poster overlay',flush=True)
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--baseline',required=True,type=Path);a.add_argument('--out',required=True,type=Path);p=a.parse_args();stage(p.baseline,p.out)
