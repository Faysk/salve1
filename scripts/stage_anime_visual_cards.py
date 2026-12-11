"""Guarded original-art and optional video preview overlay."""
import argparse, shutil
from pathlib import Path
from publish_combined import validate,live_matches,files,check_delta
from verify_multicategory import digest,write
ROOT=Path(__file__).resolve().parents[1]
ASSETS=('editorial-art.mjs','app.js','style.css')
def stage(baseline,out):
 assert not out.exists() and baseline.is_dir()
 portal=validate(baseline);live_matches(baseline)
 assert portal['version']=='home-24-anime-classic-density',portal['version']
 old=baseline/'public'
 shutil.copytree(baseline,out,ignore=shutil.ignore_patterns('.wrangler'))
 p=out/'public'
 page=p/'animes/index.html'
 html=page.read_text(encoding='utf-8')
 source=(ROOT/'public/animes/index.html').read_text(encoding='utf-8')
 start=source.index('<div class="media-toolbar">');end=source.index('<div id="cards"',start)
 assert html.count('<div id="cards"')==1
 html=html.replace('<div id="cards"',source[start:end]+'<div id="cards"',1)
 oldtext='Ilustrações gráficas temporárias não representam pôsteres oficiais.'
 assert oldtext in html
 start=source.index('Capas editoriais originais');end=source.index(' As músicas são',start)
 html=html.replace(oldtext,source[start:end]).replace('/animes/style.css?v=4','/animes/style.css?v=5').replace('/animes/app.js?v=6','/animes/app.js?v=7')
 page.write_text(html,encoding='utf-8',newline='\n')
 for name in ASSETS:shutil.copyfile(ROOT/'public/animes'/name,p/'animes'/name)
 changed={'animes/'+n for n in ('index.html',*ASSETS)}
 for name in changed:portal['files'][name]=digest((p/name).read_bytes())
 portal['version']='home-25-anime-visual-cards';write(p/'portal-release.json',portal)
 validate(out);check_delta(files(baseline),files(out),['public/'+n for n in changed|{'portal-release.json'}])
 print('PASS visual-only overlay; original catalog and other routes preserved',flush=True)
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--baseline',required=True,type=Path);a.add_argument('--out',required=True,type=Path);v=a.parse_args();stage(v.baseline,v.out)
