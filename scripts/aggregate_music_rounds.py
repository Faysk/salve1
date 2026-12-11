"""Offline music analysis of hypothetical consented closed-round exports.
No collector, remote query, identifier export, or automatic ranking updates.
"""
import argparse,json,re,time
from collections import defaultdict,Counter
from pathlib import Path
ID=re.compile(r'[A-Za-z0-9_-]{11}\Z')
HASH=re.compile(r'[a-f0-9]{64}\Z')
UUID=re.compile(r'[a-f0-9]{8}-[a-f0-9]{4}-4[a-f0-9]{3}-[89ab][a-f0-9]{3}-[a-f0-9]{12}\Z')
VERSION=re.compile(r'[a-zA-Z0-9][a-zA-Z0-9._-]{0,63}\Z')
def parse(e,now):
 if not isinstance(e,dict):raise ValueError()
 y,v,p,o,r,t,chosen,c,mode=(e[k] for k in ('year','version','policy','owner','round_id','created_at','chosen','candidates','mode'))
 if type(y) is not int or not 1950<=y<=2026 or type(t) is not int or not now-30*86400<=t<=now+60:raise ValueError()
 if not all(isinstance(s,str) and VERSION.fullmatch(s) for s in (v,p)):raise ValueError()
 if not isinstance(o,str) or not HASH.fullmatch(o) or not isinstance(r,str) or not UUID.fullmatch(r):raise ValueError()
 if mode not in ('organic','saved','requested'):raise ValueError()
 if not isinstance(c,list) or len(c)!=10:raise ValueError()
 ids=[]
 for i,a in enumerate(c,1):
  if not isinstance(a,dict) or not isinstance(a.get('id'),str) or not ID.fullmatch(a['id']) or type(a.get('position')) is not int or a['position']!=i or a.get('tier') not in ('fixed','priority','exploration','complete','pinned'):raise ValueError()
  ids.append(a['id'])
 if len(set(ids))!=10 or chosen is not None and chosen not in ids:raise ValueError()
 if mode=='organic' and any(a['tier']=='pinned' for a in c):raise ValueError()
 return o,r,(y,v,p,t,chosen,mode,tuple((a['id'],a['position'],a['tier']) for a in c))
def aggregate(events,minimum=30,now=None):
 if type(minimum) is not int or minimum<30:raise ValueError('Minimum 30 distinct browser identifiers')
 now=int(time.time()) if now is None else now
 seen={};conflicts=set();rejected=duplicates=0
 for e in events:
  try:o,r,record=parse(e,now)
  except (KeyError,TypeError,ValueError):rejected+=1;continue
  key=(o,r)
  if key in seen:
   if seen[key]==record:duplicates+=1
   else:conflicts.add(key)
  else:seen[key]=record
 stats=defaultdict(lambda:defaultdict(lambda:[0,0]));positions=defaultdict(lambda:defaultdict(lambda:[0,0]))
 totals=Counter()
 for (o,r),(y,v,p,t,chosen,mode,c) in seen.items():
  if (o,r) in conflicts:continue
  totals[mode]+=1
  if mode!='organic':continue
  totals['organic_skipped']+=int(chosen is None)
  for id,pos,tier in c:
   k=(y,v,p,id,tier)
   for table,key in ((stats,k),(positions,(*k,pos))):
    counts=table[key][o];counts[0]+=1;counts[1]+=int(id==chosen)
 def describe(owners):
  n=sum(a[0] for a in owners.values());k=sum(a[1] for a in owners.values())
  return {'presented':n,'chosen':k,'distinct_browsers':len(owners),'selection_rate':round(k/n,6),'browser_equal_rate':round(sum(k/n for n,k in owners.values())/len(owners),6)}
 result=[]
 for (y,v,p,id,tier),owners in sorted(stats.items()):
  if len(owners)<minimum:continue
  row={'year':y,'version':v,'policy':p,'id':id,'tier':tier,**describe(owners),'positions':[]}
  for pos in range(1,11):
   group=positions.get((y,v,p,id,tier,pos),{})
   if len(group)>=minimum:row['positions'].append({'position':pos,**describe(group)})
  result.append(row)
 return {'schema':1,'minimum_distinct_browsers':minimum,'rounds':dict(totals),'invalid_records':rejected,'duplicate_records':duplicates,'conflicting_rounds':len(conflicts),'suppressed_candidate_strata':len(stats)-len(result),'candidates':result,'note':'Descriptive opt-in closed-round rates, not viewport impressions or unique people. Organic rounds only; saved/requested excluded. Browser-equal rate reduces repeated-browser influence, not confounding by position or competitors. No causal correction, no automatic promotions. Catalogue identity must be verified by the future collector. Small strata suppressed; output is not a guarantee of anonymity.'}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('input',type=Path);p.add_argument('output',type=Path);p.add_argument('--minimum',type=int,default=30);a=p.parse_args()
 data=json.loads(a.input.read_text(encoding='utf-8-sig'))
 if not isinstance(data,list):raise ValueError('Expected array of events')
 if a.input.resolve()==a.output.resolve():raise ValueError('Input and output must differ')
 a.output.write_text(json.dumps(aggregate(data,a.minimum),indent=2)+'\n',encoding='utf-8')