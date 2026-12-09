"""Annual readiness, not a production approval or popularity ranking."""
import json
from pathlib import Path
from collections import Counter
ROOT=Path("data/games/curation")
def main():
 media=json.loads((ROOT/"reviewed-preview-media.json").read_text(encoding="utf-8-sig"))
 rows=[];total=Counter()
 for y in range(1972,2027):
  pool=json.loads((ROOT/"years"/f"{y}.json").read_text(encoding="utf-8"))
  approved=[r for r in pool if r["id"] in media]
  nominated=[r for r in pool if r["nomination_order"] is not None]
  fixed=nominated[:5];n=len(pool);covers=sum(media[r["id"]]["kind"] in ("cover","key_art") for r in approved)
  early=sum(media[r["id"]]["kind"]=="historical_image" for r in approved)
  display_candidates=covers+(early if y<1980 else 0)
  flagged=sum(bool(r.get("flags")) for r in pool)
  item={"year":y,"candidates":n,"editorial_nominations":len(nominated),"scored":sum(r["quality_score"] is not None for r in pool),"flagged_for_review":flagged,"preview_media":len(approved),"cover_or_key_art":covers,"historical_image":early,"media_eligible_kind":display_candidates,"fixed_proposals":len(fixed),"fixed_proposals_with_preview_media":sum(r["id"] in media for r in fixed),"minimum_release_pool_gap":max(0,10-display_candidates),"rotation_target_gap":max(0,15-display_candidates),"ready_for_release":False,"note":"Media reviewed for preview only; separate editorial/production approval required."}
  rows.append(item);total["candidate_count"]+=n;total["media_count"]+=len(approved);total["media_kind_gap_to_minimum"]+=item["minimum_release_pool_gap"];total["media_kind_gap_to_rotation_target"]+=item["rotation_target_gap"];total["years_with_media"]+=bool(approved);total["years_without_five_nominations"]+=len(nominated)<5;total["years_with_fewer_than_ten_candidates"]+=n<10;total["years_with_at_least_ten_eligible_media"]+=display_candidates>=10
 out={"status":"not_release_approved","rotation_target":15,"minimum_regular_year_pool":10,"summary":dict(total),"years":rows,"note":"15 is a planning target for variety; minimum gate remains 10 with explicit early-year exceptions. Preview media are not production approvals."}
 (ROOT/"annual-readiness.json").write_text(json.dumps(out,indent=2)+"\n",encoding="utf-8")
 print(json.dumps(out["summary"]))
 print("Sparse candidate years:",[r["year"] for r in rows if r["candidates"]<10])
 print("Fewer than five editorial nominations:",[r["year"] for r in rows if r["editorial_nominations"]<5])
if __name__=="__main__":main()

