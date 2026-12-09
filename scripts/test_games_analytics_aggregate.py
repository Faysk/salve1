from aggregate_games_analytics import aggregate
import json
now=2000000000
events=[]
for i in range(32):
 events.append({"owner":f"{i:064x}","round_id":f"00000000-0000-4000-8000-{i:012x}","year":2004,"version":"v1-approved","candidates":[{"id":"Q1","position":1,"tier":"fixed"},{"id":"M1503","position":2,"tier":"rotation"}],"chosen":"Q1" if i<20 else None,"created_at":now})
a=aggregate(events+[events[0],{**events[0],"created_at":now-31*86400}],now=now)
assert a["totals"]=={"closed_rounds":32,"skipped_rounds":12}
assert a["rejected"]==1 and len(a["candidates"])==2
r=next(r for r in a["candidates"] if r["id"]=="Q1")
assert r["presented"]==32 and r["chosen"]==20 and r["selection_rate"]==.625 and r["distinct_browsers"]==32
assert not aggregate(events[:29],now=now)["candidates"]
assert "owner" not in json.dumps(a) and "round_id" not in json.dumps(a)
print("PASS aggregate: distinct browser threshold, deduplication, retention, rates, positions/opponents, no identifiers")

