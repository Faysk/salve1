from pathlib import Path
import json,hashlib,collections
P=Path('docs/media/games-expansion-image-review.json');r=json.loads(P.read_bytes())
g=Path('public/games');idx=json.loads((g/'catalog-index.json').read_bytes());cat=g/'catalog'/idx['version']
audit=Path('docs/media/games-editorial-expansion.json');a=json.loads(audit.read_bytes())
adds={x['id']:x for x in a['added']}
refs={x['id']:x for x in r['records'] if x['technical_status']=='verified'}
assert len(adds)==len(refs)==60 and set(adds)==set(refs)
for q in ('Q2074440','Q223341'):refs[q]['visual_review']='original_cover_inspected_in_image_search'
def write(p,obj):p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
changes=0;counts=collections.Counter()
for f in sorted(cat.glob('*.json')):
 rows=json.loads(f.read_bytes());changed=False
 for item in rows:
  q=item['id']
  if q not in refs:continue
  t=refs[q];assert t['title']==item['title'] and t['year']==int(f.stem) and item['cover'] is None
  assert t['url'].startswith('https://') and t['source_page'].startswith('https://') and t['share_allowed'] is False
  item['cover']={k:t[k] for k in ('url','width','height','kind','source_page','edition','rights_status','share_allowed')}
  item['cover']['reference']=item['reference']
  a['added'][next(i for i,x in enumerate(a['added']) if x['id']==q)]['media']='external_image_verified_music_pending'
  counts[t['kind']]+=1;changes+=1;changed=True
 if changed:f.write_text(json.dumps(rows,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8',newline='\n')
assert changes==60
pending=Path('docs/media/pendencias-salve1.json');p=json.loads(pending.read_bytes());removed=0
for x in p:
 if x['categoria']=='Games' and x['id'] in refs:
  assert x['pendencias']==['imagem','musica']
  x['pendencias']=['musica'];removed+=1
assert removed==60
write(pending,p);write(P,r)
a['notes'].append('All 60 added titles now have individually inspected external image references; rights not established; no image files hosted or included in posters. Music remains pending. Image sources and editions in games-expansion-image-review.json.')
write(audit,a)
p=g/'app.mjs';s=p.read_text(encoding='utf-8-sig')
needle="const c=r.cover;if(c?.kind==='album_art')"
replacement="""const c=r.cover;if(c?.rights_status==='not_established'){const li=make('li',r.title+' - '+(c.edition||'Refer\\u00eancia externa')+' - '),link=make('a','Fonte da imagem');link.href=c.source_page;link.target='_blank';link.rel='noopener noreferrer';li.append(link,document.createTextNode(' | Direitos de reutiliza\\u00e7\\u00e3o n\\u00e3o verificados.'));list.append(li);continue}if(c?.kind==='album_art')"""
assert needle in s;s=s.replace(needle,replacement,1)
needle="else if(r.cover.kind==='historical_image')b.append(make('span','Foto','media-kind'));"
replacement="""else if(r.cover.kind==='historical_image')b.append(make('span','Foto','media-kind'));else if(r.cover.kind==='historical_flyer')b.append(make('span','Cartaz','media-kind'));else if(r.cover.kind==='retail_cover'||(r.cover.kind==='retro_cover'&&r.cover.rights_status==='not_established'))b.append(make('span','Capa','media-kind'));else if(r.cover.rights_status==='not_established'&&['publisher_art','store_art'].includes(r.cover.kind))b.append(make('span','Arte','media-kind'));"""
assert needle in s;s=s.replace(needle,replacement,1)
s=s.replace("img.loading='lazy';img.referrerPolicy", "if(r.cover.edition)img.title=r.cover.edition;img.loading='lazy';img.referrerPolicy",1)
p.write_text(s,encoding='utf-8',newline='\n')
allrows=[x for f in cat.glob('*.json') for x in json.loads(f.read_bytes())];media=sum(x.get('cover') is not None for x in allrows)
assert len(allrows)==2160 and media==2001
rel=g/'release.json';manifest=json.loads(rel.read_bytes());manifest['reviewed_media']=media
manifest['ui_version']='editorial-images-v1';manifest['editorial_image_references']=changes
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for k in manifest['files']:
 if (g/k).is_file():manifest['files'][k]=sha(g/k)
write(rel,manifest)
p=Path('public/portal-release.json');portal=json.loads(p.read_bytes())
for k in portal['files']:
 if k.startswith('games/') and (g/k[6:]).is_file():portal['files'][k]=sha(g/k[6:])
write(p,portal)
t=Path('scripts/test_games_editorial_integrity.py');s=t.read_text(encoding='utf-8')
s=s.replace('media==1941','media==2001').replace("r['pendencias']==['imagem','musica']","r['pendencias']==['musica']").replace('1941 visual records','2001 visual records')
s=s.replace("assert added=={r['id'] for r in d['added']} and changes==['Q23648408']", "assert added=={r['id'] for r in d['added']} and changes==['Q23648408']\nrefs={r['id']:r for r in json.loads((ROOT/'docs/media/games-expansion-image-review.json').read_bytes())['records']}\nassert set(refs)==added\nfor y,row in allrows:\n if row['id'] in refs:\n  ref=refs[row['id']];assert ref['technical_status']=='verified' and ref['year']==y and ref['title']==row['title']\n  assert all(row['cover'][k]==ref[k] for k in ('url','width','height','kind','source_page','edition','rights_status','share_allowed')) and row['cover']['share_allowed'] is False")
t.write_text(s,encoding='utf-8',newline='\n')
print('INTEGRATED',changes,'TOTAL',media,'BY KIND',dict(counts))

