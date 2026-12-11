"""Verify the current catalog's image availability without copying artwork to Git."""
import datetime,argparse,concurrent.futures,hashlib,io,json,urllib.request
from pathlib import Path
from PIL import Image
ROOT=Path("data/games/curation")
def check(pair):
 q,a=pair
 try:
  req=urllib.request.Request(a["url"],headers={"User-Agent":"Salve1Catalog/1.0 (https://github.com/Faysk/salve1)"})
  with urllib.request.urlopen(req,timeout=12) as res:
   assert res.status==200 and res.headers.get_content_type().startswith("image/")
   b=res.read(1000001);assert len(b)<=1000000,"byte bound"
  im=Image.open(io.BytesIO(b));size=im.size;im.verify()
  assert size==(a["width"],a["height"]),f"dimensions {size}"
  digest=hashlib.sha256(b).hexdigest()
  if a.get("validated_sha256"):assert digest==a["validated_sha256"],"digest changed"
  return {"id":q,"kind":a["kind"],"status":"ok","bytes":len(b),"sha256":digest,"width":size[0],"height":size[1]}
 except Exception as e:return {"id":q,"kind":a["kind"],"status":"review","reason":str(e)[:160]}
def main():
 a=argparse.ArgumentParser();a.add_argument("--out",type=Path,default=ROOT/"media-health.json");args=a.parse_args()
 media=json.loads((ROOT/"reviewed-preview-media.json").read_text(encoding="utf-8-sig"))
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:rows=list(pool.map(check,sorted(media.items())))
 out={"checked_at":datetime.datetime.now(datetime.timezone.utc).isoformat(),"total":len(rows),"ok":sum(r["status"]=="ok" for r in rows),"requires_review":sum(r["status"]!="ok" for r in rows),"results":rows}
 args.out.write_text(json.dumps(out,indent=2)+"\n",encoding="utf-8")
 print({k:v for k,v in out.items() if k!="results"})
 for r in rows:
  if r["status"]!="ok":print("REVIEW",r)
if __name__=="__main__":main()

