"""Discover exact IGDB cover candidates. No approval or image download is implied."""
import argparse,json,os,re,time,urllib.request
from pathlib import Path
from urllib.parse import urlparse
ROOT=Path("data/games/curation")
def main():
 p=argparse.ArgumentParser();p.add_argument("--fetch",action="store_true");p.add_argument("--out",type=Path,default=ROOT/"igdb-media-discovery.json");a=p.parse_args()
 byslug={}
 for f in sorted((ROOT/"years").glob("*.json")):
  for row in json.loads(f.read_text(encoding="utf-8")):
   url=row["references"].get("igdb")
   if not url:continue
   slug=urlparse(url).path.rsplit("/",1)[-1]
   if re.fullmatch(r"[a-z0-9][a-z0-9-]*",slug):byslug.setdefault(slug,[]).append({"id":row["id"],"year":row["year"],"title":row["title"]})
 unique={s:rows[0] for s,rows in byslug.items() if len(rows)==1};ambiguous={s:rows for s,rows in byslug.items() if len(rows)>1}
 print(json.dumps({"unique_slugs":len(unique),"ambiguous_slugs":len(ambiguous),"fetch":a.fetch}))
 if not a.fetch:return
 client=os.environ.get("IGDB_CLIENT_ID");token=os.environ.get("IGDB_ACCESS_TOKEN")
 if not client or not token:raise SystemExit("IGDB_CLIENT_ID and IGDB_ACCESS_TOKEN must be configured locally; no secrets are read from files or printed.")
 output=[]
 slugs=sorted(unique)
 for i in range(0,len(slugs),40):
  batch=slugs[i:i+40]
  query="fields id,name,slug,first_release_date,cover.image_id,cover.width,cover.height,cover.url; where slug = ("+",".join(json.dumps(s) for s in batch)+"); limit 100;"
  req=urllib.request.Request("https://api.igdb.com/v4/games",data=query.encode(),headers={"Client-ID":client,"Authorization":"Bearer "+token,"Content-Type":"text/plain","Accept":"application/json","User-Agent":"Salve1Catalog/1.0"},method="POST")
  with urllib.request.urlopen(req,timeout=20) as r:rows=json.load(r)
  matched={}
  for r in rows:
   if r.get("slug") in batch:matched.setdefault(r["slug"],[]).append(r)
  for s in batch:
   found=matched.get(s,[])
   if len(found)!=1:output.append({**unique[s],"slug":s,"status":"missing_or_ambiguous"});continue
   g=found[0];c=g.get("cover",{});image=c.get("image_id","")
   output.append({**unique[s],"slug":s,"igdb_id":g["id"],"igdb_title":g.get("name"),"igdb_release_timestamp":g.get("first_release_date"),"image_id":image or None,"width":c.get("width"),"height":c.get("height"),"candidate_url":"https://images.igdb.com/igdb/image/upload/t_cover_big/"+image+".jpg" if re.fullmatch(r"[A-Za-z0-9_-]+",image) else None,"status":"needs_identity_and_rights_review"})
  time.sleep(.4)
 a.out.write_text(json.dumps({"status":"discovery_only","source":"https://api-docs.igdb.com/","records":output,"ambiguous":ambiguous},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
if __name__=="__main__":main()

