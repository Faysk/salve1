import json,pathlib,urllib.request,unicodedata,re,concurrent.futures,sys
from bs4 import BeautifulSoup
root=pathlib.Path(__file__).resolve().parents[1]
cat=json.loads((root/'public/pool.json').read_text(encoding='utf-8'))
patch=json.loads((root/'public/media-overrides.json').read_text(encoding='utf-8'))
path=root/'docs/expanded-chart-audit.json'
report=json.loads(path.read_text(encoding='utf-8')) if path.exists() else {'method':'Exact title and artist after accent, punctuation and whitespace normalization; comparison of annual lists, not independent proof. Shared upstream sources possible.','years':{}}
def norm(s):return re.sub(r'[^a-z0-9]','', ''.join(c for c in unicodedata.normalize('NFKD',s).casefold() if not unicodedata.combining(c)))
def audit(y):
    url=f'https://playback.fm/charts/brasil/{y}'
    out={'source':url,'status':'unconfirmed','matches':[],'unmatched':[]}
    try:
        req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 (Salve1 research)'})
        with urllib.request.urlopen(req,timeout=8) as r:soup=BeautifulSoup(r.read(),'html.parser')
        h=soup.select_one('h1')
        if not h or not re.search(r'\b'+str(y)+r'\b',h.get_text()):raise ValueError('year mismatch')
        rows={}
        for tr in soup.select('#myTable tr[itemprop=track]'):
            t=tr.select_one('.mobile-hide .song');a=tr.select_one('.artist');rank=tr.select_one('td')
            if t and a and rank:
                pair=norm(t.get_text(strip=True)),norm(a.get_text(strip=True))
                if all(pair):rows[pair]=rank.get_text(strip=True)
        if len(rows)<10:raise ValueError('too few entries')
        out['status']='ok';out['entries']=len(rows)
        for t,a,id in cat[str(y)]:
            p=patch.get(str(y),{}).get(id,{})
            key=norm(p.get('title',t)),norm(p.get('artist',a))
            if key in rows:out['matches'].append({'id':id,'rank':rows[key]})
            else:out['unmatched'].append(id)
    except Exception as e:out['error']=str(e)[:120]
    return str(y),out
lo,hi=map(int,sys.argv[1:3])
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
    for y,r in ex.map(audit,range(lo,hi+1)):
        report['years'][y]=r
        print(y,r['status'],len(r['matches']),flush=True)
path.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
ys=[r for r in report['years'].values() if r['status']=='ok']
print('TOTAL',len(ys),'years',sum(len(r['matches']) for r in ys),'matches',sum(len(r['matches'])+len(r['unmatched']) for r in ys),'compared',flush=True)