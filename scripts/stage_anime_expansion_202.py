"""Build the 39-work anime expansion without touching other catalogues."""
import argparse, collections, hashlib, io, json, shutil
from pathlib import Path
import requests
from PIL import Image
P=argparse.ArgumentParser()
P.add_argument('--baseline',required=True,type=Path)
P.add_argument('--stage',required=True,type=Path)
args=P.parse_args()
root=Path(__file__).resolve().parents[1]; b=args.baseline; s=args.stage
assert not s.exists()
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def dump(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def jsload(p,prefix):return json.loads(p.read_text(encoding='utf-8-sig').strip().removeprefix(prefix).removesuffix(';'))
def jswrite(p,prefix,v):p.write_text(prefix+json.dumps(v,ensure_ascii=False,indent=2)+';\n',encoding='utf-8',newline='\n')
manifest=load(b/'public/portal-release.json')
assert manifest['version']=='home-28-acervo-retro'
for n,h in manifest['files'].items():assert sha(b/'public'/n)==h,n
docs=root/'docs/media'
batch1=load(docs/'anime-research-source-reviewed-batch1.json')['items']
batch2=load(docs/'anime-research-sparse-years-batch2.json')['items']
audit=load(docs/'anime-research-cover-audit.json')['items']
covers={x['id']:x for x in audit}
rows=batch1+batch2
assert len(rows)==len(covers)==39 and set(covers)=={x['id'] for x in rows}
assert all(x['status']=='image_decoded' for x in covers.values())
source_overrides={
'Q702373':'https://www.bnfw.co.jp/eye/works/587/',
'Q70209136':'https://www.ntv.co.jp/english/pc/2011/10/hunter-x-hunter-and-chihayafuru-can-be-watched-online.html',
'Q1186025':'https://www.tv-tokyo.co.jp/anime/yugioh2000/story/001_010.html',
'Q22126305':'https://www.shingeki.tv/season1/products/bd_01.php',
'Q112305523':'https://ichigoproduction.com/Season1/onair/index.html'}
music_extra={
'Q703088':('Taiyou no Shisha Tetsujin 28-gou','Gimmick','https://www.tms-e.co.jp/alltitles/1980s/032101.html'),
'Q3038453':('Wai Wai World','Ado Mizumori / Koorogi 73','https://lineup.toei-anim.co.jp/ja/tv/arale/song/'),
'Q127717083':('Yuzurenai Negai','Naomi Tamura','https://www.tms-e.co.jp/alltitles/1990s/080101.html'),
'Q5363072':('Mune ga Dokidoki','THE HIGH-LOWS','https://www.tms-e.co.jp/alltitles/conan/087101.html')}
# External catalogue image references follow the existing PR21 convention.
# They are not represented as licensed assets or copied into the project.
# Only Ghibli gallery stills have explicit publisher-provided common-sense use notice.
gallery={
'Q1045889':('omoide','001','© 1991 Hotaru Okamoto, Yuko Tone/Isao Takahata/Studio Ghibli, NH','https://www.ghibli.jp/info/013409/'),
'Q699835':('karigurashi','009','© 2010 Mary Norton/Keiko Niwa/Studio Ghibli, NDHDMTW','https://www.ghibli.jp/info/013344/')}
s.mkdir()
shutil.copytree(b/'public',s/'public')
for n in ('worker.js','wrangler.json','champion-ranking.mjs','games-ranking.mjs','games-analytics.mjs'):
 shutil.copyfile(b/n,s/n)
p=s/'public'
cat=jsload(p/'animes/catalog.js','window.SALVE_ANIME_CATALOG = ')
old=cat['items'][:]
assert len(old)==163
media=jsload(p/'animes/edition-media.mjs','// Cover crosswalk: https://github.com/manami-project/anime-offline-database\n// Music credits and playback links are provided per title.\nexport const editionMedia = ')
oldmedia=media.copy()
battle=load(p/'battle/anime-catalog.json')
report=[]
local_files=[]
for row in rows:
 q=row['qid'];i=row['id'];a=covers[i]
 assert a['year']==row['year'] and a['format']==row['format'] and a['matchedYear']==row['year']
 assert i not in media and i not in {x['id'] for x in old}
 src=source_overrides.get(q,row.get('workSource') or row.get('officialSource'))
 assert src.startswith('https://')
 cat['items'].append(dict(id=i,storageId=q,year=row['year'],title=row['title'],format=row['format'],source=src,anchor=False,approved=True,score=1,scoreStatus='unranked_editorial_expansion',media=None))
 battle[str(row['year'])].append([q,row['title'],'Filme' if row['format']=='film' else 'Série de TV'])
 entry=dict(cover=a['cover'],catalog=a['catalog'],coverSource=a['catalog'],coverCredit='Capa de catálogo · MyAnimeList',coverStatus='external_reference_provisional',coverRights='Not independently licensed; original external catalogue reference, no local image copy',song=None)
 if q in gallery:
  slug,num,credit,notice=gallery[q]
  url=f'https://www.ghibli.jp/gallery/{slug}{num}.jpg'
  page=f'https://www.ghibli.jp/works/{slug}/'
  pg=requests.get(page,timeout=12);pg.raise_for_status();assert url in pg.text,url
  r=requests.get(url,timeout=12);r.raise_for_status()
  with Image.open(io.BytesIO(r.content)) as im:
   im.load();assert im.width>=640
   im.thumbnail((768,480));file=f'animes/{slug}-official.webp';im.convert('RGB').save(p/file,quality=86)
  local_files.append(file)
  entry.update(cover='/'+file,coverSource=page,coverCredit=credit,coverStatus='official_gallery_still',coverRights=notice,originalImage=url)
 else:assert entry['cover'].startswith('https://cdn.myanimelist.net/')
 m=row.get('media',{}).get('music')
 if m:
  entry['song']={'title':m['title'],'artist':m['artist'],'version':m['version'],'source':m['source'],'language':'ja'}
  if m.get('videoId'):entry['song'].update(video=m['videoId'],publisher=m['channel'])
 if q in music_extra:
  t,artist,source=music_extra[q];entry['song']=dict(title=t,artist=artist,version='Abertura original · busca',source=source,language='ja')
 if q=='Q112305523' and entry['song']:entry['song']['source']='https://ichigoproduction.com/Season1/music/'
 media[i]=entry
 report.append(dict(id=i,year=row['year'],title=row['title'],workSource=src,cover=entry['cover'],coverSource=entry['coverSource'],coverStatus=entry['coverStatus'],coverRights=entry['coverRights'],song=entry['song'],playerStatus='oEmbed metadata checked; regional playback unknown' if entry['song'] and entry['song'].get('video') else ('credit reference only' if entry['song'] else 'unidentified; search fallback'),visualReview='recognizable work-specific reference; external catalogue art may be retrospective rather than premiere artwork'))
assert len(cat['items'])==202 and len({r['id'] for r in cat['items']})==202
assert cat['items'][:163]==old and all(media[k]==v for k,v in oldmedia.items())
assert min(collections.Counter(r['year'] for r in cat['items']).values())>=2
jswrite(p/'animes/catalog.js','window.SALVE_ANIME_CATALOG = ',cat)
jswrite(p/'animes/edition-media.mjs','// Cover crosswalk: https://github.com/manami-project/anime-offline-database\n// Music credits and playback links are provided per title.\nexport const editionMedia = ',media)
dump(p/'battle/anime-catalog.json',battle)
app=p/'animes/app.js';v=app.read_text(encoding='utf-8')
v=v.replace('./edition-media.mjs?v=1','./edition-media.mjs?v=2')
oldline="if(!still&&media?.catalog){const credit=external('Capa · MyAnimeList',media.catalog);credit.className='image-credit';cap.append(credit)}"
newline="if(!still&&media?.catalog){const credit=external(media.coverCredit||'Capa · MyAnimeList',media.coverSource||media.catalog);credit.className='image-credit';cap.append(credit)}"
assert v.count(oldline)==1;v=v.replace(oldline,newline)
app.write_text(v,encoding='utf-8',newline='\n')
for n in ('index.html','animes/index.html'):
 path=p/n;v=path.read_text(encoding='utf-8')
 assert v.count('/animes/catalog.js?v=5')==1
 v=v.replace('/animes/catalog.js?v=5','/animes/catalog.js?v=6')
 if n.startswith('animes/'):
  assert v.count('/animes/app.js?v=media163-v1')==1
  v=v.replace('/animes/app.js?v=media163-v1','/animes/app.js?v=media202-v1').replace('As músicas são links ou incorporações','As capas externas são referências de catálogo, não uma declaração de licença. As cenas oficiais têm créditos e fonte próprios. As músicas são links ou incorporações')
 path.write_text(v,encoding='utf-8',newline='\n')
changed=['index.html','animes/index.html','animes/app.js','animes/catalog.js','animes/edition-media.mjs','battle/anime-catalog.json']+local_files
for n in changed:manifest['files'][n]=sha(p/n)
manifest['version']='home-29-anime-expansion-202'
dump(p/'portal-release.json',manifest)
dump(root/'docs/media/anime-expansion-202-integration.json',{'base': 'home-28-acervo-retro','candidateRelease':manifest['version'],'count':202,'new':39,'imagePolicy':'External linked references use existing catalogue convention; rights not cleared. Ghibli stills use their published common-sense notice; credits retained. No claim of global music playback.','items':report,'changed':changed+['portal-release.json']})
for n,h in manifest['files'].items():assert sha(p/n)==h,n
oldfiles={x.relative_to(b/'public').as_posix():sha(x) for x in (b/'public').rglob('*') if x.is_file()}
newfiles={x.relative_to(p).as_posix():sha(x) for x in p.rglob('*') if x.is_file()}
assert set(oldfiles)<=set(newfiles)
assert {n for n in set(oldfiles)|set(newfiles) if oldfiles.get(n)!=newfiles.get(n)}==set(changed+['portal-release.json'])
print('PASS: 202 works, all 64 years >=2, 39 specific images, existing entries and other assets unchanged',flush=True)
