"""Bounded candidate discovery by English Wikipedia annual film categories.

Category membership is a discovery signal, not release-year or film-class proof.
No article prose or media copied. No writes to the playable catalogue.
"""
import argparse,datetime as dt,hashlib,json,re,time
from pathlib import Path
import urllib.parse,urllib.request

API="https://en.wikipedia.org/w/api.php"
UA="Salve1 film research (https://github.com/Faysk/salve1)"
QID=re.compile(r"Q[1-9][0-9]*")

def fetch(params):
    req=urllib.request.Request(API+"?"+urllib.parse.urlencode(params),headers={"User-Agent":UA,"Accept":"application/json"})
    with urllib.request.urlopen(req,timeout=15) as res: raw=res.read(2_000_001)
    if len(raw)>2_000_000:raise ValueError("Oversized response")
    data=json.loads(raw)
    if "error" in data:raise ValueError(str(data["error"]))
    return data,hashlib.sha256(raw).hexdigest()

def discover(year,max_batches=3,fetcher=fetch,sleeper=time.sleep):
    if not 1920<=year<=2026 or not 1<=max_batches<=20:raise ValueError("Invalid year or batch limit")
    params={"action":"query","generator":"categorymembers","gcmtitle":f"Category:{year} films",
            "gcmnamespace":"0","gcmtype":"page","gcmlimit":"50","prop":"pageprops",
            "ppprop":"wikibase_item","format":"json","formatversion":"2","maxlag":"5"}
    records={};hashes=[];cursor={};seen=set();missing=0
    for i in range(max_batches):
        data,sha=fetcher({**params,**cursor});hashes.append(sha)
        for page in data.get("query",{}).get("pages",[]):
            qid=page.get("pageprops",{}).get("wikibase_item","")
            if not QID.fullmatch(qid):missing+=1;continue
            rec={"qid":qid,"article":page["title"],"pageId":page["pageid"],"expectedYear":year,"status":"category_candidate"}
            if qid in records and records[qid]!=rec:raise ValueError("Conflicting category identity")
            records[qid]=rec
        cursor=data.get("continue",{})
        if not cursor:break
        if not isinstance(cursor,dict) or not set(cursor)<={"continue","gcmcontinue","ppcontinue"}:raise ValueError("Unexpected continuation")
        signature=json.dumps(cursor,sort_keys=True)
        if signature in seen:raise ValueError("Repeated continuation")
        seen.add(signature)
        if i+1<max_batches:sleeper(1)
    return {"source":f"https://en.wikipedia.org/wiki/Category:{year}_films","expectedYear":year,
            "status":"partial_category" if cursor else "complete_for_category_query",
            "continuation":cursor,"responseSHA256":hashes,"withoutQid":missing,
            "records":sorted(records.values(),key=lambda r:r["qid"])}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("year",type=int);p.add_argument("--max-batches",type=int,default=3);p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    if "public" in a.out.resolve().parts or a.out.exists():p.error("new review-only output required")
    report=discover(a.year,a.max_batches)
    report["retrievedAt"]=dt.datetime.now(dt.timezone.utc).isoformat()
    with a.out.open("x",encoding="utf-8") as f:json.dump(report,f,ensure_ascii=False,indent=2)
    print(json.dumps({**{k:v for k,v in report.items() if k!="records"},"count":len(report["records"])}))
if __name__=="__main__":main()
