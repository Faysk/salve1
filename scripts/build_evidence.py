import json,pathlib
root=pathlib.Path(__file__).resolve().parents[1]
cat=json.loads((root/'public/catalog.json').read_text(encoding='utf-8'))
pb=json.loads((root/'docs/playback-audit.json').read_text(encoding='utf-8'))['years']
sd=json.loads((root/'docs/historical-audit.json').read_text(encoding='utf-8'))['years']
extra=json.loads((root/'docs/recent-year-audit.json').read_text(encoding='utf-8'))['years']
review=json.loads((root/'docs/chart-reviewed.json').read_text(encoding='utf-8'))
result={};total=0
for y,rows in cat.items():
    p=pb.get(y,{});s=sd.get(y,{});x=extra.get(y,{})
    ids={r[2] for r in rows}
    reviewed={r[0] for r in review.get(y,[])}
    assert reviewed<=ids,(y,reviewed-ids)
    pids=({r['id'] for r in p.get('matches',[])}|reviewed)&ids
    sids=set(s.get('matched',[]))&ids
    xids=set(x.get('ids',[]))
    assert xids<=ids,(y,xids-ids)
    entry={'matched':len(pids|sids|xids),'sources':[],'tracks':{}}
    if p.get('status')=='ok' or reviewed:
        source={'name':'Playback.fm','url':f'https://playback.fm/charts/brasil/{y}','matches':len(pids)}
        if reviewed:source['note']=f'{len(reviewed)} faixa(s) recuperada(s) por revisão manual de grafia, crédito ou nova consulta. Correspondência não significa posição idêntica.'
        entry['sources'].append(source)
    if s.get('read',0): entry['sources'].append({'name':'Som do Rádio','url':s['sources'][0],'matches':len(sids),'pages':s['read']})
    if x: entry['sources'].append({'name':x['name'],'url':x['url'],'matches':len(xids),'note':x['note']})
    for row in rows:
        id=row[2];found=[]
        if id in pids: found.append('Playback.fm')
        if id in sids: found.append('Som do Rádio')
        if id in xids: found.append(x['name'])
        if found: entry['tracks'][id]=found
    total+=entry['matched']
    result[y]=entry
(root/'public/evidence.json').write_text(json.dumps(result,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
print('TOTAL',total,'tracks matched in at least one additional publication;',sum(bool(r['sources']) for r in result.values()),'years with comparison')