"""Exact historical cabinet photographs; preview-only identification."""
import json,urllib.request,io,hashlib
from pathlib import Path
from PIL import Image
from refresh_games_commons_media import request,parse
ROOT=Path("data/games/curation")
records=[
("Q1192514",1979,"Galaxian","Original Namco (Japan) Galaxian and very early Midway (USA) Galaxian arcade machines.jpg","AtariAndre","4.0","Original Namco and early Midway cabinets"),
("Q1053648",1981,"Centipede","Centipede Arcade Automat.jpg","joho345","3.0","Photograph of original-style Centipede arcade cabinet")]
def main():
 p=ROOT/"reviewed-preview-media.json";out=json.loads(p.read_text(encoding="utf-8-sig"))
 names=[r[3] for r in records];meta=parse(request(names),names)
 approved=[]
 for q,y,title,n,artist,version,note in records:
  assert q not in out
  rows=json.loads((ROOT/"years"/f"{y}.json").read_text(encoding="utf-8"))
  assert any(r["id"]==q and r["title"]==title for r in rows)
  m=meta[n];assert m["status"]=="license_lead" and m["license"]=="CC BY-SA "+version and not m["flags"] and not m["category_truncated"] and m["artist"].casefold()==artist.casefold()
  url=m["thumbnail"].split("?")[0];assert url.startswith(("https://thumb.wikimedia.org/","https://upload.wikimedia.org/"))
  req=urllib.request.Request(url,headers={"User-Agent":"Salve1Catalog/1.0 (https://github.com/Faysk/salve1)"})
  with urllib.request.urlopen(req,timeout=12) as res:
   assert res.status==200 and res.headers.get_content_type()=="image/jpeg"
   b=res.read(1000001);assert len(b)<=1000000
  im=Image.open(io.BytesIO(b));w,h=im.size;assert (w,h)==(m["thumbwidth"],m["thumbheight"]) and w>=300 and h>=400;im.verify()
  out[q]={"status":"approved","kind":"historical_image","url":url,"width":w,"height":h,"source_page":m["page"],"rights_evidence":m["page"]+"#Licensing","license":"CC BY-SA "+version,"license_url":"https://creativecommons.org/licenses/by-sa/"+version+"/","credit":artist+" / Wikimedia Commons","reviewed_at":"2026-12-11","display_allowed":True,"share_allowed":False,"note":note+". Photograph license recorded; depicted cabinet artwork may have separate rights. Identification only, not a retail cover; no poster export; final review separate.","validated_bytes":len(b),"validated_sha256":hashlib.sha256(b).hexdigest(),"source_revision":m["revision"]}
  approved.append({"id":q,"year":y,"title":title,"kind":"historical_image","source":m["page"],"width":w,"height":h,"bytes":len(b)})
  print("PASS",q,title,w,h,len(b),flush=True)
 p.write_text(json.dumps(out,ensure_ascii=True,indent=2)+"\n",encoding="utf-8")
 (ROOT/"media-licensed-batch-v16.json").write_text(json.dumps({"approved":approved,"rejected":[{"title":"Pac-Man","source":"https://commons.wikimedia.org/wiki/File:PacManArcadeSanJuan.jpg","reason":"Visual inspection confirms Pixel Bash compilation cabinet, not original Pac-Man release."}],"publisher_conditional":["Q112617712"]},indent=2)+"\n",encoding="utf-8")
 print("Total",len(out))
if __name__=="__main__":main()

