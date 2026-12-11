import {championRanking} from './champion-ranking.mjs';
import {gamesAnalytics,purgeGamesAnalytics} from './games-analytics.mjs';
import {gamesRanking} from './games-ranking.mjs';
import catalog from './public/catalog.json';
import pool from './public/pool.json';
const json=(data,status=200,extra={})=>Response.json(data,{status,headers:{'Cache-Control':'no-store','X-Content-Type-Options':'nosniff',...extra}});
const uuid=/^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i;
async function sha(value){return Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(value)))).map(n=>n.toString(16).padStart(2,'0')).join('')}
async function boundedJSON(req){const declared=req.headers.get('Content-Length');if(declared&&(!/^\d+$/.test(declared)||Number(declared)>300))return {error:413};if(!req.body)return {error:400};const reader=req.body.getReader(),decoder=new TextDecoder('utf-8',{fatal:true});let size=0,text='';try{while(true){const {done,value}=await reader.read();if(done)break;size+=value.byteLength;if(size>300){await reader.cancel();return {error:413}}text+=decoder.decode(value,{stream:true})}text+=decoder.decode();return {value:JSON.parse(text)}}catch{return {error:400}}finally{reader.releaseLock()}}
const limited=()=>json({error:'Muitas solicitações. Aguarde um minuto e tente novamente.'},429,{'Retry-After':'60'});
export default {async scheduled(event,env,ctx){if(env.GAMES_ANALYTICS_RETENTION_ENABLED==='1')ctx.waitUntil(purgeGamesAnalytics(env))},async fetch(req,env){const u=new URL(req.url);if(!u.pathname.startsWith('/api/'))return env.ASSETS.fetch(req);
if(u.pathname.startsWith('/api/champions/'))return championRanking(req,env,catalog,pool);
if(env.GAMES_PUBLIC_PREVIEW==='1'&&u.pathname.startsWith('/api/games/'))return json({error:'Games preview: community services disabled'},503);
if(u.pathname.startsWith('/api/games/analytics/'))return gamesAnalytics(req,env);
 if(u.pathname.startsWith('/api/games/'))return gamesRanking(req,env);
try{
 const read=u.pathname==='/api/ranking',write=u.pathname==='/api/vote';
 if(!read&&!write)return json({error:'Não encontrado'},404);
 if(req.method!==(read?'GET':'POST'))return json({error:'Método inválido'},405,{'Allow':read?'GET':'POST'});
 const rawYear=u.searchParams.get('year');if(!rawYear||!/^\d{4}$/.test(rawYear)||u.searchParams.getAll('year').length!==1)return json({error:'Ano inválido'},400);
 const y=Number(rawYear),rows=catalog[y]?[...catalog[y],...(pool[y]||[])]:null;if(!rows)return json({error:'Ano inválido'},400);
 // Cloudflare-provided address is used only in transient edge limiter; never stored in D1.
 const ip=req.headers.get('CF-Connecting-IP')||'unknown';
 if(read){if(!(await env.READ_LIMIT.limit({key:'salve1:read:'+ip})).success)return limited();
 const {results}=await env.VOTES.prepare('SELECT track,COUNT(*) AS votes FROM votes WHERE year=? GROUP BY track').bind(y).all();
 const counts=Object.fromEntries(results.filter(r=>rows.some(t=>t[2]===r.track)).map(r=>[r.track,Number(r.votes)]));return json({year:y,total:Object.values(counts).reduce((a,b)=>a+b,0),counts})}
 if(req.headers.get('Origin')!==u.origin)return json({error:'Origem inválida'},403);
 if(req.headers.get('Sec-Fetch-Site')==='cross-site')return json({error:'Origem inválida'},403);
 if(!/^application\/json(?:\s*;|$)/i.test(req.headers.get('Content-Type')||''))return json({error:'Formato inválido'},415);
 if(!(await env.WRITE_LIMIT.limit({key:'salve1:ip:'+ip})).success)return limited();
 const parsed=await boundedJSON(req);if(parsed.error)return json({error:parsed.error===413?'Muito grande':'JSON inválido'},parsed.error);
 const b=parsed.value;if(!b||typeof b!=='object'||Array.isArray(b)||typeof b.token!=='string'||!uuid.test(b.token)||(b.remove!==true&&(typeof b.track!=='string'||!rows.some(r=>r[2]===b.track))))return json({error:'Voto inválido'},400);
 const hash=await sha(b.token);if(!(await env.TOKEN_LIMIT.limit({key:'salve1:token:'+hash})).success)return limited();
 if(b.remove===true){await env.VOTES.prepare('DELETE FROM votes WHERE year=? AND voter=?').bind(y,hash).run();return json({ok:true})}
 await env.VOTES.prepare('INSERT INTO votes (year,voter,track) VALUES (?,?,?) ON CONFLICT(year,voter) DO UPDATE SET track=excluded.track').bind(y,hash,b.track).run();return json({ok:true})
}catch{return json({error:'Ranking temporariamente indisponível'},503)}}};