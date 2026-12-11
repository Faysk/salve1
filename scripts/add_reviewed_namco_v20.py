"""Explicit parent-video licence review, not a blanket exception for Bandai Namco."""
import json,urllib.request,io,hashlib
from pathlib import Path
from PIL import Image
from refresh_games_commons_media import request,parse
ROOT=Path("data/games/curation")
PARENT="https://commons.wikimedia.org/wiki/File:PAC-MAN_Museum_Trailer.webm"
RECORDS=[("Q173626",1980,"Pac-Man","Pac-Man gameplay.png",1288209498),("Q2141683",1982,"Ms. Pac-Man","Ms. Pac-Man gameplay Screenshot.png",1288208448)]
def main():
 p=ROOT/"reviewed-preview-media.json";out=json.loads(p.read_text(encoding="utf-8-sig"))
 names=[r[3] for r in RECORDS]+["PAC-MAN Museum Trailer.webm"]
 meta=parse(request(names),names)
 parent=meta[names[-1]]
 assert parent["revision"]==1288209801 and parent["license"]=="CC BY 3.0"
 assert parent["artist"]=="Bandai Namco Entertainment America"
 approved=[]
 for q,y,title,n,rev in RECORDS:
  assert q not in out
  rows=json.loads((ROOT/"years"/f"{y}.json").read_text(encoding="utf-8"))
  assert any(r["id"]==q and r["title"]==title for r in rows)
  m=meta[n]
  assert m["revision"]==rev and m["license"]=="CC BY 3.0" and m["artist"]==parent["artist"]
  assert m["flags"]==["Category:Free depictions of non-free Bandai Namco works"] and not m["category_truncated"]
  url=m["thumbnail"].split("?")[0];assert url.startswith("https://upload.wikimedia.org/")
  req=urllib.request.Request(url,headers={"User-Agent":"Salve1Catalog/1.0 (https://github.com/Faysk/salve1)"})
  with urllib.request.urlopen(req,timeout=12) as res:
   assert res.status==200 and res.headers.get_content_type()=="image/png"
   b=res.read(1000001);assert len(b)<=1000000
  im=Image.open(io.BytesIO(b));w,h=im.size;assert (w,h)==(m["width"],m["height"]);im.verify()
  out[q]={"status":"approved","kind":"screenshot","url":url,"width":w,"height":h,"source_page":m["page"],"rights_evidence":PARENT+"#Licensing","license":"CC BY 3.0","license_url":"https://creativecommons.org/licenses/by/3.0/","credit":"Bandai Namco Entertainment America / Wikimedia Commons","reviewed_at":"2026-12-11","display_allowed":True,"share_allowed":False,"note":"Exact gameplay crop from PAC-MAN Museum Trailer (2014), YouTube I3TTOM2STQ0. Parent file licence reviewed 2016-05-03 by INeverCry; exact parent and crop revisions pinned, visual identity checked. Specific licensed depiction only, trademarks may apply; no endorsement or poster export.","validated_bytes":len(b),"validated_sha256":hashlib.sha256(b).hexdigest(),"source_revision":rev,"parent_revision":parent["revision"]}
  approved.append({"id":q,"year":y,"title":title,"source":m["page"],"width":w,"height":h,"bytes":len(b)})
  print("PASS",q,title,w,h,len(b))
 p.write_text(json.dumps(out,ensure_ascii=True,indent=2)+"\n",encoding="utf-8")
 (ROOT/"media-licensed-batch-v20.json").write_text(json.dumps({"approved":approved,"parent":PARENT,"parent_revision":parent["revision"],"deferred":[{"file":"Galaga arcade gameplay.png","reason":"Commons licence review needed"}]},indent=2)+"\n",encoding="utf-8")
 print("Total",len(out))
if __name__=="__main__":main()

