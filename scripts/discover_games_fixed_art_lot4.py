import requests,bs4,concurrent.futures,json,os
from pathlib import Path
H={'User-Agent':'Mozilla/5.0 (compatible; Salve1Catalog/1.0; +https://github.com/Faysk/salve1)'}
pages={
'Q13427106':'https://www.nintendo.com/en-gb/Games/Wii-U-games/Mario-Kart-8-765384.html',
'Q27950674':'https://www.playstation.com/pt-pt/games/the-last-of-us-part-ii/',
'Q17154554':'https://www.playstation.com/en-us/games/bloodborne/',
'Q126199700':'https://www.playstation.com/en-us/games/astro-bot/',
'Q115641709':'https://www.playstation.com/en-us/games/death-stranding-2-on-the-beach/',
'Q20155528':'https://www.playstation.com/en-us/games/horizon-zero-dawn/',
'Q25340029':'https://www.playstation.com/en-us/games/marvels-spider-man/',
'Q49740':'https://www.minecraft.net/en-us/about-minecraft',
'Q108417001':'https://www.alanwake.com/',
'Q23648408':'https://www.rockstargames.com/VI/media/artwork-wallpapers',
'Q220767':'https://gamesdb.launchbox-app.com/games/images/725-age-of-empires'}
def run(it):
 q,u=it
 try:
  r=requests.get(u,headers=H,timeout=12);s=bs4.BeautifulSoup(r.content,'html.parser')
  return q,{'status':r.status_code,'page':r.url,'title':s.title.get_text(strip=True) if s.title else '', 'og':[(x.get('property'),x.get('content')) for x in s.select('meta[property^="og:"]')], 'images':[(x.get('alt'),x.get('src'),x.get('data-src')) for x in s.select('img') if any(t in (str(x.get('alt'))+' '+str(x.get('src'))).lower() for t in ('cover','key art','box','hero','packshot'))][:15]}
 except Exception as e:return q,{'error':type(e).__name__}
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:d=dict(ex.map(run,pages.items()))
Path(os.environ['TEMP'],'salve1-lot4-pages.json').write_text(json.dumps(d,ensure_ascii=True),encoding='utf-8')
for q,v in d.items():print(q,json.dumps(v,ensure_ascii=True)[:3500])

