import assert from 'node:assert/strict';
import {DatabaseSync} from 'node:sqlite';
import {readFileSync} from 'node:fs';
import {gamesAnalytics,purgeGamesAnalytics} from '../games-analytics.mjs';
const db=new DatabaseSync(':memory:');db.exec(readFileSync(new URL('../schema.sql',import.meta.url),'utf8'));db.exec(readFileSync(new URL('../migrations/0003_games_round_events.sql',import.meta.url),'utf8'));db.exec(readFileSync(new URL('../migrations/0003_games_round_events.sql',import.meta.url),'utf8'));
db.exec(readFileSync(new URL('../migrations/0004_games_analytics_revocations.sql',import.meta.url),'utf8'));db.exec(readFileSync(new URL('../migrations/0004_games_analytics_revocations.sql',import.meta.url),'utf8'));
db.prepare('INSERT INTO votes(year,voter,track) VALUES(?,?,?)').run(2004,'music-sentinel','music-id');
let prototype=false,allow=true;
const rows=Array.from({length:12},(_,i)=>({id:i===0?'M1503':'Q'+(i+1),tier:i<5?'fixed':'rotation',cover:{}})),ids=rows.slice(0,10).map(r=>r.id);
const env={GAMES_ANALYTICS_ENABLED:'1',GAMES_ANALYTICS_RETENTION_ENABLED:'1',ASSETS:{fetch:async r=>Response.json(r.url.endsWith('catalog-index.json')?{prototype,analyticsEnabled:true,version:'v1-approved',years:[2004]}:rows)},VOTES:{prepare(sql){return {bind(...args){return {run:async()=>db.prepare(sql).run(...args)}}}}},WRITE_LIMIT:{limit:async()=>({success:allow})},TOKEN_LIMIT:{limit:async()=>({success:allow})}};
const base='https://salve1.faysk.dev',token=crypto.randomUUID(),event={token,round:crypto.randomUUID(),year:2004,version:'v1-approved',candidates:ids,chosen:ids[0]};
const post=(obj,path='round',headers={})=>gamesAnalytics(new Request(base+'/api/games/analytics/'+path,{method:'POST',headers:{Origin:base,'Content-Type':'application/json',...headers},body:typeof obj==='string'?obj:JSON.stringify(obj)}),env);
async function status(r,n){assert.equal((await r).status,n)}
const count=()=>db.prepare('SELECT COUNT(*) AS n FROM games_round_events').get().n;
env.GAMES_ANALYTICS_ENABLED='0';await status(post(event),503);env.GAMES_ANALYTICS_ENABLED='1';env.GAMES_ANALYTICS_RETENTION_ENABLED='0';await status(post(event),503);env.GAMES_ANALYTICS_RETENTION_ENABLED='1';
prototype=true;await status(post(event),503);prototype=false;await status(post(event,'round',{Origin:'https://example.com'}),403);await status(post('x'.repeat(2049)),413);await status(post({...event,chosen:'Q99'}),400);await status(post({...event,candidates:[...ids.slice(1),'Q11']}),400);await status(post({...event,candidates:[...ids.slice(1),ids[1]]}),400);await status(post({...event,version:'v0-old'}),503);assert.equal(count(),0);
allow=false;await status(post(event),429);allow=true;await status(post(event),200);await status(post(event),200);assert.equal(count(),1);
const record=db.prepare('SELECT * FROM games_round_events').get();assert.equal(record.owner.length,64);assert.notEqual(record.owner,token);assert.equal(record.chosen,'M1503');assert.deepEqual(JSON.parse(record.candidates)[0],{id:'M1503',position:1,tier:'fixed'});
await status(post({...event,round:crypto.randomUUID(),chosen:null}),200);assert.equal(count(),2);
await status(post({...event,token:crypto.randomUUID(),round:crypto.randomUUID()}),200);assert.equal(count(),3);
env.GAMES_ANALYTICS_ENABLED='0';await status(post({token},'erase'),200);assert.equal(count(),1);env.GAMES_ANALYTICS_ENABLED='1';await status(post({...event,round:crypto.randomUUID()}),200);assert.equal(count(),1);await status(post({token},'erase'),200);assert.equal(db.prepare('SELECT COUNT(*) AS n FROM games_analytics_revocations').get().n,1);
await purgeGamesAnalytics(env,Math.floor(Date.now()/1000)+31*86400);assert.equal(count(),0);assert.equal(db.prepare('SELECT COUNT(*) AS n FROM games_analytics_revocations').get().n,0);assert.equal(db.prepare('SELECT COUNT(*) AS n FROM votes').get().n,1);
console.log('PASS analytics: consent gates, valid candidates, mixed IDs, deduplication, skip, token deletion, retention, music isolation');

