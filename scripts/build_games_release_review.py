"""Prioritized editorial review list; never used as production approval."""
import json
from pathlib import Path
from collections import Counter
ROOT=Path("data/games/curation")
TARGET=15
HARD={"current_year_release_unconfirmed","early_access_review","release_type_review","cultural_edition_review","non_game_review"}
def family(r):
 names=" ".join(p.get("name","").casefold() for p in r.get("platforms",[]))
 families=set()
 if any(k in names for k in ("arcade","atari 2600","magnavox")):families.add("arcade_early")
 if any(k in names for k in ("playstation","xbox","nintendo","game boy","mega drive","master system","dreamcast","saturn","super famicom","snes","wii","switch","sega")):families.add("console")
 if any(k in names for k in ("windows","dos","linux","macos","amiga","commodore","apple ii","zx spectrum","mainframe","pdp","pc-")):families.add("computer")
 if any(k in names for k in ("android","ios","mobile","windows phone","browser")):families.add("mobile_browser")
 return sorted(families) or ["unknown"]
def priority(r):
 reasons=set(r["reasons"])
 cultural=set(x["kind"] for x in r.get("cultural_evidence",[]))
 return (int("editorial_nomination" in reasons),len(cultural),int("museum_recognition" in reasons),int("critic" in reasons)+int("steam_reach" in reasons)+int("wiki_attention" in reasons),r["quality_score"] or 0,r["steam_reviews"] or 0)
def shortlist(rows,media):
 # Editorial nominations are not automatically approved. Keep risky records visible in a separate queue.
 available=[r for r in rows if not HARD.intersection(r.get("flags",[]))]
 deferred=[r for r in rows if HARD.intersection(r.get("flags",[]))]
 chosen=[]
 noms=sorted((r for r in available if r["nomination_order"] is not None),key=lambda r:r["nomination_order"])
 chosen.extend(noms[:5])
 fixed_ids={r["id"] for r in chosen}
 while len(chosen)<min(TARGET,len(available)):
  used={r["id"] for r in chosen}
  coverage=Counter(f for r in chosen for f in family(r))
  remaining=[r for r in available if r["id"] not in used]
  def key(r):
   p=priority(r)
   # Give every represented family a chance, but do not override the remaining named classics.
   novelty=int(any(coverage[f]==0 for f in family(r) if f!="unknown"))
   return (-p[0],-novelty,-p[1],-p[2],-p[3],-p[4],-p[5],r["id"])
  chosen.append(min(remaining,key=key))
 def item(r,role):
  return {"id":r["id"],"title":r.get("display_title",r["title"]),"review_role":role,"evidence_lanes":r["reasons"],"quality_score":r["quality_score"],"platform_families":family(r),"flags":r["flags"],"preview_media":r["id"] in media,"production_approved":False}
 return [item(r,"fixed_review" if r["id"] in fixed_ids else "rotation_review") for r in chosen],[item(r,"deferred_identity_or_release") for r in deferred]
def main():
 media=json.loads((ROOT/"reviewed-preview-media.json").read_text(encoding="utf-8-sig"))
 target=ROOT/"release-review";target.mkdir(exist_ok=True)
 counts=Counter();annual={}
 for y in range(1972,2027):
  rows=json.loads((ROOT/"years"/f"{y}.json").read_text(encoding="utf-8"))
  chosen,deferred=shortlist(rows,media)
  nfixed=sum(r["review_role"]=="fixed_review" for r in chosen)
  d={"year":y,"status":"editorial_review_only","target":TARGET,"proposed_fixed":nfixed,"shortlist":chosen,"deferred":deferred,"missing_to_target":max(0,TARGET-len(chosen)),"missing_to_minimum":max(0,10-len(chosen)),"missing_fixed_nominations":max(0,5-nfixed)}
  (target/f"{y}.json").write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
  annual[str(y)]={k:d[k] for k in ("proposed_fixed","missing_to_target","missing_to_minimum","missing_fixed_nominations")}
  annual[str(y)].update(candidates=len(chosen),deferred=len(deferred),with_preview_media=sum(r["preview_media"] for r in chosen))
  counts["shortlist"]+=len(chosen);counts["deferred"]+=len(deferred);counts["fixed_proposals"]+=nfixed;counts["with_preview_media"]+=annual[str(y)]["with_preview_media"];counts["years_with_minimum"]+=len(chosen)>=10;counts["years_with_target"]+=len(chosen)>=15
 summary={"status":"editorial_review_only","stats":dict(counts),"years":annual,"note":"A planning queue, no production approval. Missing nominations and deferred titles must be reviewed. Platform families include later ports and are not original release platform evidence."}
 (target/"manifest.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
 print(json.dumps(summary["stats"]))
 print("Years below minimum:",[y for y,r in annual.items() if r["missing_to_minimum"]])
if __name__=="__main__":main()

