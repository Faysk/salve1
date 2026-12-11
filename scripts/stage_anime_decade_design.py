"""Scope anime visual refresh to the exact live combined baseline."""
import argparse,shutil,json
from pathlib import Path
from publish_combined import validate,live_matches,files,check_delta
from verify_multicategory import digest,write
from build_shared_nav import decorate
ROOT=Path(__file__).resolve().parents[1]
ASSETS=('app.js','style.css','themes.mjs','laputa.webp','totoro.webp','majo.webp','nausicaa.webp')
def stage(baseline,out):
 assert not out.exists()
 portal=validate(baseline);live_matches(baseline)
 assert portal['version']=='home-17-collection-restore',portal['version']
 old=baseline/'public'
 assert json.loads((old/'animes/catalog.js').read_text(encoding='utf-8').strip().removeprefix('window.SALVE_ANIME_CATALOG = ').removesuffix(';'))==json.loads((ROOT/'public/animes/catalog.js').read_text(encoding='utf-8').strip().removeprefix('window.SALVE_ANIME_CATALOG = ').removesuffix(';'))
 shutil.copytree(baseline,out,ignore=shutil.ignore_patterns('.wrangler'))
 p=out/'public'
 html=decorate((ROOT/'public/animes/index.html').read_text(encoding='utf-8'),'anime')
 html=html.replace('</head>','<link rel="stylesheet" href="/battle/entry.css?v=2"></head>',1)
 (p/'animes/index.html').write_text(html,encoding='utf-8',newline='\n')
 for name in ASSETS:shutil.copyfile(ROOT/'public/animes'/name,p/'animes'/name)
 changed={'animes/'+n for n in ('index.html',*ASSETS)}
 for n in changed:portal['files'][n]=digest((p/n).read_bytes())
 portal['version']='home-18-anime-decade-design';write(p/'portal-release.json',portal)
 validate(out);check_delta(files(baseline),files(out),['public/'+n for n in changed|{'portal-release.json'}])
 print('PASS design-only overlay, catalog and all other routes unchanged',flush=True)
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--baseline',required=True,type=Path);a.add_argument('--out',required=True,type=Path);v=a.parse_args();stage(v.baseline,v.out)
