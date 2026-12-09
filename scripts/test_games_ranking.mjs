import assert from 'node:assert/strict';
import {DatabaseSync} from 'node:sqlite';
import {readFileSync} from 'node:fs';
import {gamesRanking} from '../games-ranking.mjs';
const db=new DatabaseSync(':memory:');db.exec(readFileSync(new URL('../schema.sql',import.meta.url),'utf8'));db.exec(readFileSync(new URL('../migrations/0002_games_votes.sql',import.meta.url),'utf8'));db.exec(readFileSync(new URL('../migrations/0002_games_votes.sql',import.meta.url),'utf8'));
db.prepare('INSERT INTO votes(year,voter,track) VALUES(?,?,?)').run(2004,'music-sentinel','music-id');
let prototype=false,fail=false,allow=true,keys=[],calls=0;
const env={GAMES_RANKING_ENABLED:'1',ASSETS:{fetch:async r=>{const p=new URL(r.url).pathname;if(p.endsWith('catalog-index.json'))return Response.json({prototype,version:'v1-approved',years:[2004]});if(p.endsWith('2004.json'))return Response.json([{id:'Q83265',cover:{url:'https://example.com/a.png'}},{id:'Q193581',cover:{url:'https://example.com/b.png'}}]);return new Response('',{status:404})}},VOTES:{prepare(sql){calls++;if(fail)throw Error();return {bind(...args){return {all:async()=>({results:db.prepare(sql).all(...args)}),run:async()=>db.prepare(sql).run(...args)}}}}}};
for(const name of ['READ_LIMIT','WRITE_LIMIT','TOKEN_LIMIT'])env[name]={limit:async({key})=>{keys.push(key);return {success:allow}}};
const base='https://salve1.faysk.dev',token=crypto.randomUUID(),g='Q83265',other='Q193581';
const get=(year='2004')=>gamesRanking(new Request(base+'/api/games/ranking?year='+year),env);
const post=(obj,headers={},year='2004')=>gamesRanking(new Request(base+'/api/games/vote?year='+year,{method:'POST',headers:{Origin:base,'Content-Type':'application/json',...headers},body:typeof obj==='string'?obj:JSON.stringify(obj)}),env);
async function status(r,n){assert.equal((await r).status,n)}
env.GAMES_RANKING_ENABLED='0';await status(get(),503);env.GAMES_RANKING_ENABLED='1';prototype=true;await status(get(),503);prototype=false;assert.equal(calls,0);
await status(get('1900'),400);await status(get('2004&year=2005'),400);await status(get('2005'),400);
await status(post({token,game:g},{Origin:'https://example.com'}),403);await status(post({token,game:g},{'Sec-Fetch-Site':'cross-site'}),403);await status(post({token,game:g},{'Content-Type':'text/plain'}),415);
await status(post('x'.repeat(301)),413);await status(post('{'),400);await status(post({token:'bad',game:g}),400);await status(post({token,track:'music-id'}),400);await status(post({token,game:'Q99999'}),400);await status(post({token,game:g,remove:true}),400);assert.equal(calls,0);
allow=false;await status(get(),429);await status(post({token,game:g}),429);allow=true;
await status(post({token,game:g}),200);await status(post({token,game:other}),200);assert.deepEqual(await (await get()).json(),{category:'games',year:2004,total:1,counts:{[other]:1}});
await status(post({token:token.toUpperCase(),game:g}),200);assert.equal((await(await get()).json()).total,1);
const saved=db.prepare('SELECT voter FROM games_votes').get().voter;assert.equal(saved.length,64);assert.notEqual(saved,token);assert.ok(keys.every(k=>k.startsWith('salve1:games:')));
await status(post({token,remove:true}),200);assert.equal((await(await get()).json()).total,0);assert.equal(db.prepare('SELECT COUNT(*) AS n FROM votes').get().n,1);
fail=true;await status(get(),503);fail=false;
console.log('PASS games API: production gate, prototype rejection, method/body/origin, rate limits, valid IDs, SQLite upsert/delete, token normalization and music isolation');

