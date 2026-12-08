import json,pathlib,re,unicodedata
root=pathlib.Path(__file__).resolve().parents[1]
base=json.loads((root/'public/catalog.json').read_text(encoding='utf-8'))
raw=json.loads((root/'docs/expanded-candidates.json').read_text(encoding='utf-8'))
def norm(s):return re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower())
pool={}
for y,rows in base.items():
    ids={r[2] for r in rows};pairs={(norm(r[0]),norm(r[1])) for r in rows}
    extra=[]
    for t,a,id in raw.get(y,[]):
        pair=norm(t),norm(a)
        if id in ids or pair in pairs or not all(pair):continue
        if not re.fullmatch(r'[A-Za-z0-9_-]{11}',id):continue
        ids.add(id);pairs.add(pair);extra.append([t,a,id])
    pool[y]=extra
(root/'public/pool.json').write_text(json.dumps(pool,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
print('TOTAL',sum(map(len,pool.values())),'new;',sum(map(len,base.values()))+sum(map(len,pool.values())),'total;',min(len(base[y])+len(pool[y]) for y in raw),'minimum 1950-2025;',max(len(base[y])+len(pool[y]) for y in raw),'maximum')