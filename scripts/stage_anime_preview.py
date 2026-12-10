"""Add an anime preview to a verified, currently published combined stage."""
import argparse, shutil, json, re
from pathlib import Path
from verify_multicategory import fetch, load, digest, write
from build_shared_nav import decorate, nav
ROOT=Path(__file__).resolve().parents[1]
def assemble(baseline,stage):
    assert not stage.exists()
    old=baseline/'public'
    for n in ('portal-release.json','release.json','games/release.json'):
        assert load(old/n)==json.loads(fetch('/'+n)),n+' live baseline changed'
    portal=load(old/'portal-release.json');music=load(old/'release.json');games=load(old/'games/release.json')
    for n,h in portal['files'].items():assert digest((old/n).read_bytes())==h,n
    for n,h in music['files'].items():
        if n not in ('index.html','escolha.html','trilha.html'):assert digest((old/n).read_bytes())==h,n
    for n,h in games['files'].items():assert digest((old/'games'/n).read_bytes())==h,n
    shutil.copytree(baseline,stage,ignore=shutil.ignore_patterns('.wrangler'))
    p=stage/'public'
    shutil.copytree(ROOT/'public/animes',p/'animes')
    html=(ROOT/'public/home/index.html').read_text(encoding='utf-8')
    tile=re.search(r'<a class="tile anime".*?</a>',html,re.S).group(0)
    pages={'index.html':'home','musicas/index.html':'music','games/index.html':'games','escolha.html':'music','trilha.html':'music'}
    for n,active in pages.items():
        path=p/n;s=path.read_text(encoding='utf-8')
        s,count=re.subn(r'<nav class="salve-nav".*?</nav>',lambda m:nav(active),s,count=1,flags=re.S);assert count==1,n
        if active=='home':
            s,count=re.subn(r'<article class="tile anime".*?</article>',lambda m:tile,s,count=1,flags=re.S);assert count==1
        path.write_text(s,encoding='utf-8',newline='\n')
        portal['files'][n]=digest(path.read_bytes())
    a=p/'animes/index.html';a.write_text(decorate(a.read_text(encoding='utf-8'),'anime'),encoding='utf-8',newline='\n')
    games['files']['index.html']=digest((p/'games/index.html').read_bytes());write(p/'games/release.json',games)
    portal['files']['games/release.json']=digest((p/'games/release.json').read_bytes())
    for path in (p/'animes').iterdir():portal['files'][path.relative_to(p).as_posix()]=digest(path.read_bytes())
    portal['version']='home-7-anime-preview';write(p/'portal-release.json',portal)
    changes={n for n in portal['files'] if portal['files'][n]!=load(old/'portal-release.json')['files'].get(n)}
    assert changes<=set(pages)|{'games/release.json','animes/index.html','animes/style.css','animes/app.js'},changes
    print('PASS preserved live baseline; only intentional files changed:',sorted(changes))
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--baseline',type=Path,required=True);a.add_argument('--stage',type=Path,required=True);args=a.parse_args();assemble(args.baseline,args.stage)
