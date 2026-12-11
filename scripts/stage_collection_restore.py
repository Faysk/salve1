"""Overlay local restore on the exact combined live stage."""
import argparse,shutil,re
from pathlib import Path
from publish_combined import validate,live_matches,files,check_delta
from verify_multicategory import digest,write
ROOT=Path(__file__).resolve().parents[1]
def stage(baseline,out):
 assert not out.exists() and baseline.is_dir()
 portal=validate(baseline);live_matches(baseline)
 assert portal['version']=='home-16-collection-poster'
 old=baseline/'public'
 for n in ('home/collection.js','home/home.css'):
  src=(ROOT/'public'/n).read_text(encoding='utf-8')
  prior=(old/n).read_text(encoding='utf-8')
  if n.endswith('.css'):assert src.startswith(prior),'CSS baseline changed'
  else:
   stripped=re.sub(r' const importButton=.*?\n let shareGeneration=0;', ' let shareGeneration=0;',src,flags=re.S).replace('Exportação gerada. Guarde o arquivo para recuperar sua coleção.','Exportação gerada. Importação ainda não disponível.')
   assert stripped==prior,'collection baseline changed'
 shutil.copytree(baseline,out,ignore=shutil.ignore_patterns('.wrangler'))
 p=out/'public';html=(old/'index.html').read_text(encoding='utf-8')
 source=(ROOT/'public/home/index.html').read_text(encoding='utf-8')
 dialog=re.search(r'<dialog id="collection-import-dialog".*?</dialog>',source).group(0)
 for marker in ('/home/home.css?v=16','/home/collection.js?v=16','<span id="collection-export-status"','</dialog><p class="collection-note">'):assert html.count(marker)==1,marker
 html=html.replace('/home/home.css?v=16','/home/home.css?v=17').replace('/home/collection.js?v=16','/home/collection.js?v=17').replace('<span id="collection-export-status"','<button type="button" id="collection-import">Importar JSON</button><span id="collection-export-status"').replace('</dialog><p class="collection-note">','</dialog>'+dialog+'<p class="collection-note">').replace('21 anos na prévia','35 anos na prévia')
 (p/'index.html').write_text(html,encoding='utf-8',newline='\n')
 for n in ('home/collection.js','home/home.css','home/collection-restore.mjs'):shutil.copyfile(ROOT/'public'/n,p/n)
 changed=['index.html','home/collection.js','home/home.css','home/collection-restore.mjs']
 for n in changed:portal['files'][n]=digest((p/n).read_bytes())
 portal['version']='home-17-collection-restore';write(p/'portal-release.json',portal)
 validate(out);check_delta(files(baseline),files(out),['public/'+n for n in changed+['portal-release.json']])
 print('PASS exact restore-only overlay',flush=True)
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--baseline',required=True,type=Path);a.add_argument('--out',required=True,type=Path);p=a.parse_args();stage(p.baseline,p.out)
