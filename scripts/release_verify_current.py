"""Preflight/remote verification for restoring the combined portal, no deployment."""
import argparse, concurrent.futures, hashlib, json, urllib.request, urllib.error
from pathlib import Path
BASE="https://salve1.faysk.dev"
def fetch(path):
 req=urllib.request.Request(BASE+path,headers={"Accept-Encoding":"identity","Cache-Control":"no-cache","User-Agent":"Salve1 combined verifier"})
 with urllib.request.urlopen(req,timeout=12) as r:return r.read()
def digest(b):return hashlib.sha256(b).hexdigest()
def load(p):return json.loads(p.read_bytes())
def write(p,obj):p.write_text(json.dumps(obj,indent=2)+"\n",encoding="utf-8",newline="\n")
def norm(b):return b.decode("utf-8-sig").replace("\r\n","\n")
def preflight(p):
 mp=p/"release.json";gp=p/"games/release.json";pp=p/"portal-release.json"
 music=load(mp);games=load(gp);portal=load(pp)
 assert json.loads(fetch("/release.json"))==music,"Music baseline changed; integrate first"
 live=json.loads(fetch("/games/release.json"))
 for key in ("catalog","mode","years","candidates","reviewed_media","music_version"):
  assert games[key]==live[key],key+" differs; integrate latest Games first"
 assert set(games["files"])==set(live["files"]),"Games file set changed"
 for name,want in live["files"].items():
  if name=="index.html":continue
  path=p/"games"/name;local=path.read_bytes()
  if digest(local)!=want:
   remote=fetch("/games/"+name)
   assert digest(remote)==want and norm(local)==norm(remote),name+" substantive change"
   path.write_bytes(remote);games["files"][name]=want
   print("Preserved live bytes:",name)
 write(gp,games);portal["files"]["games/release.json"]=digest(gp.read_bytes());write(pp,portal)
 for name,want in portal["files"].items():assert digest((p/name).read_bytes())==want,name
 print("PASS combined restoration preflight",flush=True)
def verify(p):
 portal=load(p/"portal-release.json");music=load(p/"release.json");games=load(p/"games/release.json")
 for name,obj in [("portal-release.json",portal),("release.json",music),("games/release.json",games)]:
  assert json.loads(fetch("/"+name))==obj,name
 jobs={}
 for name,want in music["files"].items():
  if not name.endswith(".html"):jobs["/"+name]=want
 for name,want in games["files"].items():
  if not name.endswith(".html"):jobs["/games/"+name]=want
 for name,want in portal["files"].items():
  if not name.endswith(".html"):jobs["/"+name]=want
 def check(pair):
  path,want=pair;assert digest(fetch(path))==want,path
 with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:list(ex.map(check,jobs.items()))
 for path,marker in [("/",b"/home/home.js"),("/musicas/",b'id="year"'),("/games/",b'href="/musicas/"'),("/escolha",b'id="year"'),("/trilha",b'id="year"')]:
  assert marker in fetch(path),path
 if 'home/nav.css' in portal['files']:
  anime_ready='animes/index.html' in portal['files']
  for route,active in [('/', '/'),('/musicas/','/musicas/'),('/games/','/games/'),('/escolha','/musicas/'),('/trilha','/musicas/')]+([('/animes/','/animes/')] if anime_ready else []):
   raw=fetch(route)
   assert b'class="salve-nav" aria-label="Universos Salve 1"' in raw,route
   assert ('href="'+active+'" aria-current="page"').encode() in raw,route
   assert (b'href="/filmes/"' if 'filmes/index.html' in portal['files'] else b'href="/#filmes"') in raw and (b'href="/animes/"' if anime_ready else b'href="/#animes"') in raw,route
 if 'battle/index.html' in portal['files']:
  assert b'id="arena"' in fetch('/battle/')
  for route in ('/','/musicas/','/games/','/escolha','/trilha','/animes/'):
   assert b'Batalha Final' in fetch(route),route
 for year in (1950,2004,2026):
  r=json.loads(fetch("/api/ranking?year="+str(year)));assert r["year"]==year and r["total"]==sum(r["counts"].values())
 for path in ("/api/games/ranking?year=2004","/api/games/analytics/round"):
  try:fetch(path);raise AssertionError(path)
  except urllib.error.HTTPError as e:assert e.code==503,path
 print("PASS live combined routes, APIs and",len(jobs),"asset hashes",flush=True)
if __name__=="__main__":
 parser=argparse.ArgumentParser();parser.add_argument("mode",choices=("preflight","remote"));parser.add_argument("--stage",type=Path,required=True);a=parser.parse_args()
 (preflight if a.mode=="preflight" else verify)(a.stage/"public")
