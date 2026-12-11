"""Validate a review batch against the existing catalogue identities before editorial insertion.
No network access or writes to public assets. All results remain candidates.
"""
import argparse,json,re
from pathlib import Path
QID=re.compile(r"Q[1-9][0-9]*")

def validate(seeds,reports,previous):
    expected={s["localId"]:s["year"] for s in seeds}
    if not expected or len(expected)!=len(seeds):raise ValueError("Duplicate or empty seeds")
    old_ids=set();old_qids=set()
    for report in previous:
        for r in report["records"]:
            lid,qid=r["localId"],r["qid"]
            if lid in old_ids or qid in old_qids or not QID.fullmatch(qid or ""):
                raise ValueError("Invalid previous identity: "+lid)
            old_ids.add(lid);old_qids.add(qid)
    rows={};hashes=[]
    for report in reports:
        hashes.extend(b["responseSHA256"] for b in report["batches"])
        for r in report["records"]:
            lid=r["localId"]
            if lid not in expected or r["expectedYear"]!=expected[lid]:
                raise ValueError("Unexpected review identity: "+lid)
            if lid in rows and rows[lid]["status"]=="candidate_review":
                if r["status"]!="candidate_review" or r.get("qid")!=rows[lid].get("qid"):
                    raise ValueError("Conflicting retry: "+lid)
            rows[lid]=r
    if set(rows)!=set(expected):raise ValueError("Incomplete batch")
    qids=set()
    for lid,r in rows.items():
        qid=r.get("qid")
        if (lid in old_ids or r["status"]!="candidate_review" or not QID.fullmatch(qid or "")
            or qid in qids or qid in old_qids):
            raise ValueError("Unresolved or duplicate identity: "+lid)
        if expected[lid] not in r.get("releaseYears",[]) or not {"Q11424","Q202866","Q20650540"}.intersection(r.get("classIds",[])):
            raise ValueError("Incompatible evidence: "+lid)
        qids.add(qid)
    fields=("localId","expectedYear","article","site","qid","revision","status","releaseYears","classIds","imdbIds","tmdbIds","posterCandidates")
    return {"status":"review_only","source":"Wikidata","count":len(rows),"previousCount":len(old_ids),
            "responseSHA256":hashes,"records":[{k:rows[lid].get(k) for k in fields} for lid in sorted(rows)]}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seeds",type=Path,required=True)
    p.add_argument("--report",type=Path,action="append",required=True)
    p.add_argument("--previous",type=Path,action="append",required=True)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    if "public" in a.out.resolve().parts or a.out.exists():p.error("new review-only output required")
    read=lambda p:json.loads(p.read_text(encoding="utf-8-sig"))
    result=validate(read(a.seeds),[read(x) for x in a.report],[read(x) for x in a.previous])
    with a.out.open("x",encoding="utf-8") as f:json.dump(result,f,ensure_ascii=False,indent=2)
    print(json.dumps({k:v for k,v in result.items() if k!="records"}))
if __name__=="__main__":main()
