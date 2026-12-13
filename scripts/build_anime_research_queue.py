from pathlib import Path
import json,re,hashlib,collections,unicodedata,argparse
p=argparse.ArgumentParser()
p.add_argument('--raw',type=Path,required=True)
p.add_argument('--sitelinks',type=Path,required=True)
p.add_argument('--out',type=Path,required=True)
a=p.parse_args()
raw=json.loads(a.raw.read_text(encoding='utf-8-sig'))
snap=json.loads(a.sitelinks.read_text(encoding='utf-8-sig'))
catalog=json.loads(Path('public/animes/catalog.js').read_text(encoding='utf-8-sig').strip().removeprefix('window.SALVE_ANIME_CATALOG = ').removesuffix(';'))
audit=json.loads(Path('docs/media/anime-expansion-priority.json').read_text(encoding='utf-8'))
known={r['id'].removeprefix('anime:') for r in catalog['items']}
def norm(s):return re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower())
titles={(r['year'],norm(r['title'])) for r in catalog['items']}
explicit={(r['year'],norm(r['title'])) for r in audit['discovery']+audit['verified']}
ids={r['qid'] for r in audit['verified'] if r['qid']}
links={r['work']['value'].split('/')[-1]:int(r['links']['value']) for r in snap}
assert len(known)==163 and len(raw)==6403
groups=collections.defaultdict(list);exclusions=collections.Counter()
for r in raw:
 y=r['candidateYear'];q=r['qid']; labels=r['labels']
 if q in known:exclusions['already_in_catalog']+=1;continue
 if not labels or 'missing_label' in r['flags']:exclusions['missing_label']+=1;continue
 label=labels[0]
 if re.search(r'^(list of|lista de|liste des|list episode|episode list|episodes of)',label,re.I):exclusions['episode_list']+=1;continue
 if (y,norm(label)) in titles:exclusions['exact_title_year_already_in_catalog']+=1;continue
 manual=q in ids or any((y,norm(l)) in explicit for l in labels)
 groups[y].append(dict(id='anime:'+q,qid=q,yearCandidate=y,title=label,types=r['types'],flags=r['flags'],sitelinks=links.get(q),priority='named_editorial_gap' if manual else 'historical_discovery',source='https://www.wikidata.org/wiki/'+q,identityStatus='pending',mediaStatus='pending',releaseApproved=False))
queue=[];annual=[]
for y in range(1963,2027):
 pool=groups[y]
 pool.sort(key=lambda r:(r['priority']!='named_editorial_gap',-(r['sitelinks'] or 0),bool(r['flags']),r['qid']))
 selected=pool[:20]
 queue.extend(selected)
 current=sum(r['year']==y for r in catalog['items'])
 annual.append(dict(year=y,current=current,eligibleRawCandidates=len(pool),shortlist=len(selected),atLeastFourPossible=current+len(selected)>=4))
assert len({r['qid'] for r in queue})==len(queue) and not any(r['releaseApproved'] for r in queue)
assert not ({r['qid'] for r in queue}&known)
data=dict(schemaVersion=1,checkedAt='2026-12-13',baseCommit='99a562d6b39a19be96144a29495a9b33ddc839ae',source={'rawSha256':hashlib.sha256(a.raw.read_bytes()).hexdigest(),'sitelinksSha256':hashlib.sha256(a.sitelinks.read_bytes()).hexdigest(),'rawSource':'data/anime-ingestion-v1:data/anime/candidates.json','sitelinksQuery':'SELECT DISTINCT ?work ?links WHERE { VALUES ?kind { wd:Q63952888 wd:Q20650540 wd:Q117717390 wd:Q220898 wd:Q1047299 wd:Q113671041 wd:Q113687694 wd:Q11086742 } ?work wdt:P31 ?kind; wikibase:sitelinks ?links . FILTER(?links >= 2) }','license':'Wikidata structured data CC0','warning':'Sitelink count is an editorial discovery signal, not popularity, viewership, quality or Brazilian relevance. Null means not returned, not zero. Raw candidate dates and types can be wrong. No automatic import.'},metrics={'existing':len(known),'raw':len(raw),'sitelinkResults':len(snap),'rawWithSitelinks':sum(r['qid'] in links for r in raw),'shortlist':len(queue),'explicitMatches':sum(r['priority']=='named_editorial_gap' for r in queue),'years':len(annual),'exclusions':dict(exclusions)},annual=annual,items=queue)
a.out.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(data['metrics'],ensure_ascii=True))
print('sparse years',[(r['year'],r['shortlist']) for r in annual if r['shortlist']<20])
