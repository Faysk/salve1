import json,pathlib,urllib.request,concurrent.futures,sys,datetime
root=pathlib.Path(__file__).resolve().parents[1]
cat=json.loads((root/'public/catalog.json').read_text(encoding='utf-8'))
path=root/'docs/thumbnail-audit.json'
old=json.loads(path.read_text(encoding='utf-8')) if path.exists() else {'results':{}}
def check(item):
    y,r=item
    v=r[4].get('video',r[2]) if len(r)>4 and isinstance(r[4],dict) else r[2]
    result={'year':y,'id':r[2],'video':v}
    if not v:result['status']='no_video';return result
    try:
        req=urllib.request.Request('https://i.ytimg.com/vi/'+v+'/hqdefault.jpg',method='HEAD',headers={'User-Agent':'Salve1 thumbnail availability check'})
        with urllib.request.urlopen(req,timeout=6) as response:
            result.update(status='http_ok' if response.headers.get_content_type().startswith('image/') else 'unexpected_type',http=response.status,content_type=response.headers.get_content_type())
    except Exception as e:result.update(status='unconfirmed',error=str(e)[:100])
    return result
lo,hi=map(int,sys.argv[1:3])
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
    for r in pool.map(check,[(y,r) for y,rows in cat.items() if lo<=int(y)<=hi for r in rows]):
        old['results'][r['year']+':'+r['id']]=r
old['method']='HEAD of public thumbnail URL; confirms response type, not image content or rights. No playback or image storage.'
old['date']=datetime.datetime.now(datetime.timezone.utc).isoformat()
path.write_text(json.dumps(old,ensure_ascii=False,indent=2),encoding='utf-8')
from collections import Counter
print(len(old['results']),dict(Counter(r['status'] for r in old['results'].values())),flush=True)
