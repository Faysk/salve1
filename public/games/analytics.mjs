export function bindAnalytics({enabled,version}){
 const $=id=>document.getElementById(id),dialog=$('analyticsDialog'),button=$('analyticsButton'),toggle=$('analyticsConsent'),erase=$('analyticsErase'),status=$('analyticsStatus');
 const key='salve1:games:analytics:token',consentKey='salve1:games:analytics:consent';
 let token=null,consent=false,round=null,queue=Promise.resolve(),erasing=false;
 try{token=localStorage.getItem(key);consent=enabled&&!!token&&localStorage.getItem(consentKey)==='yes'}catch{}
 button.hidden=!enabled&&!token;toggle.disabled=!enabled;toggle.checked=consent;erase.disabled=!token;
 function disable(){consent=false;round=null;toggle.checked=false;try{localStorage.removeItem(consentKey)}catch{}}
 button.onclick=()=>{status.textContent='';dialog.showModal()};
 $('analyticsClose').onclick=()=>dialog.close();
 toggle.onchange=()=>{if(!toggle.checked){disable();status.textContent='Coleta desativada.';return}if(!enabled||erasing){toggle.checked=false;return}try{if(!token){token=crypto.randomUUID();localStorage.setItem(key,token)}localStorage.setItem(consentKey,'yes');consent=true;erase.disabled=false;status.textContent='Ativada a partir da pr\u00f3xima rodada.'}catch{disable();status.textContent='Armazenamento indispon\u00edvel.'}};
 function send(path,b){return fetch('/api/games/analytics/'+path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)}).then(r=>{if(!r.ok)throw Error('analytics')})}
 erase.onclick=()=>{if(!token||erasing)return;disable();erasing=true;toggle.disabled=true;erase.disabled=true;const owner=token;queue=queue.catch(()=>{}).then(()=>send('erase',{token:owner})).then(()=>{try{localStorage.removeItem(key)}catch{}token=null;status.textContent='Dados removidos.'}).catch(()=>{status.textContent='N\u00e3o foi poss\u00edvel remover. Tente novamente.'}).finally(()=>{erasing=false;toggle.disabled=!enabled;erase.disabled=!token;button.hidden=!enabled&&!token})};
 return {start(year,rows){round=null;if(!consent||!enabled||!token||!rows.length)return;try{round={token,round:crypto.randomUUID(),year,version,candidates:rows.map(r=>r.id),chosen:null}}catch{}},finish(chosen=null){const event=round;round=null;if(!consent||!event)return;if(chosen!==null&&!event.candidates.includes(chosen))return;event.chosen=chosen;queue=queue.catch(()=>{}).then(()=>send('round',event)).catch(()=>{})},discard(){round=null}};
}

