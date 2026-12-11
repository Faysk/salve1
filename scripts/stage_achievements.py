"""Overlay trophy cabinet on an exact current combined stage."""
import argparse,shutil,re,subprocess
from pathlib import Path
from publish_combined import validate,live_matches,files,check_delta
from verify_multicategory import digest,write
ROOT=Path(__file__).resolve().parents[1]
def stage(baseline,out):
 assert not out.exists() and baseline.is_dir()
 portal=validate(baseline);live_matches(baseline)
 assert portal.get('champion_ranking')=='music','Preserve active champion ranking'
 old=baseline/'public'
 for n in ('home/collection.js','home/home.css'):
  prior=subprocess.check_output(['git','show','ebbfdca:public/'+n],cwd=ROOT).decode('utf-8-sig').replace('\r\n','\n')
  assert (old/n).read_text(encoding='utf-8-sig')==prior,n+' changed; review first'
 shutil.copytree(baseline,out,ignore=shutil.ignore_patterns('.wrangler'))
 p=out/'public';html=(old/'index.html').read_text(encoding='utf-8')
 source=(ROOT/'public/home/index.html').read_text(encoding='utf-8')
 dialog=re.search(r'<dialog id="achievement-dialog".*?</dialog>',source).group(0)
 for marker in ('/home/home.css?v=19','/home/collection.js?v=19','<span id="collection-export-status"','<p class="collection-note">'):assert html.count(marker)==1,marker
 html=html.replace('/home/home.css?v=19','/home/home.css?v=20').replace('/home/collection.js?v=19','/home/collection.js?v=20').replace('<span id="collection-export-status"','<button type="button" id="collection-achievements">Trof&eacute;us</button><span id="collection-export-status"').replace('<p class="collection-note">',dialog+'<p class="collection-note">')
 (p/'index.html').write_text(html,encoding='utf-8',newline='\n')
 changed=['index.html','home/collection.js','home/home.css','home/achievement-engine.mjs','home/achievements.mjs']
 for n in changed[1:]:shutil.copyfile(ROOT/'public'/n,p/n)
 for n in changed:portal['files'][n]=digest((p/n).read_bytes())
 portal['version']=portal['version']+'-trophies';write(p/'portal-release.json',portal)
 validate(out);check_delta(files(baseline),files(out),['public/'+n for n in changed+['portal-release.json']])
 print('PASS exact trophies-only overlay; champion ranking preserved',flush=True)
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--baseline',required=True,type=Path);a.add_argument('--out',required=True,type=Path);p=a.parse_args();stage(p.baseline,p.out)