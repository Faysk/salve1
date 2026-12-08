import json,pathlib,sys
p=pathlib.Path(r'E:\Projects\salve1\public\catalog.json')
data=json.loads(p.read_text(encoding='utf-8'))
for patch in json.loads(sys.argv[1]):
    row=next(r for r in data[patch['year']] if r[2]==patch['id'])
    if 'title' in patch: row[0]=patch['title']
    if 'artist' in patch: row[1]=patch['artist']
    if 'video' in patch:
        while len(row)<5: row.append(None)
        row[4]={'video':patch['video'],'note':patch['note']}
p.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
print('Applied corrections; stable IDs preserved.')
