"""Explicit public-preview packaging, separate from the final release approval gate."""
import argparse,hashlib,json,shutil,re,subprocess
from pathlib import Path
from compile_games_catalog import compile_year,ROOT,YEARS
def load(p):return json.loads(p.read_text(encoding="utf-8-sig"))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def build(out):
 assert not out.exists(),"Use a fresh staging directory"
 root=Path.cwd();public=root/"public";g=public/"games"
 index=load(g/"catalog-index.json")
 assert index["prototype"] is True and index["years"]==list(YEARS)
 assert re.fullmatch(r"v[0-9]+-review",index["version"])
 media=load(ROOT/"reviewed-preview-media.json");seen=set();count=0
 for y in YEARS:
  rows=load(g/"catalog"/index["version"]/f"{y}.json")
  assert rows==compile_year(y,load(ROOT/"years"/f"{y}.json"),preview_media=media)
  assert len(rows)==index["counts"][str(y)] and rows
  for r in rows:
   assert r["id"] not in seen;seen.add(r["id"])
   if r["cover"]:
    assert r["id"] in media and r["cover"]["share_allowed"] is False
    assert r["cover"]["url"].startswith(("https://thumb.wikimedia.org/","https://upload.wikimedia.org/"))
    count+=1
 assert count==len(media)
 # Keep music byte-identical to current release manifest.
 music=load(public/"release.json")
 actual={p.name:p.read_bytes() for p in public.iterdir() if p.is_file() and p.name!="release.json" and not p.name.startswith("_")}
 assert set(actual)==set(music["files"])
 for name,b in actual.items():
  expected=music["files"][name]
  if hashlib.sha256(b).hexdigest()!=expected:
   b=b.replace(b"\r\n",b"\n")
   assert hashlib.sha256(b).hexdigest()==expected,name
   actual[name]=b
 out.mkdir(parents=True)
 dst=out/"public";dst.mkdir()
 for p in public.iterdir():
  if p.is_file():
   if p.name in actual:(dst/p.name).write_bytes(actual[p.name])
   else:shutil.copy2(p,dst/p.name)
 target=dst/"games";target.mkdir()
 for p in g.iterdir():
  if p.is_file():shutil.copy2(p,target/p.name)
 shutil.copytree(g/"catalog"/index["version"],target/"catalog"/index["version"])
 index.update(publicPreview=True,rankingEnabled=False,analyticsEnabled=False)
 (target/"catalog-index.json").write_text(json.dumps(index,indent=2)+"\n",encoding="utf-8")
 page=target/"index.html";html=page.read_text(encoding="utf-8")
 assert '<meta name="robots" content="noindex">' in html
 assert "Pr\u00e9via p\u00fablica" in html
 for name in ("worker.js","games-ranking.mjs","games-analytics.mjs","champion-ranking.mjs"):shutil.copy2(root/name,out/name)
 cfg=load(root/"wrangler.json");assert cfg["name"]=="salve1" and cfg["routes"]==[{"pattern":"salve1.faysk.dev","custom_domain":True}]
 assert not cfg.get("triggers")
 cfg["vars"]={**cfg.get("vars",{}),"GAMES_PUBLIC_PREVIEW":"1","GAMES_RANKING_ENABLED":"0","GAMES_ANALYTICS_ENABLED":"0","GAMES_ANALYTICS_RETENTION_ENABLED":"0"}
 (out/"wrangler.json").write_text(json.dumps(cfg,indent=2)+"\n",encoding="utf-8")
 files={p.relative_to(target).as_posix():sha(p) for p in sorted(target.rglob("*")) if p.is_file()}
 release={"mode":"public-preview","source_commit":subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip(),"catalog":index["version"],"years":55,"candidates":len(seen),"reviewed_media":count,"music_version":music["version"],"files":files}
 (target/"release.json").write_text(json.dumps(release,indent=2)+"\n",encoding="utf-8")
 print(json.dumps({k:v for k,v in release.items() if k!="files"}))
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--out",required=True,type=Path);p.add_argument("--public-preview",action="store_true");a=p.parse_args()
 if not a.public_preview:raise SystemExit("Explicit --public-preview required. Final release gate unchanged.")
 raise SystemExit("Standalone deployment packaging retired: use scripts/build_multicategory.py on the integrated portal branch. Import build() only from the combined builder.")

