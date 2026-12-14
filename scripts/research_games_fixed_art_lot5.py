from pathlib import Path
import json,requests,bs4,io,hashlib,concurrent.futures,datetime,os
from PIL import Image,ImageDraw
H={'User-Agent':'Mozilla/5.0 (compatible; Salve1Catalog/1.0; +https://github.com/Faysk/salve1)'}
g=Path('public/games/catalog/v22-review')
rows={r['id']:(int(f.stem),r) for f in g.glob('*.json') for r in json.loads(f.read_bytes())}
archive=[
('Q3492613','39041-space-wars','Advertisement Flyer - Front','Space Wars','1977 arcade sales flyer'),
('Q1592239','34928-head-on','Screenshot - Gameplay','Head-On','1979 arcade gameplay'),
('Q1340846','8493-tempest','Arcade - Cabinet','Tempest','1981 arcade cabinet image'),
('Q55815','34759-elite','Box - Front','Elite','1984 original computer game'),
('Q179247','139-the-secret-of-monkey-island','Box - Front','The Secret of Monkey Island','1990 original computer release'),
('Q636219','20-gears-of-war','Box - Front','Gears of War','Original game retail edition'),
('Q57270','10-bioshock','Box - Front','BioShock','Original game retail edition'),
('Q1986744','10001-the-last-of-us','Box - Front','The Last of Us','Original PS3 release'),
('Q210275','20320-destiny','Box - Front','Destiny','2014 original retail edition'),
('Q18515944','32032-overwatch','Box - Front','Overwatch','2016 original game, not Overwatch 2'),
('Q4267401','32959-the-witcher-3-wild-hunt','Box - Front','The Witcher 3: Wild Hunt','2015 base game'),
('Q20155528','29585-horizon-zero-dawn','Box - Front','Horizon: Zero Dawn','2017 original PS4 edition'),
('Q25340029','98142-marvels-spider-man','Box - Front',"Marvel's Spider-Man",'2018 original PS4 edition'),
('Q71910','10221-tetris','Box - Front','Tetris','1989 Game Boy adaptation of original 1984 game'),
('Q49740','16635-minecraft-xbox-360-edition','Box - Front','Minecraft: Xbox 360 Edition','2013 Xbox 360 retail port of original 2011 game')]
nintendo=[('Q17006956','Metroid-Dread-1987653.html','Metroid Dread'),('Q17185964','The-Legend-of-Zelda-Breath-of-the-Wild-1173609.html','Breath of the Wild'),('Q64577191','The-Legend-of-Zelda-Tears-of-the-Kingdom-1576884.html','Tears of the Kingdom'),('Q119819453','Super-Mario-Bros-Wonder-2404150.html','Super Mario Bros. Wonder')]
def discover(t):
 q,slug,typ,title,ed=t
 source='https://gamesdb.launchbox-app.com/games/images/'+slug
 try:
  r=requests.get(source,headers=H,timeout=12);r.raise_for_status();s=bs4.BeautifulSoup(r.content,'html.parser')
  assert s.title and s.title.get_text(strip=True)==title+' Images - LaunchBox Games Database',s.title
  a=next(i.find_parent('a',href=True) for i in s.select('img[alt][src]') if i['alt']==title+' - '+typ+' Image')
  kind={'Advertisement Flyer - Front':'historical_flyer','Screenshot - Gameplay':'screenshot','Arcade - Cabinet':'historical_image'}.get(typ,'retail_cover')
  return (q,kind,a['href'],source,ed,a.get('data-title',title)),None
 except Exception as e:return None,{'id':q,'reason':str(e)[:160]}
def official(t):
 q,slug,title=t;source='https://www.nintendo.com/en-gb/Games/Nintendo-Switch-games/'+slug
 try:
  r=requests.get(source,headers=H,timeout=12);r.raise_for_status();s=bs4.BeautifulSoup(r.content,'html.parser')
  assert title in s.title.get_text()
  u=s.select_one('meta[property="og:image"]')['content'].strip()
  return (q,'publisher_art',u,source,'Original Nintendo Switch game official promotional art',s.title.get_text(strip=True)),None
 except Exception as e:return None,{'id':q,'reason':str(e)[:160]}
def check(t):
 q,k,url,source,ed,evidence=t;y,row=rows[q];old=row.get('cover')
 assert row['tier']=='fixed' and (old or {}).get('kind') in (None,'logo','platform','album_art')
 out={'id':q,'year':y,'title':row['title'],'kind':k,'url':url,'source_page':source,'edition':ed,'previous_cover':old,'rights_status':'not_established','share_allowed':False,'identity_evidence':evidence}
 try:
  with requests.get(url,headers=H,timeout=15,stream=True) as r:
   r.raise_for_status();assert r.url.startswith('https://') and r.headers.get('Content-Type','').startswith('image/')
   b=r.raw.read(8000001,decode_content=True);assert len(b)<=8000000
  im=Image.open(io.BytesIO(b));w,h=im.size;assert w>=180 and h>=180;im.verify()
  out.update(width=w,height=h,bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),technical_status='verified')
  im=Image.open(io.BytesIO(b)).convert('RGB');im.thumbnail((104,90));return out,im
 except Exception as e:out.update(technical_status='deferred',reason=type(e).__name__);return out,None
candidates=[];deferred=[]
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
 for t,err in list(ex.map(discover,archive))+list(ex.map(official,nintendo)):
  if t:candidates.append(t)
  else:deferred.append(err)
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:checked=list(ex.map(check,candidates))
valid=[(r,i) for r,i in checked if i is not None]
for k in range(0,len(valid),8):
 sheet=Image.new('RGB',(440,210),'#eee');d=ImageDraw.Draw(sheet)
 for j,(r,i) in enumerate(valid[k:k+8]):
  x=j%4*110;y=j//4*105;sheet.paste(i,(x+(110-i.width)//2,y));d.text((x+3,y+91),str(k+j+1)+' '+r['id'],fill='black')
 sheet.save(Path(os.environ['TEMP'],f'salve1-lot5-art-{k//8}.jpg'),quality=65)
out={'checked_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'records':[r for r,i in checked if i is not None],'deferred':deferred+[r for r,i in checked if i is None],'note':'External references, rights not established; no poster export. Later regional ports explicitly labelled. Previous covers preserved.'}
Path('docs/media/games-fixed-art-lot5.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('VERIFIED',len(valid),'SHEETS',(len(valid)+7)//8)
print([(r['id'],r['title'],r.get('width'),r.get('height')) for r,i in valid]);print('DEFERRED',[(x['id'],x.get('reason')) for x in out['deferred']])

