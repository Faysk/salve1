import urllib.request,re,html,json,concurrent.futures,pathlib,sys
root=pathlib.Path(r'E:\Projects\salve1\public\catalog.json')
def clean(s):
    return ' '.join(html.unescape(re.sub(r'<[^>]+>','',s)).split())
def year(y):
    try:
        req=urllib.request.Request(f'https://maistocadas.mus.br/{y}/',headers={'User-Agent':'Mozilla/5.0'})
        with urllib.request.urlopen(req,timeout=8) as res: page=res.read().decode('utf-8','replace')
        if not re.search(r'<title>[^<]*'+str(y),page,re.I): return y,[]
        rows=[]
        for vid,body in re.findall(r'<li\b[^>]*\bid=["\x27]([A-Za-z0-9_-]{11})["\x27][^>]*>(.*?)</li>',page,re.I|re.S):
            m=re.search(r'<span\b[^>]*class=["\x27]musicas["\x27][^>]*>(.*?)</span>',body,re.I|re.S)
            a=re.search(r'<span\b[^>]*class=["\x27]artista["\x27][^>]*>(.*?)</span>',body,re.I|re.S)
            if m and a:
                title,artist=clean(m.group(1)),clean(a.group(1))
                if title and artist and not any(r[:2]==[title,artist] for r in rows): rows.append([title,artist,vid])
            if len(rows)>=10: break
        return y,rows
    except Exception as e: print(y,str(e),flush=True);return y,[]
results=json.loads(root.read_text(encoding='utf-8')) if root.exists() else {}
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
    for y,rows in pool.map(year,range(int(sys.argv[1]),int(sys.argv[2])+1)):
        print(y,len(rows),flush=True)
        if len(rows)>=len(results.get(str(y),[])): results[str(y)]=rows
root.write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
print('TOTAL',len(results),sum(map(len,results.values())))