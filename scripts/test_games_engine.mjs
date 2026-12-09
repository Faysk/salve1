import assert from 'node:assert/strict';
import {YEARS,validateYear,sampleRound,parseBackup,shareFragment,readFragment,safeUrl} from '../public/games/engine.mjs';
const rows=Array.from({length:20},(_,i)=>({id:'Q'+(i+1),title:'Game '+i,tier:i<5?'fixed':'rotation',cover:null,reference:null}));
assert.equal(YEARS.length,55);assert.equal(validateYear(2004,rows),rows);
assert.throws(()=>validateYear(2004,[...rows,rows[0]]));assert.throws(()=>validateYear(2004,[{...rows[0],reference:'javascript:alert(1)'}]));assert.equal(safeUrl('https://user:pass@example.com'),null);
for(let i=0;i<100;i++){const a=sampleRound(rows,'Q20');assert.equal(a.length,10);assert.equal(new Set(a.map(r=>r.id)).size,10);assert.ok(a.some(r=>r.id==='Q20'));assert.deepEqual(a.slice(0,5),rows.slice(0,5));const b=sampleRound(rows,'Q20',a);assert.ok(b.some(r=>!a.includes(r)))}
assert.equal(sampleRound(rows.slice(0,3)).length,3);assert.equal(sampleRound([]).length,0);
const picks={2004:'Q83265',2018:'Q27438121'};assert.deepEqual(readFragment(shareFragment(picks)),picks);
assert.throws(()=>readFragment('#mix=2004:Q1,2004:Q2'));assert.throws(()=>readFragment('#mix=1900:Q1'));assert.throws(()=>parseBackup({format:'salve1-selection',version:1,selection:picks}));
assert.deepEqual(parseBackup({format:'salve1-games-selection',category:'games',version:1,selection:picks}),picks);
console.log('PASS engine: 100 randomized samples, saved retention, fixed candidates, validation, links, backup isolation');
