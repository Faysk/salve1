import json,pathlib,urllib.request,urllib.parse,concurrent.futures,datetime
root=pathlib.Path(__file__).resolve().parents[1]
pool=json.loads((root/'public/pool.json').read_text(encoding='utf-8'))
sample=[(y,pool[y][i]) for y in map(str,range(1950,2021,10)) for i in (0,-1)]
def check(item):
    y,(title,artist,id)=item
    out={'year':int(y),'id':id,'title':title,'artist':artist}
    try:
        req=urllib.request.Request('https://www.youtube.com/oembed?'+urllib.parse.urlencode({'url':'https://www.youtube.com/watch?v='+id,'format':'json'}),headers={'User-Agent':'Mozilla/5.0'})
        with urllib.request.urlopen(req,timeout=8) as r:d=json.load(r)
        out.update(status='metadata_ok',video_title=d.get('title'),channel=d.get('author_name'))
    except Exception as e:out.update(status='unconfirmed',error=str(e)[:120])
    return out
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:results=list(ex.map(check,sample))
(root/'docs/expanded-media-sample.json').write_text(json.dumps({'date':datetime.datetime.now(datetime.timezone.utc).isoformat(),'method':'First and last new entry of the first year of each decade. oEmbed metadata only; not full audio validation.','results':results},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(results,ensure_ascii=True))
print('METADATA',sum(r['status']=='metadata_ok' for r in results),'of',len(results))