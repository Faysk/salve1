import json,pathlib
root=pathlib.Path(__file__).resolve().parents[1]
cat=json.loads((root/'public/catalog.json').read_text(encoding='utf-8'))
pb=json.loads((root/'docs/playback-audit.json').read_text(encoding='utf-8'))['years']
sd=json.loads((root/'docs/historical-audit.json').read_text(encoding='utf-8'))['years']
result={};total=0
for y,rows in cat.items():
    p=pb.get(y,{});s=sd.get(y,{})
    ids={r[2] for r in rows}
    pids={r['id'] for r in p.get('matches',[])}&ids
    sids=set(s.get('matched',[]))&ids
    entry={'matched':len(pids|sids),'sources':[],'tracks':{}}
    if p.get('status')=='ok': entry['sources'].append({'name':'Playback.fm','url':p['source'],'matches':len(pids)})
    if s.get('read',0): entry['sources'].append({'name':'Som do Rádio','url':s['sources'][0],'matches':len(sids),'pages':s['read']})
    for id in ids:
        found=[]
        if id in pids: found.append('Playback.fm')
        if id in sids: found.append('Som do Rádio')
        if found: entry['tracks'][id]=found
    total+=entry['matched']
    result[y]=entry
(root/'public/evidence.json').write_text(json.dumps(result,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
print('TOTAL',total,'tracks matched in at least one additional list;',sum(bool(r['sources']) for r in result.values()),'years with comparison')
