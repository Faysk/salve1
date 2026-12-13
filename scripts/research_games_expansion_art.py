"""Research artwork for the 60 editorial additions. Explicit title/edition mapping.
External references are not proof of reuse permission; never mark as freely licensed.
"""
import json,os,requests,bs4,hashlib,io,concurrent.futures,datetime
from urllib.parse import quote,urljoin
from pathlib import Path
from PIL import Image,ImageDraw
H={'User-Agent':'Salve1Catalog/1.0 (https://github.com/Faysk/salve1)'}
R=Path('docs/media/games-editorial-expansion.json')
report=json.loads(R.read_bytes()); additions={r['id']:r for r in report['added']}
trees=json.loads(Path(os.environ['TEMP'],'salve1-editorial-image-trees.json').read_text(encoding='utf-8'))
A='Atari_-_2600';S='Nintendo_-_Super_Nintendo_Entertainment_System';M='Sega_-_Master_System_-_Mark_III';G='Sega_-_Mega_Drive_-_Genesis';P='Sony_-_PlayStation_2';PP='Sony_-_PlayStation_Portable'
retro=[
('Q475055',A,'Chopper Command (1982)(Activision)(NTSC).png','Atari 2600 NTSC 1982'),
('Q88972',A,'River Raid (USA).png','Atari 2600 USA'),
('Q2835899',A,'Enduro (1983)(Activision)(NTSC).png','Atari 2600 NTSC 1983'),
('Q2214754',A,'Keystone Kapers (USA).png','Atari 2600 USA'),
('Q1422227',A,'H.E.R.O. (USA).png','Atari 2600 USA'),
('Q88855',M,'California Games _ Jogos de Verao (USA, Europe, Brazil) (En).png','Master System regional edition; original 1987 computer game'),
('Q2361509',M,'Phantasy Star (Brazil).png','Master System Brazilian localization; original 1987 Japan'),
('M26282',G,'Ferias Frustradas do Pica-Pau (Brazil).png','Mega Drive Brazil'),
('Q2721899',S,'Top Gear (USA).png','SNES USA'),
('Q1851017',S,'International Superstar Soccer (USA).png','SNES USA'),
('Q2529207',S,'International Superstar Soccer Deluxe (USA).png','SNES USA'),
('Q94778',PP,'Grand Theft Auto - Liberty City Stories (USA) (En,Fr,De,Es,It) (v1.05).png','PSP USA original platform'),
('Q94640',PP,'Grand Theft Auto - Vice City Stories (USA).png','PSP USA original platform'),
('Q587752',P,'Dragon Ball Z - Budokai (USA).png','PS2 USA'),
('Q3108132',P,'Dragon Ball Z - Budokai 2 (USA).png','PS2 USA'),
('Q3038707',P,'Dragon Ball Z - Budokai 3 (USA).png','PS2 USA non-Greatest Hits'),
('Q2414858',P,'Dragon Ball Z - Budokai Tenkaichi (USA).png','PS2 USA'),
('Q2712053',P,'Dragon Ball Z - Budokai Tenkaichi 2 (USA) (En,Ja).png','PS2 USA'),
('Q2520122',P,'Dragon Ball Z - Budokai Tenkaichi 3 (USA) (En,Ja).png','PS2 USA'),
('Q219795',P,'Need for Speed - Carbon (USA).png','PS2 USA'),
('Q663665',P,'Need for Speed - ProStreet (USA).png','PS2 USA'),
('Q1195153',P,'Rock Band (USA).png','PS2 USA, later platform release in same year')]
candidates=[]
for q,repo,name,edition in retro:
 path='Named_Boxarts/'+name
 assert path in trees[repo]['paths'],(q,path)
 enc=quote(path,safe='/')
 candidates.append((q,'retro_cover','https://raw.githubusercontent.com/libretro-thumbnails/'+repo+'/master/'+enc,'https://github.com/libretro-thumbnails/'+repo+'/blob/master/'+enc,edition,'Libretro exact repository file; underlying box art copyright not established'))
# Official catalog pages: correlate each thumbnail with its title / product URL.
u='https://www.snk-corp.co.jp/us/games/kof-portal/series/'
s=bs4.BeautifulSoup(requests.get(u,headers=H,timeout=12).content,'html.parser')
for i in s.select('img[src*="series_img"]'):
 a=i
 for _ in range(5):
  a=a.parent
  if a.find('a',href=True):break
 title=a.get_text(' ',strip=True).removesuffix(' DETAIL')
 matches=[q for q,r in additions.items() if r['title'].casefold()==title.casefold()]
 if not matches:continue
 assert len(matches)==1
 candidates.append((matches[0],'publisher_art',urljoin(u,i['src']),u,'SNK official series illustration for '+title,'Official series page exact adjacent title; not a retail cover'))
