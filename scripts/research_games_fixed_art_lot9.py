from pathlib import Path
import json,requests,bs4,io,hashlib,concurrent.futures,datetime,os
from PIL import Image,ImageDraw
H={'User-Agent':'Mozilla/5.0 (compatible; Salve1Catalog/1.0; +https://github.com/Faysk/salve1)'}
g=Path('public/games/catalog/v22-review')
rows={r['id']:(int(f.stem),r) for f in g.glob('*.json') for r in json.loads(f.read_bytes())}
archive=[["Q16743240","408545-destruction-derby","Advertisement Flyer - Front","Destruction Derby","1975 Exidy arcade flyer"],["Q7713325","34934-amazing-maze","Arcade - Cabinet","Amazing Maze","1976 Midway arcade cabinet"],["Q7272706","38417-quiz-show","Advertisement Flyer - Front","Quiz Show","1976 arcade flyer"],["Q5182323","35675-crash-n-score","Advertisement Flyer - Front","Crash 'n Score","1975 Atari arcade flyer"],["Q7112116","37985-outlaw","Advertisement Flyer - Front","Outlaw","1976 Atari arcade flyer, not the 1978 console adaptation"],["Q2990911","169542-computer-othello","Advertisement Flyer - Front","Computer Othello","1978 Nintendo arcade flyer"],["Q6900773","37691-monkey-magic","Screenshot - Gameplay","Monkey Magic","1979 Nintendo arcade gameplay"],["Q4876174","35104-beam-invader","Screenshot - Gameplay","Beam Invader","1979 arcade gameplay"]]
nintendo=[]
def discover(t):
 q,slug,typ,title,ed=t
 source='https://gamesdb.launchbox-app.com/games/images/'+slug
 try:
  r=requests.get(source,headers=H,timeout=12);r.raise_for_status();s=bs4.BeautifulSoup(r.content,'html.parser')
  assert s.title and s.title.get_text(strip=True)==title+' Images - LaunchBox Games Database',s.title
  a=next(i.find_parent('a',href=True) for i in s.select('img[alt][src]') if i['alt']==title+' - '+typ+' Image')
  kind={'Advertisement Flyer - Front':'historical_flyer','Screenshot - Gameplay':'screenshot','Screenshot - Game Title':'screenshot','Arcade - Control Panel':'historical_image','Arcade - Cabinet':'historical_image'}.get(typ,'retail_cover')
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
 assert old is None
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
 sheet.save(Path(os.environ['TEMP'],f'salve1-lot9-art-{k//8}.jpg'),quality=65)
out={'checked_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'records':[r for r,i in checked if i is not None],'deferred':deferred+[r for r,i in checked if i is None],'note':'External references, rights not established; no poster export. Later regional ports explicitly labelled. Previous covers preserved.'}
Path('docs/media/games-fixed-art-lot9.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('VERIFIED',len(valid),'SHEETS',(len(valid)+7)//8)
print([(r['id'],r['title'],r.get('width'),r.get('height')) for r,i in valid]);print('DEFERRED',[(x['id'],x.get('reason')) for x in out['deferred']])

