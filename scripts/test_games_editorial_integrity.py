from pathlib import Path
import json,subprocess,hashlib,collections
ROOT=Path(__file__).resolve().parents[1]
g=ROOT/'public/games'
d=json.loads((ROOT/'docs/media/games-editorial-expansion.json').read_bytes());base=d['base']
def old(p):return json.loads(subprocess.check_output(['git','show',base+':'+p],cwd=ROOT))
idx=json.loads((g/'catalog-index.json').read_bytes());assert idx['years']==list(range(1972,2027))
upgrades={r['id']:r for lot in (2,3,4,5,6,7,8,9,10,11) for r in json.loads((ROOT/f'docs/media/games-fixed-art-lot{lot}.json').read_bytes())['records']}
seen=set();added=set();changes=[];media=0;silence=0;allrows=[]
for y in idx['years']:
 name=f'public/games/catalog/{idx["version"]}/{y}.json';before={r['id']:r for r in old(name)}
 rows=json.loads((ROOT/name).read_bytes());now={r['id']:r for r in rows}
 assert len(now)==len(rows)==idx['counts'][str(y)]>=10
 assert not seen.intersection(now);seen.update(now)
 assert set(before)<=set(now)
 for q,r in before.items():
  if q in upgrades:
   u=upgrades[q];assert r['cover']==u['previous_cover']
   expected={k:v for k,v in r.items() if k!='cover'}
   if q=='Q23648408':
    assert expected['tier']=='rotation';expected['tier']='fixed';changes.append(q)
   assert expected=={k:v for k,v in now[q].items() if k!='cover'}
   assert all(now[q]['cover'][k]==u[k] for k in ('url','width','height','kind','source_page','edition','rights_status','share_allowed'))
  elif r!=now[q]:assert q=='Q23648408' and now[q]=={**r,'tier':'fixed'};changes.append(q)
 added.update(set(now)-set(before))
 assert sum(r['tier']=='fixed' for r in rows)<=5
 media+=sum(r['cover'] is not None for r in rows)
 silence+=sum(r.get('originalAudio',{}).get('status')=='silent' for r in rows)
 allrows.extend((y,r) for r in rows)
assert added=={r['id'] for r in d['added']} and changes==['Q23648408']
refs={r['id']:r for r in json.loads((ROOT/'docs/media/games-expansion-image-review.json').read_bytes())['records']}
assert set(refs)==added
for y,row in allrows:
 if row['id'] in refs:
  ref=refs[row['id']];assert ref['technical_status']=='verified' and ref['year']==y and ref['title']==row['title']
  assert all(row['cover'][k]==ref[k] for k in ('url','width','height','kind','source_page','edition','rights_status','share_allowed')) and row['cover']['share_allowed'] is False
assert len(seen)==2160 and len(added)==60 and media==2050 and silence==7
before=old('docs/media/pendencias-salve1.json');after=json.loads((ROOT/'docs/media/pendencias-salve1.json').read_bytes())
before=[{**r,'pendencias':[k for k in r['pendencias'] if not (r['categoria']=='Games' and r['id'] in upgrades and k=='imagem')]} for r in before]
before=[r for r in before if r['pendencias']]
assert after[:len(before)]==before and len(after)==len(before)+len(added)
assert {r['id'] for r in after[len(before):]}==added
assert all(r['categoria']=='Games' and r['pendencias']==['musica'] for r in after[len(before):])
assert subprocess.check_output(['git','show',base+':public/games/soundtrack.mjs'],cwd=ROOT)==(g/'soundtrack.mjs').read_bytes()
kof=[r for y,r in allrows if r['title'].startswith('The King of Fighters ') and r['title'].split(' ')[-1] in ["'94","'95","'96","'97","'98","'99",'2000','2001','2002','2003','XI','XII','XIII','XIV','XV']]
assert len(kof)==15
for q,y in [('Q372083',2002),('Q484877',2008),('Q390004',2001),('Q20990658',2016)]:assert any(a==y and r['id']==q for a,r in allrows)
for p in (g/'release.json',ROOT/'public/portal-release.json'):
 m=json.loads(p.read_bytes());root=p.parent
 for k,v in m['files'].items():
  if p.parent==g or k.startswith('games/'):
   assert hashlib.sha256((root/k).read_bytes()).hexdigest()==v,k
print('PASS: 55 years >=10, 2160 unique IDs, 60 additions, 2050 visual records, 7 documented silences, unchanged soundtrack, all 15 KOF, preserved pending rows and Games asset hashes.')

