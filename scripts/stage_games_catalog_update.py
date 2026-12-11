"""Stage a catalog-only Games update on a verified live multicategory baseline."""
import argparse,concurrent.futures,hashlib,json,re,shutil,subprocess,urllib.request
from pathlib import Path
from compile_games_catalog import compile_year,ROOT,YEARS
BASE="https://salve1.faysk.dev"
def load(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def write(p,obj):p.write_text(json.dumps(obj,indent=2)+"\n",encoding="utf-8",newline="\n")
def fetch(path):
 req=urllib.request.Request(BASE+"/"+path,headers={"Accept-Encoding":"identity","Cache-Control":"no-cache","User-Agent":"Salve1 combined verifier"})
 with urllib.request.urlopen(req,timeout=12) as res:return res.read()
def local_files(p):return {f.relative_to(p).as_posix():sha(f.read_bytes()) for f in p.rglob("*") if f.is_file()}
def baseline_check(p):
 music=load(p/"release.json");portal=load(p/"portal-release.json");games=load(p/"games/release.json")
 for name,data in [("release.json",music),("portal-release.json",portal),("games/release.json",games)]:
  assert json.loads(fetch(name))==data,name+" live changed"
 assert games["mode"]=="public-preview"
 expected={**music["files"],**{"games/"+k:v for k,v in games["files"].items()},**portal["files"]}
 for name,want in expected.items():assert sha((p/name).read_bytes())==want,name+" baseline digest"
 def check(pair):
  name,want=pair
  if not name.endswith(".html"):assert sha(fetch(name))==want,name+" remote digest"
 with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:list(ex.map(check,expected.items()))
 allowed=set(expected)|{"_headers","portal-release.json","release.json","games/release.json"}
 assert set(local_files(p))<=allowed,"unexpected baseline paths"
 return music,portal,games
def stage(source,baseline,out,layout=False):
 assert not out.exists() and baseline.resolve()!=out.resolve()
 p=baseline/"public";g=source/"public/games";music,portal,old=baseline_check(p)
 idx=load(g/"catalog-index.json")
 assert idx["prototype"] is True and idx["years"]==list(YEARS)
 assert re.fullmatch(r"v[0-9]+-review",idx["version"]) and idx["version"]!=old["catalog"]
 assert int(idx["version"].split("-")[0][1:])>int(old["catalog"].split("-")[0][1:])
 media=load(ROOT/"reviewed-preview-media.json");seen=set();count=0
 for y in YEARS:
  rows=load(g/"catalog"/idx["version"]/f"{y}.json")
  assert rows==compile_year(y,load(ROOT/"years"/f"{y}.json"),preview_media=media)
  prev=load(p/"games/catalog"/old["catalog"]/f"{y}.json")
  assert {r["id"] for r in prev}<={r["id"] for r in rows}
  assert {r["id"] for r in prev if r["tier"]=="fixed"}=={r["id"] for r in rows if r["tier"]=="fixed"}
  assert len(rows)==idx["counts"][str(y)]
  for r in rows:
   assert r["id"] not in seen;seen.add(r["id"])
   if r["cover"]:
    assert r["id"] in media and r["cover"]["share_allowed"] is False and r["cover"]["url"].startswith(("https://thumb.wikimedia.org/","https://upload.wikimedia.org/"))
    count+=1
 assert count==len(media)
 # Only catalog data changes. Require every runtime file in source to match baseline,
 # except HTML shared navigation and Windows checkout newline normalization.
 for name in old["files"]:
  if name.startswith("catalog/") or name in ("catalog-index.json","index.html"):continue
  a=(g/name).read_bytes();b=(p/"games"/name).read_bytes()
  if name=="games.css" and layout:
   assert a.decode("utf-8-sig").replace("\r\n","\n").startswith(b.decode("utf-8-sig").replace("\r\n","\n").rstrip()),"layout must append to live stylesheet"
   continue
  assert a==b or (name.endswith((".mjs",".css",".svg",".js")) and a.decode("utf-8-sig").replace("\r\n","\n")==b.decode("utf-8-sig").replace("\r\n","\n")),name+" runtime changed"
 cfg=load(baseline/"wrangler.json")
 assert cfg["name"]=="salve1" and cfg["vars"]=={"GAMES_PUBLIC_PREVIEW":"1","GAMES_RANKING_ENABLED":"0","GAMES_ANALYTICS_ENABLED":"0","GAMES_ANALYTICS_RETENTION_ENABLED":"0","CHAMPION_RANKING_ENABLED":"1"} and not cfg.get("triggers")
 out.mkdir(parents=True)
 for name in ("worker.js","games-ranking.mjs","games-analytics.mjs","champion-ranking.mjs","wrangler.json"):shutil.copy2(baseline/name,out/name)
 def ignore(path,names):return ["catalog"] if Path(path).resolve()==(p/"games").resolve() else []
 dst=out/"public";shutil.copytree(p,dst,ignore=ignore)
 target=dst/"games"
 if layout:(target/"games.css").write_bytes((g/"games.css").read_bytes())
 shutil.copytree(g/"catalog"/idx["version"],target/"catalog"/idx["version"])
 idx.update(publicPreview=True,rankingEnabled=False,analyticsEnabled=False)
 write(target/"catalog-index.json",idx)
 files=local_files(target);files.pop("release.json")
 release={**old,"source_commit":subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip(),"catalog":idx["version"],"candidates":len(seen),"reviewed_media":count,"files":files}
 write(target/"release.json",release)
 portal["files"]["games/release.json"]=sha((target/"release.json").read_bytes())
 if layout and "games/games.css" in portal["files"]:portal["files"]["games/games.css"]=sha((target/"games.css").read_bytes())
 write(dst/"portal-release.json",portal)
 def unaffected(p):return {k:v for k,v in local_files(p).items() if not (k.startswith("games/catalog/") or k in ("games/catalog-index.json","games/release.json","portal-release.json") or (layout and k=="games/games.css"))}
 assert unaffected(p)==unaffected(dst),"unrelated asset changed"
 print(json.dumps({k:v for k,v in release.items() if k!="files"}))
 print("PASS Games catalog"+(" and CSS" if layout else "")+" stage; all other assets unchanged")
if __name__=="__main__":
 a=argparse.ArgumentParser();a.add_argument("--baseline",type=Path,required=True);a.add_argument("--out",type=Path,required=True);a.add_argument("--layout",action="store_true");args=a.parse_args();stage(Path.cwd(),args.baseline,args.out,args.layout)

