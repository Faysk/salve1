import json,pathlib,urllib.request,urllib.parse,concurrent.futures,datetime,unicodedata,re
root=pathlib.Path(__file__).resolve().parents[1]
cat=json.loads((root/'public/catalog.json').read_text(encoding='utf-8'))
def norm(s):
    return ' '.join(re.sub(r'[^a-z0-9 ]',' ',''.join(c for c in unicodedata.normalize('NFKD',s).casefold() if not unicodedata.combining(c))).split())
def audit(item):
    y,row=item; title,artist,vid,*_=row
    media=row[4] if len(row)>4 and isinstance(row[4],dict) else {}
    video=media.get('video',vid)
    out={'year':y,'id':vid,'video':video,'title':title,'artist':artist}
    if video is None:
        out.update(status='no_verified_recording',reason=media.get('note',''));return out
    url='https://www.youtube.com/oembed?'+urllib.parse.urlencode({'url':'https://www.youtube.com/watch?v='+video,'format':'json'})
    try:
        req=urllib.request.Request(url,headers={'User-Agent':'Salve1 media metadata audit'})
        with urllib.request.urlopen(req,timeout=8) as r: info=json.load(r)
        out.update(status='metadata_ok',video_title=info.get('title',''),channel=info.get('author_name',''))
        out['title_match']=norm(title) in norm(out['video_title'])
    except Exception as e: out.update(status='unconfirmed',error=str(e)[:100])
    return out
import sys
path=root/'docs/media-audit.json'
old=json.loads(path.read_text(encoding='utf-8'))['results'] if path.exists() else []
lo,hi=map(int,sys.argv[1:3]) if len(sys.argv)>2 else (1950,2026)
current={(y,row[2]):row for y,rows in cat.items() for row in rows}
def valid_cache(r):
    row=current.get((r['year'],r['id']))
    if not row: return False
    media=row[4] if len(row)>4 and isinstance(row[4],dict) else {}
    return r['status']=='metadata_ok' and r['title']==row[0] and r['artist']==row[1] and r.get('video',r['id'])==media.get('video',row[2])
known={(r['year'],r['id']):r for r in old if valid_cache(r)}
sample=[(y,row) for y,rows in cat.items() if lo<=int(y)<=hi for row in rows if (y,row[2]) not in known]
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool: checked=list(pool.map(audit,sample))
for r in checked: known[(r['year'],r['id'])]=r
valid={(y,row[2]) for y,rows in cat.items() for row in rows}
results=sorted((r for k,r in known.items() if k in valid),key=lambda r:(r['year'],r['id']))
report={'date':datetime.datetime.now(datetime.timezone.utc).isoformat(),'method':'Cumulative metadata audit of catalog; explicit year ranges, three workers, existing successful results reused. Public YouTube oEmbed metadata only; no playback, no view generation. Title substring is heuristic; not proof of correct recording or regional availability.','sample':len(results),'metadata_ok':sum(r['status']=='metadata_ok' for r in results),'title_match':sum(r.get('title_match',False) for r in results),'results':results}
(root/'docs/media-audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k!='results'},ensure_ascii=False))
