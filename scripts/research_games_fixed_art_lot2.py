from pathlib import Path
import json,requests,io,hashlib,concurrent.futures,datetime,os
from urllib.parse import quote
from PIL import Image,ImageDraw
H={'User-Agent':'Salve1Catalog/1.0 (https://github.com/Faysk/salve1)'}
g=Path('public/games/catalog/v22-review')
rows={r['id']:(int(f.stem),r) for f in g.glob('*.json') for r in json.loads(f.read_bytes())}
N='Nintendo_-_Nintendo_Entertainment_System';B='Nintendo_-_Game_Boy';S='Nintendo_-_Super_Nintendo_Entertainment_System';U='Nintendo_-_Nintendo_64';P='Sony_-_PlayStation';T='Sony_-_PlayStation_2'
mapping=[
('Q764069',N,'Duck Hunt (1984-04-21)(Nintendo).png'),
('Q11168',N,'Super Mario Bros. (1985-09-13)(Nintendo)(JP-US).png'),
('Q2530723',N,'Metroid (USA).png'),
('Q1043375',N,'Castlevania (USA).png'),
('Q6586317',N,'Mega Man (1987-12)(Capcom)(US).png'),
('Q1415970',N,'Final Fantasy (1987-12-18)(Square)(JP).png'),
('Q639619',N,'Super Mario Bros. 3 (1988-10-23)(Nintendo)(JP).png'),
('Q2014882',N,'Mega Man 2 (1989-06)(Capcom)(US).png'),
('Q2014874',N,'Mega Man 3 (1990-11)(Capcom)(US).png'),
('Q647249',B,'Super Mario Land (World).png'),
('Q1060323',B,"Legend of Zelda, The - Link's Awakening (USA, Europe).png"),
('Q25536523',B,'Pokemon - Red Version (USA, Europe) (SGB Enhanced).png'),
('Q853143',S,'Super Mario World (USA).png'),
('Q1198491',S,'F-Zero (USA).png'),
('Q370055',S,'Legend of Zelda, The - A Link to the Past (USA).png'),
('Q1061560',S,'Super Mario Kart (USA).png'),
('Q518987',S,'Donkey Kong Country (USA).png'),
('Q1194825',S,'Super Metroid (Japan, USA) (En,Ja).png'),
('Q150294',S,'Mortal Kombat (USA).png'),
('Q216995',U,'Super Mario 64 (USA).png'),
('Q213911',U,'Legend of Zelda, The - Ocarina of Time (USA).png'),
('Q1142893',P,'Tekken (USA).png'),
('Q1248594',P,'Resident Evil (USA).png'),
('Q214232',P,'Final Fantasy VII (Japan).png'),
('Q2007022',P,'Castlevania - Symphony of the Night (USA).png'),
('Q6582527',P,'Metal Gear Solid (Europe).png'),
('Q733992',P,'Resident Evil 2 (USA).png'),
('Q753164',P,'Silent Hill (USA).png'),
('Q2264782',P,"Tony Hawk's Pro Skater (USA).png"),
('Q149106',T,'Grand Theft Auto III (USA).png'),
('Q907226',T,'Metal Gear Solid 2 - Sons of Liberty (USA).png'),
('Q752835',T,'Silent Hill 2 (USA) (En,Ja) (v1.20).png'),
('Q225912',T,'Kingdom Hearts (USA).png'),
('Q247210',T,'Need for Speed - Underground (USA).png'),
('Q83265',T,'Grand Theft Auto - San Andreas (USA) (v1.03).png'),
('Q726190',T,'Need for Speed - Underground 2 (USA).png'),
('Q817369',T,'God of War (USA).png'),
('Q846051',T,'Shadow of the Colossus (USA).png'),
('Q220365',T,'Need for Speed - Most Wanted (USA) (v1.01).png'),
('Q116578',T,'Guitar Hero (USA).png'),
('Q327594',T,'Final Fantasy XII (USA).png')]
candidates=[]
trees=json.loads(Path(os.environ['TEMP'],'salve1-fixed-art-paths.json').read_text(encoding='utf-8'))
for q,repo,name in mapping:
 assert name in {x for names in trees[repo].values() for x in names},name
 path=quote('Named_Boxarts/'+name,safe='/')
 candidates.append((q,'retro_cover','https://raw.githubusercontent.com/libretro-thumbnails/'+repo+'/master/'+path,'https://github.com/libretro-thumbnails/'+repo+'/blob/master/'+path,repo.replace('_',' ')+' | '+name[:-4]))
candidates.extend([
('Q2006880','historical_flyer','https://flyers.arcade-museum.com/videogame-flyers-thumbs/0/space-race-00989-01_th.webp','https://flyers.arcade-museum.com/videogames/show/989','Atari 1973 sales flyer, front scan'),
('Q1431857','historical_flyer','https://www.atarimuseum.de/bilder/arcade/tank_flyer.jpg','https://www.atarimuseum.de/arc_tank.htm','Kee Games Tank upright arcade flyer, not Tank II'),
('Q1341807','historical_flyer','https://www.atarimuseum.de/bilder/arcade/trak10_flyer.jpg','https://www.atarimuseum.de/arc_t10.htm','Atari Gran Trak 10 original arcade flyer')])
def check(t):
 q,k,url,source,ed=t;y,row=rows[q];old=row.get('cover')
 assert row['tier']=='fixed' and (old or {}).get('kind') in (None,'logo','platform','album_art')
 out={'id':q,'year':y,'title':row['title'],'kind':k,'url':url,'source_page':source,'edition':ed,'previous_cover':old,'rights_status':'not_established','share_allowed':False,'identity_evidence':'Explicit catalog ID to edition mapping; exact repository filename or named historical flyer page. Release year refers to game, not regional box release.'}
 try:
  with requests.get(url,headers=H,timeout=12,stream=True) as r:
   r.raise_for_status();assert r.url.startswith('https://') and r.headers.get('Content-Type','').startswith('image/')
   b=r.raw.read(3500001);assert len(b)<=3500000
  im=Image.open(io.BytesIO(b));w,h=im.size;assert w>=180 and h>=180;im.verify()
  out.update(width=w,height=h,bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),technical_status='verified')
  im=Image.open(io.BytesIO(b)).convert('RGB');im.thumbnail((104,90));return out,im
 except Exception as e:out.update(technical_status='deferred',reason=type(e).__name__);return out,None
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:checked=list(ex.map(check,candidates))
valid=[(r,i) for r,i in checked if i is not None]
for k in range(0,len(valid),8):
 sheet=Image.new('RGB',(440,210),'#eee');d=ImageDraw.Draw(sheet)
 for j,(r,i) in enumerate(valid[k:k+8]):
  x=j%4*110;y=j//4*105;sheet.paste(i,(x+(110-i.width)//2,y));d.text((x+3,y+91),str(k+j+1)+' '+r['id'],fill='black')
 sheet.save(Path(os.environ['TEMP'],f'salve1-fixed-art-{k//8}.jpg'),quality=65)
out={'checked_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'records':[r for r,i in checked],'note':'External visual references; no rights clearance. Previous media retained in this review record.'}
Path('docs/media/games-fixed-art-lot2.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('VERIFIED',len(valid),'TOTAL',len(checked),'SHEETS',(len(valid)+7)//8)
print([(r['id'],r['title'],r.get('width'),r.get('height'),r['technical_status']) for r,i in checked])

