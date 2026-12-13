from pathlib import Path
import json,requests,io,hashlib,concurrent.futures,datetime,os
from urllib.parse import quote
from PIL import Image,ImageDraw
H={'User-Agent':'Salve1Catalog/1.0 (https://github.com/Faysk/salve1)'}
g=Path('public/games/catalog/v22-review')
rows={r['id']:(int(f.stem),r) for f in g.glob('*.json') for r in json.loads(f.read_bytes())}
trees=json.loads(Path(os.environ['TEMP'],'salve1-lot3-paths.json').read_text(encoding='utf-8'))
X='Microsoft_-_Xbox';C='Nintendo_-_GameCube';W='Nintendo_-_Wii';N='Nintendo_-_Nintendo_Entertainment_System';A='Atari_-_2600';S='Sega_-_Mega_Drive_-_Genesis';P='Sony_-_PlayStation'
retro=[('Q276217',X,'Halo - Combat Evolved (USA).png'),('Q252804',X,'Halo 2 (USA).png'),('Q1765733',C,'Metroid Prime (USA).png'),('Q735613',C,'Legend of Zelda, The - Twilight Princess (USA).png'),('Q170489',W,'Super Mario Galaxy (USA).png'),('Q854487',W,'Super Mario Galaxy 2 (USA).png'),('Q150146',N,'Fire Emblem - Ankoku Ryuu to Hikari no Tsurugi (Japan).png'),('Q1573878',A,"Pitfall! - Pitfall Harry's Jungle Adventure (USA).png"),('Q257469',S,'Another World (Europe).png'),('Q596631',S,'Dune II - The Battle for Arrakis (Europe).png'),('Q6497116',P,'Myst (USA).png'),('Q13219473',P,'Rayman (USA).png')]
candidates=[];deferred=[]
for q,repo,name in retro:
 assert name in trees[repo]['paths']
 path=quote('Named_Boxarts/'+name,safe='/')
 candidates.append((q,'retro_cover','https://raw.githubusercontent.com/libretro-thumbnails/'+repo+'/master/'+path,'https://github.com/libretro-thumbnails/'+repo+'/blob/master/'+path,repo.replace('_',' ')+' | '+name[:-4]))
# Exact storefront names; explicitly label later ports or updated editions.
steam=[
('Q163628',10,'Counter-Strike','Original Counter-Strike Steam distribution'),
('Q193581',220,'Half-Life 2','Original game, current Steam distribution'),
('Q57270',7670,'BioShock','Original PC release, not Remastered'),
('Q94797',12210,'Grand Theft Auto IV: The Complete Edition','Later Complete Edition includes original game and expansions'),
('Q211735',33230,"Assassin's Creed 2",'Original PC port of 2009 release'),
('Q548203',2668510,'Red Dead Redemption','2024 PC port of 2010 original'),
('Q279446',620,'Portal 2','Original 2011 game'),
('Q27438121',1174180,'Red Dead Redemption 2','2019 PC port of 2018 original'),
('Q71693825',632470,'Disco Elysium - The Final Cut','2021 enhanced edition of 2019 original'),
('Q3182559',1091500,'Cyberpunk 2077','Base game, current store artwork'),
('Q64826862',1245620,'ELDEN RING','Base game, not DLC'),
('Q96247255',1332010,'Stray','Base game'),
('Q4267401',292030,'The Witcher 3: Wild Hunt','Base game, current store artwork'),
('Q20155528',1151640,'Horizon Zero Dawn Complete Edition','2020 PC complete edition of 2017 original'),
('Q25340029',1817070,"Marvel's Spider-Man Remastered",'2022 PC remaster of 2018 game'),
('Q1986744',1888930,'The Last of Us Part I','2023 PC remake of 2013 game')]
# Do not substitute remakes/remasters for original games.
steam=steam[:-2]
def store(t):
 q,app,name,ed=t
 try:
  r=requests.get('https://store.steampowered.com/api/appdetails',params={'appids':app,'l':'english','cc':'us'},headers=H,timeout=12);r.raise_for_status()
  d=r.json()[str(app)];assert d['success'];a=d['data']
  assert a['type']=='game' and a['name'].casefold()==name.casefold(),a['name']
  return (q,'store_art',a['header_image'].split('?')[0],'https://store.steampowered.com/app/'+str(app)+'/',ed),None
 except Exception as e:return None,{'id':q,'reason':str(e)[:120]}
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:
 for t,err in ex.map(store,steam):
  if t:candidates.append(t)
  else:deferred.append(err)
def check(t):
 q,k,url,source,ed=t;y,row=rows[q];old=row.get('cover')
 assert row['tier']=='fixed' and (old or {}).get('kind') in (None,'logo','platform','album_art')
 out={'id':q,'year':y,'title':row['title'],'kind':k,'url':url,'source_page':source,'edition':ed,'previous_cover':old,'rights_status':'not_established','share_allowed':False,'identity_evidence':'Exact repository filename or exact Steam app title/type; release year refers to game, not regional box release.'}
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
 sheet.save(Path(os.environ['TEMP'],f'salve1-lot3-art-{k//8}.jpg'),quality=65)
out={'checked_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'records':[r for r,i in checked],'deferred':deferred,'note':'External references, no rights clearance; prior covers retained.'}
Path('docs/media/games-fixed-art-lot3.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('VERIFIED',len(valid),'TOTAL',len(checked),'SHEETS',(len(valid)+7)//8)
print([(r['id'],r['title'],r.get('width'),r.get('height'),r['technical_status']) for r,i in checked]);print('DEFERRED',deferred)

