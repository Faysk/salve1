// Real local workerd + D1 in memory; no Wrangler subprocess or remote bindings.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {resolve,join} from 'node:path';
import {createRequire} from 'node:module';
import {fileURLToPath} from 'node:url';
const [stageArg,modulesArg]=process.argv.slice(2);
assert.ok(stageArg&&modulesArg,'Usage: node script.mjs <stage> <node_modules>');
const stage=resolve(stageArg),root=fileURLToPath(new URL('../',import.meta.url));
const require=createRequire(join(resolve(modulesArg),'_local_test.cjs'));
const {Miniflare}=require('miniflare');
const {build}=require('esbuild');
const result=await build({entryPoints:[join(stage,'worker.js')],bundle:true,format:'esm',platform:'neutral',write:false,logLevel:'silent'});
const config=JSON.parse(readFileSync(join(stage,'wrangler.json'),'utf8'));
const rates=Object.fromEntries(config.ratelimits.map(({name,...v})=>[name,v]));
const localDate='2026-10-30';
const sql=n=>readFileSync(join(root,n),'utf8');
const cat=JSON.parse(readFileSync(join(stage,'public','catalog.json'),'utf8'));
const pool=JSON.parse(readFileSync(join(stage,'public','pool.json'),'utf8'));
for(let i=0;i<2;i++){
 const mf=new Miniflare({host:'127.0.0.1',port:0,telemetry:{enabled:false},workers:[{config:{name:'champion-test',compatibilityDate:localDate,manifest:{mainModule:'worker.mjs',modules:{'worker.mjs':{type:'esm',contents:result.outputFiles[0].text}}},env:{VOTES:{type:'d1',id:'champions-local-test'},...Object.fromEntries(Object.entries(rates).map(([k,v])=>[k,{type:'rate-limit',namespace:v.namespace_id,simple:v.simple}])),...Object.fromEntries(Object.entries({...config.vars,CHAMPION_RANKING_ENABLED:'1'}).map(([k,v])=>[k,{type:'json',value:v}]))}}}]});
 try{
  const db=await mf.getD1Database('VOTES');
  for(const name of ['schema.sql','migrations/0005_champion_votes.sql','migrations/0005_champion_votes.sql']){
   await db.batch(sql(name).replace(/--[^\n]*/g,'').split(';').map(s=>s.trim()).filter(Boolean).map(s=>db.prepare(s)));
  }
  const origin='https://salve1.test';
  const token=crypto.randomUUID(),other=crypto.randomUUID(),a={token,year:1950,id:cat['1950'][0][2]},b={token,year:1951,id:pool['1951'][0][2]};
  async function req(path,data,orig=origin){const r=await mf.dispatchFetch(origin+path,data?{method:'POST',headers:{Origin:orig,'Content-Type':'application/json'},body:JSON.stringify(data)}:{});return [r.status,await r.json()]}
  const rank='/api/champions/ranking?edition=music',vote='/api/champions/vote?edition=music';
  assert.deepEqual(await req(rank),[200,{edition:'music',rows:[]}]);
  assert.equal((await req(vote,a,'https://invalid.test'))[0],403);
  assert.equal((await req(vote,{...a,id:'00000000000'}))[0],400);
  for(const v of [a,b,{...b,token:other}])assert.deepEqual(await req(vote,v),[200,{ok:true}]);
  assert.deepEqual(await req(rank),[200,{edition:'music',rows:[{year:b.year,id:b.id,votes:2}]}]);
  assert.equal((await req(vote,{token,remove:true}))[0],200);
  assert.equal((await req(rank))[1].rows[0].votes,1);
  assert.equal((await req(vote,{token:other,remove:true}))[0],200);
  assert.deepEqual((await req(rank))[1].rows,[]);
  for(const e of ['games','anime','movies'])assert.equal((await req('/api/champions/ranking?edition='+e))[0],503);
  assert.equal((await req('/api/ranking?year=1950'))[1].total,0);
  assert.equal((await req('/api/games/ranking?year=2004'))[0],503);
 }finally{await mf.dispose()}
 console.log('PASS local workerd + ephemeral D1, iteration',i+1,'including disposal');
}