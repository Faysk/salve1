import json,pathlib,urllib.request,urllib.parse,concurrent.futures,datetime,unicodedata,re,collections,sys,time
root=pathlib.Path(__file__).resolve().parents[1]
base=json.loads((root/'public/catalog.json').read_text(encoding='utf-8'))
pool=json.loads((root/'public/pool.json').read_text(encoding='utf-8'))
path=root/'docs/expanded-media-audit.json'
cache=json.loads(path.read_text(encoding='utf-8'))['videos'] if path.exists() else {}
def norm(s):return re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower())
groups=collections.defaultdict(list)
for y,rows in base.items():
    for r in rows+pool[y]:
        v=r[4].get('video',r[2]) if len(r)>4 and r[4] else r[2]
        if v:groups[v].append([y,*r[:3]])
conflicts={v:rows for v,rows in groups.items() if len({norm(r[1]) for r in rows})>1}
priority=list(dict.fromkeys([*conflicts,*[r[2] for y in pool for r in pool[y][:2]],*[rows[i][2] for i in range(max(map(len,pool.values()))) for rows in pool.values() if i<len(rows)]]))
def audit(v):
    try:
        req=urllib.request.Request('https://www.youtube.com/oembed?'+urllib.parse.urlencode({'url':'https://www.youtube.com/watch?v='+v,'format':'json'}),headers={'User-Agent':'Salve1 media metadata audit'})
        with urllib.request.urlopen(req,timeout=6) as r:d=json.load(r)
        return v,{'status':'metadata_ok','title':d.get('title',''),'channel':d.get('author_name','')}
    except Exception as e:return v,{'status':'unconfirmed','error':str(e)[:120]}
limit=int(sys.argv[1]) if len(sys.argv)>1 else 100
todo=[v for v in priority if v not in cache][:limit]
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
    for v,r in ex.map(audit,todo):cache[v]=r
report={'date':datetime.datetime.now(datetime.timezone.utc).isoformat(),'method':'Cumulative bounded public oEmbed metadata audit; priority shared-video conflicts, then two highest additional entries per year. No playback. Failed requests are unconfirmed, not proof of removal.','videos':cache}
path.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print('TOTAL',len(cache),'OK',sum(r['status']=='metadata_ok' for r in cache.values()),'CONFLICTS',len(conflicts),'ENTRIES',sum(map(len,conflicts.values())),flush=True)
for v,rows in (conflicts.items() if '--conflicts' in sys.argv else []):
    a=cache.get(v,{})
    print(json.dumps([v,a,[[y,t,ar] for y,t,ar,_ in rows]],ensure_ascii=True),flush=True)