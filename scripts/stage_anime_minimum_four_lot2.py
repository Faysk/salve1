"""Build the second image-first expansion from an exact combined release."""
import argparse,collections,hashlib,io,json,shutil
from pathlib import Path
import requests
from PIL import Image
a=argparse.ArgumentParser();a.add_argument('--baseline',required=True,type=Path);a.add_argument('--stage',required=True,type=Path);v=a.parse_args()
root=Path(__file__).resolve().parents[1];b=v.baseline;s=v.stage
assert not s.exists()
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def dump(p,obj):p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def jsload(p,prefix):return json.loads(p.read_text(encoding='utf-8').split(prefix,1)[1].strip().rstrip(';'))
def jswrite(p,prefix,obj):p.write_text(prefix+json.dumps(obj,ensure_ascii=False,indent=2)+';\n',encoding='utf-8',newline='\n')
manifest=load(b/'public/portal-release.json')
assert manifest['version']=='home-32-anime-minimum-four-lot1'
for n,h in manifest['files'].items():assert sha(b/'public'/n)==h,n
docs=root/'docs/media';audit=load(docs/'anime-minimum-four-lot2-audit.json');rows=audit['items']
assert len(rows)==len({r['id'] for r in rows})==19
assert all(r['status']=='decoded' and r['matchedYear']==r['year'] for r in rows)
music={
'Q129416172':('Kick no Oni','Tadashi Sawamura / Mizuumi Children\'s Choir','https://mediaarts-db.artmuseums.go.jp/id/C7417','ja',None,None),
'Q428130':('SONIC DRIVE','Hironobu Kageyama & Hideaki Takatori','https://www.tms-e.co.jp/alltitles/2000s/603101.html','ja',None,None),
'Q101230845':('BOY','King Gnu','https://kinggnu.jp/news/2021/08/boy-osama/','ja',None,None),
'Q108230373':('Seishun Complex','Kessoku Band','https://www.aniplex.co.jp/lineup/bocchi/news/detail/?id=61685','ja',None,None),
'Q136121463':('Honto','sumika','https://dora-world.com/contents/4083','ja','5DfWkp7uQMs','sumika official')}
s.mkdir();shutil.copytree(b/'public',s/'public')
for n in ('worker.js','wrangler.json','champion-ranking.mjs','games-ranking.mjs','games-analytics.mjs'):shutil.copyfile(b/n,s/n)
p=s/'public';prefix='window.SALVE_ANIME_CATALOG = ';mp='// Cover crosswalk: https://github.com/manami-project/anime-offline-database\n// Music credits and playback links are provided per title.\nexport const editionMedia = '
cat=jsload(p/'animes/catalog.js',prefix);media=jsload(p/'animes/edition-media.mjs','export const editionMedia = ');battle=load(p/'battle/anime-catalog.json')
old=cat['items'][:];oldmedia=media.copy();oldbattle={k:v[:] for k,v in battle.items()};assert len(old)==255
local=[];report=[]
for r in rows:
 i=r['id'];q=r['qid'];assert i not in media and i not in {x['id'] for x in old}
 cat['items'].append(dict(id=i,storageId=q,year=r['year'],title=r['title'],format=r['format'],source=r['source'],anchor=False,approved=True,score=1,scoreStatus='unranked_editorial_expansion',media=None))
 if r.get('subtype')=='short':cat['items'][-1]['subtype']='short'
 battle[str(r['year'])].append([q,r['title'],'Curta-metragem' if r.get('subtype')=='short' else ('Filme' if r['format']=='film' else 'Série de TV')])
 entry=dict(cover=r['cover'],catalog=r['catalog'],coverSource=r['catalog'],coverCredit='Capa de catálogo · MyAnimeList',coverStatus='external_reference_provisional',coverRights='External catalogue reference; image permission not independently established',song=None)
 if r.get('gallery'):
  slug=r['gallery']['slug'];res=requests.get(r['cover'],timeout=12);res.raise_for_status()
  assert hashlib.sha256(res.content).hexdigest()==r['sha256']
  with Image.open(io.BytesIO(res.content)) as im:
   im.load();im.thumbnail((768,480));file=f'animes/{slug}-official.webp';im.convert('RGB').save(p/file,quality=86)
  local.append(file);entry.update(cover='/'+file,coverSource=r['source'],coverCredit=r['gallery']['credit'],coverStatus='official_gallery_still',coverRights='https://www.ghibli.jp/info/013344/',originalImage=r['cover'])
 else:assert entry['cover'].startswith('https://cdn.myanimelist.net/')
 if q in music:
  title,artist,source,language,video,publisher=music[q]
  entry['song']=dict(title=title,artist=artist,source=source,language=language,version='Tema oficial · vídeo oficial' if video else 'Tema original · busca')
  if video:
   entry['song'].update(video=video,publisher=publisher)
 media[i]=entry
 r['visualReview']='contact_sheet_inspected';r['visualReviewDate']='2026-12-13'
 report.append(dict(id=i,year=r['year'],title=r['title'],source=r['source'],catalog=r['catalog'],image=entry['cover'],imageSource=entry['coverSource'],imageStatus=entry['coverStatus'],imageRights=entry['coverRights'],song=entry['song'],playerStatus='oEmbed metadata checked; regional playback not confirmed' if entry['song'] and entry['song'].get('video') else ('official credit; no direct player confirmed' if entry['song'] else 'unidentified; search fallback')))
