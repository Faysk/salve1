"""Preserve an already published Games edition when releasing a portal-only update.
The prior stage must match the current live manifest; never copy unverified data.
"""
import argparse,json,shutil
from pathlib import Path
from verify_multicategory import fetch,load,digest,write,norm
def preserve(stage,baseline):
 stage=stage.resolve();baseline=baseline.resolve()
 assert stage!=baseline and stage.is_dir() and baseline.is_dir()
 p=stage/"public";old=baseline/"public"
 portal=load(p/"portal-release.json");prior=load(old/"portal-release.json")
 assert prior==json.loads(fetch("/portal-release.json")),"live portal changed"
 live=load(old/"games/release.json")
 assert live==json.loads(fetch("/games/release.json")),"live Games changed"
 assert load(old/"release.json")==load(p/"release.json")==json.loads(fetch("/release.json"))
 for name,want in live["files"].items():
  assert digest((old/"games"/name).read_bytes())==want,name
 for name in ("worker.js","games-ranking.mjs","games-analytics.mjs","wrangler.json"):
  assert norm((stage/name).read_bytes())==norm((baseline/name).read_bytes()),name
 # The only intended change to Games HTML is shared anime navigation icon.
 page=(p/"games/index.html").read_bytes()
 old_page=(old/"games/index.html").read_text(encoding="utf-8")
 old_icon='<path d="m12 2 2.8 6.2L22 9l-5.3 4.7L18 21l-6-3.5L6 21l1.3-7.3L2 9l7.2-.8z"/>'
 new_icon='<path d="M2 3q10 3 20 0M3 6h18M5 10h14M7 6l-1 15M17 6l1 15M10 6v4m4-4v4"/>'
 assert old_page.replace(old_icon,new_icon)==norm(page),"unexpected Games HTML change"
 assert not (p/"games").is_symlink()
 # Only remove the newly generated Games directory from the disposable destination stage.
 shutil.rmtree(p/"games");shutil.copytree(old/"games",p/"games")
 (p/"games/index.html").write_bytes(page)
 live["files"]["index.html"]=digest(page)
 write(p/"games/release.json",live)
 for name in ("games/index.html","games/release.json"):portal["files"][name]=digest((p/name).read_bytes())
 write(p/"portal-release.json",portal)
 print("PASS preserved verified live Games",live["catalog"],live["reviewed_media"],flush=True)
if __name__=="__main__":
 a=argparse.ArgumentParser();a.add_argument("--stage",type=Path,required=True);a.add_argument("--baseline",type=Path,required=True);args=a.parse_args();preserve(args.stage,args.baseline)
