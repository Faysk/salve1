"""Exact historical cabinet photographs; preview-only identification."""
import json,urllib.request,io,hashlib
from pathlib import Path
from PIL import Image
from refresh_games_commons_media import request,parse
ROOT=Path("data/games/curation")
records=[
("Q734758",1985,"Gauntlet","Gauntlet Arcade Machine.jpg","Sebastian Grünwald","CC BY 3.0","3.0","by","Arcade cabinet, original title on marquee"),
("Q88759",1986,"Bubble Bobble","Bubble Bobble arcade machine.jpg","Alan Bruce","CC BY 2.0","2.0","by","Arcade cabinet with recognizable title marquee"),
("Q6437814",1983,"Game & Watch: Mario Bros.","Mario Bros. - Game&Watch - Nintendo.jpg","Xabi Vazquez , user of Flickr","CC BY 2.0","2.0","by","Original dual-screen handheld Mario Bros."),
("Q12395",1986,"The Legend of Zelda","Famicom Zelda Disk.png","Poirier273 at English Wikipedia ( Original text: Poirier273 )","CC BY 2.5","2.5","by","Famicom Disk System game disk, not box art"),
("Q204105",1982,"Dig Dug","Musée Mécanique 183.JPG","User:Piotrus","CC BY-SA 3.0","3.0","by-sa","Arcade cabinet at Musee Mecanique"),
("Q524267",1981,"Frogger","Diskette SEGA Frogger.jpg","S.J. de Waard","CC BY-SA 3.0","3.0","by-sa","Photograph of later Sierra computer disk port; not original 1981 arcade release")
]
def main():
 p=ROOT/"reviewed-preview-media.json";out=json.loads(p.read_text(encoding="utf-8-sig"))
 names=[r[3] for r in records];meta=parse(request(names),names)
 approved=[]
 for q,y,title,n,artist,license,version,license_path,note in records:
  assert q not in out
  rows=json.loads((ROOT/"years"/f"{y}.json").read_text(encoding="utf-8"))
  assert any(r["id"]==q and r["title"]==title for r in rows)
  m=meta[n];assert m["status"]=="license_lead" and m["license"]==license and not m["flags"] and not m["category_truncated"] and m["artist"].casefold()==artist.casefold()
  url=m["thumbnail"].split("?")[0];assert url.startswith(("https://thumb.wikimedia.org/","https://upload.wikimedia.org/"))
  req=urllib.request.Request(url,headers={"User-Agent":"Salve1Catalog/1.0 (https://github.com/Faysk/salve1)"})
  with urllib.request.urlopen(req,timeout=12) as res:
   assert res.status==200 and res.headers.get_content_type()==m["mime"] and m["mime"] in ("image/jpeg","image/png")
   b=res.read(1000001);assert len(b)<=1000000
  im=Image.open(io.BytesIO(b));w,h=im.size;assert (w,h)==(m["thumbwidth"],m["thumbheight"]) and w>=300 and h>=350;im.verify()
  out[q]={"status":"approved","kind":"historical_image","url":url,"width":w,"height":h,"source_page":m["page"],"rights_evidence":m["page"]+"#Licensing","license":license,"license_url":"https://creativecommons.org/licenses/"+license_path+"/"+version+"/","credit":artist+" / Wikimedia Commons","reviewed_at":"2026-12-11","display_allowed":True,"share_allowed":False,"note":note+". Photograph license recorded; depicted screen, packaging or cabinet artwork may have separate rights. Identification only, not a retail cover; no poster export; final review separate.","validated_bytes":len(b),"validated_sha256":hashlib.sha256(b).hexdigest(),"source_revision":m["revision"]}
  approved.append({"id":q,"year":y,"title":title,"kind":"historical_image","source":m["page"],"width":w,"height":h,"bytes":len(b)})
  print("PASS",q,title,w,h,len(b),flush=True)
 p.write_text(json.dumps(out,ensure_ascii=True,indent=2)+"\n",encoding="utf-8")
 (ROOT/"media-licensed-batch-v22.json").write_text(json.dumps({"approved":approved,"rejected":[{"title":"Galaga","source":"https://commons.wikimedia.org/wiki/File:Del_Tilt_al_Byte_-_15.jpeg","reason":"Cabinet partly obscured by person; insufficient visual clarity."},{"title":"Mortal Kombat II","source":"https://commons.wikimedia.org/wiki/File:Mortal_Kombat_II_arcade_cabinet.jpg","reason":"Close-up of controls; insufficient title identification."}],"publisher_conditional":[]},indent=2)+"\n",encoding="utf-8")
 print("Total",len(out))
if __name__=="__main__":main()

