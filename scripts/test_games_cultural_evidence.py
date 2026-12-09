import json
from pathlib import Path
from collections import Counter
p=Path("data/games/curation")
e=json.loads((p/"cultural-evidence.json").read_text(encoding="utf-8"))
rows={r["id"]:r for f in (p/"years").glob("*.json") for r in json.loads(f.read_text(encoding="utf-8"))}
queue={r["id"]:r for r in json.loads((p/"media-work-queue.json").read_text(encoding="utf-8"))}
assert len(rows)==len(queue)==json.loads((p/'manifest.json').read_text(encoding='utf-8'))['stats']['candidates']
assert len(e["entries"])==50
matched=[r for r in e["entries"] if r["id"]]
assert len(matched)==43 and sum(not r["already_candidate"] for r in matched)==22
for r in matched:
 g=rows[r["id"]]
 assert g["year"]==r["year"] and r["kind"] in g["reasons"] and any(x["kind"]==r["kind"] for x in g["cultural_evidence"])
 assert g["editorial_status"]=="pending" and queue[r["id"]]["priority"] in ("P0","P1")
 if r.get("edition_review") or r["kind"]=="brazil_publisher_history":assert "cultural_edition_review" in g["flags"]
 if r["kind"]=="publisher_sales":assert r["units"]>0 and r["as_of"] and r["scope"]
assert rows["Q544071"]["year"]==1997 and rows["Q494010"]["year"]==2001 and rows["Q477199"]["year"]==2003
assert len([r for r in e["entries"] if not r["id"]])==7
print("PASS cultural evidence: 43 exact review matches, 22 additions, 7 unresolved, separate signals, edition flags, media priorities")

