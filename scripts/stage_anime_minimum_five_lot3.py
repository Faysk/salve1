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
assert manifest['version']=='home-35-anime-minimum-five-lot2'
for n,h in manifest['files'].items():assert sha(b/'public'/n)==h,n
docs=root/'docs/media';audit=load(docs/'anime-minimum-five-lot3-audit.json');rows=audit['items']
assert len(rows)==len({r['id'] for r in rows})==14
assert all(r['status']=='decoded' and r['matchedYear']==r['year'] for r in rows)
music={
'Q122031166':('Go Go Triton','Hide Yuki','https://tezukaosamu.net/en/anime/40.html','ja',None,None),
'Q636444':('Moon Revenge','Kotono Mitsuishi, Aya Hisakawa, Michie Tomizawa, Emi Shinohara, Rika Fukami','https://columbia.jp/prod-info/COCX-36151/','ja',None,None),
'Q715526':('Bokura no Natsu no Yume','Tatsuro Yamashita','https://wmg.jp/tatsuro/news/26811','ja',None,None),
'Q45865176':('Mirai no Theme','Tatsuro Yamashita','https://wmg.jp/tatsuro/news/81474','ja',None,None)}
s.mkdir();shutil.copytree(b/'public',s/'public')
for n in ('worker.js','wrangler.json','champion-ranking.mjs','games-ranking.mjs','games-analytics.mjs'):shutil.copyfile(b/n,s/n)
p=s/'public';prefix='window.SALVE_ANIME_CATALOG = ';mp='// Cover crosswalk: https://github.com/manami-project/anime-offline-database\n// Music credits and playback links are provided per title.\nexport const editionMedia = '
cat=jsload(p/'animes/catalog.js',prefix);media=jsload(p/'animes/edition-media.mjs','export const editionMedia = ');battle=load(p/'battle/anime-catalog.json')
old=cat['items'][:];oldmedia=media.copy();oldbattle={k:v[:] for k,v in battle.items()};assert len(old)==306
local=[];report=[]
for r in rows:
 i=r['id'];q=r['qid'];assert i not in media and i not in {x['id'] for x in old}
 cat['items'].append(dict(id=i,storageId=q,year=r['year'],title=r['title'],format=r['format'],source=r['source'],anchor=False,approved=True,score=1,scoreStatus='unranked_editorial_expansion',media=None))
 if r.get('subtype')=='short':cat['items'][-1]['subtype']='short'
 battle[str(r['year'])].append([q,r['title'],'Curta-metragem' if r.get('subtype')=='short' else ('Filme' if r['format']=='film' else ('OVA' if r['format']=='OVA' else ('Série online' if r['format']=='ONA' else 'Série de TV')))])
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
 r['visualReview']='contact_sheet_inspected';r['visualReviewDate']='2026-12-14'
 if q=='Q635024':r['visualNote']='Retrospective reference art; 1973 series source is secondary, not premiere poster.'
 if q=='Q108597806':r['visualNote']='Short independent film; ASIFA records 1964 award and Annecy archive records 1964 production.'
 report.append(dict(id=i,year=r['year'],title=r['title'],source=r['source'],catalog=r['catalog'],image=entry['cover'],imageSource=entry['coverSource'],imageStatus=entry['coverStatus'],imageRights=entry['coverRights'],song=entry['song'],playerStatus='oEmbed metadata checked; regional playback not confirmed' if entry['song'] and entry['song'].get('video') else ('official credit; no direct player confirmed' if entry['song'] else 'unidentified; search fallback')))
assert len(cat['items'])==320 and len({r['id'] for r in cat['items']})==320
assert cat['items'][:306]==old and all(media[k]==v for k,v in oldmedia.items())
assert all(battle[k][:len(v)]==v for k,v in oldbattle.items())
assert all(r['id'] in media and media[r['id']]['cover'] for r in cat['items'])
jswrite(p/'animes/catalog.js',prefix,cat);jswrite(p/'animes/edition-media.mjs',mp,media);dump(p/'battle/anime-catalog.json',battle)
app=p/'animes/app.js';t=app.read_text(encoding='utf-8');assert t.count('./edition-media.mjs?v=8')==1
t=t.replace('./edition-media.mjs?v=8','./edition-media.mjs?v=9')
assert t.count("r.format==='ONA'?'Série online':'Série de TV'")==1
t=t.replace("r.format==='ONA'?'Série online':'Série de TV'","r.format==='OVA'?'OVA':(r.format==='ONA'?'Série online':'Série de TV')")
app.write_text(t,encoding='utf-8',newline='\n')
for n in ('index.html','animes/index.html'):
 path=p/n;t=path.read_text(encoding='utf-8');assert t.count('/animes/catalog.js?v=12')==1;t=t.replace('/animes/catalog.js?v=12','/animes/catalog.js?v=13')
 if n.startswith('animes/'):
  assert t.count('/animes/app.js?v=media306-v1')==1;t=t.replace('/animes/app.js?v=media306-v1','/animes/app.js?v=media320-v1')
 path.write_text(t,encoding='utf-8',newline='\n')
changed=['index.html','animes/index.html','animes/app.js','animes/catalog.js','animes/edition-media.mjs','battle/anime-catalog.json']+local
for n in changed:manifest['files'][n]=sha(p/n)
manifest['version']='home-36-anime-minimum-five-lot3';dump(p/'portal-release.json',manifest)
dump(docs/'anime-minimum-five-lot3-audit.json',audit)
counts=collections.Counter(r['year'] for r in cat['items']);assert len(counts)==64 and min(counts.values())>=4 and sum(v>=5 for v in counts.values())==54
dump(docs/'anime-minimum-five-lot3-integration.json',dict(base='home-35-anime-minimum-five-lot2',candidateRelease=manifest['version'],count=320,added=14,years=len(counts),fourChoices=sum(v==4 for v in counts.values()),items=report,changed=changed+['portal-release.json']))
for n,h in manifest['files'].items():assert sha(p/n)==h,n
oldfiles={x.relative_to(b/'public').as_posix():sha(x) for x in (b/'public').rglob('*') if x.is_file()};newfiles={x.relative_to(p).as_posix():sha(x) for x in p.rglob('*') if x.is_file()}
assert set(oldfiles)<=set(newfiles)
assert {n for n in set(oldfiles)|set(newfiles) if oldfiles.get(n)!=newfiles.get(n)}==set(changed+['portal-release.json'])
print('PASS: 320 works, 14 images, prior 306 and other assets preserved; years with four choices:',sum(v==4 for v in counts.values()),flush=True)
