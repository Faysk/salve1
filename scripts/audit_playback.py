import json,pathlib,urllib.request,unicodedata,re,concurrent.futures,sys
from bs4 import BeautifulSoup
root=pathlib.Path(__file__).resolve().parents[1]
cat=json.loads((root/'public/catalog.json').read_text(encoding='utf-8'))
path=root/'docs/playback-audit.json'
report=json.loads(path.read_text(encoding='utf-8')) if path.exists() else {'method':'Exact title and artist after accent, punctuation and whitespace normalization; comparison of published annual lists, not independent verification. Shared upstream sources possible.','years':{}}
def norm(s):
    return re.sub(r'[^a-z0-9]','', ''.join(c for c in unicodedata.normalize('NFKD',s).casefold() if not unicodedata.combining(c)))
def audit(y):
    url=f'https://playback.fm/charts/brasil/{y}'
    out={'source':url,'status':'unconfirmed','matches':[],'unmatched':[]}
    try:
        req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 (Salve1 research)'})
        with urllib.request.urlopen(req,timeout=10) as r: soup=BeautifulSoup(r.read(),'html.parser')
        if not soup.select_one('h1') or str(y) not in soup.select_one('h1').get_text(): raise ValueError('year mismatch')
        rows=[]
        for tr in soup.select('#myTable tr[itemprop=track]'):
            title=tr.select_one('.mobile-hide .song')
            artist=tr.select_one('.artist')
            rank=tr.select_one('td')
            if title and artist and rank: rows.append((norm(title.get_text(strip=True)),norm(artist.get_text(strip=True)),rank.get_text(strip=True)))
        if len(rows)<10: raise ValueError('too few entries')
        out['status']='ok';out['entries']=len(rows)
        for t,a,id,*_ in cat[str(y)]:
            found=next((r for r in rows if r[:2]==(norm(t),norm(a))),None)
            if found: out['matches'].append({'id':id,'rank':found[2]})
            else: out['unmatched'].append(id)
    except Exception as e: out['error']=str(e)[:120]
    return str(y),out
lo,hi=map(int,sys.argv[1:3])
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
    for y,r in pool.map(audit,range(lo,hi+1)):
        report['years'][y]=r
        print(y,r['status'],len(r['matches']),flush=True)
path.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
ys=[r for r in report['years'].values() if r['status']=='ok']
print('TOTAL',len(ys),'years',sum(len(r['matches']) for r in ys),'matches',sum(len(r['matches'])+len(r['unmatched']) for r in ys),'compared',flush=True)
