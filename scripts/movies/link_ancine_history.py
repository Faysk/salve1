"""Conservative historical ANCINE crosswalk. No automatic global merges."""
from collections import defaultdict, Counter
from profile_ancine_releases import normalized

def link(historical, releases):
    idx=defaultdict(list)
    for r in releases:
        idx[(normalized(r["titleBR"]),r["releaseYearBR"])].append(r)
    decisions=[]
    for h in historical:
        key=(normalized(h["titleBR"]),h["releaseYearBR"])
        matches=idx[key] if key[0] else []
        ids=sorted({r["certificate"] for r in matches if r["certificate"]})
        unlinked=sum(not r["certificate"] for r in matches)
        director=normalized(h.get("director") or "")
        known={normalized(r.get("director") or "") for r in matches}-{""}
        if not matches: status="no_exact_title_year"
        elif not ids: status="unrecognized_certificate"
        elif len(ids)>1 or unlinked: status="ambiguous_identity"
        elif not director or not known: status="director_unverified"
        elif known!={director}: status="director_conflict"
        else: status="strong_candidate_review"
        decisions.append({"rank":h["sourceRank"],"status":status,"certificates":ids,
                          "observations":len(matches),"unlinkedObservations":unlinked})
    return decisions

def summarize(decisions):
    return dict(sorted(Counter(x["status"] for x in decisions).items()))

if __name__=="__main__":
    import argparse,json
    from pathlib import Path
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("historical",type=Path)
    p.add_argument("releases",type=Path)
    p.add_argument("--out",type=Path)
    a=p.parse_args()
    if a.out and "public" in a.out.resolve().parts: p.error("review only")
    h=json.loads(a.historical.read_text(encoding="utf-8"))["records"]
    r=json.loads(a.releases.read_text(encoding="utf-8"))["records"]
    decisions=link(h,r)
    print(json.dumps(summarize(decisions)))
    if a.out:
        with a.out.open("x",encoding="utf-8") as f: json.dump(decisions,f,indent=2)
