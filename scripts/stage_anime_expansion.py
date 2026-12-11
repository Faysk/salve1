"""Expand the public anime catalogue on an exact verified combined baseline."""
import argparse, json, shutil
from pathlib import Path
from publish_combined import validate,live_matches,files,check_delta
from verify_multicategory import digest,load,write
ROOT=Path(__file__).resolve().parents[1]
def catalogue(path):
 return json.loads(path.read_text(encoding='utf-8').strip().removeprefix('window.SALVE_ANIME_CATALOG = ').removesuffix(';'))
def stage(baseline,out):
 assert not out.exists() and baseline.is_dir()
 portal=validate(baseline)
 assert portal['version'] in ('home-13-anime-editorial','home-14-collection-share'),portal['version']
 live_matches(baseline)
 old=baseline/'public'
 previous=catalogue(old/'animes/catalog.js')
 new=catalogue(ROOT/'public/animes/catalog.js')
 assert len(new['items'])==89 and len(new['years'])==35
 old_ids={r['storageId']:(r['year'],r['title'],r['id']) for r in previous['items']}
 new_ids={r['storageId']:(r['year'],r['title'],r['id']) for r in new['items']}
 assert len(new_ids)==len(new['items'])
 assert all(new_ids.get(k)==v for k,v in old_ids.items()),'Old choices changed'
 shutil.copytree(baseline,out,ignore=shutil.ignore_patterns('.wrangler'))
 p=out/'public'
 for n in ('index.html','animes/index.html'):
  path=p/n
  html=path.read_text(encoding='utf-8')
  assert html.count('/animes/catalog.js?v=1')==1,n
  html=html.replace('/animes/catalog.js?v=1','/animes/catalog.js?v=2').replace('21 anos na prévia','35 anos na prévia')
  if n.startswith('animes/'):
   assert html.count('/animes/style.css?v=2')==1
   html=html.replace('/animes/style.css?v=2','/animes/style.css?v=3')
  path.write_text(html,encoding='utf-8',newline='\n')
 for name in ('catalog.js','style.css'):
  shutil.copyfile(ROOT/'public/animes'/name,p/'animes'/name)
 battle={str(y):[[r['storageId'],r['title'],'Filme' if r['format']=='film' else 'Série de TV'] for r in new['items'] if r['year']==y] for y in new['years']}
 prev_battle=load(old/'battle/anime-catalog.json')
 for year,rows in prev_battle.items():
  assert all(r in battle[year] for r in rows),year
 write(p/'battle/anime-catalog.json',battle)
 changed={'index.html','animes/index.html','animes/catalog.js','animes/style.css','battle/anime-catalog.json'}
 for n in changed:portal['files'][n]=digest((p/n).read_bytes())
 portal['version']='home-15-anime-expansion';write(p/'portal-release.json',portal)
 validate(out)
 check_delta(files(baseline),files(out),['public/'+n for n in changed|{'portal-release.json'}])
 print('PASS 89 titles; 35 years; all previous identities and other categories preserved',flush=True)
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--baseline',required=True,type=Path);a.add_argument('--out',required=True,type=Path);args=a.parse_args();stage(args.baseline,args.out)
