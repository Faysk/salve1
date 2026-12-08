import json,pathlib,urllib.request,re,html,unicodedata,concurrent.futures,sys
root=pathlib.Path(__file__).resolve().parents[1]
base=json.loads((root/'public/catalog.json').read_text(encoding='utf-8'))
path=root/'docs/expanded-candidates.json'
out=json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
def norm(s):return re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower())
def clean(s):return ' '.join(html.unescape(re.sub(r'<[^>]+>','',s)).split())
def get(y):
    try:
        req=urllib.request.Request(f'https://maistocadas.mus.br/{y}/',headers={'User-Agent':'Mozilla/5.0'})
        with urllib.request.urlopen(req,timeout=8) as r:page=r.read().decode('utf-8','replace')
        if not re.search(r'<title>[^<]*'+str(y),page,re.I):raise ValueError('year mismatch')
        rows=[];ids=set();pairs=set()
        for vid,body in re.findall(r'<li\b[^>]*\bid=["\x27]([A-Za-z0-9_-]{11})["\x27][^>]*>(.*?)</li>',page,re.I|re.S):
            m=re.search(r'<span\b[^>]*class=["\x27]musicas["\x27][^>]*>(.*?)</span>',body,re.I|re.S)
            a=re.search(r'<span\b[^>]*class=["\x27]artista["\x27][^>]*>(.*?)</span>',body,re.I|re.S)
            if not m or not a:continue
            t,artist=clean(m.group(1)),clean(a.group(1));pair=(norm(t),norm(artist))
            if not all(pair) or vid in ids or pair in pairs:continue
            ids.add(vid);pairs.add(pair);rows.append([t,artist,vid])
        return str(y),rows[:100]
    except Exception as e:print(y,str(e),flush=True);return str(y),[]
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
    for y,rows in pool.map(get,range(int(sys.argv[1]),int(sys.argv[2])+1)):
        print(y,len(rows),flush=True)
        if len(rows)>=10:out[y]=rows
path.write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
print('TOTAL',len(out),sum(map(len,out.values())),flush=True)