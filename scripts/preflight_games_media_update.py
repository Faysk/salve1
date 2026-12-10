"""Preflight an intentional Games update while preserving the live combined portal."""
import argparse,json,hashlib
from pathlib import Path
from verify_multicategory import fetch,digest,load,write,norm
def check(p):
 live_portal=json.loads(fetch("/portal-release.json"));live_music=json.loads(fetch("/release.json"));live_games=json.loads(fetch("/games/release.json"))
 new_portal=load(p/"portal-release.json");new_music=load(p/"release.json");new_games=load(p/"games/release.json")
 assert live_music==new_music,"music baseline changed"
 assert live_games["catalog"]=="v10-review" and live_games["reviewed_media"]==31,"live Games advanced"
 assert live_games["source_commit"].startswith("037e983"),"live portal advanced"
 assert new_games["catalog"]=="v11-review" and new_games["reviewed_media"]==50
 assert set(live_portal["files"])==set(new_portal["files"]),"portal paths changed"
 assert new_portal["version"]==live_portal["version"]
 for name,want in live_portal["files"].items():
  if name.startswith("games/"):continue
  path=p/name
  if digest(path.read_bytes())!=want:
   remote=fetch("/"+name)
   assert digest(remote)==want and norm(remote)==norm(path.read_bytes()),name+" substantive change"
   path.write_bytes(remote);new_portal["files"][name]=want
  assert digest(path.read_bytes())==want,name
 for name,want in new_games["files"].items():assert digest((p/"games"/name).read_bytes())==want,name
 write(p/"portal-release.json",new_portal)
 print("PASS intentional Games update, all existing non-Games portal assets preserved")
if __name__=="__main__":
 a=argparse.ArgumentParser();a.add_argument("--stage",type=Path,required=True);check(a.parse_args().stage/"public")

