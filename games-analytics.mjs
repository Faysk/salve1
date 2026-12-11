// Opt-in closed-round telemetry. No tracking of open/abandoned rounds or viewport visibility.
const uuid=/^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i;
const gameId=/^[QM][1-9]\d{0,14}$/;
const reply=(body,status=200,headers={})=>Response.json(body,{status,headers:{'Cache-Control':'no-store','X-Content-Type-Options':'nosniff',...headers}});
const limited=()=>reply({error:'Rate limit'},429,{'Retry-After':'60'});
async function hash(token){return [...new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode('salve1:games:analytics:v1:'+token.toLowerCase())))].map(x=>x.toString(16).padStart(2,'0')).join('')}
async function body(req){const declared=req.headers.get('Content-Length');if(declared!==null&&(!/^\d+$/.test(declared)||Number(declared)>2048))return {error:413};if(!req.body)return {error:400};const reader=req.body.getReader(),decoder=new TextDecoder('utf-8',{fatal:true});let size=0,text='';try{while(true){const {done,value}=await reader.read();if(done)break;size+=value.byteLength;if(size>2048){await reader.cancel();return {error:413}}text+=decoder.decode(value,{stream:true})}text+=decoder.decode();return {value:JSON.parse(text)}}catch{return {error:400}}finally{reader.releaseLock()}}
async function asset(env,origin,path){const r=await env.ASSETS.fetch(new Request(origin+path));if(!r.ok)throw Error('catalog');return r.json()}
export async function gamesAnalytics(req,env){const u=new URL(req.url),erase=u.pathname==='/api/games/analytics/erase',record=u.pathname==='/api/games/analytics/round';
 if(!erase&&!record)return reply({error:'Not found'},404);
 if(req.method!=='POST')return reply({error:'Method'},405,{'Allow':'POST'});
 if(req.headers.get('Origin')!==u.origin||req.headers.get('Sec-Fetch-Site')==='cross-site')return reply({error:'Origin'},403);
 if(!/^application\/json(?:\s*;|$)/i.test(req.headers.get('Content-Type')||''))return reply({error:'Content type'},415);
 // Erasure stays available when recording is disabled, if the table has been migrated.
 if(record&&(env.GAMES_ANALYTICS_ENABLED!=='1'||env.GAMES_ANALYTICS_RETENTION_ENABLED!=='1'))return reply({error:'Disabled'},503);
 try{
  const ip=req.headers.get('CF-Connecting-IP')||'unknown';if(!(await env.WRITE_LIMIT.limit({key:'salve1:games:analytics:ip:'+ip})).success)return limited();
  const parsed=await body(req);if(parsed.error)return reply({error:'Body'},parsed.error);const b=parsed.value;
  if(!b||typeof b!=='object'||Array.isArray(b)||typeof b.token!=='string'||!uuid.test(b.token))return reply({error:'Token'},400);
  const owner=await hash(b.token);if(!(await env.TOKEN_LIMIT.limit({key:'salve1:games:analytics:token:'+owner})).success)return limited();
  if(erase){if(Object.keys(b).length!==1)return reply({error:'Body'},400);await env.VOTES.prepare('INSERT OR REPLACE INTO games_analytics_revocations(owner,revoked_at) VALUES (?,?)').bind(owner,Math.floor(Date.now()/1000)).run();return reply({ok:true})}
  if(Object.keys(b).some(k=>!['token','round','year','version','candidates','chosen'].includes(k))||typeof b.round!=='string'||!uuid.test(b.round)||!Number.isInteger(b.year)||b.year<1972||b.year>2026||typeof b.version!=='string'||!/^v[0-9]+(?:-[a-z0-9]+)*$/.test(b.version)||!Array.isArray(b.candidates)||b.candidates.length<1||b.candidates.length>10||new Set(b.candidates).size!==b.candidates.length||b.candidates.some(q=>typeof q!=='string'||!gameId.test(q))||(b.chosen!==null&&!b.candidates.includes(b.chosen)))return reply({error:'Round'},400);
  const index=await asset(env,u.origin,'/games/catalog-index.json');if(index.prototype!==false||index.analyticsEnabled!==true||index.version!==b.version||!index.years?.includes(b.year))return reply({error:'Catalog'},503);
  const rows=await asset(env,u.origin,'/games/catalog/'+index.version+'/'+b.year+'.json');if(!Array.isArray(rows)||!rows.length||rows.length>10000||rows.some(r=>!gameId.test(r?.id)||!r.cover||!['fixed','rotation'].includes(r.tier)))return reply({error:'Catalog'},503);
  const lookup=new Map(rows.map(r=>[r.id,r]));if(lookup.size!==rows.length||b.candidates.length!==Math.min(10,rows.length)||b.candidates.some(q=>!lookup.has(q))||rows.filter(r=>r.tier==='fixed').some(r=>!b.candidates.includes(r.id)))return reply({error:'Candidates'},400);
  const candidates=b.candidates.map((q,i)=>({id:q,position:i+1,tier:lookup.get(q).tier}));
  const now=Math.floor(Date.now()/1000);
  await env.VOTES.prepare('INSERT INTO games_round_events (owner,round_id,year,version,candidates,chosen,created_at) VALUES (?,?,?,?,?,?,?) ON CONFLICT(owner,round_id) DO NOTHING').bind(owner,b.round.toLowerCase(),b.year,b.version,JSON.stringify(candidates),b.chosen,now).run();
  return reply({ok:true});
 }catch{return reply({error:'Unavailable'},503)}
}
export async function purgeGamesAnalytics(env,now=Math.floor(Date.now()/1000)){await env.VOTES.prepare('DELETE FROM games_round_events WHERE created_at < ?').bind(now-30*86400).run();return env.VOTES.prepare('DELETE FROM games_analytics_revocations WHERE revoked_at < ?').bind(now-30*86400).run()}

