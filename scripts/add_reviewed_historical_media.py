"""Add explicitly reviewed Commons media records, not automatic license inference."""
import json,urllib.request,urllib.parse,io,hashlib
from pathlib import Path
from PIL import Image
from refresh_games_commons_media import request,parse
root=Path("data/games/curation")
records=[
("Q4039627",1973,"Gotcha","Vp4a front.png","MikeAtari","CC BY-SA 3.0","historical_image"),
("Q4052351",1981,"Ulysses and the Golden Fleece","On-Line Systems-04-Ulysses and the Golden Fleece.jpg","On-Line Systems","CC BY-SA 4.0","cover"),
("Q2708024",1982,"Ultima II: The Revenge of the Enchantress","On-Line-Systems-Ultima2.jpg","On-Line Systems","CC BY-SA 4.0","cover"),
("Q3965806",1989,"Space Quest III","SierraOnLine-Box-SpaceQuest3.jpg","Sierra On-Line","CC BY-SA 4.0","cover"),
("Q1114596",1993,"Space Quest V","SierraOnLine-Box-SpaceQuest 5.jpg","Sierra On-Line","CC BY-SA 4.0","cover"),
("Q930283",1993,"Lost Secret of the Rainforest","SierraOnLine-Box-LostSecretoftheRainforest.jpg","Sierra On-Line","CC BY-SA 4.0","cover"),
]
def main():
 f=root/"reviewed-preview-media.json";out=json.loads(f.read_text(encoding="utf-8-sig"))
 names=[r[3] for r in records];metadata=parse(request(names),names)
 intake=[]
 for q,y,title,name,artist,license,kind in records:
  m=metadata[name]
  if m["status"] in ("blocked_review","missing_or_unresolved") or m["flags"]:raise ValueError("review flags "+name)
  assert m["license"]==license or (kind=="historical_image" and "CC BY-SA 3.0" in m["license"]),m["license"]
  if kind=="cover":assert m["status"]=="permission_lead",name
  url=m["thumbnail"];assert url.startswith(("https://thumb.wikimedia.org/","https://upload.wikimedia.org/"))
  req=urllib.request.Request(url,headers={"User-Agent":"Salve1Catalog/1.0 (https://github.com/Faysk/salve1)"})
  with urllib.request.urlopen(req,timeout=12) as res:
   assert res.status==200 and res.headers.get_content_type().startswith("image/")
   b=res.read(1000001);assert len(b)<=1000000
  im=Image.open(io.BytesIO(b));w,h=im.size;im.verify()
  version=license.rsplit(" ",1)[-1]
  note="Source page individually reviewed: VRT copyright holder permission for original packaging." if kind=="cover" else "Own-work photograph of arcade cabinet; source file cropped in 2016, used without further modification."
  out[q]={"status":"approved","kind":kind,"url":url,"width":w,"height":h,"source_page":m["page"],"rights_evidence":m["page"]+"#Licensing","license":license,"license_url":"https://creativecommons.org/licenses/by-sa/"+version+"/","credit":artist+" / Wikimedia Commons","reviewed_at":"2026-12-09","display_allowed":True,"share_allowed":False,"note":note+" Identification only, no endorsement or poster export.","validated_bytes":len(b),"validated_sha256":hashlib.sha256(b).hexdigest(),"source_revision":m["revision"]}
  intake.append({"id":q,"year":y,"title":title,"source":m["page"],"reason":"historical_media_lead","status":"review_only"})
  print(q,title,w,h,len(b))
 f.write_text(json.dumps(out,ensure_ascii=True,indent=2)+"\n",encoding="utf-8")
 (root/"historical-media-intake.json").write_text(json.dumps(intake,indent=2)+"\n",encoding="utf-8")
if __name__=="__main__":main()

