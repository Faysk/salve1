"""Resolve explicitly reviewed Wikipedia article candidates to Wikidata.
Read-only review output; never overwrite local IDs or approve poster rights.
"""
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import re
import time
import urllib.parse
import urllib.request

UA="Salve1 film research (https://github.com/Faysk/salve1)"
API="https://www.wikidata.org/w/api.php"
QID=re.compile(r"Q[1-9][0-9]*")

def fetch(params):
    req=urllib.request.Request(API+"?"+urllib.parse.urlencode(params),headers={"User-Agent":UA,"Accept":"application/json"})
    with urllib.request.urlopen(req,timeout=18) as res: raw=res.read(16_000_001)
    if len(raw)>16_000_000: raise ValueError("response too large")
    data=json.loads(raw)
    if "error" in data: raise ValueError(str(data["error"]))
    return data,hashlib.sha256(raw).hexdigest()

def values(entity,prop):
    return [s["mainsnak"]["datavalue"]["value"] for s in entity.get("claims",{}).get(prop,[])
            if s.get("rank")!="deprecated" and s.get("mainsnak",{}).get("snaktype")=="value" and "datavalue" in s["mainsnak"]]

def review(seed,entity):
    year=seed["year"]
    dates=values(entity,"P577")
    years=sorted({int(d["time"][1:5]) for d in dates if isinstance(d,dict) and d.get("precision",0)>=9 and re.match(r"^\+\d{4}-",d.get("time",""))})
    classes=[v.get("id") for v in values(entity,"P31") if isinstance(v,dict)]
    film_class=bool({"Q11424","Q202866","Q20650540"} & set(classes))
    ids=values(entity,"P345")
    status="candidate_review"
    if not film_class: status="class_review"
    elif year not in years: status="year_conflict"
    elif years and min(years)!=year: status="earlier_date_review"
    return {"localId":seed["localId"],"expectedYear":year,"article":seed["article"],"site":seed.get("site","enwiki"),"qid":entity["id"],
            "revision":entity.get("lastrevid"),"status":status,"releaseYears":years,"classIds":classes,
            "imdbIds":ids,"tmdbIds":values(entity,"P4947"),"posterCandidates":values(entity,"P3383"),
            "durationClaims":values(entity,"P2047"),"dateClaims":entity.get("claims",{}).get("P577",[]),
            "posterStatus":"not_reviewed"}

def resolve(seeds):
    if len({s["localId"] for s in seeds})!=len(seeds) or len({(s.get("site","enwiki"),s["article"]) for s in seeds})!=len(seeds):
        raise ValueError("duplicate seed")
    results=[]; batches=[]
    sites=sorted({s.get("site","enwiki") for s in seeds})
    if not set(sites)<={"enwiki","ptwiki"}: raise ValueError("unsupported site")
    chunks=[(site,group[i:i+12]) for site in sites for group in [[s for s in seeds if s.get("site","enwiki")==site]] for i in range(0,len(group),12)]
    for index,(site,batch) in enumerate(chunks):
        titles=[s["article"] for s in batch]
        data,sha=fetch({"action":"wbgetentities","sites":site,"titles":"|".join(titles),
                        "props":"claims|sitelinks|info","sitefilter":site,"format":"json","maxlag":"5"})
        lookup={}
        for q,e in data.get("entities",{}).items():
            if QID.fullmatch(q) and "missing" not in e:
                title=e.get("sitelinks",{}).get(site,{}).get("title")
                if title: lookup.setdefault(title,[]).append(e)
        for s in batch:
            matches=lookup.get(s["article"],[])
            if len(matches)==1: results.append(review(s,matches[0]))
            else: results.append({"localId":s["localId"],"expectedYear":s["year"],"article":s["article"],"site":site,"status":"unresolved_article","qid":None,"posterStatus":"not_reviewed"})
        batches.append({"site":site,"articles":titles,"responseSHA256":sha})
        if index+1<len(chunks): time.sleep(1)
    return {"retrievedAt":dt.datetime.now(dt.timezone.utc).isoformat(),"batches":batches,"records":results}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("seeds",type=Path)
    p.add_argument("--out",required=True,type=Path)
    a=p.parse_args()
    if "public" in a.out.resolve().parts or a.out.exists(): p.error("new review-only output required")
    seeds=json.loads(a.seeds.read_text(encoding="utf-8"))
    report=resolve(seeds)
    with a.out.open("x",encoding="utf-8") as f: json.dump(report,f,ensure_ascii=False,indent=2)
    from collections import Counter
    print(json.dumps({"count":len(report["records"]),"statuses":dict(Counter(r["status"] for r in report["records"])),
                      "posterCandidates":sum(bool(r.get("posterCandidates")) for r in report["records"])}))
if __name__=="__main__": main()
