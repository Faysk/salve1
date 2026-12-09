"""Classify every raw catalog entity with traceable internet review evidence."""
import argparse,csv,json,hashlib,math,re,statistics,zipfile
from collections import Counter,defaultdict
from pathlib import Path
from bisect import bisect_right
AGG={"Q21039459":"OpenCritic","Q131917281":"CriticDB","Q117190337":"Kritikanstvo","Q150248":"Metacritic","Q40160":"GameRankings"}
PRESS={"Q3100340":"Gen4","Q2366665":"Gameblog.fr","Q2936149":"Canard PC","Q45836":"GameSpot","Q281055":"Jeuxvideo.com","Q281042":"Gamekult","Q207708":"IGN","Q591573":"Famitsu","Q21563301":"Nintendo Life","Q27197":"Game Informer","Q5265424":"Destructoid","Q2283786":"PC Gamer","Q281243":"Eurogamer"}
METHOD={"Q21039459":{"Q114712322"},"Q131917281":{"Q132178503"},"Q150248":{"Q106515043"},"Q117190337":{"","Q114712322"},"Q40160":{""}}
def dump(x):return json.dumps(x,ensure_ascii=False,separators=(",",":"),sort_keys=True)
def digest(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def num(s):
    try:return float(s)
    except (ValueError,TypeError):return None
def parse(s):
    m=re.fullmatch(r"\s*(\d+(?:[.,]\d+)?)\s*(?:/\s*(\d+(?:[.,]\d+)?)|(%))\s*",s)
    if not m:return None
    a=float(m[1].replace(",",".")); b=float(m[2].replace(",",".")) if m[2] else 100
    return 100*a/b if b in (4,5,10,20,40,100) and 0<=a<=b else None
def csvwrite(p,rs,fields):
    with p.open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields,lineterminator="\n"); w.writeheader(); w.writerows(rs)
