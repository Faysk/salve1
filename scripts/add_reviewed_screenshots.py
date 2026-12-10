"""Explicit reviewed media batch, with exact catalog identities and image type."""
import json,urllib.request,io,hashlib
from pathlib import Path
from PIL import Image
from refresh_games_commons_media import request,parse
root=Path("data/games/curation")
records=[
("Q4047361",1989,"Prince of Persia","Prince of Persia 1 - Macintosh - Starting screen.png","Jordan Mechner","CC BY-SA 4.0"),
("Q486410",2001,"Anarchy Online","Anarchy Online Land Control Area.png","Funcom Productions","CC BY-SA 3.0"),
("Q580202",2002,"Syberia","Syberia 02 - Oscar.jpg","Anuman Interactive","CC BY-SA 3.0"),
("Q130887",2009,"Killing Floor","Killing Floor Biohazard1.jpg","Tripwire Interactive","CC BY-SA 3.0"),
("Q218568",2012,"Super Hexagon","Super Hexagon - iPad Hexagon 02.png","Terry Cavanagh","CC BY-SA 3.0"),
("Q15916871",2013,"Charlie Murder","Charlie Murder screenshot 5.png","Ska Studios","CC BY-SA 3.0"),
("Q17989013",2014,"Abyss Odyssey","Abyss Odyssey - Screenshot 01.jpg","ACE Team","CC BY-SA 3.0"),
]
def main():
 f=root/"reviewed-preview-media.json";out=json.loads(f.read_text(encoding="utf-8-sig"))
 names=[r[3] for r in records];metadata=parse(request(names),names)
 approved=[];rejected=[]
 for q,y,title,name,artist,license in records:
  try:
   rows=json.loads((root/"years"/f"{y}.json").read_text(encoding="utf-8"))
   assert any(r["id"]==q and r["title"]==title for r in rows),"identity"
   m=metadata[name]
   assert m["status"]=="permission_lead" and not m["flags"],m["status"]
   assert m["license"]==license,m["license"]
   url=m["thumbnail"];assert url.startswith(("https://thumb.wikimedia.org/","https://upload.wikimedia.org/"))
   req=urllib.request.Request(url,headers={"User-Agent":"Salve1Catalog/1.0 (https://github.com/Faysk/salve1)"})
   with urllib.request.urlopen(req,timeout=12) as res:
    assert res.status==200 and res.headers.get_content_type().startswith("image/")
    b=res.read(1000001);assert len(b)<=1000000
   im=Image.open(io.BytesIO(b));w,h=im.size;assert w>=300 and h>=180;im.verify()
   version=license.rsplit(" ",1)[-1]
   out[q]={"status":"approved","kind":"screenshot","url":url,"width":w,"height":h,"source_page":m["page"],"rights_evidence":m["page"]+"#Licensing","license":license,"license_url":"https://creativecommons.org/licenses/by-sa/"+version+"/","credit":artist+" / Wikimedia Commons","reviewed_at":"2026-12-10","display_allowed":True,"share_allowed":False,"note":"Copyright holder permission recorded by Commons VRT. Screenshot of game, not official cover. Unmodified thumbnail, identification only, no endorsement or poster export.","validated_bytes":len(b),"validated_sha256":hashlib.sha256(b).hexdigest(),"source_revision":m["revision"]}
   approved.append({"id":q,"year":y,"title":title,"kind":"screenshot","source":m["page"],"width":w,"height":h,"bytes":len(b)})
   print("PASS",q,title,w,h,len(b),flush=True)
  except Exception as e:
   rejected.append({"id":q,"title":title,"reason":str(e)[:200]});print("SKIP",q,str(e)[:200],flush=True)
 f.write_text(json.dumps(out,ensure_ascii=True,indent=2)+"\n",encoding="utf-8")
 (root/"media-batch-2026-12-10.json").write_text(json.dumps({"approved":approved,"rejected":rejected,"deferred":[{"id":"Q1141140","reason":"Little Big Adventure source image dates original to 1994; catalog currently places it in 1996. Resolve before display."}]},indent=2)+"\n",encoding="utf-8")
 print("Total media",len(out),"new",len(approved),"rejected",len(rejected))
 assert approved
if __name__=="__main__":main()

