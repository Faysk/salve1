import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
const catalog=JSON.parse(await fs.readFile(new URL('../public/catalog.json',import.meta.url),'utf8'));
const pool=JSON.parse(await fs.readFile(new URL('../public/pool.json',import.meta.url),'utf8'));
let source=(await fs.readFile(new URL('../worker.js',import.meta.url),'utf8')).replace("import catalog from './public/catalog.json';",'const catalog='+JSON.stringify(catalog)+';').replace("import pool from './public/pool.json';",'const pool='+JSON.stringify(pool)+';').replace("import {gamesRanking} from './games-ranking.mjs';","import {gamesRanking} from "+JSON.stringify(new URL('../games-ranking.mjs',import.meta.url).href)+';');
source=source.replace("import {gamesAnalytics,purgeGamesAnalytics} from './games-analytics.mjs';","import {gamesAnalytics,purgeGamesAnalytics} from "+JSON.stringify(new URL('../games-analytics.mjs',import.meta.url).href)+';');
const worker=(await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'))).default;
const votes=new Map(),limits={read:true,write:true,token:true},calls=[];
const env={READ_LIMIT:{limit:async()=>({success:limits.read})},WRITE_LIMIT:{limit:async()=>({success:limits.write})},TOKEN_LIMIT:{limit:async()=>({success:limits.token})},ASSETS:{fetch:async()=>new Response('asset')},VOTES:{prepare(sql){return {bind(...args){return {async all(){calls.push('read');const counts={};for(const [k,v] of votes)if(k.startsWith(args[0]+':'))counts[v]=(counts[v]||0)+1;return {results:Object.entries(counts).map(([track,votes])=>({track,votes}))}},async run(){calls.push('write');const key=args[0]+':'+args[1];if(sql.startsWith('DELETE'))votes.delete(key);else votes.set(key,args[2]);return {success:true}}}}}}}};
const base='https://salve1.faysk.dev',year=1950,track=catalog[year][0][2],other=catalog[year][1][2],token=crypto.randomUUID();
const get=path=>worker.fetch(new Request(base+path),env);
const post=(obj,headers={},path='/api/vote?year=1950')=>worker.fetch(new Request(base+path,{method:'POST',headers:{Origin:base,'Content-Type':'application/json',...headers},body:typeof obj==='string'?obj:JSON.stringify(obj)}),env);
async function status(r,n){assert.equal((await r).status,n)}
await status(get('/'),200);await status(get('/api/nope'),404);await status(get('/api/vote?year=1950'),405);await status(get('/api/ranking?year=1900'),400);await status(get('/api/ranking?year=1950&year=1951'),400);await status(get('/api/ranking?year=1950.0'),400);
await status(post({token,track},{Origin:'https://example.com'}),403);await status(post({token,track},{'Sec-Fetch-Site':'cross-site'}),403);await status(post({token,track},{'Content-Type':'application/jsonx'}),415);await status(post('x'.repeat(301)),413);await status(post('{'),400);await status(post({token:'bad',track}),400);await status(post({token,track:'invalid'}),400);assert.equal(calls.length,0);
limits.write=false;let r=await post({token,track});assert.equal(r.status,429);assert.equal(r.headers.get('Retry-After'),'60');limits.write=true;limits.token=false;await status(post({token,track}),429);limits.token=true;assert.equal(calls.length,0);
await status(post({token,track}),200);await status(post({token,track:other}),200);r=await get('/api/ranking?year=1950');assert.deepEqual(await r.json(),{year,total:1,counts:{[other]:1}});
await status(post({token,remove:true}),200);r=await get('/api/ranking?year=1950');assert.equal((await r.json()).total,0);
limits.read=false;await status(get('/api/ranking?year=1950'),429);limits.read=true;
console.log('PASS 20+ API assertions: invalid inputs, origin, methods, body bounds, three limiter paths, upsert, deletion, ranking');

const expanded=pool[year][0][2];await status(post({token,track:expanded}),200);assert.deepEqual(await (await get('/api/ranking?year=1950')).json(),{year,total:1,counts:{[expanded]:1}});await status(post({token,remove:true}),200);console.log('PASS expanded catalogue voting');