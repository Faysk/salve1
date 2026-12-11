// Deterministic exposure audit of the actual deployed music rotation, no network.
import fs from 'node:fs';
import vm from 'node:vm';
import assert from 'node:assert/strict';
import {join} from 'node:path';
import {createHash} from 'node:crypto';
const [stage,output,policy="baseline"]=process.argv.slice(2);
assert.ok(["baseline","explore4"].includes(policy));
assert.ok(stage&&output,'Usage: node script <stage> <report.json>');
const read=n=>fs.readFileSync(join(stage,'public',n),'utf8'),json=n=>JSON.parse(read(n));
const source=read('rotation.js'),base=json('catalog.json'),pool=json('pool.json'),over=json('media-overrides.json'),status=json('pool-media-status.json'),evidence=json('pool-evidence.json');
const context=vm.createContext({document:{getElementById:()=>({addEventListener(){}})},data:{},selected:{},years:[],index:0,fetch:async p=>({ok:true,json:async()=>json(p.slice(1))}),base,evidence});
const marker="const tier=out.length<7?0:1";
if(policy==="explore4")assert.equal(source.split(marker).length,2,"Reviewed sampler changed");
const effective=policy==="explore4"?source.replace(marker,"const tier=out.length<6?0:1"):source;
vm.runInContext(effective,context);
await vm.runInContext('loadPool(base).then(x=>{data=x;poolEvidence=evidence})',context);
const result=vm.runInContext(`
(()=>{let seed=20261211;Math.random=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296};
const rounds=250,report={};
for(const mode of ['continuous','fresh']){
 const summary={rounds:0,slots:0,eligible:0,covered:0,excluded:0,repeatSlots:0,rotatingSlots:0,groups:{},years:[]};
 for(const y of Object.keys(data)){
  roundYear=null;roundRows=[];roundBags.clear();const all=data[y],fixed=all.slice(0,5),extra=all.slice(5),complete=all.length<=10;
  const eligible=extra.filter(r=>complete||eligibleRotation(y,r)),allowed=new Set(eligible.map(r=>r[2])),counts=new Map(all.map(r=>[r[2],0]));let prior=new Set();
  for(let i=0;i<rounds;i++){
   if(mode==='fresh'){roundYear=null;roundRows=[];roundBags.clear();prior=new Set()}
   const rows=sampleRound(y,true),ids=rows.map(r=>r[2]);
   if(ids.length!==10||new Set(ids).size!==10||fixed.some((r,j)=>r[2]!==ids[j])||ids.slice(5).some(id=>!allowed.has(id)))throw Error('invalid round '+y);
   ids.forEach((id,j)=>{counts.set(id,counts.get(id)+1);if(j>=5){summary.rotatingSlots++;if(prior.has(id))summary.repeatSlots++}});
   prior=new Set(ids.slice(5));summary.rounds++;summary.slots+=ids.length;
  }
  const add=(g,n)=>{const a=summary.groups[g]??={entries:0,presentations:0};a.entries++;a.presentations+=n};
  for(const r of fixed)add('fixed',counts.get(r[2]));
  for(const r of eligible){const id=r[2];add(complete?'complete':extra.indexOf(r)<15?'priority':'exploration',counts.get(id));if(!complete&&extra.indexOf(r)>=15)add(Object.hasOwn(poolEvidence[y]?.matches||{},id)&&poolMediaStatus[y]?.[id]==='title_match'?'exploration_evidence':'exploration_other',counts.get(id))}
  const vals=eligible.map(r=>counts.get(r[2]));summary.eligible+=vals.length;summary.covered+=vals.filter(n=>n>0).length;summary.excluded+=extra.length-eligible.length;
  summary.years.push({year:Number(y),eligible:vals.length,covered:vals.filter(n=>n>0).length,min:Math.min(...vals),max:Math.max(...vals)});
  const blocked=extra.find(r=>!allowed.has(r[2]));if(blocked){selected[y]=blocked[2];if(!sampleRound(y,true).some(r=>r[2]===blocked[2]))throw Error('saved lost');delete selected[y];if(!sampleRound(y,true,blocked[2]).some(r=>r[2]===blocked[2]))throw Error('requested lost')}
 }
 for(const g of Object.values(summary.groups))g.meanRate=g.presentations/(g.entries*rounds);
 report[mode]=summary;
}
return report})()
`,context);
assert.equal(result.continuous.rounds,19250);assert.equal(result.fresh.rounds,19250);
assert.equal(result.continuous.covered,result.continuous.eligible);
const report={schema:1,kind:'simulation_not_player_data',policy,effectiveSamplerHash:createHash('sha256').update(effective).digest('hex'),seed:20261211,roundsPerYear:250,release:json('portal-release.json').version,musicVersion:json('release.json').version,hashes:Object.fromEntries(['rotation.js','catalog.json','pool.json','pool-media-status.json','media-overrides.json','pool-evidence.json'].map(n=>[n,createHash('sha256').update(read(n)).digest('hex')])),scenarios:result};
fs.writeFileSync(output,JSON.stringify(report,null,2)+'\n');
for(const [mode,{years,...s}] of Object.entries(result))console.log(mode,JSON.stringify(s));