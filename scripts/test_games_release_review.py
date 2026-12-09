import json
from pathlib import Path
from build_games_release_review import shortlist,HARD,TARGET
p=Path("data/games/curation")
media=json.loads((p/"reviewed-preview-media.json").read_text(encoding="utf-8-sig"))
seen=set();count=0
for y in range(1972,2027):
 raw=json.loads((p/"years"/f"{y}.json").read_text(encoding="utf-8"))
 d=json.loads((p/"release-review"/f"{y}.json").read_text(encoding="utf-8"))
 a,b=shortlist(raw,media)
 assert d["shortlist"]==a and d["deferred"]==b
 assert len(a)<=TARGET and sum(x["review_role"]=="fixed_review" for x in a)<=5
 for r in a+b:
  assert r["id"] not in seen;seen.add(r["id"])
  assert r["production_approved"] is False
 for r in a:assert not HARD.intersection(r["flags"])
 for r in b:assert HARD.intersection(r["flags"])
 count+=len(a)
print("PASS review list:",count,"provisional candidates, 55 years, deterministic, deferred flags, no production approval")

