"""Resumable Commons search for missing fixed-game imagery; no automatic approval."""
import argparse,datetime,json,re,time,urllib.parse,urllib.request,urllib.error
from pathlib import Path
from collections import Counter
from refresh_games_commons_media import request,parse
ROOT=Path("data/games/curation")
API="https://commons.wikimedia.org/w/api.php"
def targets():
 return [r for r in json.loads((ROOT/"media-priority-missing.json").read_text(encoding="utf-8")) if r["role"]=="fixed"]
def query(t):
 title=re.sub(r'["\\]+',' ',t["title"]).strip()
 return 'intitle:"'+title+'"'
def search(t):
 params={"action":"query","format":"json","formatversion":"2","maxlag":"5","list":"search","srnamespace":6,"srlimit":8,"srsearch":query(t),"srprop":"size"}
 req=urllib.request.Request(API+"?"+urllib.parse.urlencode(params),headers={"User-Agent":"Salve1Catalog/1.0 (https://github.com/Faysk/salve1)","Accept":"application/json"})
 with urllib.request.urlopen(req,timeout=12) as res:d=json.load(res)
 if "error" in d:raise RuntimeError(d["error"].get("code","search error"))
 return [r["title"][5:] for r in d["query"]["search"] if r["title"].startswith("File:")]
def classify(t,names,metadata):
 known=set(t["commons_pages"]);rows=[]
 for n in names:
  m=metadata.get(n,{})
  if m.get("status")=="missing_or_unresolved":continue
  rows.append({"file":n,"new_to_catalog":m.get("page") not in known,"source_page":m.get("page"),"license":m.get("license"),"artist":m.get("artist"),"status":m.get("status"),"flags":m.get("flags"),"revision":m.get("revision"),"category_truncated":m.get("category_truncated"),"dimensions":[m.get("width"),m.get("height")],"thumbnail":m.get("thumbnail"),"permission_categories":m.get("permission_categories"),"review_required":True})
 return {"id":t["id"],"year":t["year"],"title":t["title"],"query":query(t),"results":rows}
def save(path,rows):
 allrows=list(rows.values());files={r["file"] for x in allrows for r in x["results"]}
 report={"status":"discovery_only","updated_at":datetime.datetime.now(datetime.timezone.utc).isoformat(),"targets":len(allrows),"unique_files":len(files),"associations":sum(len(r["results"]) for r in allrows),"new_associations":sum(x["new_to_catalog"] for r in allrows for x in r["results"]),"records":allrows,"note":"Filename search is not proof of game identity, edition, copyright clearance or image quality. All results require manual review; never compiled into public data."}
 tmp=path.with_suffix(".tmp");tmp.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8");tmp.replace(path)
 return report
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--limit",type=int,default=12);ap.add_argument("--out",type=Path,default=ROOT/"commons-fixed-discovery.json");ap.add_argument("--fetch",action="store_true");a=ap.parse_args()
 ts=targets();rows={r["id"]:r for r in json.loads(a.out.read_text(encoding="utf-8"))["records"]} if a.out.exists() else {}
 rows={t["id"]:rows[t["id"]] for t in ts if t["id"] in rows and rows[t["id"]]["title"]==t["title"] and rows[t["id"]]["year"]==t["year"]}
 print("Fixed targets",len(ts),"already checked",len(rows),flush=True)
 if not a.fetch:return
 for t in [t for t in ts if t["id"] not in rows][:max(0,min(a.limit,30))]:
  try:
   names=search(t);time.sleep(.4);meta=parse(request(names),names) if names else {}
   rows[t["id"]]=classify(t,names,meta);save(a.out,rows);print("SEARCH",t["id"],len(names),flush=True);time.sleep(.5)
  except (urllib.error.URLError,RuntimeError,TimeoutError) as e:
   print("Stopped safely",type(e).__name__);break
 result=save(a.out,rows);print(json.dumps({k:v for k,v in result.items() if k not in ("records","note")}))
if __name__=="__main__":main()

