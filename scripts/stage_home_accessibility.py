"""Overlay reviewed home presentation on exact live combined package."""
import argparse,shutil,re,subprocess
from pathlib import Path
from publish_combined import validate,live_matches,files,check_delta
from verify_multicategory import digest,write
ROOT=Path(__file__).resolve().parents[1]
def stage(baseline,out):
 assert not out.exists() and baseline.is_dir()
 portal=validate(baseline);live_matches(baseline)
 assert portal['version']=='home-22-anime-complete-years'
 old=baseline/'public'
 prior=(old/'home/home.css').read_text(encoding='utf-8')
 css=(ROOT/'public/home/home.css').read_text(encoding='utf-8')
 assert css.startswith(prior),'CSS baseline changed'
 shutil.copytree(baseline,out,ignore=shutil.ignore_patterns('.wrangler'))
 p=out/'public';html=(old/'index.html').read_text(encoding='utf-8')
 source=(ROOT/'public/home/index.html').read_text(encoding='utf-8')
 for name in ('retro','poster','share','export','import','achievements'):
  pattern=r'<button[^>]+id="collection-'+name+r'"[^>]*>.*?</button>'
  new=re.search(pattern,source).group(0)
  assert len(re.findall(pattern,html))==1,name
  html=re.sub(pattern,lambda m:new,html,count=1)
 for marker in ('/home/home.css?v=21','id="categories" aria-labelledby'):assert html.count(marker)==1,marker
 html=html.replace('/home/home.css?v=21','/home/home.css?v=23').replace('id="categories" aria-labelledby','id="categories" tabindex="-1" aria-labelledby')
 (p/'index.html').write_text(html,encoding='utf-8',newline='\n')
 shutil.copyfile(ROOT/'public/home/home.css',p/'home/home.css')
 changed=['index.html','home/home.css']
 for n in changed:portal['files'][n]=digest((p/n).read_bytes())
 portal['version']='home-23-accessibility-polish';write(p/'portal-release.json',portal)
 validate(out);check_delta(files(baseline),files(out),['public/'+n for n in changed+['portal-release.json']])
 print('PASS exact home-only accessibility overlay',flush=True)
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--baseline',required=True,type=Path);a.add_argument('--out',required=True,type=Path);p=a.parse_args();stage(p.baseline,p.out)
