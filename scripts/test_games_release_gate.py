import json,tempfile,hashlib
from pathlib import Path
from verify_games_release import verify
from compile_games_catalog import compile_year
def dump(p,v):p.write_text(json.dumps(v,indent=2)+"\n",encoding="utf-8")
def expect_error(fn,needle):
 try:fn()
 except (ValueError,FileNotFoundError) as e:
  assert needle in str(e),str(e)
 else:raise AssertionError("gate accepted invalid release")
root=Path("data/games/curation")
expect_error(lambda:verify(Path("public/games"),root/"production-approvals.json"),"prototype")
with tempfile.TemporaryDirectory() as d:
 base=Path(d);games=base/"games";curation=base/"curation";(curation/"years").mkdir(parents=True);version="v99-test";target=games/"catalog"/version;target.mkdir(parents=True)
 approvals={};pools={}
 for y in range(1972,2027):
  src=[]
  for i in range(10):
   q=f"Q{y}{i}";src.append({"id":q,"year":y,"title":f"Fixture {q}","nomination_order":i})
   approvals[q]={"status":"approved","year":y,"identity_verified":True,"release_verified":True,"tier":"fixed" if i<5 else "rotation","evidence":["https://example.com/fixture"],"reference":None,"asset":{"status":"approved","url":"https://example.com/image.png","width":300,"height":400,"credit":"Fixture","license":"TEST","license_url":"https://example.com/license","source_page":"https://example.com/source","rights_evidence":"https://example.com/rights","kind":"cover","reviewed_at":"2026-12-09","display_allowed":True}}
  dump(curation/"years"/f"{y}.json",src)
  pools[y]=compile_year(y,src,approvals);dump(target/f"{y}.json",pools[y])
 ap=base/"approval.json";dump(ap,approvals)
 idx={"prototype":False,"version":version,"years":list(range(1972,2027)),"counts":{str(y):10 for y in range(1972,2027)},"short_years":{},"approval_sha256":hashlib.sha256(ap.read_bytes()).hexdigest()}
 ip=games/"catalog-index.json";dump(ip,idx)
 check=lambda:verify(games,ap,curation=curation)
 assert check()["approved"]==550
 (games/"catalog"/"v1-review").mkdir();expect_error(check,"review/obsolete");(games/"catalog"/"v1-review").rmdir()
 y=2004;dump(target/f"{y}.json",pools[y][:-1]);expect_error(check,"mismatch");dump(target/f"{y}.json",pools[y])
 dump(ip,{**idx,"approval_sha256":"0"*64});expect_error(check,"hash");dump(ip,idx)
 q="Q20040";approvals[q]["asset"]["kind"]="logo";dump(ap,approvals);idx["approval_sha256"]=hashlib.sha256(ap.read_bytes()).hexdigest();dump(ip,idx)
 dump(target/"2004.json",compile_year(2004,json.loads((curation/"years"/"2004.json").read_text()),approvals));expect_error(check,"logo alone")
 print("PASS synthetic approved 550-game release; rejects prototype, stale version, mismatched pool, changed approval hash and logos-only")

