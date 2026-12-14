from pathlib import Path
import argparse, json, hashlib, shutil, subprocess, concurrent.futures, requests
ROOT=Path(__file__).resolve().parents[1]
SITE='https://salve1.faysk.dev'
def load(p): return json.loads(p.read_bytes())
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v): p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def verify(public,remote=True,full_remote=True):
    paths={}
    for name,prefix in [('release.json',''),('games/release.json','games/'),('portal-release.json','')]:
        local=load(public/name)
        if remote:
            r=requests.get(SITE+'/'+name,timeout=15,headers={'Cache-Control':'no-cache'});r.raise_for_status()
            assert r.json()==local,('manifest differs',name)
        for k,v in local['files'].items():
            path=prefix+k
            if path.endswith('.html') and path in paths: pass # portal may override music HTML
            else: assert paths.get(path,v)==v,('manifest conflict',path)
            paths[path]=v
    for path,v in paths.items(): assert sha(public/path)==v,('local hash',path)
    if remote and full_remote:
        def check(it):
            path,v=it
            if path.endswith('.html'): return
            r=requests.get(SITE+'/'+path,timeout=20);r.raise_for_status()
            assert hashlib.sha256(r.content).hexdigest()==v,('live hash',path)
        with concurrent.futures.ThreadPoolExecutor(max_workers=12) as ex: list(ex.map(check,paths.items()))
        for route in ['','musicas/','games/','filmes/','animes/','battle/']:
            r=requests.get(SITE+'/'+route,timeout=15);r.raise_for_status()
            assert 'salve' in r.text.lower(),route
    print('VERIFIED',len(paths),'manifest paths; remote=',remote,flush=True)
def stage(base,out):
    verify(base/'public',full_remote=False)
    assert not out.exists()
    shutil.copytree(base,out)
    pub=out/'public'; source=ROOT/'public/games'; games=pub/'games'
    old=load(games/'release.json'); new=load(source/'release.json')
    assert old['candidates']==2160 and old['reviewed_media']==2016 and old['soundtrack_tracks']==229
    assert (games/'soundtrack.mjs').read_bytes()==(source/'soundtrack.mjs').read_bytes()
    for name in ['app.mjs','games.css']:
        initial=subprocess.check_output(['git','show','c9bb1a0:public/games/'+name],cwd=ROOT).replace(b'\r\n',b'\n')
        assert (games/name).read_bytes().replace(b'\r\n',b'\n')==initial,name
    changed=[]
    for f in (source/'catalog/v22-review').glob('*.json'):
        target=games/'catalog/v22-review'/f.name
        a=load(target);b=load(f)
        # Compare live original with the exact branch-base catalog, before expansion.
        initial=json.loads(subprocess.check_output(['git','show','c9bb1a0:public/games/catalog/v22-review/'+f.name],cwd=ROOT))
        assert a==initial,('live annual catalog differs',f.name)
        if a!=b: shutil.copyfile(f,target);changed.append('games/catalog/v22-review/'+f.name)
    for name in ['app.mjs','games.css','catalog-index.json']:
        if (games/name).read_bytes()!=(source/name).read_bytes(): shutil.copyfile(source/name,games/name);changed.append('games/'+name)
    for k in ['candidates','reviewed_media','ui_version','editorial_image_references','fixed_visual_upgrades','rotation_visual_upgrades']:old[k]=new[k]
    old['source_commit']=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    for k in old['files']:old['files'][k]=sha(games/k)
    write(games/'release.json',old);changed.append('games/release.json')
    portal=load(pub/'portal-release.json')
    for k in changed:
        if k in portal['files']:portal['files'][k]=sha(pub/k)
    write(pub/'portal-release.json',portal);changed.append('portal-release.json')
    for f in base.rglob('*'):
        if f.is_file() and f.relative_to(base).as_posix() not in {'public/'+x for x in changed}:
            assert sha(f)==sha(out/f.relative_to(base)),f
    verify(pub,False)
    print('STAGED',out,'changed',len(changed),'games',old['candidates'],'media',old['reviewed_media'],flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['stage','verify']);p.add_argument('base',type=Path);p.add_argument('out',type=Path,nargs='?');a=p.parse_args()
    if a.mode=='stage':stage(a.base,a.out)
    else:verify(a.base/'public')