assert len(cat['items'])==274 and len({r['id'] for r in cat['items']})==274
assert cat['items'][:255]==old and all(media[k]==v for k,v in oldmedia.items())
assert all(battle[k][:len(v)]==v for k,v in oldbattle.items())
assert all(r['id'] in media and media[r['id']]['cover'] for r in cat['items'])
jswrite(p/'animes/catalog.js',prefix,cat);jswrite(p/'animes/edition-media.mjs',mp,media);dump(p/'battle/anime-catalog.json',battle)
app=p/'animes/app.js';t=app.read_text(encoding='utf-8');assert t.count('./edition-media.mjs?v=5')==1
t=t.replace('./edition-media.mjs?v=5','./edition-media.mjs?v=6')
assert t.count("r.format==='film'?'Filme':'Série de TV'")==1
t=t.replace("r.format==='film'?'Filme':'Série de TV'","r.subtype==='short'?'Curta-metragem':(r.format==='film'?'Filme':'Série de TV')")
app.write_text(t,encoding='utf-8',newline='\n')
for n in ('index.html','animes/index.html'):
 path=p/n;t=path.read_text(encoding='utf-8');assert t.count('/animes/catalog.js?v=9')==1;t=t.replace('/animes/catalog.js?v=9','/animes/catalog.js?v=10')
 if n.startswith('animes/'):
  assert t.count('/animes/app.js?v=media255-v1')==1;t=t.replace('/animes/app.js?v=media255-v1','/animes/app.js?v=media274-v1')
 path.write_text(t,encoding='utf-8',newline='\n')
changed=['index.html','animes/index.html','animes/app.js','animes/catalog.js','animes/edition-media.mjs','battle/anime-catalog.json']+local
for n in changed:manifest['files'][n]=sha(p/n)
manifest['version']='home-33-anime-minimum-four';dump(p/'portal-release.json',manifest)
dump(docs/'anime-minimum-four-lot2-audit.json',audit)
counts=collections.Counter(r['year'] for r in cat['items']);assert len(counts)==64 and min(counts.values())>=4
dump(docs/'anime-minimum-four-lot2-integration.json',dict(base='home-32-anime-minimum-four-lot1',candidateRelease=manifest['version'],count=274,added=19,years=len(counts),threeChoices=sum(v==3 for v in counts.values()),items=report,changed=changed+['portal-release.json']))
for n,h in manifest['files'].items():assert sha(p/n)==h,n
oldfiles={x.relative_to(b/'public').as_posix():sha(x) for x in (b/'public').rglob('*') if x.is_file()};newfiles={x.relative_to(p).as_posix():sha(x) for x in p.rglob('*') if x.is_file()}
assert set(oldfiles)<=set(newfiles)
assert {n for n in set(oldfiles)|set(newfiles) if oldfiles.get(n)!=newfiles.get(n)}==set(changed+['portal-release.json'])
print('PASS: 274 works, 19 images, prior 255 and other assets preserved; years with three choices:',sum(v==3 for v in counts.values()),flush=True)
