"""Integrate the final ten years with four choices from the exact published baseline."""
import collections,hashlib,json,shutil,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
b=Path(sys.argv[1]);s=Path(sys.argv[2])
def load(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def dump(p,v): p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def jsload(p,prefix): return json.loads(p.read_text(encoding='utf-8').split(prefix,1)[1].strip().rstrip(';'))
def jswrite(p,prefix,v): p.write_text(prefix+json.dumps(v,ensure_ascii=False,indent=2)+';\n',encoding='utf-8',newline='\n')
manifest=load(b/'public/portal-release.json')
assert manifest['version']=='home-39-anime-modern-384'
for n,h in manifest['files'].items(): assert sha(b/'public'/n)==h,n
rows=load(root/'docs/media/anime-balanced-416-audit.json')['items']
assert len(rows)==len({r['id'] for r in rows})==32
assert all(r['status']=='decoded' and r['visualReview']=='contact_sheet_inspected' and r['width']>=120 and r['height']>=120 for r in rows)
assert not s.exists()
s.mkdir()
shutil.copytree(b/'public',s/'public')
for n in ('worker.js','wrangler.json','champion-ranking.mjs','games-ranking.mjs','games-analytics.mjs'): shutil.copyfile(b/n,s/n)
p=s/'public'; cp='window.SALVE_ANIME_CATALOG = '; mp='// Cover crosswalk: https://github.com/manami-project/anime-offline-database\n// Music credits and playback links are provided per title.\nexport const editionMedia = '
cat=jsload(p/'animes/catalog.js',cp);media=jsload(p/'animes/edition-media.mjs','export const editionMedia = ');battle=load(p/'battle/anime-catalog.json')
old=cat['items'][:];oldmedia=media.copy();oldbattle={k:v[:] for k,v in battle.items()};assert len(old)==384
counts=collections.Counter(r['year'] for r in old);assert all(r['year'] in counts for r in rows)
for r in rows:
 i=r['id'];q=r['qid'];assert i not in media and i not in {x['id'] for x in old}
 cat['items'].append(dict(id=i,storageId=q,year=r['year'],title=r['title'],format=r['format'],source=r['source'],anchor=False,approved=True,score=1,scoreStatus='unranked_editorial_expansion',media=None))
 battle[str(r['year'])].append([q,r['title'],{'TV':'Série de TV','film':'Filme','OVA':'OVA','ONA':'S├®rie online'}[r['format']]])
 media[i]=dict(cover=r['cover'],catalog=r['catalog'],coverSource=r['catalog'],coverCredit='Capa de catálogo · MyAnimeList',coverStatus='external_reference_provisional',coverRights='External catalogue reference; image permission not independently established',song=r['song'])
assert len(cat['items'])==len({r['id'] for r in cat['items']})==416
assert cat['items'][:384]==old and all(media[k]==v for k,v in oldmedia.items())
assert all(battle[k][:len(v)]==v for k,v in oldbattle.items())
assert all(r['id'] in media and media[r['id']]['cover'] for r in cat['items'])
counts=collections.Counter(r['year'] for r in cat['items']);assert len(counts)==64 and min(counts.values())>=5
jswrite(p/'animes/catalog.js',cp,cat);jswrite(p/'animes/edition-media.mjs',mp,media);dump(p/'battle/anime-catalog.json',battle)
for n,prev,new in [('animes/app.js','./edition-media.mjs?v=12','./edition-media.mjs?v=13'),('index.html','/animes/catalog.js?v=16','/animes/catalog.js?v=17'),('animes/index.html','/animes/catalog.js?v=16','/animes/catalog.js?v=17'),('animes/index.html','/animes/app.js?v=media384-v1','/animes/app.js?v=media416-v1')]:
 f=p/n;t=f.read_text(encoding='utf-8');assert t.count(prev)==1,n;f.write_text(t.replace(prev,new),encoding='utf-8',newline='\n')
changed=['index.html','animes/index.html','animes/app.js','animes/catalog.js','animes/edition-media.mjs','battle/anime-catalog.json']
for n in changed:manifest['files'][n]=sha(p/n)
manifest['version']='home-40-anime-balanced-416';dump(p/'portal-release.json',manifest)
for n,h in manifest['files'].items():assert sha(p/n)==h,n
before={x.relative_to(b/'public').as_posix():sha(x) for x in (b/'public').rglob('*') if x.is_file()}
after={x.relative_to(p).as_posix():sha(x) for x in p.rglob('*') if x.is_file()}
assert set(before)==set(after)
assert {n for n in before if before[n]!=after[n]}==set(changed+['portal-release.json'])
dump(root/'docs/media/anime-balanced-416-integration.json',dict(base='home-39-anime-modern-384',candidateRelease=manifest['version'],count=416,added=32,years=64,minimum=min(counts.values()),items=rows,changed=changed+['portal-release.json']))
print('PASS: 416 distinct anime, 64 years with at least five; prior 384 and all unrelated files preserved',flush=True)
