// Evidence scores are reviewer-supplied values, not fabricated popularity.
export const WEIGHTS = Object.freeze({globalPopularity:25,brRelevance:25,culturalImpact:20,audienceRating:15,historicalInfluence:10,criticalReception:5});
export function scoreAnime(evidence) {
  if (!evidence || typeof evidence !== 'object' || Array.isArray(evidence)) throw new TypeError('Invalid evidence');
  if (Object.keys(evidence).some(k=>!Object.hasOwn(WEIGHTS,k))) throw new Error('Unknown evidence dimension');
  let covered=0, sum=0; const missing=[];
  for(const [key,weight] of Object.entries(WEIGHTS)){
    const row=evidence[key];
    if(row===null || row===undefined){missing.push(key);continue;}
    if(!Number.isFinite(row.value)||row.value<0||row.value>100||!Array.isArray(row.sources)||!row.sources.length||row.sources.some(s=>typeof s!=='string'||!s.startsWith('https://'))) throw new Error('Invalid scored evidence: '+key);
    covered+=weight;sum+=weight*row.value;
  }
  const score=covered?Math.round(sum/covered*100)/100:null;
  // Coverage is not a probability or a popularity score.
  return {score,coverage:covered,missing,rankingReady:covered>=60,anchorReady:covered>=75&&!missing.includes('brRelevance')&&!missing.includes('culturalImpact')};
}
export function animeRound(candidates, year, savedId=null, seenIds=[], random=Math.random) {
  if(!Number.isInteger(year)||year<1963||year>2026||!Array.isArray(candidates)||!Array.isArray(seenIds))throw new Error('Invalid round input');
  const pool=candidates.filter(x=>x.year===year&&x.approved===true);
  if(new Set(pool.map(x=>x.id)).size!==pool.length)throw new Error('Duplicate anime identity');
  if(pool.some(x=>!/^anime:Q[1-9]\d*$/.test(x.id)||!Number.isFinite(x.score)||x.score<0||x.score>100))throw new Error('Invalid candidate');
  const sort=(a,b)=>b.score-a.score||(a.id<b.id?-1:a.id>b.id?1:0);
  const fixed=pool.filter(x=>x.anchor===true).sort(sort).slice(0,4);
  const selected=[...fixed];
  const saved=pool.find(x=>x.id===savedId);
  if(saved&&!selected.some(x=>x.id===saved.id))selected.push(saved);
  const pinned=new Set(selected.map(x=>x.id)), rotating=pool.filter(x=>!pinned.has(x.id)).sort(sort);
  const eligible=new Set(rotating.map(x=>x.id));
  const seen=new Set(seenIds.filter(id=>eligible.has(id)));
  const selectedIds=new Set(pinned);
  while(selected.length<Math.min(10,pool.length)){
    let options=rotating.filter(x=>!selectedIds.has(x.id)&&!seen.has(x.id));
    if(!options.length){
      // A cycle only resets once every currently rotating title has appeared.
      if(rotating.some(x=>!seen.has(x.id)&&!selectedIds.has(x.id)))throw new Error('Rotation invariant');
      seen.clear(); options=rotating.filter(x=>!selectedIds.has(x.id));
    }
    if(!options.length)break;
    const r=random();if(!Number.isFinite(r)||r<0||r>=1)throw new Error('Invalid random value');
    let point=r*options.reduce((s,x)=>s+Math.max(1,x.score),0);
    let choice=options.at(-1);
    for(const x of options){point-=Math.max(1,x.score);if(point<0){choice=x;break;}}
    selected.push(choice);selectedIds.add(choice.id);seen.add(choice.id);
  }
  return {items:selected,nextSeenIds:[...seen],savedUnavailable:Boolean(savedId&&!saved)};
}
