import requests,json,concurrent.futures,os
from pathlib import Path
H={'User-Agent':'Salve1Catalog/1.0 (https://github.com/Faysk/salve1)'}
repos={'Microsoft_-_Xbox':['Halo','Halo 2'],'Nintendo_-_GameCube':['Metroid Prime','Twilight Princess'],'Nintendo_-_Wii':['Super Mario Galaxy'],'Sony_-_PlayStation_3':['Grand Theft Auto IV','Metal Gear Solid 4','Red Dead Redemption','The Last of Us','Assassin','BioShock'],'Nintendo_-_Nintendo_Entertainment_System':['Fire Emblem'],'Atari_-_2600':['Pitfall'],'Sega_-_Mega_Drive_-_Genesis':['Dune','Another World','Out of This World'],'Sony_-_PlayStation':['Rayman','Myst']}
def scan(it):
 repo,terms=it
 r=requests.get('https://api.github.com/repos/libretro-thumbnails/'+repo+'/git/trees/master?recursive=1',headers=H,timeout=12)
 if r.status_code!=200:return repo,{'error':r.status_code}
 d=r.json();return repo,{'paths':[a['path'][14:] for a in d.get('tree',[]) if a['path'].startswith('Named_Boxarts/') and any(t.casefold() in a['path'].casefold() for t in terms)]}
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:out=dict(ex.map(scan,repos.items()))
Path(os.environ['TEMP'],'salve1-lot3-paths.json').write_text(json.dumps(out,ensure_ascii=True),encoding='utf-8')
for repo,d in out.items():print(repo,json.dumps(d,ensure_ascii=True)[:6500])

