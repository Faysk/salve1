"""Compile game preview or approved production pool. Never promote pending rows."""
import argparse,json,re,hashlib
from pathlib import Path
from urllib.parse import urlparse
ROOT=Path("data/games/curation")
YEARS=range(1972,2027)
def https(value):
 if not isinstance(value,str):return False
 try:
  p=urlparse(value);return p.scheme=="https" and bool(p.hostname) and p.username is None and p.password is None
 except ValueError:return False
def valid_asset(a):
 return isinstance(a,dict) and a.get("status")=="approved" and all(https(a.get(k)) for k in ("url","source_page","rights_evidence","license_url")) and all(type(a.get(k)) is int and a[k]>0 for k in ("width","height")) and all(isinstance(a.get(k),str) and a[k].strip() for k in ("credit","license","reviewed_at","kind")) and a["kind"] in ("cover","key_art","historical_image","logo","screenshot") and a.get("display_allowed") is True
def compile_year(year,source,approved=None,preview_media=None):
 rows=[];ids=set();fixed=0
 for r in source:
  q=r["id"]
  if q in ids or not re.fullmatch(r"[QM][1-9]\d{0,14}",q) or r["year"]!=year or not r["title"].strip():raise ValueError("identity "+q)
  ids.add(q)
  if approved is None:
   tier="fixed" if r["nomination_order"] is not None and fixed<5 else "rotation"
   cover=None;reference=r["references"].get("wikidata") or r["references"]["mobygames"]
   asset=(preview_media or {}).get(q)
   if asset is not None:
    if not valid_asset(asset) or not https(asset.get("license_url")):raise ValueError("preview asset "+q)
    cover={k:asset[k] for k in ("url","width","height","credit","source_page","license","license_url","rights_evidence")};cover["share_allowed"]=False;cover["kind"]=asset["kind"];cover.update({"background":asset["background"]} if asset["kind"]=="logo" and asset.get("background") in ("light","dark") else {})
  else:
   v=approved.get(q)
   if v is None:continue
   if v.get("year")!=year or v.get("status")!="approved" or not v.get("identity_verified") or not v.get("release_verified") or not isinstance(v.get("evidence"),list) or not v["evidence"] or not all(https(u) for u in v["evidence"]):raise ValueError("editorial review "+q)
   if v.get("tier") not in ("fixed","rotation") or not valid_asset(v.get("asset")):raise ValueError("media or tier "+q)
   tier=v["tier"];asset=v["asset"];cover={k:asset[k] for k in ("url","width","height")}
   reference=v.get("reference")
   if reference is not None and (not https(reference) or v.get("reference_verified") is not True):raise ValueError("reference "+q)
   cover["credit"]=asset["credit"];cover["source_page"]=asset["source_page"];cover["license"]=asset["license"];cover["license_url"]=asset["license_url"];cover["rights_evidence"]=asset["rights_evidence"];cover["share_allowed"]=asset.get("share_allowed") is True;cover["kind"]=asset["kind"];cover.update({"background":asset["background"]} if asset["kind"]=="logo" and asset.get("background") in ("light","dark") else {})
  fixed+=tier=="fixed"
  if fixed>5:raise ValueError("too many fixed")
  rows.append({"id":q,"title":r.get("display_title",r["title"]),"tier":tier,"reference":reference,"cover":cover})
 return rows
def main():
 p=argparse.ArgumentParser();p.add_argument("--out",type=Path,default=Path("public/games"));p.add_argument("--approval",type=Path);p.add_argument("--version",default="v5-review");p.add_argument("--short-years",type=Path);a=p.parse_args()
 if not re.fullmatch(r"v[0-9]+(?:-[a-z0-9]+)*",a.version):raise ValueError("version")
 approved=None
 if a.approval:
  approved=json.loads(a.approval.read_text(encoding="utf-8-sig"))
  if not isinstance(approved,dict) or not approved:raise ValueError("no approved records")
  if a.out.resolve()==Path("public/games").resolve():raise ValueError("production compiler must use staging directory")
 media_path=ROOT/"reviewed-preview-media.json"
 preview_media=json.loads(media_path.read_text(encoding="utf-8-sig")) if media_path.exists() and approved is None else None
 pools={y:compile_year(y,json.loads((ROOT/"years"/f"{y}.json").read_text(encoding="utf-8")),approved,preview_media) for y in YEARS}
 if approved is not None:
  emitted={r["id"] for rows in pools.values() for r in rows}
  if emitted!=set(approved):raise ValueError("unknown approval IDs")
  if any(not rows for rows in pools.values()):raise ValueError("missing approved years")
  if "review" in a.version or "prototype" in a.version:raise ValueError("production version must not be a preview")
 target=a.out/"catalog"/a.version;target.mkdir(parents=True,exist_ok=True)
 index={"version":a.version,"prototype":approved is None,"years":[y for y in YEARS if pools[y]],"counts":{str(y):len(pools[y]) for y in YEARS}}
 if approved is not None:
  index["approval_sha256"]=hashlib.sha256(a.approval.read_bytes()).hexdigest()
  index["short_years"]=json.loads(a.short_years.read_text(encoding="utf-8-sig")) if a.short_years else {}
  index["rankingEnabled"]=False
 for y,rows in pools.items():
  (target/f"{y}.json").write_text(json.dumps(rows,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
 (a.out/"catalog-index.json").write_text(json.dumps(index,indent=2)+"\n",encoding="utf-8")
 if approved is not None:
  from verify_games_release import verify
  verify(a.out,a.approval)
 print(json.dumps({"prototype":index["prototype"],"years":len(index["years"]),"rows":sum(index["counts"].values())}))
if __name__=="__main__":main()


