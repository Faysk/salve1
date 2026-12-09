"""Verify the full review pool and fail-closed production compiler."""
import json,re,sys
from pathlib import Path
from compile_games_catalog import compile_year,valid_asset
base=Path("data/games/curation")
public=Path("public/games")
m=json.loads((base/"manifest.json").read_text(encoding="utf-8"))
i=json.loads((public/"catalog-index.json").read_text(encoding="utf-8"))
assert i["prototype"] is True and i["years"]==list(range(1972,2027))
media=json.loads((base/"reviewed-preview-media.json").read_text(encoding="utf-8-sig"))
seen=set()
for y in i["years"]:
 rows=json.loads((base/"years"/f"{y}.json").read_text(encoding="utf-8"))
 preview=json.loads((public/"catalog"/i["version"]/f"{y}.json").read_text(encoding="utf-8"))
 assert len(rows)==len(preview)==i["counts"][str(y)]==m["years"][str(y)]["candidates"]
 assert preview==compile_year(y,rows,preview_media=media)
 assert sum(r["tier"]=="fixed" for r in preview)<=5
 for raw,r in zip(rows,preview):
  assert raw["id"]==r["id"] and r["id"] not in seen;seen.add(r["id"])
  assert (r["cover"] is not None)==(r["id"] in media) and raw["editorial_status"]=="pending"
 assert compile_year(y,rows,{})==[]
assert len(seen)==m["stats"]["candidates"]
sample=json.loads((base/"years"/"2004.json").read_text(encoding="utf-8"))[0]
q=sample["id"]
try:compile_year(2004,[sample],{q:{"status":"approved","year":2004}})
except ValueError:pass
else:raise AssertionError("unverified editorial approved")
asset={"status":"approved","url":"https://example.com/cover.png","source_page":"https://example.com/game","rights_evidence":"https://example.com/license","license_url":"https://example.com/license","width":300,"height":400,"credit":"Test artist","license":"TEST ONLY","reviewed_at":"2026-12-09","kind":"cover","display_allowed":True}
assert valid_asset(asset) and not valid_asset({**asset,"display_allowed":False})
approval={"year":2004,"status":"approved","identity_verified":True,"release_verified":True,"evidence":["https://example.com/game"],"tier":"fixed","asset":asset}
assert compile_year(2004,[sample],{q:approval})[0]["cover"]["share_allowed"] is False
for patch in ({"asset":{**asset,"url":"javascript:alert(1)"}},{"reference":"https://example.com/game"},{"release_verified":False}):
 try:compile_year(2004,[sample],{q:{**approval,**patch}})
 except ValueError:pass
 else:raise AssertionError("invalid approval accepted")
print(f"PASS: {len(seen)} candidate identities, 55 years, deterministic preview, production rejection tests")


