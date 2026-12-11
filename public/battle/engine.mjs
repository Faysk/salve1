// Pure bracket engine. A snapshot of annual choices and a replayable decision log.
const valid=r=>r&&Number.isInteger(r.year)&&r.year>=1900&&r.year<=2100&&typeof r.id==='string'&&/^[A-Za-z0-9_-]{1,80}$/.test(r.id);
export const key=r=>r.year+':'+r.id;
export function create(entries,rng=Math.random){
 if(!Array.isArray(entries)||entries.length<2||entries.length>201||!entries.every(valid)||new Set(entries.map(r=>r.year)).size!==entries.length)throw Error('entries');
 const seed=entries.map(({year,id})=>({year,id}));
 for(let i=seed.length-1;i>0;i--){const j=Math.floor(rng()*(i+1));[seed[i],seed[j]]=[seed[j],seed[i]]}
 return {version:1,seed,decisions:[]};
}
export function replay(s){
 if(!s||s.version!==1||!Array.isArray(s.seed)||s.seed.length<2||s.seed.length>201||!s.seed.every(valid)||new Set(s.seed.map(r=>r.year)).size!==s.seed.length||!Array.isArray(s.decisions)||s.decisions.length>=s.seed.length)throw Error('state');
 let queue=s.seed.slice(),next=[],round=1,history=[],i=0;
 while(queue.length>1||next.length){
  if(queue.length===1){next.push(queue.shift());}
  if(!queue.length){queue=next;next=[];round++;continue}
  if(queue.length===1)break;
  const pair=queue.slice(0,2);
  if(i===s.decisions.length)return {round,pair,history,winner:null,remaining:s.seed.length-i};
  const decision=s.decisions[i++];const winner=pair.find(r=>key(r)===decision);if(!winner)throw Error('decision');
  history.push({round,winner,loser:pair.find(r=>r!==winner)});queue.splice(0,2);next.push(winner);
 }
 if(i!==s.decisions.length||queue.length!==1)throw Error('state');
 return {round,pair:[],history,winner:queue[0],remaining:1};
}
export function choose(s,id){const r=replay(s);if(!r.pair.some(p=>key(p)===id))throw Error('choice');return {...s,decisions:[...s.decisions,id]}}
export function undo(s){replay(s);return {...s,decisions:s.decisions.slice(0,-1)}}