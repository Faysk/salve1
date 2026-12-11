// Explicit opt-in; no requests until the player opens the ranking.
const endpoint='/api/champions/';
const tokenKey='salve1:champion:music:token:v1';
const make=(tag,text='')=>{const el=document.createElement(tag);el.textContent=text;return el};
export function bindChampionRanking({winner,resolve,display}){
 const dialog=make('dialog');dialog.id='championRankDialog';dialog.setAttribute('aria-labelledby','championRankTitle');
 const title=make('h2','Ranking das campe\u00e3s');title.id='championRankTitle';
 const note=make('p','Participa\u00e7\u00e3o opcional. Publicamos apenas sua campe\u00e3 e armazenamos o hash de um identificador aleat\u00f3rio deste navegador. Um voto por identificador; voc\u00ea pode alter\u00e1-lo ou retir\u00e1-lo. N\u00e3o \u00e9 uma pesquisa representativa nem prova de vit\u00f3ria.');
 const privacy=make('a','Privacidade');privacy.href='/battle/privacy.html';
 const current=make('p');current.id='championRankCurrent';
 const status=make('p');status.id='championRankStatus';status.setAttribute('role','status');
 const list=make('ol');list.id='championRankList';
 const publish=make('button','Publicar minha campe\u00e3');publish.id='championRankPublish';
 const remove=make('button','Retirar meu voto');remove.id='championRankRemove';
 const refresh=make('button','Atualizar');refresh.id='championRankRefresh';
 const close=make('button','Fechar');close.id='championRankClose';
 const actions=make('div');actions.className='champion-rank-actions';actions.append(publish,remove,refresh,close);
 dialog.append(title,note,privacy,current,status,list,actions);document.querySelector('main').append(dialog);
 let busy=false,ready=false,candidate=null;
 function token(create=false){
  try{const t=localStorage.getItem(tokenKey);if(t&&/^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i.test(t))return t;
   if(!create)return null;const fresh=crypto.randomUUID();localStorage.setItem(tokenKey,fresh);return fresh;
  }catch{return null}
 }
 function controls(){publish.disabled=busy||!ready||!candidate;remove.disabled=busy||!ready||!token();refresh.disabled=busy}
 async function request(path,options){
  const r=await fetch(endpoint+path+'?edition=music',{cache:'no-store',signal:AbortSignal.timeout(10000),...options});
  if(!r.ok)throw Error(String(r.status));return r.json();
 }
 async function load(prefix=''){
  busy=true;ready=false;controls();status.textContent=prefix||'Carregando ranking...';list.replaceChildren();
  try{
   const data=await request('ranking');
   if(data.edition!=='music'||!Array.isArray(data.rows)||data.rows.length>50||data.rows.some(r=>!Number.isInteger(r.year)||r.year<1950||r.year>2026||typeof r.id!=='string'||!/^[A-Za-z0-9_-]{11}$/.test(r.id)||!Number.isSafeInteger(r.votes)||r.votes<1))throw Error('response');
   await resolve(data.rows);
   list.replaceChildren(...data.rows.map(r=>{const d=display(r);return make('li',d.title+' ('+r.year+') \u00b7 '+r.votes+(r.votes===1?' voto':' votos'))}));
   ready=true;status.textContent=(prefix?prefix+' ':'')+(data.rows.length?'At\u00e9 50 campe\u00e3s mais votadas.':'Nenhum voto publicado ainda.');
  }catch(e){status.textContent=(prefix?prefix+' ':'')+(e.message==='429'?'Muitas solicita\u00e7\u00f5es. Tente novamente depois.':'Ranking indispon\u00edvel no momento.');}
  finally{busy=false;controls()}
 }
 async function vote(deleting){
  if(busy||!ready||(!deleting&&!candidate))return;
  const t=token(!deleting);if(!t){status.textContent='N\u00e3o foi poss\u00edvel acessar o identificador local.';return}
  busy=true;controls();status.textContent='Enviando...';
  try{
   const data=await request('vote',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(deleting?{token:t,remove:true}:{token:t,year:candidate.year,id:candidate.id})});
   if(data.ok!==true)throw Error('response');
   await load(deleting?'Voto retirado.':'Campe\u00e3 publicada!');
  }catch(e){status.textContent=e.message==='429'?'Limite de solicita\u00e7\u00f5es. Tente novamente depois.':'N\u00e3o foi poss\u00edvel confirmar o voto. Atualize o ranking ou tente novamente.';busy=false;controls()}
 }
 function open(){if(busy){dialog.showModal();return}candidate=winner();current.textContent=candidate?'Sua campe\u00e3: '+display(candidate).title+' ('+candidate.year+')':'Conclua uma batalha para publicar sua campe\u00e3.';dialog.showModal();load()}
 for(const id of ['intro','victory']){const b=make('button','Ranking das campe\u00e3s');b.type='button';b.id='championRanking-'+id;b.onclick=open;document.getElementById(id).append(b)}
 publish.onclick=()=>vote(false);remove.onclick=()=>vote(true);refresh.onclick=()=>load();close.onclick=()=>dialog.close();

}