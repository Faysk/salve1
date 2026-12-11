"""Expand anime history and media on the exact live combined baseline."""
import argparse,json,shutil
from pathlib import Path
from publish_combined import validate,live_matches,files,check_delta
from verify_multicategory import digest,load,write
ROOT=Path(__file__).resolve().parents[1]
ASSETS=('app.js','catalog.js','themes.mjs','tanuki.webp','mononoke.webp','chihiro.webp','baron.webp','ponyo.webp','kazetachinu.webp','kaguyahime.webp')
def catalogue(p):
 return json.loads(p.read_text(encoding='utf-8').strip().removeprefix('window.SALVE_ANIME_CATALOG = ').removesuffix(';'))
def stage(baseline,out):
 assert not out.exists() and baseline.is_dir()
 portal=validate(baseline);live_matches(baseline)
 old=baseline/'public'
 previous=catalogue(old/'animes/catalog.js')
 new=catalogue(ROOT/'public/animes/catalog.js')
 assert len(new['items'])==106 and len(new['years'])==45
 assert set(range(1970,1980))<=set(new['years'])
 old_ids={r['storageId']:(r['year'],r['title'],r['id']) for r in previous['items']}
 new_ids={r['storageId']:(r['year'],r['title'],r['id']) for r in new['items']}
 assert len(new_ids)==106 and all(new_ids.get(k)==v for k,v in old_ids.items())
 shutil.copytree(baseline,out,ignore=shutil.ignore_patterns('.wrangler'))
 p=out/'public'
 for n in ('index.html','animes/index.html'):
  path=p/n;html=path.read_text(encoding='utf-8')
  assert html.count('/animes/catalog.js?v=2')==1,n
  html=html.replace('/animes/catalog.js?v=2','/animes/catalog.js?v=3').replace('35 anos na prévia','45 anos na prévia')
  if n.startswith('animes/'):
   assert html.count('/animes/app.js?v=3')==1
   html=html.replace('/animes/app.js?v=3','/animes/app.js?v=4').replace('0 / 35','0 / 45').replace('Ano 1 de 35','Ano 1 de 45').replace('max="35"','max="45"')
  path.write_text(html,encoding='utf-8',newline='\n')
 for name in ASSETS:shutil.copyfile(ROOT/'public/animes'/name,p/'animes'/name)
 battle={str(y):[[r['storageId'],r['title'],'Filme' if r['format']=='film' else 'Série de TV'] for r in new['items'] if r['year']==y] for y in new['years']}
 for y,rows in load(old/'battle/anime-catalog.json').items():
  assert all(r in battle[y] for r in rows),y
 write(p/'battle/anime-catalog.json',battle)
 changed={'index.html','animes/index.html','battle/anime-catalog.json',*('animes/'+n for n in ASSETS)}
 for n in changed:portal['files'][n]=digest((p/n).read_bytes())
 portal['version']='home-20-anime-seventies-media';write(p/'portal-release.json',portal)
 validate(out);check_delta(files(baseline),files(out),['public/'+n for n in changed|{'portal-release.json'}])
 print('PASS 106 titles, 45 years, 1970s complete, original IDs preserved; media overlay only',flush=True)
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--baseline',required=True,type=Path);a.add_argument('--out',required=True,type=Path);v=a.parse_args();stage(v.baseline,v.out)
