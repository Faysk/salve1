import argparse,json,pathlib,urllib.request,datetime,time
root=pathlib.Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser(description='Export public aggregated Salve1 rankings without individual identifiers.')
p.add_argument('--output',required=True,type=pathlib.Path)
args=p.parse_args()
base=json.loads((root/'public/catalog.json').read_text(encoding='utf-8'))
pool=json.loads((root/'public/pool.json').read_text(encoding='utf-8'))
overrides=json.loads((root/'public/media-overrides.json').read_text(encoding='utf-8'))
results=[]
for y,rows in base.items():
    req=urllib.request.Request('https://salve1.faysk.dev/api/ranking?year='+y,headers={'User-Agent':'Salve1 aggregate report'})
    with urllib.request.urlopen(req,timeout=10) as r:rank=json.load(r)
    assert rank['year']==int(y) and rank['total']==sum(rank['counts'].values())
    tracks=[]
    for i,(title,artist,id,*_) in enumerate(rows+pool[y]):
        patch=overrides.get(y,{}).get(id,{})
        title,artist=patch.get('title',title),patch.get('artist',artist)
        n=rank['counts'].get(id,0)
        if n:tracks.append({'id':id,'title':title,'artist':artist,'votes':n,'group':'complete' if not pool[y] else 'fixed' if i<5 else 'rotating'})
    results.append({'year':int(y),'total_votes':rank['total'],'catalog_size':len(rows)+len(pool[y]),'tracks':sorted(tracks,key=lambda r:-r['votes'])})
    time.sleep(.8)
report={'timestamp':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source':'Public ranking API; current opt-in votes only, not all local saves. Exposure counts unavailable, not a representative survey.','years':results}
args.output.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print('Saved aggregated snapshot for',len(results),'years')