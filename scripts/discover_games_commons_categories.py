"""Discover file categories through exact Wikidata game IDs, not name search.
Categories and files are review leads only; no automatic display eligibility.
"""
import argparse,datetime,json,re,time,urllib.parse,urllib.request,urllib.error
from pathlib import Path
from discover_games_commons_fixed import targets,classify
from refresh_games_commons_media import request,parse
ROOT=Path("data/games/curation")
WIKIDATA="https://www.wikidata.org/w/api.php"
COMMONS="https://commons.wikimedia.org/w/api.php"
def api(base,params):
 params={"format":"json","formatversion":"2","maxlag":"5",**params}
 req=urllib.request.Request(base+"?"+urllib.parse.urlencode(params),headers={"User-Agent":"Salve1Catalog/1.0 (https://github.com/Faysk/salve1)","Accept":"application/json"})
 with urllib.request.urlopen(req,timeout=12) as res:d=json.load(res)
 if "error" in d:raise RuntimeError(d["error"].get("code","API error"))
 return d
def categories(entity):
 result={}
 for stmt in entity.get("claims",{}).get("P373",[]):
  if stmt.get("rank")=="deprecated":continue
  value=stmt.get("mainsnak",{}).get("datavalue",{}).get("value")
  if isinstance(value,str) and value.strip() and not any(c in value for c in ("|","\n","#")):
   title=value if value.startswith("Category:") else "Category:"+value
   result[title]="P373"
 link=entity.get("sitelinks",{}).get("commonswiki",{}).get("title","")
 if isinstance(link,str) and link.startswith("Category:") and not any(c in link for c in ("|","\n","#")):result.setdefault(link,"commonswiki")
 return [{"category":k,"relationship":v} for k,v in sorted(result.items())]
def resolve(ids):
 assert all(re.fullmatch(r"Q[1-9][0-9]*",q) for q in ids)
 data=api(WIKIDATA,{"action":"wbgetentities","ids":"|".join(ids),"props":"claims|sitelinks","sitefilter":"commonswiki"})
 return {q:categories(data.get("entities",{}).get(q,{})) for q in ids}
def files(cat):
 d=api(COMMONS,{"action":"query","list":"categorymembers","cmtitle":cat,"cmtype":"file","cmlimit":30})
 return [r["title"][5:] for r in d["query"]["categorymembers"] if r["title"].startswith("File:") and re.search(r"\.(jpg|jpeg|png|webp|svg|tif|tiff)$",r["title"],re.I)],"continue" in d
def save(p,rows):
 values=list(rows.values());allfiles={f["file"] for r in values for f in r.get("results",[])}
 d={"status":"discovery_only","updated_at":datetime.datetime.now(datetime.timezone.utc).isoformat(),"targets":len(values),"with_category":sum(bool(r["categories"]) for r in values),"files_checked":sum(r.get("files_checked",False) for r in values),"distinct_files":len(allfiles),"records":values,"note":"Exact ID category links reduce filename ambiguity but do not establish artwork identity, edition, licence or approval. No assets published from this report automatically."}
 tmp=p.with_suffix(".tmp");tmp.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8");tmp.replace(p)
 return d
def main():
 a=argparse.ArgumentParser();a.add_argument("--out",type=Path,default=ROOT/"commons-category-discovery.json");a.add_argument("--fetch",action="store_true");a.add_argument("--limit",type=int,default=12);args=a.parse_args()
 ts={t["id"]:t for t in targets() if t["id"].startswith("Q")}
 rows={r["id"]:r for r in json.loads(args.out.read_text(encoding="utf-8"))["records"] if r["id"] in ts and r["year"]==ts[r["id"]]["year"] and r["title"]==ts[r["id"]]["title"]} if args.out.exists() else {}
 print("Fixed Wikidata targets",len(ts),"resolved",len(rows),flush=True)
 if not args.fetch:return
 todo=[q for q in ts if q not in rows]
 for start in range(0,len(todo),40):
  try:
   batch=todo[start:start+40];resolved=resolve(batch)
   for q,cats in resolved.items():rows[q]={"id":q,"year":ts[q]["year"],"title":ts[q]["title"],"categories":cats,"files_checked":not bool(cats),"results":[]}
   save(args.out,rows);time.sleep(.6)
  except (urllib.error.URLError,RuntimeError,TimeoutError) as e:
   print("Resolution stopped",type(e).__name__);break
 # Prioritize early arcade and computer games; then existing ordered fixed queue.
 pending=[r for r in rows.values() if not r["files_checked"]]
 pending.sort(key=lambda r:(0 if r["year"]<1990 else 1,r["year"],r["id"]))
 for r in pending[:max(0,min(args.limit,20))]:
  try:
   names=[];truncated=False
   for c in r["categories"][:2]:
    ns,tr=files(c["category"]);names.extend(ns);truncated|=tr;time.sleep(.4)
   names=list(dict.fromkeys(names));meta={}
   for start in range(0,len(names),15):
    batch=names[start:start+15];meta.update(parse(request(batch),batch));time.sleep(.4)
   r["results"]=classify(ts[r["id"]],names,meta)["results"];r["files_checked"]=True;r["truncated"]=truncated or len(r["categories"])>2;save(args.out,rows)
   print("CATEGORY",r["id"],len(r["results"]),flush=True);time.sleep(.5)
  except (urllib.error.URLError,RuntimeError,TimeoutError) as e:
   print("File discovery stopped",type(e).__name__);break
 result=save(args.out,rows);print(json.dumps({k:v for k,v in result.items() if k not in ("records","note")}))
if __name__=="__main__":main()

