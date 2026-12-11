import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {buildPilot,pilotRound,readPilotChoices} from './anime-editorial-pilot.mjs';
const read=p=>JSON.parse(readFileSync(new URL('../data/anime/'+p,import.meta.url),'utf8'));
const records=read('curation/identity-review-v1.json').items, raw=read('candidates.json');
const pilot=buildPilot(records,raw);
assert.equal(pilot.items.length,records.length);
assert.equal(pilot.items.filter(r=>!/^Q[1-9]\d*$/.test(r.storageId)).length,12);
assert.equal(pilot.ranking,false);
assert.ok(pilot.items.every(r=>r.score===1&&r.scoreStatus==='unranked_editorial_pilot'&&r.media===null));
for(const year of pilot.years){
 const round=pilotRound(pilot,year,null,[],()=>0);
 assert.ok(round.items.length>0&&round.items.length<=10);
 assert.ok(round.items.every(r=>r.year===year));
 assert.equal(new Set(round.items.map(r=>r.id)).size,round.items.length);
}
for(const r of pilot.items){
 const saved=readPilotChoices({[r.year]:r.storageId},pilot);
 assert.equal(saved[r.year],r.storageId);
 assert.ok(pilotRound(pilot,r.year,r.storageId,[],()=>0.5).items.some(x=>x.id===r.id));
}
assert.deepEqual(readPilotChoices({1986:'one-piece-1999',2002:'naruto-2002'},pilot),{2002:'naruto-2002'});
assert.throws(()=>buildPilot([...records,records[0]],raw));
assert.throws(()=>buildPilot([{...records[0],year:1999}],raw));
assert.equal(pilotRound(pilot,1986,'unknown',[],()=>0).savedUnavailable,true);
console.log('PASS',pilot.items.length,'editorial titles,',pilot.years.length,'years, compatibility and source gates');
