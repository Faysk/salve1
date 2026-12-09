"""Verify the rating output against the original inventory."""
import csv,json,math
from pathlib import Path
from collections import Counter
from build_games_ratings import parse
assert parse("8/10")==80 and parse("35/40")==87.5 and parse("90%")==90
assert parse("100/10") is None and parse("A+") is None
base=Path("data/games/catalog"); out=Path("data/games/ratings")
m=json.loads((out/"manifest.json").read_text(encoding="utf-8"))
ids=set();counts=Counter(); zero_years=[]
for f in sorted(base.glob("*.csv")):
    if f.stem=="possible-duplicates":continue
    with f.open(encoding="utf-8") as s: original={r["id"]:r for r in csv.DictReader(s)}
    with (out/f.name).open(encoding="utf-8") as s: rows=list(csv.DictReader(s))
    assert set(original)=={r["id"] for r in rows} and len(rows)==len(original)
    ranks=[]; screened=[]; reach=[]
    for r in rows:
        q=r["id"];assert q not in ids;ids.add(q);assert r["year"]==original[q]["year"] and r["status"]==original[q]["status"]
        score=r["quality_score"]; counts["scored" if score else "unscored"]+=1;counts[r["decision"]]+=1
        if score:assert 0<=float(score)<=100 and r["tier"]!="UNRATED"
        else:assert r["tier"]=="UNRATED" and not r["annual_quality_rank"]
        if r["steam_total"]:
            p,n,t=map(int,(r["steam_positive"],r["steam_negative"],r["steam_total"]));assert p+n==t and t>0
            assert abs(float(r["steam_raw_pct"])-100*p/t)<=.0051
        for e in json.loads(r["review_evidence"]):
            if e["used"]:assert e["normalized"] is not None
            if e["source"]=="Q21039459" and "Q119576498" in e["methods"]:assert not e["used"]
        if r["annual_quality_rank"]:ranks.append(int(r["annual_quality_rank"]))
        if r["annual_screened_rank"]:screened.append(int(r["annual_screened_rank"]));assert r["decision"]=="ranked_candidate"
        if r["annual_steam_relevance_rank"]:reach.append(int(r["annual_steam_relevance_rank"]));assert r["steam_relevance_score"] and r["steam_year_popularity_percentile"]
    if f.stem.isdigit():
        assert sorted(ranks)==list(range(1,m["years"][f.stem]["scored"]+1))
        assert sorted(screened)==list(range(1,m["years"][f.stem]["ranked"]+1))
        assert sorted(reach)==list(range(1,len(reach)+1))
        if not ranks:zero_years.append(f.stem)
assert len(ids)==m["catalog_total"] and counts["scored"]==m["stats"]["scored"]
print(json.dumps({"result":"PASS","verified":len(ids),"counts":dict(counts),"years_without_scores":zero_years}))

