"""First publisher-policy artwork candidate: exact official Rebirth image.
Preview display only, conditional on individual noncommercial fan project.
"""
from pathlib import Path
import json,urllib.request,io,hashlib
from PIL import Image
ROOT=Path("data/games/curation")
Q="Q112617712"
SOURCE="https://www.square-enix.com/ffvii/en-us/games/rebirth/"
POLICY="https://www.square-enix-games.com/en_US/documents/live-streaming-and-video-image-posting-guidelines-for-final-fantasy-vii-rebirth"
URL="https://fyre.cdn.sewest.net/ffvii-hub/6471442498774a5fd66555de/ffviirebirth_mobile_banner_496x516-58664490614280910.jpg"
NOTICE="\u00a9 SQUARE ENIX | CHARACTER DESIGN: TETSUYA NOMURA / ROBERTO FERRARI | LOGO ILLUSTRATION: \u00a9 YOSHITAKA AMANO"
def main():
 rows=json.loads((ROOT/"years/2024.json").read_text(encoding="utf-8"))
 assert any(r["id"]==Q and r["title"]=="Final Fantasy VII Rebirth" for r in rows)
 req=urllib.request.Request(URL,headers={"User-Agent":"Salve1Catalog/1.0 (https://github.com/Faysk/salve1)"})
 with urllib.request.urlopen(req,timeout=12) as res:
  assert res.status==200 and res.geturl()==URL and res.headers.get_content_type()=="image/jpeg"
  b=res.read(1000001);assert len(b)<=1000000
 im=Image.open(io.BytesIO(b));assert im.size==(496,516);im.verify()
 assert hashlib.sha256(b).hexdigest()=="da702f692f0b87e2110ac75967052bfa4f0e0e0d74753d47d7e88dc5ebe26861"
 asset={"id":Q,"year":2024,"title":"Final Fantasy VII Rebirth","status":"conditional_review","kind":"key_art","url":URL,"width":496,"height":516,"source_page":SOURCE,"rights_evidence":POLICY,"license_url":POLICY,"license":"Publisher fan-content guidelines (not Creative Commons)","credit":"Square Enix","required_notice":NOTICE,"reviewed_at":"2026-12-11","display_allowed":False,"share_allowed":False,"validated_bytes":len(b),"validated_sha256":hashlib.sha256(b).hexdigest(),"conditions":["Individual noncommercial use outside Japan","Display required legal notices on every surface showing the art","No use to advertise other products or services","No misleading endorsement, spoilers or modification","Remove promptly if publisher requests; review third-party rights","Confirm applicability to cross-publisher comparison portal before activating"],"note":"Official mobile key art, not retail cover. Verified image bytes and exact title. Not yet compiled or published. Conditional publisher permission is separate from open licensing."}
 path=ROOT/"publisher-media-candidates.json"
 old=json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
 old[Q]=asset;path.write_text(json.dumps(old,ensure_ascii=True,indent=2)+"\n",encoding="utf-8")
 print("PASS fixed title official artwork verified",Q,im.size,len(b),"conditional review")
if __name__=="__main__":main()

