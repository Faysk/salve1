import json,pathlib,unicodedata,re,urllib.request,urllib.parse,datetime
root=pathlib.Path(__file__).resolve().parents[1]
base=json.loads((root/'public/catalog.json').read_text(encoding='utf-8'))
pool=json.loads((root/'public/pool.json').read_text(encoding='utf-8'))
patch=json.loads((root/'public/media-overrides.json').read_text(encoding='utf-8'))
path=root/'docs/expanded-media-audit.json'
report=json.loads(path.read_text(encoding='utf-8'))
audit=report['videos']
for v in ['Xr0fEbOSAd0','USSEVeIHwYw','eGgMUZybUdY','5dqvZ86VJlI','uW1UIDYmYyI','s61-e29Vr6Q','fbPb9_KkI9I','Vh2I2HabjEM']:
    if v in audit and audit[v]['status']=='metadata_ok':continue
    try:
        req=urllib.request.Request('https://www.youtube.com/oembed?'+urllib.parse.urlencode({'url':'https://www.youtube.com/watch?v='+v,'format':'json'}),headers={'User-Agent':'Salve1 media metadata audit'})
        with urllib.request.urlopen(req,timeout=6) as r:d=json.load(r)
        audit[v]={'status':'metadata_ok','title':d.get('title',''),'channel':d.get('author_name','')}
    except Exception as e:audit[v]={'status':'unconfirmed','error':str(e)[:120]}
report['date']=datetime.datetime.now(datetime.timezone.utc).isoformat()
path.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
def norm(s):return re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower())
out={}
for y,rows in pool.items():
    result={}
    for t,a,id in rows:
        p=patch.get(y,{}).get(id,{})
        v=p.get('video',id);t=p.get('title',t)
        if v is None:result[id]='no_recording';continue
        info=audit.get(v)
        if not info:continue
        if info['status']!='metadata_ok':result[id]='unconfirmed'
        elif norm(t) and norm(t) in norm(info.get('title','')):result[id]='title_match'
        else:result[id]='review'
    out[y]=result
(root/'public/pool-media-status.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
from collections import Counter
print('IDS',len(audit),'METADATA',sum(v['status']=='metadata_ok' for v in audit.values()),'ENTRIES',dict(Counter(s for rows in out.values() for s in rows.values())))