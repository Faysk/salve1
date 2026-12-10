"""Fail-closed release gate for the Games public subtree."""
import json,re,hashlib
from pathlib import Path
from compile_games_catalog import compile_year,ROOT,YEARS
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_text(encoding="utf-8-sig"))
def verify(games,approval_path,*,curation=ROOT):
 index=load(games/"catalog-index.json")
 if index.get("prototype") is not False:raise ValueError("Games prototype must not be deployed")
 version=index.get("version","")
 if not re.fullmatch(r"v[0-9]+(?:-[a-z0-9]+)*",version) or any(t in version for t in ("review","prototype")):raise ValueError("invalid production version")
 if index.get("years")!=list(YEARS):raise ValueError("incomplete years")
 approvals=load(approval_path)
 if not isinstance(approvals,dict) or not approvals:raise ValueError("approval manifest required")
 if index.get("approval_sha256")!=digest(approval_path):raise ValueError("approval hash mismatch")
 catalog=games/"catalog";versions={p.name for p in catalog.iterdir() if p.is_dir()}
 if versions!={version}:raise ValueError("remove review/obsolete versions from production staging")
 files={p.name for p in (catalog/version).iterdir() if p.is_file()}
 if files!={f"{y}.json" for y in YEARS}:raise ValueError("catalog file set")
 seen=set();short=[]
 exceptions=index.get("short_years",{})
 if not isinstance(exceptions,dict):raise ValueError("short-year exceptions")
 for y in YEARS:
  source=load(curation/"years"/f"{y}.json")
  expected=compile_year(y,source,approvals)
  path=catalog/version/f"{y}.json";rows=load(path)
  if rows!=expected or not rows or index.get("counts",{}).get(str(y))!=len(rows):raise ValueError(f"{y}: approved catalog mismatch")
  if len(rows)<10:
   reason=exceptions.get(str(y))
   if y>=1980 or not isinstance(reason,str) or len(reason.strip())<30:raise ValueError(f"{y}: insufficient candidates")
   short.append(str(y))
  fixed=sum(r["tier"]=="fixed" for r in rows)
  if fixed!=min(5,len(rows)):raise ValueError(f"{y}: expected five fixed (or all for very short year)")
  for r in rows:
   q=r["id"]
   if q in seen:raise ValueError("duplicate identity across years")
   seen.add(q)
   a=approvals[q]["asset"]
   if a["kind"]=="screenshot":raise ValueError(f"{q}: screenshot requires explicit production policy review")
   if a["kind"]=="logo":raise ValueError(f"{q}: logo alone is not a production cover")
   if a["kind"]=="historical_image" and y>=1980:raise ValueError(f"{q}: historical photo requires explicit policy review")
   if not a.get("rights_evidence") or not a.get("license_url"):raise ValueError("missing rights evidence")
 if seen!=set(approvals) or set(exceptions)!=set(short):raise ValueError("unused approval/exception")
 return {"years":55,"approved":len(seen),"short_years":short}
if __name__=="__main__":
 import argparse
 p=argparse.ArgumentParser();p.add_argument("--games",type=Path,default=Path("public/games"));p.add_argument("--approval",type=Path,default=ROOT/"production-approvals.json");a=p.parse_args()
 print(json.dumps(verify(a.games,a.approval)))

