// Public preference, not proof of a tournament outcome. Disabled by default.
const uuid=/^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i;
const reply=(body,status=200,extra={})=>Response.json(body,{status,headers:{'Cache-Control':'no-store','X-Content-Type-Options':'nosniff',...extra}});
const limited=()=>reply({error:'Rate limit'},429,{'Retry-After':'60'});
async function hash(token){return [...new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode('salve1:champion:music:v1:'+token.toLowerCase())))].map(x=>x.toString(16).padStart(2,'0')).join('')}
async function body(req){
 const length=req.headers.get('Content-Length');if(length!==null&&(!/^\d+$/.test(length)||Number(length)>300))return {error:413};if(!req.body)return {error:400};
 const reader=req.body.getReader(),decoder=new TextDecoder('utf-8',{fatal:true});let size=0,text='';
 try{while(true){const {done,value}=await reader.read();if(done)break;size+=value.byteLength;if(size>300){await reader.cancel();return {error:413}}text+=decoder.decode(value,{stream:true})}text+=decoder.decode();return {value:JSON.parse(text)}}catch{return {error:400}}finally{reader.releaseLock()}
}
export async function championRanking(req,env,catalog,pool){
 const u=new URL(req.url),read=u.pathname==='/api/champions/ranking',write=u.pathname==='/api/champions/vote';
 if(!read&&!write)return reply({error:'Not found'},404);
 if(req.method!==(read?'GET':'POST'))return reply({error:'Invalid method'},405,{'Allow':read?'GET':'POST'});
 const edition=u.searchParams.get('edition');
 if(u.searchParams.getAll('edition').length!==1||[...u.searchParams.keys()].some(k=>k!=='edition')||!['music','games','anime','movies'].includes(edition))return reply({error:'Invalid edition'},400);
 if(edition!=='music'||env.CHAMPION_RANKING_ENABLED!=='1')return reply({error:'Champion ranking unavailable'},503);
 const ip=req.headers.get('CF-Connecting-IP')||'unknown';
 const find=(y,id)=>Number.isInteger(y)&&y>=1950&&y<=2026&&typeof id==='string'&&/^[A-Za-z0-9_-]{11}$/.test(id)&&[...(catalog[y]||[]),...(pool[y]||[])].find(r=>r[2]===id);
 try{
  if(read){
   if(!(await env.READ_LIMIT.limit({key:'salve1:champions:read:'+ip})).success)return limited();
   const {results}=await env.VOTES.prepare('SELECT year,candidate,COUNT(*) AS votes FROM champion_votes WHERE edition=? GROUP BY year,candidate ORDER BY votes DESC,year ASC,candidate ASC LIMIT 50').bind(edition).all();
   // Only server-known IDs and aggregate counts; no user identifiers.
   const rows=results.filter(r=>find(r.year,r.candidate)).map(r=>({year:r.year,id:r.candidate,votes:Number(r.votes)}));
   return reply({edition,rows});
  }
  if(req.headers.get('Origin')!==u.origin||req.headers.get('Sec-Fetch-Site')==='cross-site')return reply({error:'Invalid origin'},403);
  if(!/^application\/json(?:\s*;|$)/i.test(req.headers.get('Content-Type')||''))return reply({error:'Invalid content type'},415);
  if(!(await env.WRITE_LIMIT.limit({key:'salve1:champions:ip:'+ip})).success)return limited();
  const parsed=await body(req);if(parsed.error)return reply({error:'Invalid body'},parsed.error);const b=parsed.value;
  if(!b||typeof b!=='object'||Array.isArray(b)||typeof b.token!=='string'||!uuid.test(b.token)||Object.keys(b).some(k=>!['token','year','id','remove'].includes(k))||(b.remove===true?Object.hasOwn(b,'year')||Object.hasOwn(b,'id'):Object.hasOwn(b,'remove')||!find(b.year,b.id)))return reply({error:'Invalid vote'},400);
  const voter=await hash(b.token);
  if(!(await env.TOKEN_LIMIT.limit({key:'salve1:champions:token:'+voter})).success)return limited();
  if(b.remove===true)await env.VOTES.prepare('DELETE FROM champion_votes WHERE edition=? AND voter=?').bind(edition,voter).run();
  else await env.VOTES.prepare('INSERT INTO champion_votes(edition,voter,year,candidate) VALUES(?,?,?,?) ON CONFLICT(edition,voter) DO UPDATE SET year=excluded.year,candidate=excluded.candidate').bind(edition,voter,b.year,b.id).run();
  return reply({ok:true});
 }catch{return reply({error:'Champion ranking unavailable'},503)}
}