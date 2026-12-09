"""Deterministic media work queue, separate from approved assets."""
import csv,json,re
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse
ROOT=Path("data/games/curation")
def main():
 approved=json.loads((ROOT/"reviewed-preview-media.json").read_text(encoding="utf-8-sig"))
 rows=[];stats=Counter();annual={}
 for f in sorted((ROOT/"years").glob("*.json")):
  y=int(f.stem);annual[y]=Counter()
  games=json.loads(f.read_text(encoding="utf-8"))
  for game in games:
   q=game["id"];refs=game["references"];assets=game["media_candidates"]
   images=[a for a in assets if a["kind"]=="image"]
   logos=[a for a in assets if a["kind"]=="logo"]
   cover=[a for a in images if re.search(r"cover|box.?art|box art",a["filename"],re.I)]
   lane="approved" if q in approved else "commons_cover" if cover else "commons_image" if images else "commons_logo" if logos else "igdb" if refs.get("igdb") else "steam" if refs.get("steam") else "manual"
   a=approved.get(q)
   rows.append({"year":y,"id":q,"title":game.get("display_title",game["title"]),"priority":"P0" if game["nomination_order"] is not None else "P1" if len(game["reasons"])>=2 or game.get("cultural_evidence") else "P2","nomination_order":game["nomination_order"],"quality_score":game["quality_score"],"lane":lane,"reference":refs.get("wikidata") or refs["mobygames"],"igdb":refs.get("igdb",""),"steam":refs.get("steam",""),"commons_pages":[x["source_page"] for x in assets],"cover_candidates":[x["source_page"] for x in cover],"approved_source":a["source_page"] if a else None,"status":"approved_preview" if a else "review_required"})
   stats[lane]+=1;annual[y][lane]+=1
 order={"P0":0,"P1":1,"P2":2};lanes={"approved":0,"commons_cover":1,"commons_image":2,"commons_logo":3,"igdb":4,"steam":5,"manual":6}
 rows.sort(key=lambda r:(order[r["priority"]],lanes[r["lane"]],r["year"],r["nomination_order"] if r["nomination_order"] is not None else 999,-(r["quality_score"] or 0),r["id"]))
 assert len({r["id"] for r in rows})==len(rows)
 (ROOT/"media-work-queue.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 with (ROOT/"media-work-queue.csv").open("w",encoding="utf-8",newline="") as f:
  fields=["priority","year","id","title","lane","status","reference","igdb","steam","commons_pages","cover_candidates","approved_source"]
  w=csv.DictWriter(f,fieldnames=fields,extrasaction="ignore");w.writeheader()
  for row in rows:
   r={**row,"commons_pages":" | ".join(row["commons_pages"]),"cover_candidates":" | ".join(row["cover_candidates"])}
   if r["title"].startswith(("=","+","-","@","\t","\r")):r["title"]="'"+r["title"]
   w.writerow(r)
 summary={"total":len(rows),"lanes":dict(stats),"priority":dict(Counter(r["priority"] for r in rows)),"years":{str(y):dict(c) for y,c in annual.items()},"years_with_approved_media":sum(c["approved"]>0 for c in annual.values()),"approved_ids":sorted(approved),"note":"Discovery lanes are mutually exclusive, not permission. Only separately reviewed-preview-media records are approved for prototype display."}
 (ROOT/"media-work-summary.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
 print(json.dumps({k:v for k,v in summary.items() if k!="years"}))
if __name__=="__main__":main()

