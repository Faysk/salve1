export function bindAnalytics({enabled,version}){
 const $=id=>document.getElementById(id),dialog=$('analyticsDialog'),button=$('analyticsButton'),toggle=$('analyticsConsent'),erase=$('analyticsErase'),status=$('analyticsStatus');
 const key='salve1:games:analytics:token',consentKey='salve1:games:analytics:consent',pendingKey='salve1:games:analytics:erasing';
 let token=null,consent=false,pending=false,round=null,queue=Promise.resolve(),erasing=false;
 function sync(){
  const previous=token,was=consent;
  try{token=localStorage.getItem(key);pending=!!token&&localStorage.getItem(pendingKey)===token;consent=enabled&&!!token&&!pending&&localStorage.getItem(consentKey)==='yes'}catch{token=null;pending=false;consent=false}
  if(token!==previous||was&&!consent)round=null;
  button.hidden=!enabled&&!token;toggle.disabled=!enabled||pending||erasing;toggle.checked=consent;erase.disabled=!token||erasing;
 }
 sync();
 window.addEventListener('storage',e=>{if(e.key===null||[key,consentKey,pendingKey].includes(e.key))sync()});
 function disable(){consent=false;round=null;toggle.checked=false;try{localStorage.removeItem(consentKey)}catch{}sync()}
 button.onclick=()=>{sync();status.textContent=pending?'Exclus\u00e3o pendente. Se necess\u00e1rio, tente novamente.':'';dialog.showModal()};
 $('analyticsClose').onclick=()=>dialog.close();
 toggle.onchange=()=>{const wanted=toggle.checked;sync();if(!wanted){disable();status.textContent='Coleta desativada.';return}if(!enabled||erasing||pending){toggle.checked=false;return}try{if(!token){token=crypto.randomUUID();localStorage.setItem(key,token)}localStorage.setItem(consentKey,'yes');sync();status.textContent='Ativada a partir da pr\u00f3xima rodada.'}catch{disable();status.textContent='Armazenamento indispon\u00edvel.'}};
 function send(path,b){return fetch('/api/games/analytics/'+path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)}).then(r=>{if(!r.ok)throw Error('analytics')})}
 erase.onclick=()=>{sync();if(!token||erasing)return;const owner=token;erasing=true;try{localStorage.setItem(pendingKey,owner)}catch{erasing=false;status.textContent='Armazenamento indispon\u00edvel.';return}disable();sync();
  queue=queue.catch(()=>{}).then(()=>send('erase',{token:owner})).then(()=>{try{if(localStorage.getItem(key)===owner){localStorage.removeItem(consentKey);localStorage.removeItem(key)}if(localStorage.getItem(pendingKey)===owner)localStorage.removeItem(pendingKey)}catch{}status.textContent='Dados removidos.'}).catch(()=>{status.textContent='N\u00e3o foi poss\u00edvel remover. Tente novamente.'}).finally(()=>{erasing=false;sync()})};
 return {start(year,rows){sync();round=null;if(!consent||!enabled||!token||!rows.length)return;try{round={token,round:crypto.randomUUID(),year,version,candidates:rows.map(r=>r.id),chosen:null}}catch{}},finish(chosen=null){sync();const event=round;round=null;if(!consent||!event)return;if(chosen!==null&&!event.candidates.includes(chosen))return;event.chosen=chosen;queue=queue.catch(()=>{}).then(()=>{sync();if(consent&&token===event.token&&!pending)return send('round',event)}).catch(()=>{})},discard(){round=null}};
}

