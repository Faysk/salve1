"""Discover and test actual artwork for new anime, without modifying playable data."""
import argparse, concurrent.futures, hashlib, io, json, re, unicodedata
from pathlib import Path
import requests
from PIL import Image
p=argparse.ArgumentParser()
p.add_argument('--db',type=Path,required=True)
p.add_argument('--out',type=Path,required=True)
p.add_argument('--cache',type=Path,required=True)
a=p.parse_args()
a.cache.mkdir(parents=True,exist_ok=True)
root=Path('docs/media')
items=sum([json.loads((root/n).read_text(encoding='utf-8'))['items'] for n in ('anime-research-source-reviewed-batch1.json','anime-research-sparse-years-batch2.json')],[])
db=json.loads(a.db.read_text(encoding='utf-8'))
assert len(items)==39
ids=' '.join('wd:'+x['qid'] for x in items)
q='SELECT ?work ?mal WHERE { VALUES ?work { '+ids+' } ?work wdt:P4086 ?mal }'
r=requests.get('https://query.wikidata.org/sparql',params={'query':q,'format':'json'},headers={'User-Agent':'Salve1 catalogue research (https://salve1.faysk.dev)'},timeout=30)
r.raise_for_status()
mapping={}
for row in r.json()['results']['bindings']:mapping.setdefault(row['work']['value'].split('/')[-1],set()).add(row['mal']['value'])
byid={s.split('/')[-1]:d for d in db['data'] for s in d['sources'] if re.fullmatch(r'https://myanimelist.net/anime/\d+',s)}
def norm(s):return re.sub('[^a-z0-9]','',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower())
def same(d,x):return d.get('animeSeason',{}).get('year')==x['year'] and d.get('type')==('MOVIE' if x['format']=='film' else 'TV')
# Alternate titles explicitly associated with the work; match year and format as well.
aliases={'Q3195002':['Ookami Shounen Ken'],'Q2504201':['Tetsujin 28-gou'],'Q115948099':['8 Man','Eightman'],'Q141141467':['Candy Candy'],'Q514043':['Akage no Anne'],'Q703088':['Tetsujin 28-gou (1980)'],'Q3038453':['Dr. Slump: Arale-chan'],'Q702373':['Choujikuu Yousai Macross'],'Q11362502':['Hokuto no Ken'],'Q274520':['Hotaru no Haka'],'Q1045889':['Omoide Poroporo'],'Q107046350':['Dragon Quest: Dai no Daibouken'],'Q127717083':['Magic Knight Rayearth'],'Q5363072':['Detective Conan','Case Closed'],'Q239937':['Pokemon'],'Q1186025':['Yu-Gi-Oh! Duel Monsters'],'Q437808':['Fullmetal Alchemist: Brotherhood'],'Q699835':['Karigurashi no Arrietty'],'Q70209136':['Hunter x Hunter (2011)'],'Q53353':['Mahou Shoujo Madoka Magica'],'Q28930028':['JoJo no Kimyou na Bouken (TV)'],'Q22126305':['Shingeki no Kyojin'],'Q67144604':['Haikyuu!!'],'Q63686324':['Boku no Hero Academia'],'Q65086934':['Re:Zero kara Hajimeru Isekai Seikatsu'],'Q112305523':['Oshi no Ko'],'Q1995787':['Hustle Punch'],'Q141514682':['Apache Yakyuugun'],'Q4292':['Uchuu Senkan Yamato'],'Q1092074':['Yatterman'],'Q20874770':['Dirty Pair'],'Q2274684':['Mahou no Star Magical Emi'],'Q696455':['Fushigi no Umi no Nadia'],'Q107093148':['Ghost Sweeper Mikami'],'Q107047182':['Dragon Quest: Dai no Daibouken (2020)']}
official={'Q1045889':('omoide','© 1991 Hotaru Okamoto, Yuko Tone/Isao Takahata/Studio Ghibli, NH'),'Q699835':('karigurashi','© 2010 Mary Norton/Keiko Niwa/Studio Ghibli, NDHDMTW')}
def locate(x):
 qid=x['qid']
 hit=[(i,byid[i]) for i in sorted(mapping.get(qid,set())) if i in byid and same(byid[i],x)]
 method='wikidata_mal_crosswalk_year_format'
 if len(hit)!=1:
  keys={norm(t) for t in [x['title']]+aliases.get(qid,[])}
  hit=[(i,d) for i,d in byid.items() if same(d,x) and keys & {norm(t) for t in [d['title']]+d.get('synonyms',[])}]
  method='exact_alias_year_format'
 rec=dict(id=x['id'],title=x['title'],year=x['year'],format=x['format'],status='unresolved',releaseApproved=False,visualReview='pending',rightsReview='pending')
 if len(hit)==1:
  i,d=hit[0]
  rec.update(catalog='https://myanimelist.net/anime/'+i,matchedTitle=d['title'],matchedYear=d['animeSeason']['year'],matchMethod=method,cover=d['picture'],provider='Manami/MAL catalogue cross-reference',rightsReview='image rights not established by database licence')
 elif len(hit)>1:rec['ambiguities']=[{'malId':i,'title':d['title']} for i,d in hit]
 if qid in official:
  slug,credit=official[qid]
  page='https://www.ghibli.jp/works/'+slug+'/'
  try:
   rr=requests.get(page,timeout=12);rr.raise_for_status()
   urls=re.findall(r'https://www\.ghibli\.jp/gallery/[^"\s<>]+\.jpg',rr.text)
   if urls:
    rec.update(cover=urls[0],source=page,credit=credit,provider='Studio Ghibli official still',rightsReview='official gallery common-sense use notice; context review required')
  except requests.RequestException:pass
 if not rec.get('cover'):return rec
 try:
  resp=requests.get(rec['cover'],timeout=12);resp.raise_for_status()
  with Image.open(io.BytesIO(resp.content)) as im:
   im.load();w,h=im.size
   assert w>=120 and h>=120,'small placeholder'
   rec.update(status='image_decoded',width=w,height=h,sha256=hashlib.sha256(resp.content).hexdigest(),mime=resp.headers.get('Content-Type'))
   im.thumbnail((400,400));im.convert('RGB').save(a.cache/(qid+'.jpg'),quality=85)
 except Exception as e:rec.update(status='image_check_failed',error=str(e)[:250])
 return rec
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:rows=list(ex.map(locate,items))
data={'schemaVersion':1,'base':'99a562d6b39a19be96144a29495a9b33ddc839ae','date':'2026-12-13','database':'https://github.com/manami-project/anime-offline-database/releases/tag/2026-27','databaseSha256':hashlib.sha256(a.db.read_bytes()).hexdigest(),'license':'ODbL / DbCL for metadata; not image copyright permission','scope':'Candidate links and HTTP/image-decoding checks. Manual visual and usage review required before release. Existing catalog unchanged.','items':rows}
a.out.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
from collections import Counter
print(dict(Counter(x['status'] for x in rows)))
print('unresolved',[(x['id'],x['title'],x['status']) for x in rows if x['status']!='image_decoded'])
