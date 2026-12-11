// Category-isolated ranking. Disabled until approved catalog and migration are live.
const uuid=/^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i;
const gameId=/^[QM][1-9]\d{0,14}$/;
const reply=(body,status=200,headers={})=>Response.json(body,{status,headers:{'Cache-Control':'no-store','X-Content-Type-Options':'nosniff',...headers}});
const limited=()=>reply({error:'Muitas solicita├º├Áes.'},429,{'Retry-After':'60'});
async function hash(token){return [...new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode('salve1:games:v1:'+token.toLowerCase())))].map(x=>x.toString(16).padStart(2,'0')).join('')}
async function body(req){const length=req.headers.get('Content-Length');if(length!==null&&(!/^\d+$/.test(length)||Number(length)>300))return {error:413};if(!req.body)return {error:400};const reader=req.body.getReader(),decoder=new TextDecoder('utf-8',{fatal:true});let size=0,text='';try{while(true){const {done,value}=await reader.read();if(done)break;size+=value.byteLength;if(size>300){await reader.cancel();return {error:413}}text+=decoder.decode(value,{stream:true})}text+=decoder.decode();return {value:JSON.parse(text)}}catch{return {error:400}}finally{reader.releaseLock()}}
async function asset(env,origin,path){const r=await env.ASSETS.fetch(new Request(origin+path));if(!r.ok)throw Error('catalog');return r.json()}
export async function gamesRanking(req,env){const u=new URL(req.url),read=u.pathname==='/api/games/ranking',write=u.pathname==='/api/games/vote';
 if(!read&&!write)return reply({error:'N├úo encontrado'},404);
 if(req.method!==(read?'GET':'POST'))return reply({error:'M├®todo inv├ílido'},405,{'Allow':read?'GET':'POST'});
 if(env.GAMES_RANKING_ENABLED!=='1')return reply({error:'Ranking de jogos ainda n├úo dispon├¡vel.'},503);
 const raw=u.searchParams.get('year');if(!raw||!/^\d{4}$/.test(raw)||u.searchParams.getAll('year').length!==1||Number(raw)<1972||Number(raw)>2026)return reply({error:'Ano inv├ílido'},400);
 const year=Number(raw),ip=req.headers.get('CF-Connecting-IP')||'unknown';
 try{
  if(read){if(!(await env.READ_LIMIT.limit({key:'salve1:games:read:'+ip})).success)return limited()}
  else{
   if(req.headers.get('Origin')!==u.origin||req.headers.get('Sec-Fetch-Site')==='cross-site')return reply({error:'Origem inv├ílida'},403);
   if(!/^application\/json(?:\s*;|$)/i.test(req.headers.get('Content-Type')||''))return reply({error:'Formato inv├ílido'},415);
   if(!(await env.WRITE_LIMIT.limit({key:'salve1:games:ip:'+ip})).success)return limited()
  }
  const index=await asset(env,u.origin,'/games/catalog-index.json');
  if(index.prototype!==false||!/^v[0-9]+(?:-[a-z0-9]+)*$/.test(index.version)||!Array.isArray(index.years))return reply({error:'Cat├ílogo n├úo aprovado.'},503);
  if(!index.years.includes(year))return reply({error:'Ano indispon├¡vel'},400);
  const rows=await asset(env,u.origin,'/games/catalog/'+index.version+'/'+year+'.json');
  if(!Array.isArray(rows)||!rows.length||rows.length>10000||rows.some(r=>!gameId.test(r?.id)||!r.cover))return reply({error:'Cat├ílogo inv├ílido'},503);
  const ids=new Set(rows.map(r=>r.id));if(ids.size!==rows.length)return reply({error:'Cat├ílogo inv├ílido'},503);
  if(read){const {results}=await env.VOTES.prepare('SELECT game,COUNT(*) AS votes FROM games_votes WHERE year=? GROUP BY game').bind(year).all();const counts=Object.fromEntries(results.filter(r=>ids.has(r.game)).map(r=>[r.game,Number(r.votes)]));return reply({category:'games',year,total:Object.values(counts).reduce((a,b)=>a+b,0),counts})}
  const parsed=await body(req);if(parsed.error)return reply({error:'Pedido inv├ílido'},parsed.error);const b=parsed.value;
  if(!b||typeof b!=='object'||Array.isArray(b)||typeof b.token!=='string'||!uuid.test(b.token)||Object.keys(b).some(k=>!['token','game','remove'].includes(k))||(b.remove===true?Object.hasOwn(b,'game'):Object.hasOwn(b,'remove')||typeof b.game!=='string'||!ids.has(b.game)))return reply({error:'Voto inv├ílido'},400);
  const voter=await hash(b.token);if(!(await env.TOKEN_LIMIT.limit({key:'salve1:games:token:'+voter})).success)return limited();
  if(b.remove===true)await env.VOTES.prepare('DELETE FROM games_votes WHERE year=? AND voter=?').bind(year,voter).run();
  else await env.VOTES.prepare('INSERT INTO games_votes (year,voter,game) VALUES (?,?,?) ON CONFLICT(year,voter) DO UPDATE SET game=excluded.game').bind(year,voter,b.game).run();
  return reply({ok:true});
 }catch{return reply({error:'Ranking temporariamente indispon├¡vel'},503)}
}

