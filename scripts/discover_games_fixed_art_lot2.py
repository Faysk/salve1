import requests,bs4,json,concurrent.futures,os,re
from pathlib import Path
H={'User-Agent':'Salve1Catalog/1.0 (https://github.com/Faysk/salve1)'}
systems={'Atari_-_2600':['Pitfall! (USA).png'],'Nintendo_-_Nintendo_Entertainment_System':['Duck Hunt (World).png','Super Mario Bros. (World).png','Metroid (USA).png','Castlevania (USA).png','Mega Man (USA).png','Final Fantasy (USA).png','Super Mario Bros. 3 (USA).png','Mega Man 2 (USA).png','Mega Man 3 (USA).png'],'Nintendo_-_Game_Boy':['Super Mario Land (World).png','Legend of Zelda, The - Link\'s Awakening (USA, Europe).png','Pokemon - Red Version (USA, Europe).png'],'Nintendo_-_Super_Nintendo_Entertainment_System':['Super Mario World (USA).png','F-Zero (USA).png','Legend of Zelda, The - A Link to the Past (USA).png','Super Mario Kart (USA).png','Donkey Kong Country (USA).png','Super Metroid (Japan, USA) (En,Ja).png','Mortal Kombat (USA).png'],'Nintendo_-_Nintendo_64':['Super Mario 64 (USA).png','Legend of Zelda, The - Ocarina of Time (USA).png'],'Sony_-_PlayStation':['Tekken (USA).png','Resident Evil (USA).png','Final Fantasy VII (USA).png','Castlevania - Symphony of the Night (USA).png','Metal Gear Solid (USA).png','Resident Evil 2 (USA).png','Silent Hill (USA).png','Tony Hawk\'s Pro Skater (USA).png'],'Sony_-_PlayStation_2':['Grand Theft Auto III (USA).png','Metal Gear Solid 2 - Sons of Liberty (USA).png','Silent Hill 2 (USA).png','Kingdom Hearts (USA).png','Need for Speed - Underground (USA).png','Grand Theft Auto - San Andreas (USA).png','Need for Speed - Underground 2 (USA).png','God of War (USA).png','Shadow of the Colossus (USA).png','Need for Speed - Most Wanted (USA).png','Guitar Hero (USA).png','Final Fantasy XII (USA).png']}
def norm(s):return re.sub(r'[^a-z0-9]','',s.lower().split(' (')[0])
def scan(it):
 repo,names=it
 r=requests.get('https://api.github.com/repos/libretro-thumbnails/'+repo+'/git/trees/master?recursive=1',headers=H,timeout=15);r.raise_for_status();d=r.json()
 paths=[a['path'][14:] for a in d['tree'] if a['path'].startswith('Named_Boxarts/') and a['path'].endswith('.png')]
 return repo,{n:[p for p in paths if norm(p)==norm(n) and not any(x in p.lower() for x in ('demo','beta','sample','prototype'))][:15] for n in names}
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:out=dict(ex.map(scan,systems.items()))
Path(os.environ['TEMP'],'salve1-fixed-art-paths.json').write_text(json.dumps(out,ensure_ascii=True),encoding='utf-8')
for repo,d in out.items():
 print(repo)
 for n,p in d.items():print(n,':',n if n in p else p[:5])
for u in ['https://flyers.arcade-museum.com/videogames/show/989','https://www.atarimuseum.de/arc_t10.htm']:
 try:
  r=requests.get(u,headers=H,timeout=10);b=bs4.BeautifulSoup(r.content,'html.parser');print(u,r.status_code,[(x.get('src'),x.get('alt')) for x in b.select('img')][:20])
 except Exception as e:print(type(e).__name__)

