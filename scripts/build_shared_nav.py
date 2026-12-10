"""Shared category navigation applied only to the assembled portal."""
import argparse,hashlib,json,re,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
ITEMS=[
 ('home','/','In\u00edcio','<path d="m3 10 9-7 9 7v10H3zM9 20v-6h6v6"/>'),
 ('music','/musicas/','M\u00fasicas','<path d="M9 18V5l12-2v13M9 5l12-2"/><ellipse cx="6" cy="18" rx="3" ry="2"/><ellipse cx="18" cy="16" rx="3" ry="2"/>'),
 ('games','/games/','Games','<path d="M6 7h12c3 0 5 5 4 9-1 3-4 1-6-1H8c-2 2-5 4-6 1-1-4 1-9 4-9zM7 10v5m-2.5-2.5h5m7-2h.1m3 3h.1"/>'),
 ('movies','/#filmes','Filmes','<rect x="3" y="7" width="18" height="14" rx="2"/><path d="m3 7 3-4h15l-3 4M10 11l5 3-5 3z"/>'),
 ('anime','/animes/','Animes','<path d="M2 3q10 3 20 0M3 6h18M5 10h14M7 6l-1 15M17 6l1 15M10 6v4m4-4v4"/>')]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,s):p.write_text(s,encoding='utf-8',newline='\n')
def nav(active):
    parts=[]
    for key,href,label,icon in ITEMS:
        pending=key == 'movies'
        attrs=(' aria-current="page"' if key==active else '')+(' class="pending"' if pending else '')+' aria-label="'+label+(', em breve' if pending else '')+'"'
        parts.append(f'<a href="{href}"{attrs}><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">{icon}</svg><span>{label}</span>'+('<small>em breve</small>' if pending else '')+'</a>')
    return '<nav class="salve-nav" aria-label="Universos Salve 1">'+''.join(parts)+'</nav>'
def decorate(html,active):
    assert 'class="salve-nav"' not in html,'already decorated'
    html=html.replace('</head>','<link rel="stylesheet" href="/home/nav.css?v=1"></head>',1)
    def header(m):
        h=m[0]
        if 'class="' in h.split('>',1)[0]:
            h=h.replace('class="','class="salve-nav-header ',1)
        else:h=h.replace('<header','<header class="salve-nav-header"',1)
        h=re.sub(r'<nav aria-label="Categorias">.*?</nav>','',h,count=1,flags=re.S)
        h=re.sub(r'<span class="(?:tagline|header-note)">.*?</span>','',h,count=1,flags=re.S)
        h=h.replace('</a>','</a>'+nav(active),1)
        return h
    html,n=re.subn(r'<header\b[^>]*>.*?</header>',header,html,count=1,flags=re.S)
    assert n==1 and 'class="salve-nav"' in html
    if active=='home':
        html=html.replace('<article class="tile movies">','<article class="tile movies" id="filmes">').replace('<article class="tile anime">','<article class="tile anime" id="animes">')
        assert 'id="filmes"' in html and 'id="animes"' in html
    if active=='games':html=html.replace('<a href="/">Salve 1 \u2014 M\u00fasicas</a>','<a href="/">Salve 1 \u2014 In\u00edcio</a>')
    return html
def apply(p):
    p=Path(p)
    pages={'index.html':'home','musicas/index.html':'music','games/index.html':'games','escolha.html':'music','trilha.html':'music','animes/index.html':'anime'}
    for name,active in pages.items():
        path=p/name;write(path,decorate(path.read_text(encoding='utf-8'),active))
    shutil.copyfile(ROOT/'public/home/nav.css',p/'home/nav.css')
    gp=p/'games/release.json';g=json.loads(gp.read_bytes());g['files']['index.html']=sha(p/'games/index.html');write(gp,json.dumps(g,indent=2)+'\n')
    pp=p/'portal-release.json';m=json.loads(pp.read_bytes());m['version']='home-7-anime-preview'
    for name in [*pages,'home/nav.css','games/release.json']:m['files'][name]=sha(p/name)
    write(pp,json.dumps(m,indent=2)+'\n')
    print('PASS shared navigation on five pages',flush=True)
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--stage',type=Path,required=True);a=parser.parse_args();apply(a.stage/'public')
