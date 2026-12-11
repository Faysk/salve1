"""Read public oEmbed metadata only, not playback or audio downloads."""
import concurrent.futures,datetime,json,subprocess,urllib.parse,urllib.request,urllib.error
from pathlib import Path
ROOT=Path("data/games/curation")
def check(pair):
 q,t=pair
 url="https://www.youtube.com/watch?v="+t["video"] if t.get("video") else t["spotify"]
 api="https://www.youtube.com/oembed" if t.get("video") else "https://open.spotify.com/oembed"
 try:
  req=urllib.request.Request(api+"?"+urllib.parse.urlencode({"url":url,"format":"json"}),headers={"User-Agent":"Salve1Catalog/1.0"})
  with urllib.request.urlopen(req,timeout=10) as r:d=json.load(r)
  return {"id":q,"expected_title":t["title"],"url":url,"metadata_title":d.get("title"),"author":d.get("author_name"),"status":"metadata_available"}
 except urllib.error.HTTPError as e:return {"id":q,"url":url,"status":"review","http":e.code}
 except Exception as e:return {"id":q,"url":url,"status":"review","reason":type(e).__name__}
def main():
 tracks=json.loads(subprocess.check_output(["node","--input-type=module","-e","import {tracks} from './public/games/soundtrack.mjs';console.log(JSON.stringify(tracks))"],encoding="utf-8"))
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:rows=list(pool.map(check,tracks.items()))
 out={"checked_at":datetime.datetime.now(datetime.timezone.utc).isoformat(),"results":rows,"note":"Metadata availability is not actual playback, region availability, rights or identity approval. Album links require manual track selection."}
 (ROOT/"soundtrack-link-health.json").write_text(json.dumps(out,ensure_ascii=True,indent=2)+"\n",encoding="utf-8")
 print(json.dumps(rows,ensure_ascii=True))
if __name__=="__main__":main()

