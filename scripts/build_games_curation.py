"""Build review queues, not a publishable game pool, from pinned catalog evidence."""
import argparse,csv,json,re,unicodedata,zipfile
from collections import Counter,defaultdict
from pathlib import Path
from urllib.parse import quote
BASE=Path("data/games")
def norm(s):return " ".join(re.sub(r"[^\w]+"," ",unicodedata.normalize("NFKC",s).casefold()).split())
def n(v):return float(v or 0)
def read(p):
 with p.open(encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f))
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def main():
 a=argparse.ArgumentParser();a.add_argument("archive",type=Path);args=a.parse_args()
 out=BASE/"curation";target=out/"years";target.mkdir(exist_ok=True)
 nominations={}
 for line in (out/"editorial-nominations.txt").read_text(encoding="utf-8-sig").splitlines():
  if line.strip():
   y,*names=line.split("|");nominations[int(y)]=[t for t in names if t]
 raw={y:read(BASE/"catalog"/f"{y}.csv") for y in range(1972,2027)}
 original_counts={y:len(rows) for y,rows in raw.items()}
 source_ratings={y:{r["id"]:r for r in read(BASE/"ratings"/f"{y}.csv")} for y in raw}
 overrides=json.loads((out/"release-overrides.json").read_text(encoding="utf-8-sig"))
 identity_choices=json.loads((out/"nomination-identities.json").read_text(encoding="utf-8"))
 additions=json.loads((out/"historical-additions.json").read_text(encoding="utf-8"))
 extra={(a["year"],norm(a["title"])):a for a in additions}
 cultural=defaultdict(list)
 for e in json.loads((out/"cultural-evidence.json").read_text(encoding="utf-8"))["entries"]:
  if e.get("id"):cultural[e["id"]].append(e)
 for q,v in overrides.items():
  old,new=v["source_year"],v["game_year"];matches=[r for r in raw[old] if r["id"]==q]
  if len(matches)!=1 or not v["evidence"]:raise ValueError("override "+q)
  raw[old].remove(matches[0]);raw[new].append(matches[0]);source_ratings[new][q]=source_ratings[old].pop(q)
 assert sum(map(len,raw.values()))==sum(original_counts.values())
 ids={r["id"] for rows in raw.values() for r in rows}
 with zipfile.ZipFile(args.archive) as z:
  names=z.namelist();details={}
  for f in names:
   if "/sources/wikidata-details/games/" in f and f.endswith(".json"):
    for r in json.loads(z.read(f)):
     if r["id"] in ids:details[r["id"]]=r
  commons=json.loads(z.read(next(f for f in names if f.endswith("/sources/commons/files.json"))))
 bytitle=defaultdict(list)
 for y,rows in raw.items():
  for r in rows:bytitle[norm(r["title"])].append((y,r["id"],r["title"]))
 stats=Counter();annual={};unresolved=[];media=[];seen=set()
 for y,rows in raw.items():
  ratings=source_ratings[y]
  lookup={r["id"]:r for r in rows}; names=defaultdict(set)
  for r in rows:
   g=details.get(r["id"],{})
   aliases=[r["title"],r["title_pt"],g.get("labels",{}).get("en",""),g.get("labels",{}).get("mul","")]+g.get("aliases",{}).get("en",[])
   if r["id"] in overrides:aliases.append(overrides[r["id"]]["title"])
   for t in aliases:
    if t:names[norm(t)].add(r["id"])
  selected={};nom_order={}
  def add(q,reason):
   if q not in lookup:return
   if q not in selected:selected[q]=[]
   if reason not in selected[q]:selected[q].append(reason)
  for i,t in enumerate(nominations.get(y,[])):
   if (y,norm(t)) in extra:continue
   candidates=names[norm(t)]
   choice=identity_choices.get(f"{y}:{t}")
   if choice:
    if choice["id"] not in candidates:raise ValueError("nomination identity "+t)
    candidates={choice["id"]}
   if len(candidates)==1:
    q=next(iter(candidates));add(q,"editorial_nomination");nom_order[q]=i;stats["matched_nominations"]+=1
   else:
    unresolved.append({"year":y,"nomination":t,"reason":"ambiguous" if candidates else "not_found_in_year","same_year_ids":sorted(candidates),"exact_title_other_years":bytitle.get(norm(t),[])})
  def rkey(q):return ratings[q]
  # Retain all sparse early-year records; never present volume as historical completeness.
  if y<=1979:
   for q in lookup:add(q,"early_year_inventory")
  else:
   lanes=[
    ("critic",lambda q:n(rkey(q)["critic_score"])>0,lambda q:(-n(rkey(q)["critic_score"]),-n(rkey(q)["critic_provider_count"]),-n(rkey(q)["steam_total"]),q),15),
    ("steam_reach",lambda q:n(rkey(q)["steam_total"])>=50,lambda q:(-n(rkey(q)["steam_total"]),-n(rkey(q)["quality_score"]),q),15),
    ("steam_quality",lambda q:n(rkey(q)["steam_total"])>=500 and bool(rkey(q)["quality_score"]),lambda q:(-n(rkey(q)["quality_score"]),-n(rkey(q)["steam_total"]),q),10),
    ("wiki_attention",lambda q:n(rkey(q)["wikipedia_views_60d"])>0,lambda q:(-n(rkey(q)["wikipedia_views_60d"]),q),8),
    ("retro_reference",lambda q:bool(details.get(q,{}).get("enwiki")) and y<2000,lambda q:(-n(rkey(q)["critic_score"]),-len(json.loads(lookup[q]["external_ids"])),q),12),
   ]
   for reason,eligible,key,limit in lanes:
    for q in sorted((q for q in lookup if eligible(q)),key=key)[:limit]:add(q,reason)
   # Cover gaps in sparse years with records carrying verifiable IDs, not inferred merit.
   if len(selected)<20:
    for q in sorted(lookup,key=lambda q:(-bool(details.get(q,{}).get("enwiki")),-len(json.loads(lookup[q]["external_ids"])),q)):
     if len(selected)>=20:break
     add(q,"coverage_research")
  for q in lookup:
   for e in cultural.get(q,[]):
    if e["year"]==y:add(q,e["kind"])
  intake_path=out/"historical-media-intake.json"
  if intake_path.exists():
   for e in json.loads(intake_path.read_text(encoding="utf-8")):
    if e["year"]==y:
     if e["id"] not in lookup:raise ValueError("historical media identity "+e["id"])
     add(e["id"],"historical_media_lead")
  result=[]
  for q,reasons in selected.items():
   r=lookup[q]; rr=ratings[q];g=details.get(q,{});ext=json.loads(r["external_ids"])
   refs={"wikidata":"https://www.wikidata.org/wiki/"+q}
   if g.get("enwiki"):refs["wikipedia"]="https://en.wikipedia.org/wiki/"+quote(g["enwiki"].replace(" ","_"),safe="")
   for k,prefix,pattern in [("igdb","https://www.igdb.com/games/",r"[a-z0-9][a-z0-9-]*"),("steam","https://store.steampowered.com/app/",r"\d+"),("mobygames","https://www.mobygames.com/game/",r"\d+")]:
    value=ext.get(k);values=value if isinstance(value,list) else [value]
    valid=[str(v) for v in values if v and re.fullmatch(pattern,str(v))]
    if len(set(valid))==1:refs[k]=prefix+valid[0]
   assets=[]
   for kind,key in [("image","commons_images"),("logo","commons_logos")]:
    for filename in g.get(key,[]):
     info=commons["files"].get(filename,{})
     # Only factual fields and links, no prose/credit text copied from CC BY-SA source.
     entry={"kind":kind,"filename":filename,"source_page":info.get("page") or "https://commons.wikimedia.org/wiki/File:"+quote(filename.replace(" ","_"),safe=""),"license_code":info.get("licence_code"),"license_url":info.get("licence_url"),"reuse_hint":info.get("reuse"),"status":"needs_identity_and_license_review"}
     assets.append(entry);media.append({"id":q,"year":y,"title":r["title"],**entry})
   flags=rr["flags"].split(";") if rr["flags"] else []
   result.append({"id":q,"title":overrides.get(q,{}).get("title",r["title"]),"year":y,"source_year":int(r["year"]),"release_override":overrides.get(q),"nomination_order":nom_order.get(q),"reasons":reasons,"quality_score":float(rr["quality_score"]) if rr["quality_score"] else None,"confidence":rr["confidence"],"critic_score":float(rr["critic_score"]) if rr["critic_score"] else None,"steam_reviews":int(rr["steam_total"]) if rr["steam_total"] else None,"platforms":json.loads(r["platforms"]),"flags":flags,"references":refs,"reference_status":"unverified","cover_status":"pending","media_candidates":assets,"editorial_status":"pending","proposed_tier":"fixed_review" if "editorial_nomination" in reasons else "rotation_review"})
   assert q not in seen;seen.add(q);stats["candidates"]+=1;stats["with_igdb_reference"]+=int("igdb" in refs);stats["with_commons_candidate"]+=int(bool(assets));stats["with_score"]+=int(bool(rr["quality_score"]));stats.update("lane_"+v for v in reasons)
  for a in additions:
   if a["year"]!=y:continue
   q=a["id"];assert re.fullmatch(r"M[1-9]\d{0,14}",q) and q not in seen and a["evidence"]
   order=next(i for i,t in enumerate(nominations[y]) if norm(t)==norm(a["title"]))
   result.append({"id":q,"title":a["title"],"year":y,"source_year":None,"release_override":None,"nomination_order":order,"reasons":["editorial_nomination","historical_external_identity"],"quality_score":None,"confidence":"unrated","critic_score":None,"steam_reviews":None,"platforms":[{"name":a["platform"]}],"flags":["external_identity_review"],"references":{"mobygames":a["reference"]},"reference_status":"historical_evidence","cover_status":"pending","media_candidates":[],"editorial_status":"pending","proposed_tier":"fixed_review","historical_evidence":a["evidence"],"identity_note":a["note"]})
   seen.add(q);stats["candidates"]+=1;stats["matched_nominations"]+=1;stats["lane_editorial_nomination"]+=1;stats["lane_historical_external_identity"]+=1;nom_order[q]=order
  for r in result:
   r["cultural_evidence"]=[{k:v for k,v in e.items() if k not in ("already_candidate","same_year_ids","other_matches")} for e in cultural.get(r["id"],[]) if e["year"]==y]
   if any(e.get("edition_review") or e["kind"]=="brazil_publisher_history" for e in r["cultural_evidence"]) and "cultural_edition_review" not in r["flags"]:r["flags"].append("cultural_edition_review")
  titles=Counter(norm(r["title"]) for r in result)
  for r in result:
   if titles[norm(r["title"])]>1:
    platform_names=[x["name"] for x in r["platforms"]]
    preferred=next((x for x in ("Sega Genesis/Mega Drive","Sega Master System","Nintendo 64","Nintendo Entertainment System","Game Boy Color","Game Boy Advance","Nintendo DS","arcade video game machine") if x in platform_names),None)
    r["display_title"]=r["title"]+" ("+(preferred or ", ".join(platform_names[:2]) or r["id"])+")"
  result.sort(key=lambda r:(r["nomination_order"] is None,r["nomination_order"] or 0,-len(r["reasons"]),-(r["quality_score"] or 0),r["id"]))
  write(target/f"{y}.json",result)
  annual[y]={"inventory":len(rows),"original_inventory":original_counts[y],"candidates":len(result),"nominated":len(nom_order),"scored":sum(r["quality_score"] is not None for r in result),"commons_candidates":sum(bool(r["media_candidates"]) for r in result)}
 write(out/"unresolved-nominations.json",unresolved);write(out/"media-review.json",media)
 write(out/"manifest.json",{"status":"review_only","source_commit":"2722c64937e61714c37da550c0456ced1722e12b","commons_as_of":commons["as_of"],"stats":dict(stats),"unresolved_nominations":len(unresolved),"release_overrides":len(overrides),"years":annual})
 print(json.dumps({"stats":dict(stats),"unresolved":len(unresolved),"sample":{k:annual[k] for k in (1972,1979,1985,2004,2018,2026)}},ensure_ascii=True))
if __name__=="__main__":main()


