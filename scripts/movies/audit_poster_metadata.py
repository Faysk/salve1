"""Read Commons poster license metadata for review. Never downloads images."""
import argparse
import hashlib
import json
from pathlib import Path
import urllib.parse
import urllib.request

API="https://commons.wikimedia.org/w/api.php"
UA="Salve1 film research (https://github.com/Faysk/salve1)"
FIELDS=("LicenseShortName","LicenseUrl","UsageTerms","Copyrighted","Artist","Credit","AttributionRequired","Restrictions","ImageDescription")

def inspect(records):
    files=sorted({f for r in records for f in r.get("posterCandidates",[]) if isinstance(f,str) and f.strip()})
    if len(files)>25: raise ValueError("review batch exceeds 25 posters")
    if not files:return {"files":[],"responseSHA256":None}
    params={"action":"query","titles":"|".join("File:"+f for f in files),"prop":"imageinfo",
            "iiprop":"url|mime|size|sha1|extmetadata","iiextmetadatafilter":"|".join(FIELDS),
            "format":"json","formatversion":"2","maxlag":"5"}
    req=urllib.request.Request(API+"?"+urllib.parse.urlencode(params),headers={"User-Agent":UA,"Accept":"application/json"})
    with urllib.request.urlopen(req,timeout=18) as res: raw=res.read(8_000_001)
    if len(raw)>8_000_000:raise ValueError("oversized response")
    data=json.loads(raw)
    if "error" in data:raise ValueError(str(data["error"]))
    result=[]
    for page in data["query"]["pages"]:
        info=(page.get("imageinfo") or [{}])[0]
        meta={k:v.get("value") for k,v in info.get("extmetadata",{}).items() if k in FIELDS}
        result.append({"title":page["title"],"pageId":page.get("pageid"),"source":info.get("descriptionurl"),
                       "sha1":info.get("sha1"),"mime":info.get("mime"),"width":info.get("width"),"height":info.get("height"),
                       "metadata":meta,"status":"manual_rights_review" if info else "missing_file",
                       "approvedForPublic":False})
    return {"files":result,"responseSHA256":hashlib.sha256(raw).hexdigest()}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("identity_report",type=Path)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    if "public" in a.out.resolve().parts or a.out.exists():p.error("new review-only output required")
    report=inspect(json.loads(a.identity_report.read_text(encoding="utf-8"))["records"])
    with a.out.open("x",encoding="utf-8") as f:json.dump(report,f,ensure_ascii=False,indent=2)
    print(json.dumps({"count":len(report["files"]),"sha256":report["responseSHA256"],
        "licenses":[{"title":r["title"],"license":r["metadata"].get("LicenseShortName"),"usage":r["metadata"].get("UsageTerms"),"copyrighted":r["metadata"].get("Copyrighted"),"status":r["status"]} for r in report["files"]]},ensure_ascii=True))
if __name__=="__main__":main()
