import assert from 'node:assert/strict';
import {nextRotation,restoreRotation,readRotation} from '../public/games/engine.mjs';
for(let n=1;n<=75;n++){
 const rows=Array.from({length:n},(_,i)=>({id:'Q'+(i+1),tier:i<5?'fixed':'rotation'}));
 for(const saved of [null,rows.at(-1).id]){
  let state={},seen=new Set(),previous=[];
  const need=rows.filter(r=>r.tier==='rotation'&&r.id!==saved).length;
  const slots=Math.min(10,n)-Math.min(5,n)-(saved&&n>5?1:0);
  const rounds=slots?Math.ceil(need/slots):1;
  for(let i=0;i<rounds;i++){
   const r=nextRotation(rows,saved,state);state=r.state;
   assert.equal(r.rows.length,Math.min(10,n));assert.equal(new Set(r.rows.map(x=>x.id)).size,r.rows.length);
   for(const f of rows.filter(x=>x.tier==='fixed'))assert.ok(r.rows.includes(f));
   if(saved)assert.ok(r.rows.some(x=>x.id===saved));
   for(const x of r.rows)if(x.tier==='rotation')seen.add(x.id);
   assert.deepEqual(restoreRotation(rows,saved,state),r.rows);
   if(previous.length&&n>=15&&!saved)assert.ok(r.rows.slice(5).some(x=>!previous.includes(x)));
   previous=r.rows;
   state=readRotation(JSON.stringify({version:'v9-review',years:{2004:state}}),'v9-review')[2004];
  }
  assert.equal(seen.size,rows.filter(r=>r.tier==='rotation').length,'coverage n='+n);
 }
}
assert.deepEqual(readRotation('bad','v9-review'),{});
assert.deepEqual(readRotation(JSON.stringify({version:'v8-review',years:{}}),'v9-review'),{});
const sample=Array.from({length:20},(_,i)=>({id:'Q'+(i+1),tier:i<5?'fixed':'rotation'}));
const corrupt={known:['Q999'],pending:['Q999','Q6','Q6'],previous:['Q999']};
assert.equal(restoreRotation(sample,null,corrupt),null);assert.equal(nextRotation(sample,null,corrupt).rows.length,10);
console.log('PASS fair rotation: 150 pool/saved variants, complete cycle coverage, saved/fixed retention, persistence, invalid state');

