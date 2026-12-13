from pathlib import Path
import json,requests,bs4,io,hashlib,concurrent.futures,datetime,os
from urllib.parse import urljoin
from PIL import Image,ImageDraw
H={'User-Agent':'Mozilla/5.0 (compatible; Salve1Catalog/1.0; +https://github.com/Faysk/salve1)'}
g=Path('public/games/catalog/v22-review')
rows={r['id']:(int(f.stem),r) for f in g.glob('*.json') for r in json.loads(f.read_bytes())}
pages=json.loads(Path(os.environ['TEMP'],'salve1-lot4-pages.json').read_text(encoding='utf-8'))
candidates=[];deferred=[]
for q in ['Q13427106','Q27950674','Q17154554','Q126199700','Q115641709','Q108417001']:
 p=pages[q];assert p['status']==200
 candidates.append((q,'publisher_art',dict(p['og'])['og:image'].strip(),p['page'],'Official game page preview artwork',p['title']))
p=pages['Q23648408'];url=next(x[1] for x in p['images'] if 'Official_Cover_Art_landscape' in x[1])
candidates.append(('Q23648408','publisher_art',urljoin(p['page'],url.replace('imwidth=3840','imwidth=960')),p['page'],'Official landscape cover artwork (not album)','Exact Official_Cover_Art_landscape asset on official artwork page'))
archive=[
('Q220767','725-age-of-empires','Box - Front','1997 Windows original'),
('Q34852','726-age-of-empires-ii-the-age-of-kings','Box - Front','1999 Windows original'),
('Q244033','736-diablo-ii','Box - Front','2000 Windows retail edition'),
('Q207948','779-warcraft-iii-reign-of-chaos','Box - Front','2002 Windows retail edition'),
('Q131007','143-world-of-warcraft','Box - Front','2004 Windows original retail edition'),
('Q239288','144-starcraft-ii-wings-of-liberty','Box - Front','2010 Wings of Liberty base game'),
('M1503','33209-dragons-lair','Advertisement Flyer - Front','1983 arcade sales flyer'),
('Q846167','42-metal-gear-solid-4-guns-of-the-patriots','Box - Front','2008 PS3 original')]
def archive_find(t):
 q,slug,typ,edition=t;source='https://gamesdb.launchbox-app.com/games/images/'+slug
 try:
  r=requests.get(source,headers=H,timeout=12);r.raise_for_status();s=bs4.BeautifulSoup(r.content,'html.parser')
  assert s.title and 'Images - LaunchBox' in s.title.get_text()
  choices=[i for i in s.select('img[alt][src]') if i['alt'].endswith(' - '+typ+' Image')]
  assert choices, 'No exact media type'
  # Exact front scan, no reconstructed or fanart. Prefer first scan as listed.
  i=choices[0];return (q,'historical_flyer' if typ.startswith('Advertisement') else 'retail_cover',i.find_parent('a',href=True)['href'],source,edition,i.find_parent('a',href=True).get('data-title',i['alt'])),None
 except Exception as e:return None,{'id':q,'reason':str(e)[:160]}
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
 for t,err in ex.map(archive_find,archive):
  if t:candidates.append(t)
  else:deferred.append(err)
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
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:checked=list(ex.map(check,candidates))
valid=[(r,i) for r,i in checked if i is not None]
for k in range(0,len(valid),8):
 sheet=Image.new('RGB',(440,210),'#eee');d=ImageDraw.Draw(sheet)
 for j,(r,i) in enumerate(valid[k:k+8]):
  x=j%4*110;y=j//4*105;sheet.paste(i,(x+(110-i.width)//2,y));d.text((x+3,y+91),str(k+j+1)+' '+r['id'],fill='black')
 sheet.save(Path(os.environ['TEMP'],f'salve1-lot4-art-{k//8}.jpg'),quality=65)
out={'checked_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'records':[r for r,i in checked if i is not None],'deferred':deferred+[r for r,i in checked if i is None],'note':'External image references; rights not established; no poster export. Existing references preserved in previous_cover.'}
Path('docs/media/games-fixed-art-lot4.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('VERIFIED',len(valid),'TOTAL',len(checked),'SHEETS',(len(valid)+7)//8)
print([(r['id'],r['title'],r.get('width'),r.get('height'),r['technical_status']) for r,i in checked]);print('DEFERRED',[(x['id'],x.get('reason')) for x in out['deferred']])

