import assert from 'node:assert/strict';import {create,replay,choose,undo,key} from '../public/battle/engine.mjs';
let duels=0;
for(const n of [...Array.from({length:76},(_,i)=>i+2),78,100,201])for(let run=0;run<2;run++){
 const seed=Array.from({length:n},(_,i)=>({year:1900+i,id:'id'+i}));let s=create(seed);
 while(!replay(s).winner){const r=replay(s);assert.equal(r.pair.length,2);assert.notEqual(key(r.pair[0]),key(r.pair[1]));const before=JSON.stringify(s);const v=choose(s,key(r.pair[run%2]));assert.equal(JSON.stringify(undo(v)),before);assert.deepEqual(replay(JSON.parse(JSON.stringify(v))),replay(v));s=v;duels++}
 const r=replay(s);assert.equal(s.decisions.length,n-1);assert.equal(new Set(r.history.map(h=>key(h.loser))).size,n-1);assert.ok(!r.history.some(h=>key(h.loser)===key(r.winner)));assert.throws(()=>choose(s,key(r.winner)));
}
assert.throws(()=>create([{year:2000,id:'a'}]));assert.throws(()=>replay({version:1,seed:[{year:2000,id:'a'},{year:2001,id:'b'}],decisions:['bad']}));
console.log('PASS',duels,'duels; sizes 2-78, 100, 201, replay, undo, unique eliminations and invalid state');