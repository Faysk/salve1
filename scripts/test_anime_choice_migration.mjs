import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {migrateAnimeChoices} from './anime-choice-migration.mjs';
const {items}=JSON.parse(readFileSync(new URL('../data/anime/curation/identity-review-v1.json',import.meta.url),'utf8'));
const legacy=items.filter(x=>x.legacyId);
assert.equal(legacy.length,12);
for(const r of legacy){
 const previous={[r.year]:r.legacyId};
 const m=migrateAnimeChoices(previous,{},items);
 assert.equal(m.choices[r.year],r.id);
 assert.equal(m.canPersist,true);
 assert.equal(previous[r.year],r.legacyId);
 assert.deepEqual(migrateAnimeChoices(previous,m.choices,items),m);
}
const a=legacy.find(x=>x.legacyId==='dragon-ball-1986'),b=legacy.find(x=>x.legacyId==='saint-seiya-1986');
const conflict=migrateAnimeChoices({1986:a.legacyId},{1986:b.id},items);
assert.equal(conflict.choices[1986],b.id);assert.equal(conflict.conflicts.length,1);assert.equal(conflict.canPersist,false);
assert.equal(migrateAnimeChoices({1987:a.legacyId},{},items).unresolved.length,1);
assert.equal(migrateAnimeChoices({1986:'unknown'},{},items).canPersist,false);
assert.equal(migrateAnimeChoices({}, {1986:'anime:Q999999999'},items).canPersist,false);
assert.throws(()=>migrateAnimeChoices({}, {}, [...items,a]));
assert.throws(()=>migrateAnimeChoices([],{},items));
assert.equal(migrateAnimeChoices(JSON.parse('{"__proto__":"bad"}'),{},items).canPersist,false);
console.log('PASS 12 alias migrations; idempotency, conflict, unknown IDs, wrong year, duplicate IDs and invalid input');
