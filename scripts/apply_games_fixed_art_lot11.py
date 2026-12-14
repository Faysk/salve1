from pathlib import Path
import json,hashlib,collections,subprocess
root=Path('.');g=root/'public/games';cat=g/'catalog/v22-review'
p=Path('docs/media/games-fixed-art-lot11.json');audit=json.loads(p.read_bytes())
records={r['id']:r for r in audit['records']}
assert len(records)==9 and all(r['technical_status']=='verified' for r in records.values())
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
prior=collections.Counter();changed=set()
for f in cat.glob('*.json'):
 rows=json.loads(f.read_bytes());dirty=False
 for r in rows:
  if r['id'] not in records:continue
  t=records[r['id']]
  assert (r['title'],int(f.stem),r.get('cover'))==(t['title'],t['year'],t['previous_cover'])
  assert r.get('cover') is None and t['share_allowed'] is False
  prior[(r.get('cover') or {}).get('kind') or 'missing']+=1
  t['visual_review']='source_metadata_and_browser_verified'
  r['cover']={k:t[k] for k in ('url','width','height','kind','source_page','edition','rights_status','share_allowed')}
  r['cover']['reference']=r['reference']
  changed.add(r['id']);dirty=True
 if dirty:f.write_text(json.dumps(rows,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8',newline='\n')
assert changed==set(records)
pending=Path('docs/media/pendencias-salve1.json');d=json.loads(pending.read_bytes());before=len(d)
for r in d:
 if r['categoria']=='Games' and r['id'] in records and 'imagem' in r['pendencias']:
  assert records[r['id']]['previous_cover'] is None
  r['pendencias'].remove('imagem')
d=[r for r in d if r['pendencias']];write(pending,d)
allrows=[r for f in cat.glob('*.json') for r in json.loads(f.read_bytes())];counts=collections.Counter((r.get('cover') or {}).get('kind') or 'missing' for r in allrows)
audit['summary']={'replaced':dict(prior),'visual_kind_counts':dict(counts),'remaining_weak':sum(counts[k] for k in ('missing','logo','platform','album_art')),'music_unchanged':True,'empty_pending_rows_removed':before-len(d)}
write(p,audit)
m=g/'release.json';manifest=json.loads(m.read_bytes());manifest['reviewed_media']=len(allrows)-counts['missing'];manifest['fixed_visual_upgrades']=101;manifest['rotation_visual_upgrades']=44
for k in manifest['files']:manifest['files'][k]=sha(g/k)
write(m,manifest)
p=Path('public/portal-release.json');portal=json.loads(p.read_bytes())
for k in portal['files']:
 if k.startswith('games/') and (g/k[6:]).is_file():portal['files'][k]=sha(g/k[6:])
write(p,portal)
print('APPLIED',len(changed),'PREVIOUS',dict(prior),'COUNTS',dict(counts),'remaining',audit['summary']['remaining_weak'])
# Verify incremental scope against the last actually published Games commit.
base='8610bf5'
def old(p):return json.loads(subprocess.check_output(['git','show',base+':'+p.as_posix()]))
for f in cat.glob('*.json'):
 a=old(f);b=json.loads(f.read_bytes())
 assert len(a)==len(b)
 for x,y in zip(a,b):
  if x['id'] in records:
   assert {k:v for k,v in x.items() if k!='cover'}=={k:v for k,v in y.items() if k!='cover'}
   assert x['cover']==records[x['id']]['previous_cover']
  else:assert x==y
assert (g/'soundtrack.mjs').read_bytes()==subprocess.check_output(['git','show',base+':public/games/soundtrack.mjs'])
oldp=old(pending)
expected=[]
for x in oldp:
 if x['categoria']=='Games' and x['id'] in records:x['pendencias']=[k for k in x['pendencias'] if k!='imagem']
 if x['pendencias']:expected.append(x)
assert d==expected
print('PASS incremental preservation of all other catalog rows, IDs, music and pending entries')

