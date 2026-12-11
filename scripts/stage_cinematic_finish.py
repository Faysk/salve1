"""Scope cinematic finish to an exact live home package; no catalogue changes."""
import argparse,shutil,re
from pathlib import Path
from publish_combined import validate,live_matches,files,check_delta
from verify_multicategory import digest,write
ROOT=Path(__file__).resolve().parents[1]
def stage(baseline,out):
 assert not out.exists() and baseline.is_dir()
 portal=validate(baseline);live_matches(baseline)
 assert portal['version']=='home-24-anime-classic-density'
 old=baseline/'public'
 css=(ROOT/'public/home/home.css').read_text(encoding='utf-8')
 assert css.startswith((old/'home/home.css').read_text(encoding='utf-8')),'CSS baseline changed'
 shutil.copytree(baseline,out,ignore=shutil.ignore_patterns('.wrangler'))
 p=out/'public';html=(old/'index.html').read_text(encoding='utf-8')
 marker='<a class="collection-jump" href="/battle/">Batalha Final &#8599;</a>'
 assert html.count(marker)==1 and html.count('/home/home.css?v=23')==1
 icon='<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M8 3h8v8a4 4 0 0 1-8 0zM8 5H4v3a4 4 0 0 0 4 4m8-7h4v3a4 4 0 0 1-4 4m-4 3v6m-4 0h8"/></svg>'
 html=html.replace(marker,'<a class="collection-jump" href="/battle/">'+icon+'Batalha Final &#8599;</a>').replace('/home/home.css?v=23','/home/home.css?v=25')
 (p/'index.html').write_text(html,encoding='utf-8',newline='\n')
 shutil.copyfile(ROOT/'public/home/home.css',p/'home/home.css')
 changed=['index.html','home/home.css']
 for n in changed:portal['files'][n]=digest((p/n).read_bytes())
 portal['version']='home-25-cinematic-finish';write(p/'portal-release.json',portal)
 validate(out);check_delta(files(baseline),files(out),['public/'+n for n in changed+['portal-release.json']])
 print('PASS exact cinematic finish overlay',flush=True)
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--baseline',required=True,type=Path);a.add_argument('--out',required=True,type=Path);p=a.parse_args();stage(p.baseline,p.out)
