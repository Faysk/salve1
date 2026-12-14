import argparse,concurrent.futures,hashlib,io,json
from pathlib import Path
import requests
from PIL import Image
p=argparse.ArgumentParser();p.add_argument('--db',type=Path,required=True);p.add_argument('--cache',type=Path,required=True);a=p.parse_args()
a.cache.mkdir(parents=True,exist_ok=True)
root=Path('docs/media');items=json.loads((root/'anime-minimum-five-lot3-candidates.json').read_text(encoding='utf-8'))['items']
db=json.loads(a.db.read_text(encoding='utf-8'))['data']
def locate(x):
 r=dict(x);r.update(status='unresolved',visualReview='pending',rightsReview='external reference; permission not independently established')
 url='https://myanimelist.net/anime/'+x['mal']
 hit=[d for d in db if url in d['sources'] and d.get('animeSeason',{}).get('year')==x['year'] and d.get('type')==('MOVIE' if x['format']=='film' else x['format'])]
 if len(hit)!=1:r['matches']=len(hit);return r
 d=hit[0];r.update(catalog=url,cover=d['picture'],matchedTitle=d['title'],matchedYear=d['animeSeason']['year'],matchedFormat=d['type'])
 try:
  res=requests.get(r['cover'],timeout=12);res.raise_for_status()
  with Image.open(io.BytesIO(res.content)) as im:
   im.load();assert im.width>=120 and im.height>=120
   r.update(status='decoded',width=im.width,height=im.height,sha256=hashlib.sha256(res.content).hexdigest())
   im.thumbnail((400,400));im.convert('RGB').save(a.cache/(x['qid']+'.jpg'),quality=85)
 except Exception as e:r.update(status='failed',error=str(e)[:200])
 return r
with concurrent.futures.ThreadPoolExecutor(8) as ex:rows=list(ex.map(locate,items))
(root/'anime-minimum-five-lot3-audit.json').write_text(json.dumps({'date':'2026-12-14','database':'https://github.com/manami-project/anime-offline-database/releases/tag/2026-27','databaseSha256':hashlib.sha256(a.db.read_bytes()).hexdigest(),'items':rows},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(ascii([(r['qid'],r['status'],r.get('matchedTitle'),r.get('width'),r.get('height')) for r in rows]),flush=True)
