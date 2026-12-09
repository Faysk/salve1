"""Aggregate consented closed rounds from a local JSON export. Never emit owner or round identifiers."""
import argparse,json,math,re,time
from collections import Counter,defaultdict
from pathlib import Path
ID=re.compile(r"[QM][1-9]\d{0,14}\Z")
def aggregate(events,minimum=30,now=None):
 now=int(time.time()) if now is None else now
 seen=set();totals=Counter();stats=defaultdict(Counter);position=defaultdict(Counter);opponents=defaultdict(Counter);owners=defaultdict(set);position_owners=defaultdict(set);opponent_owners=defaultdict(set);rejected=0
 for e in events:
  try:
   y=e["year"];v=e["version"];r=e["round_id"];o=e["owner"];created=e["created_at"];chosen=e["chosen"]
   c=json.loads(e["candidates"]) if isinstance(e["candidates"],str) else e["candidates"]
   ids=[a["id"] for a in c]
   assert type(y) is int and 1972<=y<=2026 and isinstance(v,str) and re.fullmatch(r"v[0-9]+(?:-[a-z0-9]+)*",v)
   assert isinstance(o,str) and re.fullmatch(r"[a-f0-9]{64}",o) and isinstance(r,str) and len(r)==36
   assert type(created) is int and now-30*86400<=created<=now+60
   assert 1<=len(ids)<=10 and len(set(ids))==len(ids) and all(ID.fullmatch(q) for q in ids)
   assert all(a["position"]==i+1 and a["tier"] in ("fixed","rotation") for i,a in enumerate(c))
   assert chosen is None or chosen in ids
  except (KeyError,TypeError,ValueError,AssertionError):rejected+=1;continue
  if (o,r) in seen:continue
  seen.add((o,r));totals["closed_rounds"]+=1;totals["skipped_rounds"]+=int(chosen is None)
  for a in c:
   q=a["id"];key=(y,v,q);owners[key].add(o);stats[key]["presented"]+=1;stats[key]["chosen"]+=int(q==chosen);stats[key]["fixed"]+=int(a["tier"]=="fixed");stats[key]["skipped"]+=int(chosen is None)
   pk=(*key,a["position"]);position_owners[pk].add(o);position[pk]["presented"]+=1;position[pk]["chosen"]+=int(q==chosen)
   for other in ids:
    if other!=q:
     op=(*key,other);opponent_owners[op].add(o);opponents[op]["copresented"]+=1
 def interval(k,n):
  p=k/n;z=1.96;center=(p+z*z/(2*n))/(1+z*z/n);half=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n)
  return [round(max(0,center-half),4),round(min(1,center+half),4)]
 result=[]
 for (y,v,q),c in sorted(stats.items()):
  n=c["presented"];k=c["chosen"];distinct=len(owners[(y,v,q)])
  if distinct<minimum:continue
  result.append({"year":y,"version":v,"id":q,"presented":n,"chosen":k,"distinct_browsers":distinct,"skipped":c["skipped"],"fixed_presentations":c["fixed"],"selection_rate":round(k/n,4),"positions":[{"position":p,**position[(y,v,q,p)]} for p in range(1,11) if len(position_owners[(y,v,q,p)])>=minimum],"opponents":[{"id":other,"copresented":counts["copresented"]} for (yy,vv,qq,other),counts in sorted(opponents.items()) if (yy,vv,qq)==(y,v,q) and len(opponent_owners[(yy,vv,qq,other)])>=minimum]})
 return {"minimum_distinct_browsers":minimum,"totals":dict(totals),"rejected":rejected,"suppressed_candidates":len(stats)-len(result),"candidates":result,"note":"Opt-in closed rounds only, not viewport impressions or unique people. Repeated rounds by a browser are correlated; descriptive rates, not representative rankings. Position/opponent counts are exploratory, not causal adjustments."}
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("input",type=Path);p.add_argument("output",type=Path);p.add_argument("--minimum",type=int,default=30);a=p.parse_args()
 if a.minimum<30:raise SystemExit("Minimum 30 distinct browser IDs")
 data=json.loads(a.input.read_text(encoding="utf-8-sig"));assert isinstance(data,list)
 a.output.write_text(json.dumps(aggregate(data,a.minimum),indent=2)+"\n",encoding="utf-8")

