"""Verify the raw game catalog without trusting the builder's counters."""
import csv,json,sys
from pathlib import Path
from collections import Counter
p=Path(sys.argv[1] if len(sys.argv)>1 else "data/games/catalog")
m=json.loads((p/"manifest.json").read_text(encoding="utf-8"))
ids=set(); states=Counter(); years={}; wanted={"Pong":1972,"Super Mario Bros.":1985,"Sonic the Hedgehog":1991,"Doom":1993,"Half-Life":1998,"Grand Theft Auto: San Andreas":2004,"Half-Life 2":2004,"The Witcher 3: Wild Hunt":2015,"Red Dead Redemption 2":2018,"Elden Ring":2022}; found={t:[] for t in wanted}
for f in sorted(p.glob("*.csv")):
    if f.stem=="possible-duplicates": continue
    n=0
    with f.open(encoding="utf-8",newline="") as s:
        for r in csv.DictReader(s):
            assert r["id"] not in ids,r["id"]; ids.add(r["id"]); n+=1; states[r["status"]]+=1
            if f.stem.isdigit(): assert r["year"]==f.stem and r["status"]=="historical_candidate",r["id"]
            else: assert r["status"]==f.stem,r["id"]
            for field in ("platforms","genres","developers","publishers","series","instance_of","external_ids","release_evidence"): json.loads(r[field])
            if r["title"] in wanted: found[r["title"]].append([r["year"],r["id"]])
    if f.stem.isdigit(): years[f.stem]=n
assert len(ids)==m["unique_ids"]
assert dict(states)==m["status_counts"]
assert years==m["years"]
assert all(any(int(y)==wanted[t] for y,q in rows if y) for t,rows in found.items()),found
print(json.dumps({"verified_ids":len(ids),"year_files":len(years),"classic_checks":found,"status":"PASS"},ensure_ascii=True))

