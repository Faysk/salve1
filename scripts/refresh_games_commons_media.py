"""Refresh Commons metadata for exact known file identities, no automatic approval."""
import argparse,html,json,re,time,urllib.parse,urllib.request,urllib.error
from pathlib import Path
from html.parser import HTMLParser
from collections import Counter
ROOT=Path("data/games/curation")
API="https://commons.wikimedia.org/w/api.php"
class Plain(HTMLParser):
 def __init__(self):super().__init__();self.parts=[]
 def handle_data(self,data):self.parts.append(data)
def plain(value):
 p=Plain();p.feed(str(value or ""));return " ".join(" ".join(p.parts).split())[:220]
def canonical(s):return s.replace("_"," ").strip().casefold()
def request(titles):
 params={"action":"query","format":"json","formatversion":"2","maxlag":"5","prop":"imageinfo|categories|revisions","titles":"|".join("File:"+t for t in titles),"iiprop":"url|mime|size|sha1|extmetadata","iiurlwidth":"500","iiextmetadatafilter":"LicenseShortName|LicenseUrl|Artist|Credit|Copyrighted|Restrictions|LicenseReview|AttributionRequired","cllimit":"max","rvprop":"ids|timestamp","redirects":"1"}
 req=urllib.request.Request(API+"?"+urllib.parse.urlencode(params),headers={"User-Agent":"Salve1Catalog/1.0 (https://github.com/Faysk/salve1)","Accept":"application/json"})
 with urllib.request.urlopen(req,timeout=18) as res:data=json.load(res)
 if "error" in data:raise RuntimeError(data["error"].get("code","API error"))
 return data
def parse(data,titles):
 query=data["query"];mapping={canonical(x["from"]):canonical(x["to"]) for x in query.get("normalized",[])+query.get("redirects",[])}
 pages={canonical(p["title"]):p for p in query.get("pages",[])}
 result={}
 for t in titles:
  k=canonical("File:"+t)
  for _ in range(5):
   if k not in mapping:break
   k=mapping[k]
  p=pages.get(k,{})
  if p.get("missing") or not p.get("imageinfo"):
   result[t]={"status":"missing_or_unresolved"};continue
  i=p["imageinfo"][0];m=i.get("extmetadata",{})
  def val(key):return m.get(key,{}).get("value")
  categories=[x["title"] for x in p.get("categories",[])]
  flags=[x for x in categories if re.search(r"deletion request|copyright violation|license review|licence review|permission pending|disputed|non.free",x,re.I)]
  vrt=[x for x in categories if re.search(r"VRT permission|OTRS permission|VRTS permission",x,re.I)]
  rev=(p.get("revisions") or [{}])[0]
  license_name=plain(val("LicenseShortName"))
  mime=i.get("mime","")
  lane="blocked_review" if flags else "permission_lead" if vrt else "license_lead" if license_name else "manual_review"
  result[t]={"status":lane,"page":i.get("descriptionurl"),"revision":rev.get("revid"),"revision_timestamp":rev.get("timestamp"),"license":license_name,"license_url":val("LicenseUrl"),"artist":plain(val("Artist")),"credit":plain(val("Credit")),"copyrighted":plain(val("Copyrighted")),"restrictions":plain(val("Restrictions")),"license_review":plain(val("LicenseReview")),"mime":mime,"width":i.get("width"),"height":i.get("height"),"sha1":i.get("sha1"),"thumbnail":i.get("thumburl"),"thumbwidth":i.get("thumbwidth"),"thumbheight":i.get("thumbheight"),"flags":flags,"permission_categories":vrt,"category_truncated":"continue" in data}
 return result
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--limit",type=int,default=100);ap.add_argument("--output",type=Path,default=ROOT/"commons-live-review.json");a=ap.parse_args()
 queue=json.loads((ROOT/"media-work-queue.json").read_text(encoding="utf-8"))
 source=json.loads((ROOT/"media-review.json").read_text(encoding="utf-8"))
 priority={r["id"]:i for i,r in enumerate(queue)}
 files={}
 for r in sorted(source,key=lambda x:(priority.get(x["id"],99999),x["filename"])):
  if r["id"] not in priority:continue
  files.setdefault(r["filename"],[]).append({"id":r["id"],"kind":r["kind"],"year":r["year"]})
 old=json.loads(a.output.read_text(encoding="utf-8"))["files"] if a.output.exists() else {}
 old={k:v for k,v in old.items() if k in files}
 todo=[k for k in files if k not in old][:max(0,a.limit)]
 for start in range(0,len(todo),20):
  batch=todo[start:start+20]
  try:old.update(parse(request(batch),batch))
  except (urllib.error.URLError,RuntimeError,TimeoutError) as e:
   print("Stopped safely:",type(e).__name__,str(e)[:160]);break
  time.sleep(0.7)
 for k,v in old.items():v["games"]=files[k]
 out={"source":API,"date":"2026-12-09","status":"discovery_only","total_known_files":len(files),"checked":len(old),"counts":dict(Counter(v["status"] for v in old.values())),"files":old,"note":"No automatic display approval. Extmetadata/categories may be incomplete, verify file page and rights."}
 a.output.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 print(json.dumps({k:v for k,v in out.items() if k!="files"}))
if __name__=="__main__":main()

