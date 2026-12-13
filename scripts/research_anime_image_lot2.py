import argparse, concurrent.futures, hashlib, io,json,re,unicodedata
from pathlib import Path
import requests
from PIL import Image,ImageOps,ImageDraw
p=argparse.ArgumentParser();p.add_argument('--db',type=Path,required=True);p.add_argument('--cache',type=Path,required=True);a=p.parse_args()
a.cache.mkdir(parents=True,exist_ok=True)
root=Path('docs/media')
items=json.loads((root/'anime-image-lot2-candidates.json').read_text(encoding='utf-8'))['items']
db=json.loads(a.db.read_text(encoding='utf-8'))['data']
def norm(s):return re.sub('[^a-z0-9]','',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower())
def locate(x):
 r=dict(x);r.update(status='unresolved',visualReview='pending',rightsReview='pending')
 keys={norm(x['alias']),norm(x['title'])}
 matches=[d for d in db if d.get('animeSeason',{}).get('year')==x['year'] and d.get('type')==('MOVIE' if x['format']=='film' else 'TV') and keys & {norm(n) for n in [d['title']]+d.get('synonyms',[])}]
 if x['qid']=='Q50376961':
  matches=[d for d in matches if 'https://myanimelist.net/anime/24833' in d['sources']]
  r['identityEvidence']='https://www.wikidata.org/wiki/Q50376961 (P4086=24833); 2015 TV series, 22 episodes'
 if len(matches)!=1:r['matches']=[d['title'] for d in matches];return r
 d=matches[0];r.update(matchedTitle=d['title'],matchedYear=d['animeSeason']['year'],catalog=next((s for s in d['sources'] if re.fullmatch(r'https://myanimelist.net/anime/\d+',s)),None),cover=d['picture'],rightsReview='external catalogue reference; permission not independently established')
 if not r['catalog']:return r
 if x.get('gallery'):
  slug=x['gallery']['slug'];page=x['source'];res=requests.get(page,timeout=12);res.raise_for_status()
  urls=list(dict.fromkeys(re.findall(r'https://www\.ghibli\.jp/gallery/[^"\s<>]+\.jpg',res.text)))
  if urls:
   r.update(cover=next((u for u in urls if u.endswith({'porco':'008.jpg','mimi':'002.jpg'}[slug])),urls[0]),rightsReview='official gallery common-sense notice; context review required',galleryOptions=urls[:8])
 try:
  res=requests.get(r['cover'],timeout=12);res.raise_for_status()
  with Image.open(io.BytesIO(res.content)) as im:
   im.load();assert im.width>=120 and im.height>=120
   r.update(status='decoded',width=im.width,height=im.height,sha256=hashlib.sha256(res.content).hexdigest())
   im.thumbnail((400,400));im.convert('RGB').save(a.cache/(x['qid']+'.jpg'),quality=85)
 except Exception as e:r.update(status='failed',error=str(e)[:200])
 return r
with concurrent.futures.ThreadPoolExecutor(8) as ex:rows=list(ex.map(locate,items))
(root/'anime-image-lot2-audit.json').write_text(json.dumps({'date':'2026-12-13','database':'https://github.com/manami-project/anime-offline-database/releases/tag/2026-27','items':rows},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print([(r['qid'],r['status'],r.get('matchedTitle'),r.get('matches')) for r in rows],flush=True)
