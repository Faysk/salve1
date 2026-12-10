"""Bounded Wikidata film discovery and enrichment, review only."""
import argparse
import datetime as dt
import hashlib
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

UA = "Salve1 film research (https://github.com/Faysk/salve1)"
WDQS = "https://query.wikidata.org/sparql"
API = "https://www.wikidata.org/w/api.php"
QID = re.compile(r"Q[1-9][0-9]*")
PROPS = ("P31","P577","P2047","P57","P495","P136","P1476","P345","P4947")

def request(endpoint, params):
    req = urllib.request.Request(endpoint+"?"+urllib.parse.urlencode(params),headers={"User-Agent":UA,"Accept":"application/json"})
    with urllib.request.urlopen(req,timeout=22) as response:
        raw = response.read(12_000_001)
    if len(raw)>12_000_000: raise ValueError("response exceeds bound")
    return json.loads(raw), hashlib.sha256(raw).hexdigest()

def query(start, end, cap):
    if not start < end or not 1<=cap<=1000: raise ValueError("invalid partition")
    return f'''SELECT DISTINCT ?film WHERE {{
 ?film wdt:P577 ?date ; wdt:P31 wd:Q11424 .
 FILTER(?date >= "{start}T00:00:00Z"^^xsd:dateTime && ?date < "{end}T00:00:00Z"^^xsd:dateTime)
}} LIMIT {cap+1}'''

def discover(start,end,cap):
    q=query(start,end,cap)
    data,sha=request(WDQS,{"query":q,"format":"json"})
    ids=sorted({b["film"]["value"].rsplit("/",1)[-1] for b in data["results"]["bindings"]})
    if not all(QID.fullmatch(x) for x in ids): raise ValueError("unexpected entity ID")
    return ids,{"start":str(start),"endExclusive":str(end),"query":q,"responseSHA256":sha,
                "count":len(ids),"cap":cap,"status":"partial" if len(ids)>cap else "complete_for_query"}

def project(entity):
    claims=entity.get("claims",{})
    return {"qid":entity["id"],"revision":entity.get("lastrevid"),
            "labels":entity.get("labels",{}),"aliases":entity.get("aliases",{}),
            "claims":{p:claims[p] for p in PROPS if p in claims}}

def enrich(ids):
    records, batches = [], []
    for i in range(0,len(ids),20):
        batch=ids[i:i+20]
        data,sha=request(API,{"action":"wbgetentities","ids":"|".join(batch),"props":"labels|aliases|claims|info",
                              "languages":"pt-br|pt|en","format":"json","maxlag":"5"})
        if "error" in data: raise ValueError(str(data["error"]))
        entities=data["entities"]
        if set(entities)!=set(batch) or any("missing" in v for v in entities.values()):
            raise ValueError("incomplete entity response")
        records.extend(project(entities[x]) for x in batch)
        batches.append({"ids":batch,"responseSHA256":sha})
        if i+20<len(ids): time.sleep(1)
    return records,batches

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("start",type=dt.date.fromisoformat)
    p.add_argument("end",type=dt.date.fromisoformat)
    p.add_argument("--cap",type=int,default=200)
    p.add_argument("--enrich",action="store_true")
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    if "public" in a.out.resolve().parts: p.error("review output cannot enter public/")
    if a.out.exists(): p.error("output already exists")
    if (a.end-a.start).days>31: p.error("maximum 31 days per partition")
    ids,meta=discover(a.start,a.end,a.cap)
    result={"retrievedAt":dt.datetime.now(dt.timezone.utc).isoformat(),"partition":meta,"ids":ids}
    if a.enrich and meta["status"]=="complete_for_query":
        time.sleep(1)
        result["records"],result["batches"]=enrich(ids)
    a.out.parent.mkdir(parents=True,exist_ok=True)
    with a.out.open("x",encoding="utf-8") as f: json.dump(result,f,ensure_ascii=False,indent=2)
    print(json.dumps({"partition":meta,"enriched":len(result.get("records",[]))}))
    return 2 if meta["status"]=="partial" else 0

if __name__=="__main__": raise SystemExit(main())
