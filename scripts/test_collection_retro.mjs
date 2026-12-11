import assert from 'node:assert/strict';
import {summarize} from '../public/home/collection-retro.mjs';
const a={id:'music',name:'Músicas',years:[1989,1990,1991,2000]};
const b={id:'anime',name:'Animes',years:[1990,2000]};
let s=summarize([{c:a,rows:[]},{c:b,rows:[]}]);assert.equal(s.total,0);assert.equal(s.capacity,6);assert.deepEqual(s.leaders,[]);assert.equal(s.first,null);assert.deepEqual(s.completed,[]);
s=summarize([{c:a,rows:[['1989','a'],['1990','b'],['2000','c']]},{c:b,rows:[['2000','d'],['1990','e']]}]);
assert.equal(s.total,5);assert.equal(s.distinctYears,3);assert.equal(s.first,1989);assert.equal(s.last,2000);assert.deepEqual(s.leaders,[1990,2000]);assert.deepEqual(s.completed,[1980,2000]);assert.deepEqual(s.decades.map(d=>[d.year,d.count,d.capacity]),[[1980,1,1],[1990,2,3],[2000,2,2]]);
assert.deepEqual(s.decades[1].by,{music:1,anime:1});console.log('PASS empty, totals, distinct years, sparse catalog, ties, complete decades');
