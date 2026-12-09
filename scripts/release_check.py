import argparse,hashlib,json,pathlib,re,subprocess,sys,time,urllib.request,urllib.error
root=pathlib.Path(__file__).resolve().parents[1]
public=root/'public'
manifest=public/'release.json'
def sha(b):return hashlib.sha256(b).hexdigest()
def snapshot():
    return {p.name:sha(p.read_bytes()) for p in sorted(public.iterdir()) if p.is_file() and p.name!='release.json' and not p.name.startswith('_')}
def validate():
    games_index=public/"games"/"catalog-index.json"
    if games_index.exists():
        assert not json.loads(games_index.read_text(encoding="utf-8-sig")).get("prototype"),"Games prototype must not be deployed"
        from verify_games_release import verify
        verify(games_index.parent,root/"data/games/curation/production-approvals.json")
    cat=json.loads((public/'catalog.json').read_text(encoding='utf-8'))
    ev=json.loads((public/'evidence.json').read_text(encoding='utf-8'))
    identity=json.loads((root/'docs/catalog-identity.json').read_text(encoding='utf-8'))
    assert {y:[r[2] for r in rows] for y,rows in cat.items()}==identity,'Stable catalog identities changed; explicit migration required'
    notes=json.loads((public/'recording-notes.json').read_text(encoding='utf-8'))
    for y,rows in notes.items():
        assert y in cat and len({r[0] for r in rows})==len(rows)
        for row in rows:
            assert len(row) in (2,4,6,8) and row[0] in identity[y] and row[1].strip()
            assert all(row[i].startswith('https://') for i in range(2,len(row),2))
    assert set(cat)==set(ev)=={str(y) for y in range(1950,2027)}
    pool=json.loads((public/'pool.json').read_text(encoding='utf-8'))
    assert set(pool)==set(cat) and not pool['2026']
    pool_identity=json.loads((root/'docs/pool-identity.json').read_text(encoding='utf-8'))
    assert set(pool_identity)==set(pool) and all(set(pool_identity[y])<={r[2] for r in pool[y]} for y in pool),'Expanded identities removed; explicit migration required'
    for y,extra in pool.items():
        ids=[r[2] for r in cat[y]+extra];assert len(ids)==len(set(ids)) and len(ids)<=100,(y,len(ids))
        assert all(len(r)==3 and all(isinstance(s,str) and s.strip() for s in r) and re.fullmatch(r'[A-Za-z0-9_-]{11}',r[2]) for r in extra),y
    pool_ev=json.loads((public/'pool-evidence.json').read_text(encoding='utf-8'))
    assert set(pool_ev)==set(pool)
    for y,evrow in pool_ev.items():
        assert evrow['status'] in ('ok','unconfirmed','not_reviewed')
        assert set(evrow['matches'])<={r[2] for r in pool[y]},y
        assert evrow['compared']==(len(pool[y]) if evrow['status']=='ok' else 0),y
        assert len(evrow['matches'])<=evrow['compared'],y
    overrides=json.loads((public/'media-overrides.json').read_text(encoding='utf-8'))
    for y,patches in overrides.items():
        assert y in cat and isinstance(patches,dict)
        for id,patch in patches.items():
            assert id in {r[2] for r in cat[y]+pool[y]},(y,id)
            assert set(patch)<={'video','title','artist','note'} and isinstance(patch.get('note'),str) and patch['note'].strip(),(y,id)
            for key in ('title','artist'):
                if key in patch: assert isinstance(patch[key],str) and patch[key].strip()
            if 'video' in patch and patch['video'] is not None:assert re.fullmatch(r'[A-Za-z0-9_-]{11}',patch['video']),(y,id)
    for y,rows in cat.items():
        ids={r[2] for r in rows}
        assert len(rows)==len(ids)==10 and all(re.fullmatch(r'[A-Za-z0-9_-]{11}',i) for i in ids),y
        assert set(ev[y]['tracks'])<=ids and ev[y]['matched']==len(ev[y]['tracks']),y
        for row in rows:
            assert all(isinstance(s,str) and s.strip() for s in row[:3]),y
            m=row[4] if len(row)>4 else {}
            if m and m.get('video') is not None:assert re.fullmatch(r'[A-Za-z0-9_-]{11}',m['video']),y
    media_status=json.loads((public/'pool-media-status.json').read_text(encoding='utf-8'))
    assert set(media_status)==set(pool)
    for y,status in media_status.items():
        assert set(status)<={r[2] for r in pool[y]},y
        assert set(status.values())<={'title_match','review','unconfirmed','no_recording'},y
        assert {k for k,v in status.items() if v=='no_recording'}=={k for k,v in overrides.get(y,{}).items() if v.get('video','') is None and k in {r[2] for r in pool[y]}},y
    html=(public/'index.html').read_text(encoding='utf-8')
    for f in re.findall(r'(?:src|href)="/([^"?]+)(?:\?[^"]*)?"',html):
        assert (public/f).is_file(),f
    for name in ('trilha','escolha'):
        shared=(public/(name+'.html')).read_text(encoding='utf-8')
        assert '<body' in shared and shared[shared.index('<body'):]==html[html.index('<body'):],name+' game body differs'
        assert f'https://salve1.faysk.dev/og-{name}-v32.jpg' in shared
        assert f'property="og:url" content="https://salve1.faysk.dev/{name}"' in shared
    for name in ('og-salve1-v32.jpg','og-trilha-v32.jpg','og-escolha-v32.jpg'):
        from PIL import Image
        assert Image.open(public/name).size==(1200,630),name
        assert (public/name).stat().st_size<350000,name
    for p in public.glob('*.js'):subprocess.run(['node','--check',str(p)],check=True)
    print('PASS catalog, evidence, assets, JavaScript syntax',flush=True)
