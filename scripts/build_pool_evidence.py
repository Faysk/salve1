import json,pathlib
root=pathlib.Path(__file__).resolve().parents[1]
a=json.loads((root/'docs/expanded-chart-audit.json').read_text(encoding='utf-8'))['years']
pool=json.loads((root/'public/pool.json').read_text(encoding='utf-8'))
out={}
for y,rows in pool.items():
    r=a.get(y,{})
    ids={t[2] for t in rows}
    matched={x['id']:x['rank'] for x in r.get('matches',[])}
    assert set(matched)<=ids
    out[y]={'status':r.get('status','not_reviewed'),'matches':matched,'compared':len(r.get('matches',[]))+len(r.get('unmatched',[]))}
(root/'public/pool-evidence.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
print('TOTAL',sum(len(r['matches']) for r in out.values()),'matches',sum(r['compared'] for r in out.values()),'compared')