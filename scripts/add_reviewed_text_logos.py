"""Review explicit exact-match text-logo leads for preview only; not covers."""
import json,urllib.parse,urllib.request,io,hashlib,re
from pathlib import Path
from PIL import Image,ImageStat
from refresh_games_commons_media import request,parse,canonical
ROOT=Path("data/games/curation")
FILES=[
("Q83265","Grand Theft Auto San Andreas logo.svg"),("Q193581","Half-Life 2 text logo.svg"),("Q726190","NFSU2.svg"),
("Q94671","Grand Theft Auto Vice City logo.svg"),("Q149106","Grand Theft Auto III logo.svg"),("Q94797","GTA IV logo.svg"),
("Q548203","Red-Dead-Redemption-Logo.svg"),("Q279446","Portal 2 Official Logo.png"),("Q1986744","The Last of Us logo.svg"),
("Q214232","Final Fantasy VII wordmark.svg"),("Q27438121","Red Dead Redemption 2 Logo.png"),("Q64826862","Elden Ring logo black.svg"),
("Q57270","BioShock-Logo.svg"),("Q11168","Super Mario Bros. Logo.svg"),("Q163628","Counter-Strike.svg"),
("Q4267401","EN The-Witcher-3 Logo-Black RGB.svg"),("Q211735","Assassins Creed II game logo.png"),
("Q3182559","Cyberpunk 2077 logo.svg"),("Q17154554","Bloodborne logo black.svg"),("Q96247255","Stray text-only logo black.svg")]
def get_text(names):
 params={"action":"query","format":"json","formatversion":"2","prop":"revisions","rvprop":"content|ids","rvslots":"main","titles":"|".join("File:"+n for n in names)}
 req=urllib.request.Request("https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode(params),headers={"User-Agent":"Salve1Catalog/1.0 (https://github.com/Faysk/salve1)"})
 with urllib.request.urlopen(req,timeout=18) as res: data=json.load(res)
 return {canonical(p["title"]):p["revisions"][0]["slots"]["main"]["content"] for p in data["query"]["pages"] if p.get("revisions")}
def main():
 f=ROOT/"reviewed-preview-media.json";out=json.loads(f.read_text(encoding="utf-8-sig"))
 known=json.loads((ROOT/"commons-live-review.json").read_text(encoding="utf-8"))["files"]
 fixed={r["id"]:r for r in json.loads((ROOT/"media-priority-missing.json").read_text(encoding="utf-8")) if r["role"]=="fixed"}
 names=[n for q,n in FILES if q in fixed];meta=parse(request(names),names);source=get_text(names)
 report={"approved":[],"rejected":[]}
 for q,n in FILES:
  try:
   assert q in fixed and q not in out
   m=meta[n];assert m["status"]=="license_lead" and m["license"]=="Public domain" and not m["flags"]
   assert any(g["id"]==q and g["kind"]=="logo" for g in known[n]["games"]),"exact identity"
   assert re.search(r"\{\{\s*PD[-_ ]textlogo\s*(?:\||\}\})",source.get(canonical("File:"+n),""),re.I),"explicit text-logo tag required"
   url=m["thumbnail"];assert url.startswith(("https://thumb.wikimedia.org/","https://upload.wikimedia.org/"))
   req=urllib.request.Request(url,headers={"User-Agent":"Salve1Catalog/1.0 (https://github.com/Faysk/salve1)"})
   with urllib.request.urlopen(req,timeout=10) as res:
    assert res.status==200 and res.headers.get_content_type().startswith("image/")
    b=res.read(1000001);assert len(b)<=1000000
   im=Image.open(io.BytesIO(b));w,h=im.size;assert w>=200 and h>=30;im.verify()
   im=Image.open(io.BytesIO(b)).convert("RGBA");opaque=[(r+g+b)/3 for r,g,b,a in im.getdata() if a>180]
   assert opaque,"blank"
   bg="light" if sum(opaque)/len(opaque)<140 else "dark"
   credit=m["artist"]
   assert credit and "unknown author" not in credit.casefold()
   out[q]={"status":"approved","kind":"logo","url":url,"width":w,"height":h,"source_page":m["page"],"rights_evidence":m["page"]+"#Licensing","license":"Public domain (Commons PD-textlogo)","license_url":"https://commons.wikimedia.org/wiki/Template:PD-textlogo","credit":credit+" / Wikimedia Commons","reviewed_at":"2026-12-10","display_allowed":True,"share_allowed":False,"background":bg,"note":"Exact text-logo lead, file page explicitly tagged PD-textlogo. Trademark and jurisdiction-specific rights may apply. Identification only, not endorsement or official cover; preview only, no export.","validated_bytes":len(b),"validated_sha256":hashlib.sha256(b).hexdigest(),"source_revision":m["revision"]}
   report["approved"].append({"id":q,"year":fixed[q]["year"],"title":fixed[q]["title"],"source":m["page"],"width":w,"height":h});print("PASS",q,fixed[q]["title"],w,h,bg,flush=True)
  except Exception as e:
   report["rejected"].append({"id":q,"file":n,"reason":str(e) or "metadata/identity/format gate"});print("SKIP",q,str(e),flush=True)
 f.write_text(json.dumps(out,ensure_ascii=True,indent=2)+"\n",encoding="utf-8")
 (ROOT/"media-logo-batch.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
 print("Total",len(out),"new",len(report["approved"]))
if __name__=="__main__":main()

