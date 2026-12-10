"""Prioritize missing media by actual preview fixed tiers, launch shortlist, and decade."""
import json,csv
from pathlib import Path
from collections import Counter
ROOT=Path("data/games/curation")
GAMES=Path("public/games")
def load(p):return json.loads(p.read_text(encoding="utf-8-sig"))
def main():
 index=load(GAMES/"catalog-index.json")
 media=load(ROOT/"reviewed-preview-media.json")
 queue={r["id"]:r for r in load(ROOT/"media-work-queue.json")}
 annual=[];missing=[];totals=Counter()
 for y in index["years"]:
  rows=load(GAMES/"catalog"/index["version"]/f"{y}.json")
  short={r["id"]:r for r in load(ROOT/"release-review"/f"{y}.json")["shortlist"]}
  fixed=[r for r in rows if r["tier"]=="fixed"]
  covers=[r for r in rows if r["id"] in media]
  a={"year":y,"candidates":len(rows),"fixed":len(fixed),"fixed_with_media":sum(r["id"] in media for r in fixed),"media":len(covers),"covers_or_key_art":sum(media[r["id"]]["kind"] in ("cover","key_art") for r in covers),"screenshots":sum(media[r["id"]]["kind"]=="screenshot" for r in covers),"photos":sum(media[r["id"]]["kind"]=="historical_image" for r in covers),"logos":sum(media[r["id"]]["kind"]=="logo" for r in covers),"fixed_with_nonlogo":sum(r["id"] in media and media[r["id"]]["kind"]!="logo" for r in fixed),"shortlist":len(short),"shortlist_with_media":sum(q in media for q in short)}
  annual.append(a)
  for k,v in a.items():
   if k!="year":totals[k]+=v
  for r in rows:
   q=r["id"]
   if q in media and media[q]["kind"]!="logo":continue
   role="fixed" if r["tier"]=="fixed" else "shortlist" if q in short else "other"
   source=queue[q]
   missing.append({"year":y,"id":q,"title":r["title"],"role":role,"current_visual":"logo" if q in media else "none","lane":source["lane"],"igdb":source["igdb"],"steam":source["steam"],"reference":source["reference"],"commons_pages":source["commons_pages"]})
 decade_order={1990:0,2000:1,2010:2,1980:3,1970:4,2020:5}
 missing.sort(key=lambda r:({"fixed":0,"shortlist":1,"other":2}[r["role"]],decade_order[r["year"]//10*10],r["year"],r["id"]))
 out={"catalog":index["version"],"totals":dict(totals),"years":annual,"needs_nonlogo_by_role":dict(Counter(r["role"] for r in missing)),"years_with_media":sum(a["media"]>0 for a in annual),"years_with_five_media":sum(a["media"]>=5 for a in annual),"years_with_ten_media":sum(a["media"]>=10 for a in annual),"note":"Preview coverage, not final production approval. Prioritize fixed, then shortlist; 1990s/2000s/2010s first within each group."}
 (ROOT/"media-coverage.json").write_text(json.dumps(out,indent=2)+"\n",encoding="utf-8")
 (ROOT/"media-priority-missing.json").write_text(json.dumps(missing,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 assert totals["media"]==len(media) and len(missing)+len(media)-totals["logos"]==totals["candidates"]
 assert all(r["id"] not in media or media[r["id"]]["kind"]=="logo" for r in missing)
 print(json.dumps({k:v for k,v in out.items() if k!="years"}))
if __name__=="__main__":main()

