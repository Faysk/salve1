"""RAWG candidate discovery, local key only; no automatic asset approval.
API terms: https://rawg.io/tos_api ; attribution: https://rawg.io/apidocs.
"""
import argparse,json,os,re,time,unicodedata,urllib.parse,urllib.request,urllib.error,datetime
from pathlib import Path
from collections import Counter
ROOT=Path("data/games/curation")
API="https://api.rawg.io/api/games"
def normalize(s):
 return " ".join(re.sub(r"[^\w]+"," ",unicodedata.normalize("NFKC",s).casefold()).split())
def targets():
 queue=json.loads((ROOT/"media-priority-missing.json").read_text(encoding="utf-8"))
 source={r["id"]:r for f in (ROOT/"years").glob("*.json") for r in json.loads(f.read_text(encoding="utf-8"))}
 return [{**{k:r[k] for k in ("id","year","role")},"title":source[r["id"]]["title"],"flags":source[r["id"]]["flags"]} for r in queue]
def assess(target,rows):
 name=normalize(target["title"])
 candidates=[]
 for row in rows:
  if not isinstance(row,dict):continue
  if type(row.get("id")) is not int or row["id"]<=0:continue
  slug=row.get("slug");title=row.get("name");released=row.get("released")
  if not isinstance(slug,str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]*",slug) or not isinstance(title,str):continue
  image=row.get("background_image")
  if not isinstance(image,str):image=None
  if image:
   parsed=urllib.parse.urlparse(image)
   if parsed.scheme!="https" or parsed.hostname!="media.rawg.io" or parsed.username or parsed.password or parsed.query or parsed.fragment:image=None
  year=int(released[:4]) if isinstance(released,str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}",released) else None
  candidates.append({"rawg_id":row["id"],"title":title,"slug":slug,"released":released,"exact_title":normalize(title)==name,"exact_year":year==target["year"],"image_url":image,"source_page":"https://rawg.io/games/"+slug,"image_kind":"background_art_unclassified"})
 exact=[r for r in candidates if r["exact_title"] and r["exact_year"]]
 # Even a unique exact title and year is only a lead; platform and edition need review.
 status="exact_candidate_review" if len(exact)==1 and exact[0]["image_url"] else "ambiguous_identity" if len(exact)>1 else "no_image" if exact else "no_exact_match"
 return {**target,"status":status,"candidates":candidates,"selected_candidate":exact[0] if status=="exact_candidate_review" else None}
def request(target,key):
 params={"key":key,"search":target["title"],"search_exact":"true","page_size":20}
 req=urllib.request.Request(API+"?"+urllib.parse.urlencode(params),headers={"Accept":"application/json","User-Agent":"Salve1Catalog/1.0"})
 # Never log request URL or exception text: the key is in the query.
 for attempt in range(3):
  try:
   with urllib.request.urlopen(req,timeout=18) as res:result=json.load(res)
   if not isinstance(result.get("results"),list):raise ValueError("invalid results")
   return result["results"]
  except urllib.error.HTTPError as e:
   if e.code not in (429,500,502,503,504) or attempt==2:raise RuntimeError("RAWG HTTP "+str(e.code)) from None
   retry=e.headers.get("Retry-After","");time.sleep(min(20,max(2,int(retry) if retry.isdigit() else 2**(attempt+1))))
  except (urllib.error.URLError,ValueError,TimeoutError):raise RuntimeError("RAWG transport/response error") from None
def save(path,rows):
 d={"status":"discovery_only","source":"https://rawg.io/apidocs","terms":"https://rawg.io/tos_api","checked_at":datetime.datetime.now(datetime.timezone.utc).isoformat(),"counts":dict(Counter(r["status"] for r in rows.values())),"records":list(rows.values()),"note":"No public image approval. Background artwork is not necessarily a cover. Verify platform, edition, rights, plan limits and attribution first."}
 path.parent.mkdir(parents=True,exist_ok=True);tmp=path.with_suffix(".tmp");tmp.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8");tmp.replace(path)
def main():
 p=argparse.ArgumentParser();p.add_argument("--fetch",action="store_true");p.add_argument("--limit",type=int,default=50);p.add_argument("--out",type=Path,default=ROOT/"rawg-media-discovery.json");p.add_argument("--all",action="store_true");a=p.parse_args()
 t=[r for r in targets() if a.all or r["role"]=="fixed"];rows={}
 if a.out.exists():
  known={r["id"]:r for r in t}
  for r in json.loads(a.out.read_text(encoding="utf-8"))["records"]:
   q=r["id"]
   if q in known and all(r.get(k)==known[q][k] for k in ("title","year","flags")):rows[q]=r
 print(json.dumps({"targets":len(t),"checked":len(rows),"key_configured":bool(os.environ.get("RAWG_API_KEY")),"fetch":a.fetch}))
 if not a.fetch:return
 key=os.environ.get("RAWG_API_KEY")
 if not key:raise SystemExit("Set RAWG_API_KEY in local environment; no key in chat or Git.")
 for target in [r for r in t if r["id"] not in rows][:max(0,min(a.limit,200))]:
  try:rows[target["id"]]=assess(target,request(target,key))
  except RuntimeError as e:save(a.out,rows);raise SystemExit(str(e))
  save(a.out,rows);time.sleep(.7)
 print("Checkpoint",len(rows),"/",len(t))
if __name__=="__main__":main()

