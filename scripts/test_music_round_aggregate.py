from aggregate_music_rounds import aggregate
from copy import deepcopy
import json
now=2000000000
ids=[f'{i:011d}' for i in range(10)]
def event(i,round_no,chosen=None,**over):
 return dict(owner=f'{i:064x}',round_id=f'00000000-0000-4000-8000-{round_no:012x}',year=2004,version='0.36',policy='rotation-1',created_at=now,chosen=chosen,mode='organic',candidates=[dict(id=q,position=j,tier='fixed' if j<=5 else 'exploration') for j,q in enumerate(ids,1)],**over)
events=[event(i,i,ids[0] if i<15 else None) for i in range(30)]
# One browser contributes 70 additional chosen rounds.
events += [event(0,100+i,ids[0]) for i in range(70)]
r=aggregate(events,now=now)
a=next(x for x in r['candidates'] if x['id']==ids[0])
assert a['presented']==100 and a['chosen']==85 and a['distinct_browsers']==30
assert a['selection_rate']==.85 and a['browser_equal_rate']==.5
assert r['rounds']=={'organic':100,'organic_skipped':15}
assert a['positions'][0]['position']==1
assert len(r['candidates'])==10
assert aggregate(events[:29],now=now)['candidates']==[]
assert aggregate(events,minimum=31,now=now)['candidates']==[]
for minimum in (0,29,30.5):
 try:aggregate(events,minimum=minimum,now=now);raise AssertionError('unsafe threshold accepted')
 except ValueError:pass
# Exact retries are deduplicated; conflicting events with same key are removed.
conflict=deepcopy(events[0]);conflict['chosen']=ids[1]
saved=deepcopy(events[0]);saved.update(round_id='00000000-0000-4000-8000-000000000200',mode='saved')
requested=deepcopy(saved);requested.update(round_id='00000000-0000-4000-8000-000000000201',mode='requested')
bad=deepcopy(events[0]);bad['candidates'][1]['position']=1
stale=deepcopy(events[0]);stale['created_at']-=31*86400
other=deepcopy(events[1]);other['policy']='rotation-2'
# Separate policy with distinct round; do not pool into the first stratum.
other['round_id']='00000000-0000-4000-8000-000000000202'
r=aggregate(events+[events[0],conflict,saved,requested,bad,stale,other],now=now)
assert r['duplicate_records']==1 and r['conflicting_rounds']==1 and r['invalid_records']==2
assert r['rounds']=={'organic':100,'organic_skipped':15,'saved':1,'requested':1}
assert len(r['candidates'])==10 and r['suppressed_candidate_strata']==10
assert all(x['policy']=='rotation-1' for x in r['candidates'])
assert next(x for x in r['candidates'] if x['id']==ids[0])['presented']==99
serialized=json.dumps(r)
assert 'round_id' not in serialized and 'owner' not in serialized and events[0]['owner'] not in serialized
print('PASS music aggregation: exposure rates, equal browser weight, threshold, deduplication, conflicts, policy isolation, expiry, opt-in mode separation, no identifiers')