def fetch(path):
    req=urllib.request.Request('https://salve1.faysk.dev'+path,headers={'Accept-Encoding':'identity','Cache-Control':'no-cache','User-Agent':'Salve1 release verifier'})
    with urllib.request.urlopen(req,timeout=10) as r:return r.read()
def verify_remote():
    local=json.loads(manifest.read_text(encoding='utf-8'))
    assert local['files']==snapshot(),'Manifest stale'
    for attempt in range(4):
        try:
            remote=json.loads(fetch('/release.json'))
            assert remote==local,'Release manifest differs'
            for name,digest in local['files'].items():
                if name in ('index.html','trilha.html','escolha.html'):
                    raw=fetch('/' if name=='index.html' else '/'+name)
                    assert ('content="'+local['version']+'"').encode() in raw,'HTML version differs'
                    expected=(public/name).read_bytes()
                    tags=rb'<(?:meta|link) [^>]*(?:og:|twitter:|canonical|favicon|apple-touch-icon)[^>]*>'
                    for tag in re.findall(tags,expected):
                        assert tag in raw,(name,tag)
                elif name=='privacy.html':
                    # Cloudflare may inject protection markup outside the authored main.
                    pattern=rb'<main class="privacy-page">.*?</main>'
                    actual=re.search(pattern,fetch('/'+name),re.S)
                    expected=re.search(pattern,(public/name).read_bytes(),re.S)
                    assert actual and expected and actual.group()==expected.group(),name+' authored content differs'
                else:
                    assert sha(fetch('/'+name))==digest,name+' content differs'
            for y in (1950,2026):
                a=json.loads(fetch('/api/ranking?year='+str(y)))
                assert a['year']==y and a['total']==sum(a['counts'].values())
            print('PASS live release',local['version'],len(local['files']),'assets and two rankings',flush=True)
            return
        except Exception as e:
            print('Remote verification attempt',attempt+1,repr(e),flush=True)
            if attempt==3:raise
            time.sleep(2)
p=argparse.ArgumentParser()
p.add_argument('mode',choices=['prepare','check','remote'])
p.add_argument('--version')
args=p.parse_args()
if args.mode=='prepare':
    assert args.version and re.fullmatch(r'\d+\.\d+',args.version)
    subprocess.run([sys.executable,str(root/'scripts/build_share_pages.py')],check=True)
    validate()
    manifest.write_text(json.dumps({'version':args.version,'files':snapshot()},indent=2)+'\n',encoding='utf-8')
elif args.mode=='check':
    validate()
    assert json.loads(manifest.read_text(encoding='utf-8'))['files']==snapshot(),'Manifest stale'
    print('PASS manifest hashes',flush=True)
else:verify_remote()

