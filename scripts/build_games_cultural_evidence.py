"""Map documented cultural/sales signals onto exact annual identities; no automatic approval."""
import csv,json,re,unicodedata
from pathlib import Path
from collections import defaultdict,Counter
BASE=Path("data/games");ROOT=BASE/"curation"
SOURCE={
 "lan":("brazil_lan_house",["https://www.nic.br/noticia/na-midia/que-fim-levaram-as-i-lan-houses-i-locais-classicos-para-jogar-e-usar-pcs-nos-anos-2000/","https://canaltech.com.br/games/jogos-de-lan-house-que-marcaram-brasil/"]),
 "tectoy":("brazil_publisher_history",["https://www.industriadejogos.com.br/estudio/Tectoy/"]),
 "museum":("museum_recognition",["https://www.museumofplay.org/exhibits/world-video-game-hall-of-fame/inducted-games/"]),
 "switch":("publisher_sales",["https://www.nintendo.co.jp/ir/en/finance/software/switch.html"]),
 "3ds":("publisher_sales",["https://www.nintendo.co.jp/ir/en/finance/software/3ds.html"]),
 "switch2":("publisher_sales",["https://www.nintendo.co.jp/ir/en/finance/software/index.html"])}
def norm(s):return " ".join(re.sub(r"[^\w]+"," ",unicodedata.normalize("NFKC",s).casefold()).split())
def read(p):
 with p.open(encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f))
def main():
 overrides=json.loads((ROOT/"release-overrides.json").read_text(encoding="utf-8-sig"))
 bytitle=defaultdict(list);byyear=defaultdict(dict)
 for y in range(1972,2027):
  for r in read(BASE/"catalog"/f"{y}.csv"):
   q=r["id"];target=overrides.get(q,{}).get("game_year",y)
   for t in {r["title"],r["title_pt"],overrides.get(q,{}).get("title","")}:
    if t:
     pair=(target,q,r["title"])
     if pair not in bytitle[norm(t)]:bytitle[norm(t)].append(pair)
   byyear[target][q]=r
 current={}
 for f in (Path("public/games/catalog/v7-review")).glob("*.json"):
  for r in json.loads(f.read_text(encoding="utf-8")):current[r["id"]]={**r,"year":int(f.stem)}
 entries=[];stats=Counter()
 for line in (ROOT/"cultural-evidence-input.txt").read_text(encoding="utf-8-sig").splitlines():
  if not line.strip():continue
  kind,y,title,*value=line.split("|");y=int(y);signal,urls=SOURCE[kind]
  matches=bytitle[norm(title)];ids=sorted({q for yy,q,_ in matches if yy==y})
  if not ids:ids=sorted(q for q,r in current.items() if r["year"]==y and norm(r["title"])==norm(title))
  e={"year":y,"title":title,"kind":signal,"sources":urls,"checked_at":"2026-12-09","status":"exact_identity_review" if len(ids)==1 else "unresolved","id":ids[0] if len(ids)==1 else None,"same_year_ids":ids,"other_matches":[{"year":yy,"id":q,"title":t} for yy,q,t in matches if yy!=y]}
  if title=="Priston Tale":e["release_evidence"]=["https://subagames.com/PressRelease.aspx/2008/10/6/83-new-priston-tale-server-on-subagames"]
  if title=="Lineage II":e["release_evidence"]=["https://www.gamespot.com/articles/lineage-ii-korean-launch-hits-jackpot/1100-6076726/"]
  if title=="GunBound":e["release_evidence"]=["https://corp.softnyx.com/infomation/index.html?link=4"];e["note"]="Global service 2003; original Korean service earlier; exact edition unresolved."
  if kind=="museum":e["inducted"]=int(value[0])
  if kind in ("switch","3ds","switch2"):
   e.update(units=int(value[0]),as_of="2026-03-31" if kind=="3ds" else "2026-09-30",platform={"switch":"Switch","switch2":"Switch 2","3ds":"3DS"}[kind],scope="outside Japan, Nintendo-published units only" if title=="Pok├®mon Pokopia" else "worldwide cumulative; bundles and digital included")
   if "Deluxe" in title or title=="Star Fox":e["edition_review"]=True
  if kind=="lan" and "note" not in e:e["note"]="Mentioned by at least one retrospective, not quantified Brazilian popularity. Sources as a group, not every title in both."
  if kind=="tectoy":e["note"]="Publisher history; release and derivative eligibility require review."
  e["already_candidate"]=e["id"] in current
  entries.append(e);stats[e["status"]]+=1;stats[signal]+=1;stats["new_candidate_leads"]+=bool(e["id"] and not e["already_candidate"])
 (ROOT/"cultural-evidence.json").write_text(json.dumps({"status":"review_only","comparison_baseline":"v7-review","entries":entries,"stats":dict(stats)},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 print(json.dumps(dict(stats)))
 for e in entries:
  if not e["id"]:print("UNRESOLVED",e["year"],ascii(e["title"]),e["same_year_ids"],[(x["year"],x["id"]) for x in e["other_matches"]][:5])
  elif not e["already_candidate"]:print("NEW",e["year"],e["id"],ascii(e["title"]))
if __name__=="__main__":main()

