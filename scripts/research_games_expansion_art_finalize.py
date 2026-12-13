from pathlib import Path
import json,requests,io,hashlib,datetime
from PIL import Image
p=Path('docs/media/games-expansion-image-review.json')
d=json.loads(p.read_bytes())
adds={x['id']:x for x in json.loads(Path('docs/media/games-editorial-expansion.json').read_bytes())['added']}
updates=[
('Q2074440','retail_cover','https://waz.vtexassets.com/arquivos/ids/188228/105342-1-ps3_naruto_shippuden_ultimate_ninja_storm_3_box-5.jpg?v=636529519749800000','https://www.waz.com.br/ps3-naruto-shippuden-ultimate-ninja-storm-3-box-html/p','PS3 original US retail cover, not Full Burst','WAZ product 105342; original 2013 release corroborated by GameTDB BLUS31066 and MobyGames 83370','https://www.gametdb.com/PS3/BLUS31066'),
('Q223341','retail_cover','https://www.gamesmeter.nl/images/cover/9000/9022.jpg?cb=1725019598','https://www.gamesmeter.nl/game/9022','PC Collector\'s Pack, 2009 retail edition','Original 2009 League of Legends retail packaging, corroborated by MobyGames Collector\'s Pack 43648 and GameFAQs EU release','https://www.mobygames.com/game/43648/league-of-legends-collectors-pack/releases/')
]
for q,k,url,source,edition,evidence,identity in updates:
 try:
  r=requests.get(url,headers={'User-Agent':'Salve1Catalog/1.0 (https://github.com/Faysk/salve1)'},timeout=15,stream=True);r.raise_for_status()
  assert r.headers.get('Content-Type','').startswith('image/')
  b=r.raw.read(3500001);assert len(b)<=3500000
  im=Image.open(io.BytesIO(b));w,h=im.size;assert w>=180 and h>=180;im.verify()
  record={'id':q,'title':adds[q]['title'],'year':adds[q]['year'],'kind':k,'url':url,'source_page':source,'edition':edition,'identity_evidence':evidence,'identity_source':identity,'rights_status':'not_established','share_allowed':False,'width':w,'height':h,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'http_status':r.status_code,'technical_status':'verified'}
  d['records']=[x for x in d['records'] if x['id']!=q]+[record]
  print('PASS',q,w,h,len(b))
 except Exception as e: print('DEFER',q,type(e).__name__)
d['unresolved']=[x for q,x in adds.items() if not any(t['id']==q and t['technical_status']=='verified' for t in d['records'])]
d['checked_at']=datetime.datetime.now(datetime.timezone.utc).isoformat()
for x in d['records']:
 if x['id']=='Q10301870':x['kind']='screenshot'
 if x['id']=='M66594':x['kind']='historical_flyer'
 if x['id']=='Q484877':x['kind']='screenshot'
 if x['id']=='Q11256854':x['source_page']='https://media.contentapi.ea.com/content/dam/gin/images/2017/01/fifa-14-key-art.jpg';x['identity_source']='https://github.com/ThirteenAG/EA-Art-Collection/blob/master/artwork.txt'
 if x['technical_status']=='verified':x['visual_review']='contact_sheet_inspected'
d['note']='Individual source identity and visual inspection plus HTTP MIME/decode/dimensions/SHA-256. External preview references only; rights are not established, no rehosting or export. Image edition may differ from original game release, explicitly recorded. No blanket licence claimed.'
p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('TOTAL',sum(x['technical_status']=='verified' for x in d['records']),'unresolved',len(d['unresolved']))

