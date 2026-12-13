from pathlib import Path
import json,requests,io,hashlib,concurrent.futures,datetime,os
from urllib.parse import quote
from PIL import Image,ImageDraw
P=Path('docs/media/games-expansion-image-review.json');r=json.loads(P.read_bytes())
adds={x['id']:x for x in json.loads(Path('docs/media/games-editorial-expansion.json').read_bytes())['added']}
H={'User-Agent':'Salve1Catalog/1.0 (https://github.com/Faysk/salve1)'}
C=[]
def add(q,k,u,p,e,n):C.append({'id':q,'title':adds[q]['title'],'year':adds[q]['year'],'kind':k,'url':u,'source_page':p,'edition':e,'identity_evidence':n,'rights_status':'not_established','share_allowed':False})
for q,n in [('Q475055','Chopper Command (USA).png'),('Q2835899','Enduro (USA).png')]:
 path=quote('Named_Boxarts/'+n,safe='/');add(q,'retro_cover','https://raw.githubusercontent.com/libretro-thumbnails/Atari_-_2600/master/'+path,'https://github.com/libretro-thumbnails/Atari_-_2600/blob/master/'+path,'Atari 2600 USA retail box','Exact archive filename from repository tree; retry with alternate regional scan')
for q,app,name,ed in [('Q1299620',495140,'NARUTO: Ultimate Ninja STORM','2017 PC port of 2008 original'),('Q2723242',543870,'NARUTO SHIPPUDEN: Ultimate Ninja STORM 2','2017 PC port of 2010 original')]:
 try:
  d=requests.get('https://store.steampowered.com/api/appdetails',params={'appids':app,'l':'english','cc':'us'},headers=H,timeout=12).json()[str(app)]
  assert d['success'] and d['data']['type']=='game' and d['data']['name'].casefold()==name.casefold()
  add(q,'store_art',d['data']['header_image'].split('?')[0],'https://store.steampowered.com/app/'+str(app)+'/',ed,'Exact base-game listing, not a collection or DLC')
 except Exception as e:print('STEAM DEFER',q,type(e).__name__)
add('Q11256854','publisher_art','https://media.contentapi.ea.com/content/dam/gin/images/2017/01/fifa-14-key-art.jpg','https://github.com/ThirteenAG/EA-Art-Collection/blob/master/artwork.txt','EA official key art archived on EA CDN','Exact FIFA 14 key-art filename and archive reference')
add('M66594','publisher_art','https://www.atarimuseum.de/bilder/arcade/elimination_flyer.jpg','https://www.atarimuseum.de/arc_elk.htm','Original Kee Games arcade flyer, not packaging','Atari Museum catalog identifies Elimination! October 1973; flyer date varies across archival sources')
add('Q372083','publisher_art','https://corp.softnyx.com/images/main/img_game5.jpg','https://corp.softnyx.com/','Softnyx current GunBound corporate game tile','Exact adjacent heading GUN BOUND on developer homepage')
add('Q498866','publisher_art','https://www.smilegate.com/assets/img/game/crossfire/gallery/img01@2x.jpg','https://www.smilegate.com/en/game/crossfire.do','Current official gallery art for original online game','Dedicated Crossfire FPS game page, not the unrelated upcoming single-player title')
add('Q484877','publisher_art','https://www.zepetto.com/images/v2/pb_info02.jpg','https://www.zepetto.com/','Official Point Blank visual, current edition','Image in the Point Blank section, alt Destructible Environment')
add('Q10301870','publisher_art','https://jogosdaqui.github.io/assets/2005/09/19/incidente-em-varginha/FFr01.jpg','https://jogosdaqui.github.io/2005/09/19/incidente-em-varginha','Historical gameplay image of Perceptum DOS game','Brazilian game archive, exact screenshot attachment from game article')
add('Q223341','publisher_art','https://cmsassets.rgpub.io/sanity/images/dsfx7636/news/565197caf987af4e4da307df6e2b235a28714736-837x469.jpg','https://www.leagueoflegends.com/en-us/','Current League of Legends official site artwork','Homepage OpenGraph image and game title matched')
add('Q86919275','publisher_art','https://cmsassets.rgpub.io/sanity/images/dsfx7636/news_live/8f0df8efd5b986039cd37a4d5f3bf31b815d0c54-3840x2160.jpg?w=960','https://playvalorant.com/en-gb/news/game-updates/valorant-asset-kit/','May 2020 character/key art from official launch-era asset kit','Official asset kit encourages fan content subject to Riot legal guidelines; no blanket license')
add('Q692989','publisher_art','https://cms-media.roblox.com/assets/a96ae937-fe86-2b75-08db-de72cc6c1609.webp','https://about.roblox.com/press-kit','Current official press kit renders and artwork for Roblox platform','Exact Renders & Artwork tile; no claim it depicts 2006 version')
add('Q51883198','store_art','https://play-lh.googleusercontent.com/PZBGu0NyGFZ8pP5aGSU3vGVE_XBCaaXTYuuefLLdw6WX5Uq57LjP9tqWoOkSDXhAFSMchV7YIRb6WJGGBqBzHZA=w526-h296','https://play.google.com/store/apps/details?id=com.dts.freefireth&hl=en','Current official base Free Fire app listing screenshot; not MAX or 2017 original art','Exact package com.dts.freefireth, current seasonal title Storm Arena')
def check(t):
 try:
  res=requests.get(t['url'],headers=H,timeout=15,stream=True);res.raise_for_status()
  assert res.url.startswith('https://') and res.headers.get('Content-Type','').startswith('image/')
  b=res.raw.read(3500001);assert len(b)<=3500000
  im=Image.open(io.BytesIO(b));w,h=im.size;assert w>=180 and h>=180;im.verify()
  t.update(width=w,height=h,bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),http_status=res.status_code,technical_status='verified')
  im=Image.open(io.BytesIO(b)).convert('RGB');im.thumbnail((104,90));return t,im
 except Exception as e:t.update(technical_status='deferred',reason=type(e).__name__);return t,None
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:checked=list(pool.map(check,C))
valid=[(a,b) for a,b in checked if b is not None]
for k in range(0,len(valid),8):
 sheet=Image.new('RGB',(440,210),'#eeeeee');draw=ImageDraw.Draw(sheet)
 for j,(t,im) in enumerate(valid[k:k+8]):
  x=j%4*110;y=j//4*105;sheet.paste(im,(x+(110-im.width)//2,y));draw.text((x+3,y+91),str(k+j+1)+' '+t['id'],fill='black')
 sheet.save(Path(os.environ['TEMP'],f'salve1-extra-art-{k//8}.jpg'),quality=65)
r['records']=[t for t in r['records'] if t['id'] not in {x['id'] for x in C}]+[a for a,b in checked]
r['unresolved']=[x for q,x in adds.items() if q not in {t['id'] for t in r['records']}]
r['checked_at']=datetime.datetime.now(datetime.timezone.utc).isoformat();P.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('EXTRA VERIFIED',len(valid),'TOTAL VERIFIED',sum(t['technical_status']=='verified' for t in r['records']),'UNRESOLVED',len(r['unresolved']))
print([(a['id'],a['title'],a.get('width'),a.get('height'),a['technical_status']) for a,b in checked])