u='https://www.gran-turismo.com/us/products/'
s=bs4.BeautifulSoup(requests.get(u,headers=H,timeout=12).content,'html.parser')
gt={'gt':'Q944320','gt2':'Q980535','gt3':'Q975773','gt4':'Q845695','gtpsp':'Q1152420','gt6':'Q5884557','gtsport':'Q21563294','gt7':'Q18345763'}
for i in s.select('a[href] > img'):
 path=i.parent['href'];slug=path.rstrip('/').split('/')[-1]
 if slug not in gt or not path.startswith('/us/products/'):continue
 candidates.append((gt[slug],'publisher_art',urljoin(u,i['src']),u,'Polyphony product tile '+slug,'Official product image linked to '+urljoin(u,path)))
# Steam official metadata: use only exact base title, do not use Naruto 3 Full Burst for original.
steam=[('Q30246735',678950,'DRAGON BALL FighterZ','2018 original PC edition'),('Q18655006',349040,'NARUTO SHIPPUDEN: Ultimate Ninja STORM 4','2016 base game'),('Q24576564',1259420,'Days Gone','2021 PC port of 2019 original; label the edition')]
for q,app,title,edition in steam:
 try:
  r=requests.get('https://store.steampowered.com/api/appdetails',params={'appids':app,'l':'english','cc':'us'},headers=H,timeout=10).json()[str(app)]
  assert r['success'] and r['data']['type']=='game' and r['data']['name'].casefold()==title.casefold(),r.get('data',{}).get('name')
  candidates.append((q,'store_art',r['data']['header_image'].split('?')[0],'https://store.steampowered.com/app/'+str(app)+'/',edition,'Exact publisher store listing and base game app ID'))
 except Exception as e:print('STEAM DEFER',q,type(e).__name__)
assert len({x[0] for x in candidates})==len(candidates)
def check(t):
 q,kind,url,source,edition,evidence=t
 out={'id':q,'title':additions[q]['title'],'year':additions[q]['year'],'kind':kind,'url':url,'source_page':source,'edition':edition,'identity_evidence':evidence,'rights_status':'not_established','share_allowed':False}
 try:
  res=requests.get(url,headers=H,timeout=15,stream=True);res.raise_for_status()
  assert res.url.startswith('https://') and res.headers.get('Content-Type','').startswith('image/')
  b=res.raw.read(3500001);assert len(b)<=3500000
  im=Image.open(io.BytesIO(b));w,h=im.size;assert w>=180 and h>=180
  im.verify()
  out.update(width=w,height=h,bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),http_status=res.status_code,technical_status='verified')
  im=Image.open(io.BytesIO(b)).convert('RGB');im.thumbnail((104,90))
  return out,im
 except Exception as e:out.update(technical_status='deferred',reason=type(e).__name__);return out,None
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:checked=list(pool.map(check,candidates))
valid=[(r,i) for r,i in checked if i is not None]
for k in range(0,len(valid),8):
 subset=valid[k:k+8];sheet=Image.new('RGB',(440,210),'#eeeeee');draw=ImageDraw.Draw(sheet)
 for j,(r,im) in enumerate(subset):
  x=j%4*110;y=j//4*105;sheet.paste(im,(x+(110-im.width)//2,y));draw.text((x+3,y+91),str(k+j+1)+' '+r['id'],fill='black')
 sheet.save(Path(os.environ['TEMP'],f'salve1-new-art-{k//8}.jpg'),quality=65)
out={'checked_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'60 new IDs','records':[r for r,i in checked],'unresolved':[r for q,r in additions.items() if q not in {x[0] for x in candidates}],'note':'Technical and source identity review, not copyright clearance. Original game year remains separate from image edition. No automatic publication from this report.'}
Path('docs/media/games-expansion-image-review.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('VERIFIED',len(valid),'CANDIDATES',len(candidates),'UNRESOLVED',len(out['unresolved']),'SHEETS',(len(valid)+7)//8)
print([(r['id'],r['title'],r.get('width'),r.get('height'),r['technical_status']) for r,i in checked])

