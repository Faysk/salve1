"""Verify collected anime candidates against the raw source snapshots."""
import json, pathlib, re, collections
root=pathlib.Path(__file__).resolve().parents[1]/'data/anime'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
raw={}; total=0; ranges=[]
for file in sorted((root/'raw').glob('*.json')):
    s=read(file)
    assert s['source']=='https://query.wikidata.org/sparql' and s['license']=='CC0'
    ranges.extend(range(s['range'][0],s['range'][1]+1))
    for row in s['rows']:
        qid=row['work']['value'].split('/')[-1]
        assert re.fullmatch(r'Q[1-9]\d*',qid)
        date=row['date']['value'][:10]
        assert re.fullmatch(r'\d{4}-\d{2}-\d{2}',date)
        assert s['range'][0]<=int(date[:4])<=s['range'][1]
        assert date<='2026-12-10'
        g=raw.setdefault(qid,{'dates':set(),'labels':set(),'types':set()})
        g['dates'].add((date,row['prop']['value']))
        label=row.get('workLabel',{}).get('value',qid)
        if label!=qid:g['labels'].add(label)
        g['types'].add(row['kind']['value'].split('/')[-1]);total+=1
assert sorted(ranges)==list(range(1963,2027))
data=read(root/'candidates.json');report=read(root/'report.json')
assert len(data)==len(raw)==len({r['id'] for r in data})
counts=collections.Counter()
for r in data:
    qid=r['qid'];g=raw[qid]
    assert r['id']=='anime:'+qid and r['source']=='https://www.wikidata.org/wiki/'+qid
    assert r['status']=='review_required'
    assert set(r['labels'])==g['labels'] and set(r['types'])==g['types']
    assert {(d['date'][:10],d['property']) for d in r['dateEvidence']}==g['dates']
    years={int(d[:4]) for d,_ in g['dates']}
    assert r['candidateYear']==min(years)
    assert ('year_conflict' in r['flags'])==(len(years)>1)
    assert ('missing_label' in r['flags'])==(not g['labels'])
    assert ('multiple_types' in r['flags'])==(len(g['types'])>1)
    counts[str(r['candidateYear'])]+=1
assert set(counts)==set(map(str,range(1963,2027)))
assert report['rawRows']==total and report['distinctCandidates']==len(data)
assert report['countsByCandidateYear']==dict(counts) and report['yearsWithCandidates']==64 and report['approved']==0
for field,flag in [('yearConflicts','year_conflict'),('missingLabels','missing_label'),('multipleTypes','multiple_types'),('afterCutoff','after_cutoff')]:
    assert report[field]==sum(flag in r['flags'] for r in data)
print(f'PASS {total} source rows, {len(data)} unique candidates, 64 years, provenance and review gate')
