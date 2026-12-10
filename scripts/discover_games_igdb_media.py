"""Resumable exact-slug IGDB discovery. No display approval or asset downloads."""
import argparse,datetime,json,os,re,time,urllib.request,urllib.parse,urllib.error
from pathlib import Path
from collections import Counter
ROOT=Path("data/games/curation")
API="https://api.igdb.com/v4/games"
OAUTH="https://id.twitch.tv/oauth2/token"
VERSION=2
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def identities():
 byslug={}
 for f in sorted((ROOT/"years").glob("*.json")):
  for row in json.loads(f.read_text(encoding="utf-8")):
   url=row["references"].get("igdb")
   if not url:continue
   slug=urllib.parse.urlparse(url).path.rsplit("/",1)[-1]
   if re.fullmatch(r"[a-z0-9][a-z0-9-]*",slug):byslug.setdefault(slug,[]).append({"id":row["id"],"year":row["year"],"title":row["title"]})
 return {s:r[0] for s,r in byslug.items() if len(r)==1},{s:r for s,r in byslug.items() if len(r)>1}
def credentials():
 client=os.environ.get("IGDB_CLIENT_ID");token=os.environ.get("IGDB_ACCESS_TOKEN")
 if not client:raise SystemExit("Configure IGDB_CLIENT_ID locally; no secrets are read from files or printed.")
 if not token:
  secret=os.environ.get("IGDB_CLIENT_SECRET")
  if not secret:raise SystemExit("Configure IGDB_ACCESS_TOKEN or IGDB_CLIENT_SECRET locally. No credentials in Git or chat.")
  data=urllib.parse.urlencode({"client_id":client,"client_secret":secret,"grant_type":"client_credentials"}).encode()
  req=urllib.request.Request(OAUTH,data=data,headers={"Content-Type":"application/x-www-form-urlencoded","Accept":"application/json"},method="POST")
  try:
   with urllib.request.urlopen(req,timeout=20) as r:token=json.load(r)["access_token"]
  except (urllib.error.URLError,ValueError,KeyError):raise SystemExit("Twitch authentication failed. Verify the local application settings.")
 if not isinstance(token,str) or not token:raise SystemExit("Twitch returned no usable token.")
 return client,token
def fetch_batch(batch,client,token):
 query="fields id,name,slug,first_release_date,cover.image_id,cover.width,cover.height,cover.url; where slug = ("+",".join(json.dumps(s) for s in batch)+"); limit 100;"
 req=urllib.request.Request(API,data=query.encode(),headers={"Client-ID":client,"Authorization":"Bearer "+token,"Content-Type":"text/plain","Accept":"application/json","User-Agent":"Salve1Catalog/1.0"},method="POST")
 for attempt in range(3):
  try:
   with urllib.request.urlopen(req,timeout=20) as r:
    rows=json.load(r)
   if not isinstance(rows,list):raise ValueError("Unexpected response")
   return rows
  except urllib.error.HTTPError as e:
   if e.code not in (429,500,502,503,504) or attempt==2:raise RuntimeError("IGDB HTTP "+str(e.code)) from None
   retry=e.headers.get("Retry-After","")
   time.sleep(min(20,max(2,int(retry) if retry.isdigit() else 2**(attempt+1))))
  except (urllib.error.URLError,ValueError,TimeoutError):raise RuntimeError("IGDB transport or response failure") from None
def records_for(batch,rows,unique):
 matched={}
 for r in rows:
  if isinstance(r,dict) and r.get("slug") in batch:matched.setdefault(r["slug"],[]).append(r)
 output={}
 for s in batch:
  base={**unique[s],"slug":s,"checked_at":utc()}
  found=matched.get(s,[])
  if len(found)!=1:output[s]={**base,"status":"missing_or_ambiguous"};continue
  g=found[0];c=g.get("cover") or {};image=c.get("image_id") if isinstance(c,dict) else None
  valid=isinstance(image,str) and re.fullmatch(r"[A-Za-z0-9_-]+",image)
  output[s]={**base,"igdb_id":g.get("id"),"igdb_title":g.get("name"),"igdb_release_timestamp":g.get("first_release_date"),"image_id":image if valid else None,"width":c.get("width") if isinstance(c,dict) else None,"height":c.get("height") if isinstance(c,dict) else None,"candidate_url":"https://images.igdb.com/igdb/image/upload/t_cover_big/"+image+".jpg" if valid else None,"status":"needs_identity_and_rights_review" if valid else "no_cover_returned"}
 return output
def save(path,unique,ambiguous,records):
 data={"schema":VERSION,"status":"discovery_only","source":"https://api-docs.igdb.com/","updated_at":utc(),"total":len(unique),"checked":len(records),"counts":dict(Counter(r["status"] for r in records.values())),"records":[records[k] for k in sorted(records)],"ambiguous":ambiguous,"note":"IGDB attribution and terms review required. No image is approved by discovery."}
 path.parent.mkdir(parents=True,exist_ok=True);tmp=path.with_suffix(path.suffix+".tmp");tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8");tmp.replace(path)
def main():
 p=argparse.ArgumentParser();p.add_argument("--fetch",action="store_true");p.add_argument("--limit",type=int,default=200);p.add_argument("--refresh",action="store_true");p.add_argument("--out",type=Path,default=ROOT/"igdb-media-discovery.json");a=p.parse_args()
 unique,ambiguous=identities();records={}
 if a.out.exists() and not a.refresh:
  old=json.loads(a.out.read_text(encoding="utf-8-sig"))
  for r in old.get("records",[]):
   slug=r.get("slug")
   if slug in unique and all(r.get(k)==unique[slug][k] for k in ("id","year","title")):records[slug]=r
 print(json.dumps({"unique_slugs":len(unique),"ambiguous_slugs":len(ambiguous),"previously_checked":len(records),"fetch":a.fetch}))
 if not a.fetch:return
 client,token=credentials()
 priority_file=ROOT/"media-priority-missing.json"
 priority={r["id"]:i for i,r in enumerate(json.loads(priority_file.read_text(encoding="utf-8")))} if priority_file.exists() else {}
 todo=sorted((s for s in unique if s not in records),key=lambda slug:(priority.get(unique[slug]["id"],999999),slug))[:max(0,a.limit)]
 for i in range(0,len(todo),40):
  batch=todo[i:i+40]
  try:rows=fetch_batch(batch,client,token)
  except RuntimeError as e:
   save(a.out,unique,ambiguous,records);raise SystemExit(str(e))
  records.update(records_for(batch,rows,unique));save(a.out,unique,ambiguous,records)
  print("Checkpoint:",len(records),"/",len(unique),flush=True);time.sleep(.4)
if __name__=="__main__":main()

