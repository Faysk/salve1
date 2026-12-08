import json,pathlib,urllib.request,unicodedata,re,concurrent.futures,sys,difflib
from bs4 import BeautifulSoup
root=pathlib.Path(__file__).resolve().parents[1]
cat=json.loads((root/'public/catalog.json').read_text(encoding='utf-8'))
ev=json.loads((root/'public/evidence.json').read_text(encoding='utf-8'))
def norm(s):
    return re.sub(r'[^a-z0-9]','', ''.join(c for c in unicodedata.normalize('NFKD',s).casefold() if not unicodedata.combining(c)))
def candidates(y):
    out=[]
    try:
        req=urllib.request.Request(f'https://playback.fm/charts/brasil/{y}',headers={'User-Agent':'Mozilla/5.0 (Salve1 research)'})
        with urllib.request.urlopen(req,timeout=8) as r:soup=BeautifulSoup(r.read(),'html.parser')
        if not soup.select_one('h1') or str(y) not in soup.select_one('h1').get_text():raise ValueError('year mismatch')
        rows=[]
        for tr in soup.select('#myTable tr[itemprop=track]'):
            t=tr.select_one('.mobile-hide .song');a=tr.select_one('.artist');rank=tr.select_one('td')
            if t and a and rank:rows.append((t.get_text(strip=True),a.get_text(strip=True),rank.get_text(strip=True)))
        for t,a,id,*_ in cat[str(y)]:
            if id in ev[str(y)]['tracks']:continue
            for tt,aa,rank in rows:
                ts=difflib.SequenceMatcher(None,norm(t),norm(tt)).ratio()
                ars=difflib.SequenceMatcher(None,norm(a),norm(aa)).ratio()
                if norm(a) and norm(aa) and ts>=.85 and (ars>=.65 or norm(a) in norm(aa) or norm(aa) in norm(a)):
                    out.append([str(y),id,t,a,tt,aa,rank,round(ts,2),round(ars,2)])
        return out
    except Exception as e:
        print('ERROR',y,str(e)[:100],flush=True);return []
lo,hi=map(int,sys.argv[1:3])
allrows=[]
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
    for rows in pool.map(candidates,[y for y in range(lo,hi+1) if ev[str(y)]['matched']<10]):
        allrows.extend(rows)
print(json.dumps(allrows,ensure_ascii=True),flush=True)