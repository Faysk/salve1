"""Add Batalha Final to a combined portal stage; never deploy an isolated edition."""
import argparse,hashlib,json,shutil,re,ast
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,s):p.write_text(s,encoding='utf-8',newline='\n')
def apply(p):
 p=Path(p)
 assert not (p/'battle').exists(),'Battle already present'
 shutil.copytree(ROOT/'public/battle',p/'battle')
 pages=['index.html','musicas/index.html','games/index.html','escolha.html','trilha.html']
 if (p/'animes/index.html').exists():
  pages.append('animes/index.html')
  catalog_path=p/'animes/catalog.js'
  if catalog_path.is_file():
   data=json.loads(catalog_path.read_text(encoding='utf-8').strip().removeprefix('window.SALVE_ANIME_CATALOG = ').removesuffix(';'))
   catalog={y:[[r['storageId'],r['title'],'Filme' if r['format']=='film' else 'Série de TV'] for r in data['items'] if r['year']==y] for y in data['years']}
  else:
   raw=(p/'animes/app.js').read_text(encoding='utf-8')
   match=re.search(r'const data=(\{[^\n]+?\});',raw)
   assert match,'Anime preview source changed: update adapter'
   catalog=ast.literal_eval(match.group(1))
  assert isinstance(catalog,dict) and all(isinstance(y,int) and isinstance(rows,list) and all(len(r)==3 and all(isinstance(x,str) for x in r) for r in rows) for y,rows in catalog.items())
  write(p/'battle/anime-catalog.json',json.dumps(catalog,ensure_ascii=False))
 else:
  raise AssertionError('Use the combined stage with anime preview')
 for name in pages:
  path=p/name;s=path.read_text(encoding='utf-8')
  if name=='index.html':
   marker='<a class="collection-jump" href="#universal-collection">'
   assert marker in s
   s=s.replace(marker,'<a class="collection-jump" href="/battle/">Batalha Final &#8599;</a>'+marker,1)
  elif name=='games/index.html':
   marker='<div class="actions">';pos=s.index(marker,s.index('<section id="results"'))
   s=s[:pos]+s[pos:].replace(marker,marker+'<a class="battle-entry" href="/battle/?edition=games">Batalha Final &#8599;</a>',1)
  elif name=='animes/index.html':
   marker='<ul id="saved"></ul>';assert marker in s
   s=s.replace(marker,marker+'<a class="battle-entry" href="/battle/?edition=anime">Batalha Final &#8599;</a>',1)
  else:
   marker='<div class="collection-actions">';assert marker in s
   s=s.replace(marker,marker+'<a class="battle-entry" href="/battle/">Batalha Final &#8599;</a>',1)
  s=s.replace('</head>','<link rel="stylesheet" href="/battle/entry.css?v=2"></head>',1)
  write(path,s)
 gp=p/'games/release.json';g=json.loads(gp.read_bytes());g['files']['index.html']=sha(p/'games/index.html');write(gp,json.dumps(g,indent=2)+'\n')
 pp=p/'portal-release.json';m=json.loads(pp.read_bytes());m['version']='home-11-battle-collection' if m['version']=='home-10-collection' else 'home-9-battle'
 for name in pages+['games/release.json']+[f.relative_to(p).as_posix() for f in (p/'battle').iterdir() if f.is_file()]:m['files'][name]=sha(p/name)
 write(pp,json.dumps(m,indent=2)+'\n')
 print('PASS battle integration in combined portal',flush=True)
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--stage',type=Path,required=True);args=a.parse_args();apply(args.stage/'public')