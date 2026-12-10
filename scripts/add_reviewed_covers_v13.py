"""Reviewed cover batch; retain all earlier media and editorial nominations."""
import csv,json,hashlib,io,urllib.request
from pathlib import Path
from PIL import Image
from refresh_games_commons_media import request,parse
root=Path("data/games/curation")
records=[
("Q590699",1987,"Leisure Suit Larry in the Land of the Lounge Lizards","Leisure-Suit-Larry-1.jpg","Sierra On-Line","4.0","cover","2024032510008734"),
("Q1269114",1993,"Freddy Pharkas: Frontier Pharmacist","Freddy Pharkas Frontier Pharmacist.jpg","Sierra On-Line","4.0","cover","2024032510008734"),
("Q19824579",2015,"Alto's Adventure","Alto's Adventure promo artwork - Poster.png","Ryan Cash of Snowman","3.0","key_art","2015032510006039"),
("Q27940629",2016,"Orwell: Keeping an Eye On You","Orwell video game poster.jpg","Osmotic Studios","3.0","key_art","2016102810013975"),
("Q51756888",2019,"Manifold Garden","Manifold Garden poster art.jpg","William Chyr","4.0","cover","2020111910012787")]
def main():
 media_path=root/"reviewed-preview-media.json";media=json.loads(media_path.read_text(encoding="utf-8-sig"))
 intake_path=root/"historical-media-intake.json";intake=json.loads(intake_path.read_text(encoding="utf-8"))
 names=[r[3] for r in records];metadata=parse(request(names),names)
 approved=[]
 for q,y,title,name,credit,version,kind,ticket in records:
  assert q not in media
  with Path(f"data/games/catalog/{y}.csv").open(encoding="utf-8-sig",newline="") as f:matches=[r for r in csv.DictReader(f) if r["id"]==q and r["title"]==title]
  assert len(matches)==1
  m=metadata[name];assert m["license"]=="CC BY-SA "+version and not m["flags"] and m["status"]=="permission_lead",m
  url=m["thumbnail"].split("?")[0];assert url.startswith(("https://thumb.wikimedia.org/","https://upload.wikimedia.org/"))
  req=urllib.request.Request(url,headers={"User-Agent":"Salve1Catalog/1.0 (https://github.com/Faysk/salve1)"})
  with urllib.request.urlopen(req,timeout=12) as res:
   assert res.status==200 and res.headers.get_content_type().startswith("image/")
   b=res.read(1000001);assert len(b)<=1000000
  im=Image.open(io.BytesIO(b));w,h=im.size;assert w>=300 and h>=400;im.verify()
  media[q]={"status":"approved","kind":kind,"url":url,"width":w,"height":h,"source_page":m["page"],"rights_evidence":m["page"]+"#Licensing","license":"CC BY-SA "+version,"license_url":"https://creativecommons.org/licenses/by-sa/"+version+"/","credit":credit+" / Wikimedia Commons","reviewed_at":"2026-12-10","display_allowed":True,"share_allowed":False,"note":"Copyright holder permission confirmed on Commons file page, VRT "+ticket+". Preview only, no endorsement or poster export.","validated_bytes":len(b),"validated_sha256":hashlib.sha256(b).hexdigest(),"source_revision":m["revision"]}
  if not any(r["id"]==q for r in intake):intake.append({"id":q,"year":y,"title":title,"source":m["page"],"reason":"historical_media_lead","status":"review_only"})
  approved.append({"id":q,"title":title,"year":y,"kind":kind,"width":w,"height":h,"bytes":len(b),"source":m["page"]})
  print("PASS",q,title,w,h,len(b),flush=True)
 media_path.write_text(json.dumps(media,ensure_ascii=True,indent=2)+"\n",encoding="utf-8")
 intake_path.write_text(json.dumps(intake,ensure_ascii=True,indent=2)+"\n",encoding="utf-8")
 (root/"media-licensed-batch-v13.json").write_text(json.dumps(approved,indent=2)+"\n",encoding="utf-8")
 print("Total visuals",len(media))
if __name__=="__main__":main()

