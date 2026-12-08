import json, pathlib, re, unicodedata, concurrent.futures, urllib.request, collections
from bs4 import BeautifulSoup
root=pathlib.Path(__file__).resolve().parents[1]
cat=json.loads((root/'public/catalog.json').read_text(encoding='utf-8'))
indexes=['https://www.somdoradio.com/p/bau-1970-1998.html','https://www.somdoradio.com/p/paradas-1999-2010.html']
def read(url):
    req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 (Salve1 research)'})
    with urllib.request.urlopen(req,timeout=10) as r:
        return BeautifulSoup(r.read(),'html.parser')
def norm(s):
    s=unicodedata.normalize('NFKD',s).casefold()
    return ' '.join(re.sub(r'[^a-z0-9 ]',' ',''.join(c for c in s if not unicodedata.combining(c))).split())
urls=collections.defaultdict(list)
for u in indexes:
    body=read(u).select_one('#page-content .entry-text')
    if not body: continue
    for a in body.select('a[href]'):
        y=a.get_text(strip=True)
        href=a['href']
        if re.fullmatch(r'19[789]\d|20[012]\d',y) and 1970<=int(y)<=2025 and re.fullmatch(r'https://www\.somdoradio\.com/\d{4}/\d{2}/[^/]+\.html',href) and href not in urls[y]:
            urls[y].append(href)
def audit(y):
    docs=[]; errors=[]; sources=urls[y]
    for url in sources:
        try:
            body=read(url).select_one('#post-body')
            if not body: raise ValueError('missing body')
            docs.append(' '+norm(body.get_text(' ',strip=True))+' ')
        except Exception as e: errors.append(type(e).__name__)
    matches=[]; missing=[]
    for title,artist,vid,*_ in cat[y]:
        nt=norm(title); na=norm(artist)
        found=False
        for d in docs:
            for m in re.finditer(r'(?<!\w)'+re.escape(nt)+r'(?!\w)',d):
                segment=d[max(0,m.start()-110):m.end()+110]
                if re.search(r'(?<!\w)'+re.escape(na)+r'(?!\w)',segment):
                    found=True;break
            if found: break
        (matches if found else missing).append(vid)
    return y,dict(sources=sources,read=len(docs),errors=errors,matched=matches,unconfirmed=missing)
report={}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
    for y,r in pool.map(audit,sorted(urls)):
        report[y]=r
        print(y,r['read'],len(r['matched']),flush=True)
(root/'docs').mkdir(exist_ok=True)
(root/'docs/historical-audit.json').write_text(json.dumps({'method':'Exact normalized title and artist within 110 characters on annual secondary archive pages. Heuristic: unconfirmed is not disproven. No catalog substitutions. Radio and streaming differ.', 'years':report},ensure_ascii=False,indent=2),encoding='utf-8')
print('TOTAL',len(report),'years; pages',sum(r['read'] for r in report.values()),'matches',sum(len(r['matched']) for r in report.values()),'tracks compared',sum(len(r['matched'])+len(r['unconfirmed']) for r in report.values()),flush=True)
