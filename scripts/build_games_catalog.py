"""Build the Salve1 games raw catalog from a pinned, CC0 Wikidata snapshot."""
import argparse, csv, hashlib, json, re, unicodedata, zipfile
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

SHA = "2722c64937e61714c37da550c0456ced1722e12b"
AS_OF = date(2026, 12, 9)
FIELDS = ["id","title","title_pt","year","first_recorded_date","date_precision","status","platforms","genres","developers","publishers","series","instance_of","external_ids","release_evidence","flags","source_revision"]
def compact(v): return json.dumps(v, ensure_ascii=False, separators=(",",":"), sort_keys=True)
def norm(s): return " ".join(re.sub(r"[^\w]+"," ",unicodedata.normalize("NFKC",s).casefold()).split())
def write_csv(path, rows, fields=FIELDS):
    with path.open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields,lineterminator="\n"); w.writeheader(); w.writerows(rows)
def main():
    p=argparse.ArgumentParser(); p.add_argument("archive",type=Path); p.add_argument("--out",type=Path,default=Path("data/games/catalog")); args=p.parse_args()
    out=args.out; out.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(args.archive) as z:
        names=z.namelist()
        root=names[0].split("/")[0]+"/"
        assert root == "focalnull-data-"+SHA+"/", root
        def get(path): return json.loads(z.read(root+path))
        def load(prefix,key):
            result={}; total=0
            for name in sorted(names):
                if name.startswith(root+prefix) and name.endswith(".json"):
                    for r in json.loads(z.read(name)):
                        total+=1; q=r[key]
                        if q in result and result[q]!=r: raise ValueError("conflicting duplicate "+q)
                        result[q]=r
            return result,total
        matched,mcount=load("matched/","wikidata")
        details,dcount=load("sources/wikidata-details/games/","id")
        labels=get("sources/wikidata-details/labels.json")["items"]
        license_text=z.read(root+"sources/wikidata-details/LICENSE-DATA.md").decode()
        assert "CC0" in license_text
    def label(q): return labels.get(q,{}).get("en") or labels.get(q,{}).get("mul") or q
    def named(ids): return compact([{"id":q,"name":label(q)} for q in sorted(set(ids))])
    buckets=defaultdict(list); dup=defaultdict(list); states=Counter(); years=Counter(); flagcounts=Counter()
    for q in sorted(set(details)|set(matched),key=lambda q:int(q[1:])):
        g=details.get(q,{}); m=matched.get(q,{}); ls=g.get("labels",{})
        title=ls.get("en") or m.get("label_en") or ls.get("mul") or ls.get("pt") or next(iter(ls.values()),"") or q
        flags=[]; evidence=[]; dates=[]
        if not g: flags.append("missing_details")
        for d in g.get("release_dates",[]):
            if d.get("rank")=="deprecated": continue
            raw=d.get("time",""); match=re.fullmatch(r"\+?(\d{4})-(\d{2})-(\d{2})T.*",raw)
            precision=d.get("precision",0); qual=d.get("qualifiers",{})
            evidence.append({"time":raw,"precision":precision,"type":[{"id":t,"name":label(t)} for t in qual.get("P3831",[])],"platform":qual.get("P400",[]),"region":qual.get("P291",[]),"statement":d.get("statement",""),"rank":d.get("rank","")})
            if not match or precision<9: continue
            y,mo,day=map(int,match.groups())
            try: dt=date(y,mo if precision>=10 else 1,day if precision>=11 else 1)
            except ValueError: continue
            display=dt.isoformat()[:{9:4,10:7}.get(precision,10)]
            dates.append((dt,precision,display))
        dates.sort(key=lambda t:(t[0],-t[1]))
        first=dates[0] if dates else None
        year=first[0].year if first else None
        types={t["name"].casefold() for e in evidence for t in e["type"]}
        if types: flags.append("release_type_review")
        if any("early access" in t for t in types): flags.append("early_access_review")
        if any(g.get("relations",{}).get(k) for k in ("P747","P629","P4969")): flags.append("edition_relation_review")
        if len({d[0].year for d in dates})>1: flags.append("multiple_release_years")
        if not ls.get("en") and not m.get("label_en"): flags.append("no_english_title")
        if g.get("is_game") is False: status="non_game_review"
        elif not g: status="missing_details"
        elif not first: status="undated"
        elif first[0]>AS_OF: status="future"
        elif year<1972: status="pre_1972"
        else: status="historical_candidate"
        if first and first[1]<11: flags.append("imprecise_date")
        if year==AS_OF.year and first and first[1]<11: flags.append("current_year_release_unconfirmed")
        ids=dict(m.get("ids",{}))
        for k in ("steam","igdb","gog","nintendo_eshop","mobygames"):
            if g.get(k): ids[k]=g[k]
        row=dict(id=q,title=title,title_pt=ls.get("pt",""),year=year or "",first_recorded_date=first[2] if first else "",date_precision=first[1] if first else "",status=status,platforms=named(g.get("platforms",[])),genres=named(g.get("genres",[])),developers=named(g.get("developers",[])),publishers=named(g.get("publishers",[])),series=named(g.get("series",[])),instance_of=named(g.get("instance_of",[])),external_ids=compact(ids),release_evidence=compact(evidence),flags=";".join(flags),source_revision=g.get("lastrevid",""))
        bucket=str(year) if status=="historical_candidate" else status
        buckets[bucket].append(row); states[status]+=1; flagcounts.update(flags)
        if status=="historical_candidate": years[year]+=1; dup[(year,norm(title))].append(q)
    for bucket,rows in sorted(buckets.items()):
        rows.sort(key=lambda r:(norm(r["title"]),r["id"]))
        write_csv(out/(bucket+".csv"),rows)
    groups=[dict(year=y,normalized_title=t,ids=";".join(qs),count=len(qs)) for (y,t),qs in sorted(dup.items()) if len(qs)>1]
    write_csv(out/"possible-duplicates.csv",groups,["year","normalized_title","ids","count"])
    summary={"source_commit":SHA,"source_archive_sha256":hashlib.file_digest(args.archive.open("rb"),"sha256").hexdigest(),"as_of":AS_OF.isoformat(),"source_license":"CC0-1.0","details_rows":dcount,"matched_rows":mcount,"unique_ids":len(set(details)|set(matched)),"overlap_ids":len(set(details)&set(matched)),"status_counts":dict(states),"years":{str(y):years[y] for y in range(1972,AS_OF.year+1)},"flags":dict(flagcounts),"possible_duplicate_groups":len(groups),"possible_duplicate_records":sum(g["count"] for g in groups)}
    assert sum(states.values())==summary["unique_ids"]
    assert sum(years.values())==states["historical_candidate"]
    (out/"manifest.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    print(json.dumps(summary,ensure_ascii=True))
if __name__=="__main__": main()

