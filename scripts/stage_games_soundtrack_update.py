"""Stage the V19 Games runtime update on an exact live portal snapshot.
Catalog and unrelated files stay byte-identical.
"""
import argparse,json,shutil,subprocess
from pathlib import Path
from stage_games_catalog_update import baseline_check,local_files,sha,write,load
CHANGED=("app.mjs","games.css","soundtrack.mjs")
def stage(baseline,out):
 assert not out.exists() and baseline.resolve()!=out.resolve()
 p=baseline/"public";g=Path("public/games")
 music,portal,old=baseline_check(p)
 assert old["catalog"]=="v17-review" and old["reviewed_media"]==74
 assert old.get("ui_version")=="v18-soundtrack" and old.get("soundtrack_tracks")==7
 for name in CHANGED:
  previous=subprocess.check_output(["git","show","44dfd3e:public/games/"+name])
  assert previous.replace(b"\r\n",b"\n")==(p/"games"/name).read_bytes().replace(b"\r\n",b"\n"),name+" runtime changed"
 cfg=load(baseline/"wrangler.json")
 assert cfg["name"]=="salve1" and cfg["vars"]=={"GAMES_PUBLIC_PREVIEW":"1","GAMES_RANKING_ENABLED":"0","GAMES_ANALYTICS_ENABLED":"0","GAMES_ANALYTICS_RETENTION_ENABLED":"0","CHAMPION_RANKING_ENABLED":"1"} and not cfg.get("triggers")
 out.mkdir(parents=True)
 for name in ("worker.js","games-ranking.mjs","games-analytics.mjs","champion-ranking.mjs","wrangler.json"):shutil.copy2(baseline/name,out/name)
 dst=out/"public";shutil.copytree(p,dst)
 target=dst/"games"
 for name in CHANGED:shutil.copy2(g/name,target/name)
 files=local_files(target);files.pop("release.json")
 release={**old,"source_commit":subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip(),"ui_version":"v19-soundtrack","soundtrack_tracks":12,"files":files}
 write(target/"release.json",release)
 portal["files"]["games/release.json"]=sha((target/"release.json").read_bytes())
 for name in CHANGED:
  if "games/"+name in portal["files"]:portal["files"]["games/"+name]=files[name]
 write(dst/"portal-release.json",portal)
 def unaffected(p):return {k:v for k,v in local_files(p).items() if k not in {"games/"+n for n in CHANGED+("release.json",)}|{"portal-release.json"}}
 assert unaffected(p)==unaffected(dst),"unrelated asset changed"
 print("PASS runtime-only stage; entire catalog and unrelated assets unchanged")
 print(json.dumps({k:v for k,v in release.items() if k!="files"}))
if __name__=="__main__":
 a=argparse.ArgumentParser();a.add_argument("--baseline",type=Path,required=True);a.add_argument("--out",type=Path,required=True);args=a.parse_args();stage(args.baseline,args.out)

