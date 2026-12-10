from pathlib import Path
import json,io,hashlib,urllib.request
from PIL import Image
from refresh_games_commons_media import request,parse
root=Path("data/games/curation")
f=root/"reviewed-preview-media.json";out=json.loads(f.read_text(encoding="utf-8-sig"))
batch=root/"media-batch-2026-12-10.json";report=json.loads(batch.read_text(encoding="utf-8"))
records=[
("Q474102",1976,"Night Driver","Night driver arcade machine.JPG","Geni","4.0"),
("Q840560",1976,"Death Race","Mus\u00e9e M\u00e9canique 221.JPG","Piotrus","3.0"),
("Q12384",1981,"Donkey Kong","Donkey Kong Arcadeautomat.PNG","Mariofan13","4.0"),
("Q1182593",1981,"Defender","Williams Defender Arcade Video Game.jpg","VMzB","4.0")]
names=[r[3] for r in records];metadata=parse(request(names),names)
for q,y,title,name,artist,version in records:
 try:
  rows=json.loads((root/"years"/f"{y}.json").read_text(encoding="utf-8"))
  assert any(r["id"]==q and r["title"]==title for r in rows),"identity"
  m=metadata[name];assert m["status"] in ("license_lead","permission_lead") and not m["flags"]
  license="CC BY-SA "+version
  assert license in m["license"],m["license"]
  url=m["thumbnail"];assert url.startswith(("https://thumb.wikimedia.org/","https://upload.wikimedia.org/"))
  req=urllib.request.Request(url,headers={"User-Agent":"Salve1Catalog/1.0 (https://github.com/Faysk/salve1)"})
  with urllib.request.urlopen(req,timeout=12) as res:
   assert res.status==200 and res.headers.get_content_type().startswith("image/")
   b=res.read(1000001);assert len(b)<=1000000
  im=Image.open(io.BytesIO(b));w,h=im.size;assert w>=300 and h>=180;im.verify()
  out[q]={"status":"approved","kind":"historical_image","url":url,"width":w,"height":h,"source_page":m["page"],"rights_evidence":m["page"]+"#Licensing","license":license,"license_url":"https://creativecommons.org/licenses/by-sa/"+version+"/","credit":artist+" / Wikimedia Commons","reviewed_at":"2026-12-10","display_allowed":True,"share_allowed":False,"note":"Licensed own-work photograph of game cabinet, not official cover. Depicted cabinet artwork may have separate rights. Identification only, no poster export; separate final production review.","validated_bytes":len(b),"validated_sha256":hashlib.sha256(b).hexdigest(),"source_revision":m["revision"]}
  report["approved"].append({"id":q,"year":y,"title":title,"kind":"historical_image","source":m["page"],"width":w,"height":h,"bytes":len(b)})
  print("PASS",q,title,w,h,len(b))
 except Exception as e:
  report["rejected"].append({"id":q,"title":title,"reason":str(e)[:200]});print("SKIP",q,str(e)[:200])
f.write_text(json.dumps(out,ensure_ascii=True,indent=2)+"\n",encoding="utf-8")
batch.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
print("Total",len(out))

