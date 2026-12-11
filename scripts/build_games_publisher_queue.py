"""Group missing fixed-game artwork by recorded historical publisher.
Publisher metadata is a research lead, not proof of present ownership.
"""
import csv,json
from collections import defaultdict,Counter
from pathlib import Path
ROOT=Path("data/games/curation")
DATA=Path("data/games/catalog")
POLICIES=[
 {"publisher":"Square Enix","url":"https://www.square-enix-games.com/en_US/documents/live-streaming-and-video-image-posting-guidelines-for-final-fantasy-vii-rebirth","scope":"Final Fantasy VII Rebirth only: official site art and fan kits; legal notices, noncommercial, outside Japan; cross-publisher use needs review","status":"conditional_review"},
 {"publisher":"Square Enix","url":"https://www.square-enix-games.com/en_GB/documents/chrono-trigger-guidelines-for-livestreaming-and-posting-videos-images","scope":"Chrono Trigger: specified images, individual noncommercial sites, required notices; no general cover grant","status":"conditional_review"},
 {"publisher":"Square Enix","url":"https://www.square-enix-games.com/en_GB/documents/nier-automata-and-nier-replicant-ver-1-22474487139-guidelines-for-livestreaming-and-posting-video-images-of-nier-series-titles","scope":"NieR series named editions; restrictions on combining content outside series; do not activate for cross-publisher portal without confirmation","status":"restricted_review"},
 {"publisher":"Electronic Arts","url":"https://help.ea.com/en/articles/security-and-rules/ea-content-policy/","scope":"Personal fan sites permitted conditionally; no endorsement, third-party licensed content or combining with third-party products/brands; explicit disclaimer","status":"restricted_review"},
 {"publisher":"CD Projekt Red","url":"https://www.cdprojektred.com/en/fan-content","scope":"Noncommercial fan pages and captured screenshots; no blanket retail packaging grant; other right holders must consent","status":"conditional_review"},
 {"publisher":"Mojang","url":"https://www.minecraft.net/en-us/usage-guidelines","scope":"Original gameplay captures subject to guidelines; official product packaging and marketing art not granted for publications","status":"conditional_review"},
 {"publisher":"PlayStation","url":"https://www.playstation.com/en-nz/legal/website-terms-of-use/","scope":"General website content terms do not authorize reuse in third-party websites/databases; separate fan kits or permission required","status":"restricted_review"},
 {"publisher":"Bethesda","url":"https://bethesda.net/en-US/news/bethesda-video-policy","scope":"Fan video policy; not an unrestricted cover licence","status":"restricted_review"},
 {"publisher":"Larian Studios","url":"https://larian.com/fan-content-policy","scope":"Fan creation rules; separate BG3 terms; verify scope before using official artwork","status":"conditional_review"}]
def main():
 targets=[r for r in json.loads((ROOT/"media-priority-missing.json").read_text(encoding="utf-8")) if r["role"]=="fixed"]
 ids={r["id"] for r in targets};raw={}
 for f in DATA.glob("*.csv"):
  if not f.stem.isdigit():continue
  with f.open(encoding="utf-8-sig",newline="") as stream:
   for row in csv.DictReader(stream):
    if row["id"] in ids:
     assert row["id"] not in raw
     raw[row["id"]]=row
 groups=defaultdict(list);missing=[];games=[]
 for t in targets:
  r=raw.get(t["id"],{})
  pubs=json.loads(r.get("publishers","[]"))
  pubs=[p for p in pubs if isinstance(p,dict) and p.get("id") and p.get("name")]
  entry={k:t[k] for k in ("id","year","title","current_visual","igdb","steam")}
  entry["historical_publishers"]=pubs
  entry["rights_status"]="needs_current_rightsholder"
  games.append(entry)
  if not pubs:missing.append(entry["id"])
  for p in pubs:groups[(p["id"],p["name"])].append({"id":t["id"],"year":t["year"],"title":t["title"]})
 result=[{"publisher_id":q,"publisher":n,"titles":rows,"count":len(rows),"status":"research_lead"} for (q,n),rows in groups.items()]
 result.sort(key=lambda r:(-r["count"],r["publisher"],r["publisher_id"]))
 report={"checked_at":"2026-12-11","fixed_targets":len(targets),"with_historical_publisher":len(targets)-len(missing),"without_historical_publisher":missing,"publisher_groups":result,"policy_references":POLICIES,"games":games,"note":"A game may be linked to multiple publishers. Counts overlap; neither historical publisher nor public policy alone proves current artwork rights. No outreach sent, no automatic approval."}
 assert len(games)==len(ids) and all(t["id"] in ids for g in result for t in g["titles"])
 (ROOT/"publisher-artwork-queue.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 print("Fixed targets",len(targets),"with historical publisher",len(targets)-len(missing),"groups",len(result))
 print(json.dumps([(g["publisher"],g["count"]) for g in result[:12]],ensure_ascii=True))
if __name__=="__main__":main()

