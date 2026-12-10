"""Explicit media intake for recognized independent titles; no automatic approvals."""
import csv,json,hashlib,io,urllib.request
from pathlib import Path
from PIL import Image
from refresh_games_commons_media import request,parse
root=Path("data/games/curation")
records=[
("Q1812427",2012,"Legend of Grimrock","Legend of Grimrock DVD cover.jpg","Almost Human","cover","VRT 2012070410001803; DVD packaging composed of licensed elements.","https://store.steampowered.com/app/207170/Legend_of_Grimrock"),
("Q3320085",2013,"Monaco: What's Yours Is Mine","Monaco What's Yours Is Mine poster.png","Pocketwatch Games","key_art","Press kit license verified by Commons reviewer Czar on 2016-07-06.","https://www.prnewswire.com/news-releases/twelfth-annual-independent-games-festival-announces-winners-pocketwatch-games-cooperative-adventure-caper-monaco-steals-the-show-along-with-the-20000-grand-prize-87426507.html"),
("Q19631660",2019,"Outer Wilds","Outer Wilds poster (no credits).jpg","Alex Beachum","key_art","VRT 2015031010022012; 2015 pre-release poster. Only current 500x688 version authorized per VRT archive, not deleted high-resolution original.","https://www.bafta.org/media-centre/press-releases/winners-announced-british-academy-games-awards-2020/")]
def main():
 media_path=root/"reviewed-preview-media.json";media=json.loads(media_path.read_text(encoding="utf-8-sig"))
 intake_path=root/"historical-media-intake.json";intake=json.loads(intake_path.read_text(encoding="utf-8"))
 names=[r[3] for r in records];metadata=parse(request(names),names)
 approved=[]
 for q,y,title,name,credit,kind,note,relevance in records:
  assert q not in media
  with Path(f"data/games/catalog/{y}.csv").open(encoding="utf-8-sig",newline="") as f:matches=[r for r in csv.DictReader(f) if r["id"]==q and r["title"]==title]
  assert len(matches)==1
  m=metadata[name];print(name,m["status"],m["license"],m["flags"],m["license_review"],flush=True)
  assert m["license"]=="CC BY-SA 3.0" and not m["flags"]
  assert m["status"]=="permission_lead" or (q=="Q3320085" and m["status"]=="license_lead"),m
  url=m["thumbnail"];assert url.startswith(("https://thumb.wikimedia.org/","https://upload.wikimedia.org/"))
  req=urllib.request.Request(url,headers={"User-Agent":"Salve1Catalog/1.0 (https://github.com/Faysk/salve1)"})
  with urllib.request.urlopen(req,timeout=12) as res:
   assert res.status==200 and res.headers.get_content_type().startswith("image/")
   b=res.read(1000001);assert len(b)<=1000000
  im=Image.open(io.BytesIO(b));w,h=im.size;assert w>=300 and h>=400;im.verify()
  if q=="Q19631660":assert (w,h)==(500,688)
  media[q]={"status":"approved","kind":kind,"url":url,"width":w,"height":h,"source_page":m["page"],"rights_evidence":m["page"]+"#Licensing","license":"CC BY-SA 3.0","license_url":"https://creativecommons.org/licenses/by-sa/3.0/","credit":credit+" / Wikimedia Commons","reviewed_at":"2026-12-10","display_allowed":True,"share_allowed":False,"note":note+" Display only, no endorsement or poster export.","validated_bytes":len(b),"validated_sha256":hashlib.sha256(b).hexdigest(),"source_revision":m["revision"]}
  intake.append({"id":q,"year":y,"title":title,"source":m["page"],"reason":"historical_media_lead","status":"review_only","relevance_source":relevance})
  approved.append({"id":q,"title":title,"year":y,"kind":kind,"width":w,"height":h,"bytes":len(b),"source":m["page"],"relevance_source":relevance})
  print("PASS",q,title,w,h,len(b),flush=True)
 media_path.write_text(json.dumps(media,ensure_ascii=True,indent=2)+"\n",encoding="utf-8")
 intake_path.write_text(json.dumps(intake,ensure_ascii=True,indent=2)+"\n",encoding="utf-8")
 (root/"media-indie-batch.json").write_text(json.dumps(approved,indent=2)+"\n",encoding="utf-8")
 print("Total visuals",len(media))
if __name__=="__main__":main()

