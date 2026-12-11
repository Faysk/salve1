/**
 * Editorial pilot: source identity is separate from ranking approval.
 * Equal weight is used only for the unranked pilot. Never publish raw candidates.
 */
import { animeRound } from './anime-curation-engine.mjs';
export function buildPilot(records, raw) {
  const sources=new Map(raw.map(r=>[r.id,r]));
  const ids=new Set(), aliases=new Set(), years=new Set();
  const items=records.map(r=>{
    const ref=sources.get(r.id);
    if(!ref || ref.candidateYear!==r.year || r.identityStatus!=='matched' || r.premiereReview!=='primary_confirmed' || !r.title || !['TV','film'].includes(r.format))throw Error('Unverified pilot record: '+r.id);
    if(ids.has(r.id)||r.legacyId&&aliases.has(r.legacyId))throw Error('Duplicate identity');
    ids.add(r.id);if(r.legacyId)aliases.add(r.legacyId);years.add(r.year);
    return {id:r.id,storageId:r.legacyId||r.qid,year:r.year,title:r.title,format:r.format,source:r.evidence.find(x=>x.kind==='primary')?.url||null,anchor:!!r.legacyId,approved:true,score:1,scoreStatus:'unranked_editorial_pilot',media:null};
  });
  return {version:'editorial-pilot-1',ranking:false,years:[...years].sort((a,b)=>a-b),items};
}
export function pilotRound(pilot,year,savedStorageId,seenIds=[],random=Math.random){
  const saved=pilot.items.find(r=>r.year===year&&r.storageId===savedStorageId);
  const out=animeRound(pilot.items,year,saved?.id||null,seenIds,random);
  return {...out,savedUnavailable:Boolean(savedStorageId&&!saved)};
}
export function readPilotChoices(raw,pilot){
  if(!raw||typeof raw!=='object'||Array.isArray(raw))return {};
  return Object.fromEntries(Object.entries(raw).filter(([year,id])=>/^\d{4}$/.test(year)&&pilot.items.some(r=>r.year===Number(year)&&r.storageId===id)));
}