def main():
    a=argparse.ArgumentParser();a.add_argument("sources",type=Path);a.add_argument("--out",type=Path,default=Path("data/games/ratings"));args=a.parse_args();out=args.out;out.mkdir(parents=True,exist_ok=True)
    root=args.sources; wd=root/"wikidata-ratings-2026-12-09.json"; st=root/"census-2026-12-09.csv"; zipf=root/"2722c64937e61714c37da550c0456ced1722e12b.zip"
    catalog={}; collisions=set()
    with Path("data/games/catalog/possible-duplicates.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):collisions.update(r["ids"].split(";"))
    for f in Path("data/games/catalog").glob("*.csv"):
        if f.stem=="possible-duplicates":continue
        with f.open(encoding="utf-8") as s:
            for r in csv.DictReader(s):assert r["id"] not in catalog;catalog[r["id"]]=r
    steamids=defaultdict(set); byid={}
    for q,r in catalog.items():
        raw=json.loads(r["external_ids"]).get("steam",[])
        ids=raw if isinstance(raw,list) else [raw]
        ids={str(i) for i in ids if str(i).isdigit()}
        byid[q]=ids
        for i in ids:steamids[i].add(q)
    with st.open(encoding="utf-8-sig",newline="") as f:
        steam={r["app_id"]:r for r in csv.DictReader(f)}
    with zipfile.ZipFile(zipf) as z:
        pv=json.loads(z.read(next(n for n in z.namelist() if n.endswith("/wikipedia-pageviews/pageviews.json"))))
    reviews=defaultdict(dict)
    for x in json.loads(wd.read_text(encoding="utf-8-sig"))["results"]["bindings"]:
        r={k:v["value"].rsplit("/",1)[-1] if v["type"]=="uri" else v["value"] for k,v in x.items()}
        q=r["game"]
        if q not in catalog:continue
        sid=r["statement"]; s=reviews[q].setdefault(sid,{"id":sid,"source":r["by"],"name":AGG.get(r["by"],PRESS.get(r["by"],r["by"])),"raw":r["score"],"methods":set(),"platforms":set(),"counts":set()})
        if r.get("method"):s["methods"].add(r["method"])
        if r.get("platform"):s["platforms"].add(r["platform"])
        if r.get("count"):s["counts"].add(r["count"])
    rows=defaultdict(list); stats=Counter(); source_counts=Counter()
    for q,r in catalog.items():
        e=[]; groups=defaultdict(list); counts=[]
        for s in reviews[q].values():
            for k in ("methods","platforms","counts"):s[k]=sorted(s[k])
            provider=s["source"]; methods=set(s["methods"]) or {""}; score=parse(s["raw"])
            accepted=score is not None and ((provider in AGG and methods<=METHOD[provider]) or (provider in PRESS and methods=={""}))
            s["normalized"]=round(score,3) if score is not None else None;s["used"]=accepted;e.append(s)
            if accepted:
                groups[provider].append(score);source_counts[provider]+=1
                counts.extend(n for v in s["counts"] if (n:=num(v)) is not None and n>=0)
        agg=[statistics.median(v) for k,v in groups.items() if k in AGG]
        press=[statistics.median(v) for k,v in groups.items() if k in PRESS]
        critic=statistics.median(agg or press) if agg or press else None
        options=[]; ambiguous=False
        for i in sorted(byid[q]):
            if len(steamids[i])!=1:ambiguous=True;continue
            if i not in steam:continue
            s=steam[i]
            try:p,n=int(s["total_positive"]),int(s["total_negative"])
            except (ValueError,TypeError):continue
            if min(p,n)<0 or p+n==0:continue
            options.append((p+n,i,p,n,s["name"]))
        # Multiple apps can be editions/platform releases. Do not sum potentially overlapping votes.
        best=max(options) if options else None
        total,app,pos,neg,steam_title=best if best else (0,"",0,0,"")
        raw=100*pos/total if total else None
        adjusted=100*(pos+14)/(total+20) if total else None
        reliable=total>=50
        if critic is not None and reliable:quality=.6*critic+.4*adjusted;basis="critic_and_steam"
        elif critic is not None:quality=critic;basis="critic_only"
        elif reliable:quality=adjusted;basis="steam_only"
        else:quality=None;basis="insufficient_evidence" if total or e else "unrated"
        if quality is None:tier="UNRATED"
        elif quality>=90:tier="S"
        elif quality>=80:tier="A"
        elif quality>=70:tier="B"
        elif quality>=60:tier="C"
        else:tier="D"
        confidence="none" if quality is None else "high" if reliable and total>=500 and agg and max(counts or [0])>=20 else "medium" if reliable and total>=500 or len(agg)>=2 or max(counts or [0])>=20 else "low"
        flags=r["flags"].split(";") if r["flags"] else []
        if q in collisions:flags.append("same_year_title_collision")
        if ambiguous:flags.append("shared_steam_id")
        if len(options)>1:flags.append("multiple_steam_apps")
        if r["status"]!="historical_candidate":decision="quarantine"
        elif quality is None:decision="research"
        elif any(f in flags for f in ("same_year_title_collision","edition_relation_review","early_access_review","current_year_release_unconfirmed")):decision="editorial_review"
        elif confidence=="low":decision="evidence_review"
        else:decision="ranked_candidate"
        stats.update([basis,"decision_"+decision,"tier_"+tier])
        if e:stats["wikidata_evidence"]+=1
        if best:stats["steam_match"]+=1
        if quality is not None:stats["scored"]+=1
        if r["status"]=="historical_candidate" and quality is not None:stats["historical_scored"]+=1
        if pv["games"].get(q) is not None:stats["pageviews_match"]+=1
        fmt=lambda v:round(v,2) if v is not None else ""
        row={"id":q,"title":r["title"],"year":r["year"],"status":r["status"],"decision":decision,"tier":tier,"quality_score":fmt(quality),"quality_basis":basis,"confidence":confidence,"critic_score":fmt(critic),"critic_provider_count":len(groups),"critic_max_reported_count":max(counts or [0]) or "","steam_app_id":app,"steam_title":steam_title,"steam_positive":pos if best else "","steam_negative":neg if best else "","steam_total":total if best else "","steam_raw_pct":fmt(raw),"steam_adjusted_pct":fmt(adjusted),"steam_year_popularity_percentile":"","wikipedia_views_60d":pv["games"].get(q,""),"annual_quality_rank":"","annual_screened_rank":"","steam_relevance_score":"","annual_steam_relevance_rank":"","flags":";".join(flags),"review_evidence":dump(sorted(e,key=lambda s:s["id"])),"other_steam_apps":dump([{"id":i,"total":t,"positive":p,"negative":n,"title":name} for t,i,p,n,name in options if i!=app])}
        rows[r["year"] if r["status"]=="historical_candidate" else r["status"]].append(row)
    summary={}
    for bucket,rs in sorted(rows.items()):
        eligible=[r for r in rs if r["decision"]=="ranked_candidate"]
        volumes=sorted(int(r["steam_total"]) for r in rs if r["steam_total"]!="" and int(r["steam_total"])>=50)
        for r in rs:
            if volumes and r["steam_total"]!="" and int(r["steam_total"])>=50:r["steam_year_popularity_percentile"]=round(100*bisect_right(volumes,int(r["steam_total"]))/len(volumes),2)
        eligible.sort(key=lambda r:(-float(r["quality_score"]),-int(r["steam_total"] or 0),r["id"]))
        if bucket.isdigit():
            scored=sorted((r for r in rs if r["quality_score"]!=""),key=lambda r:(-float(r["quality_score"]),-int(r["steam_total"] or 0),r["id"]))
            for i,r in enumerate(scored,1):r["annual_quality_rank"]=i
            for i,r in enumerate(eligible,1):r["annual_screened_rank"]=i
            relevant=[r for r in scored if r["steam_year_popularity_percentile"]!=""]
            for r in relevant:r["steam_relevance_score"]=round(.7*float(r["quality_score"])+.3*float(r["steam_year_popularity_percentile"]),2)
            relevant.sort(key=lambda r:(-r["steam_relevance_score"],-int(r["steam_total"]),r["id"]))
            for i,r in enumerate(relevant,1):r["annual_steam_relevance_rank"]=i
        rs.sort(key=lambda r:(r["annual_quality_rank"]=="" ,r["annual_quality_rank"] or 0,r["quality_score"]=="",-float(r["quality_score"] or 0),r["id"]))
        csvwrite(out/(bucket+".csv"),rs,list(rs[0]))
        if bucket.isdigit():summary[bucket]={"total":len(rs),"scored":sum(r["quality_score"]!="" for r in rs),"ranked":len(eligible),"both":sum(r["quality_basis"]=="critic_and_steam" for r in rs),"top5":[{k:r[k] for k in ("id","title","quality_score","confidence","steam_total","critic_score")} for r in eligible[:5]]}
    manifest={"as_of":"2026-12-09","catalog_total":len(catalog),"sources":{"wikidata":{"url":"https://query.wikidata.org/sparql","sha256":digest(wd),"license":"CC0-1.0","query":"SELECT ?game ?statement ?score ?by ?count ?platform ?method WHERE { ?game p:P444 ?statement . ?statement ps:P444 ?score ; pq:P447 ?by . FILTER NOT EXISTS { ?statement wikibase:rank wikibase:DeprecatedRank } OPTIONAL { ?statement pq:P7887 ?count } OPTIONAL { ?statement pq:P400 ?platform } OPTIONAL { ?statement pq:P459 ?method } }"},"steam":{"url":"https://thegamecensus.com/data/games-index.csv","sha256":digest(st),"license":"CC-BY-4.0","attribution":"The Game Census (thegamecensus.com)","rows":len(steam)},"pageviews":{"as_of":pv["as_of"],"days":pv["days"],"source_commit":"2722c64937e61714c37da550c0456ced1722e12b","license":"CC0-1.0","sha256":digest(zipf)}},"stats":dict(stats),"review_sources":{AGG.get(k,PRESS.get(k,k)):v for k,v in source_counts.items()},"years":summary}
    assert sum(len(v) for v in rows.values())==len(catalog)
    (out/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    print(json.dumps({"total":len(catalog),"stats":dict(stats),"review_sources":manifest["review_sources"],"sample":{k:summary[k] for k in ("1972","1985","1998","2004","2018","2024")}},ensure_ascii=True))
if __name__=="__main__":main()


