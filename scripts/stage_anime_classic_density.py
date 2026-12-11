"""Expand anime history and media on the exact live combined baseline."""
import argparse,json,shutil
from pathlib import Path
from publish_combined import validate,live_matches,files,check_delta
from verify_multicategory import digest,load,write
ROOT=Path(__file__).resolve().parents[1]
ASSETS=('app.js','catalog.js','themes.mjs')
def catalogue(p):
 return json.loads(p.read_text(encoding='utf-8').strip().removeprefix('window.SALVE_ANIME_CATALOG = ').removesuffix(';'))
def stage(baseline,out):
 assert not out.exists() and baseline.is_dir()
 portal=validate(baseline);live_matches(baseline)
 old=baseline/'public'
 previous=catalogue(old/'animes/catalog.js')
 new=catalogue(ROOT/'public/animes/catalog.js')
 assert len(new['items'])==163 and len(new['years'])==64
 assert set(range(1963,2027))<=set(new['years'])
 old_ids={r['storageId']:(r['year'],r['title'],r['id']) for r in previous['items']}
 new_ids={r['storageId']:(r['year'],r['title'],r['id']) for r in new['items']}
 assert len(new_ids)==163 and all(new_ids.get(k)==v for k,v in old_ids.items())
 shutil.copytree(baseline,out,ignore=shutil.ignore_patterns('.wrangler'))
 p=out/'public'
 for n in ('index.html','animes/index.html'):
  path=p/n;html=path.read_text(encoding='utf-8')
  assert html.count('/animes/catalog.js?v=4')==1,n
  html=html.replace('/animes/catalog.js?v=4','/animes/catalog.js?v=5').replace('45 anos na prévia','64 anos na prévia')
  if n.startswith('animes/'):
   assert html.count('/animes/app.js?v=5')==1
   html=html.replace('/animes/app.js?v=5','/animes/app.js?v=6').replace('0 / 45','0 / 64').replace('Ano 1 de 45','Ano 1 de 64').replace('max="45"','max="64"')
  path.write_text(html,encoding='utf-8',newline='\n')
 for name in ASSETS:shutil.copyfile(ROOT/'public/animes'/name,p/'animes'/name)
 battle={str(y):[[r['storageId'],r['title'],'Filme' if r['format']=='film' else 'Série de TV'] for r in new['items'] if r['year']==y] for y in new['years']}
 for y,rows in load(old/'battle/anime-catalog.json').items():
  assert all(r in battle[y] for r in rows),y
 write(p/'battle/anime-catalog.json',battle)
 changed={'index.html','animes/index.html','battle/anime-catalog.json',*('animes/'+n for n in ASSETS)}
 for n in changed:portal['files'][n]=digest((p/n).read_bytes())
 portal['version']='home-24-anime-classic-density';write(p/'portal-release.json',portal)
 validate(out);check_delta(files(baseline),files(out),['public/'+n for n in changed|{'portal-release.json'}])
 print('PASS 163 titles, 64 years, complete historical coverage, original IDs preserved; media overlay only',flush=True)
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--baseline',required=True,type=Path);a.add_argument('--out',required=True,type=Path);v=a.parse_args();stage(v.baseline,v.out)
