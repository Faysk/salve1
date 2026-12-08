'use strict';
const $=id=>document.getElementById(id);
const eras={50:['A era do rádio','Bolero, samba-canção e os primeiros passos do rock brasileiro.'],60:['Jovem Guarda & Tropicália','Uma geração mudou a forma de fazer música.'],70:['O Brasil em vinil','MPB, samba, soul e a explosão das discotecas.'],80:['A frequência neon','Rock nacional, pop e sintetizadores.'],90:['Do rádio à MTV','Pagode, rock, axé e a cultura dos CDs.'],'00':['A revolução MP3','O Brasil entre o rádio, a TV e a internet.'],10:['A era do streaming','Sertanejo, pop e o mundo conectado.'],20:['O Brasil no algoritmo','Streaming, novos ritmos e sucessos virais.']};
const years=Array.from({length:77},(_,i)=>1950+i);
let data={},selected={},index=0,active=null;
const storageKey='salve1:v2';
function el(tag,txt='',cls=''){const e=document.createElement(tag);e.textContent=txt;if(cls)e.className=cls;return e}
function button(label,fn,cls=''){const b=el('button',label,cls);b.type='button';b.addEventListener('click',fn);return b}
function link(label,url){const a=el('a',label);a.href=url;a.target='_blank';a.rel='noopener noreferrer';return a}
function norm(s){return s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]/g,'')}
function persist(){try{localStorage.setItem(storageKey,JSON.stringify(selected));localStorage.setItem('salve1:year',String(years[index]))}catch{}}
function progress(){const n=Object.keys(selected).length,total=Object.keys(data).length;$('count').textContent=n+' / '+total;$('bar').style.width=(n/total*100)+'%';$('progress').setAttribute('aria-valuenow',n);$('progress').setAttribute('aria-valuemax',total)}
let ytApiPromise;
function youtubeAPI(){
 if(window.YT?.Player)return Promise.resolve(window.YT);
 if(ytApiPromise)return ytApiPromise;
 ytApiPromise=new Promise((resolve,reject)=>{
  const prior=window.onYouTubeIframeAPIReady;
  const script=document.createElement('script');script.src='https://www.youtube.com/iframe_api';script.async=true;
  const timeout=setTimeout(()=>{script.remove();ytApiPromise=null;reject(new Error('timeout'))},12000);
  window.onYouTubeIframeAPIReady=()=>{clearTimeout(timeout);if(typeof prior==='function')prior();resolve(window.YT)};
  script.onerror=()=>{clearTimeout(timeout);script.remove();ytApiPromise=null;reject(new Error('network'))};
  document.head.append(script);
 });
 return ytApiPromise;
}
function stopPreview(){
 if(!active)return;
 const item=active;active=null;
 clearTimeout(item.timer);
 try{item.player?.destroy()}catch{}
 item.dock.remove();item.btn.textContent='▶ Ouvir prévia';item.btn.setAttribute('aria-pressed','false');
}
function playPreview(vid,title,cover,btn){
 if(active?.vid===vid){stopPreview();return}
 stopPreview();
 const dock=el('aside','','player-dock');dock.setAttribute('aria-label','Player de prévia');
 const head=el('div','','dock-head');const close=button('✕',()=>{stopPreview();btn.focus()});close.setAttribute('aria-label','Fechar prévia');
 const side=button('⇄',()=>{dock.classList.toggle('dock-left')});side.setAttribute('aria-label','Mudar player de lado');
 head.append(el('strong',title),side,close);
 const frame=el('iframe','','preview-frame');frame.title='Prévia de '+title;frame.allow='autoplay; encrypted-media; picture-in-picture; fullscreen';frame.allowFullscreen=true;frame.referrerPolicy='strict-origin-when-cross-origin';
 const params=new URLSearchParams({autoplay:'1',playsinline:'1',start:'0',end:'30',rel:'0',enablejsapi:'1',origin:location.origin});frame.src='https://www.youtube-nocookie.com/embed/'+vid+'?'+params;
 const status=el('p','Carregando prévia…','preview-status');status.setAttribute('role','status');
 const fallback=link('Abrir no YouTube ↗','https://www.youtube.com/watch?v='+vid);
 dock.append(head,frame,status,fallback);document.body.append(dock);
 btn.textContent='■ Parar prévia';btn.setAttribute('aria-pressed','true');
 const item={vid,frame,dock,btn,status,player:null,timer:null};active=item;
 const current=()=>active===item;
 const report=(message)=>{if(current())status.textContent=message};
 item.timer=setTimeout(()=>report('Se não começar, pressione o play no vídeo ou abra no YouTube.'),8000);
 youtubeAPI().then(YT=>{
  if(!current())return;
  item.player=new YT.Player(frame,{events:{
   onReady:()=>{if(current()){clearTimeout(item.timer);report('Pronto. Se necessário, pressione play no vídeo.');}},
   onStateChange:e=>{if(!current())return;clearTimeout(item.timer);switch(e.data){case 1:report('Tocando · prévia de até 30 segundos');break;case 2:report('Pausado');break;case 3:report('Carregando áudio e vídeo…');break;case 0:report('Prévia encerrada. Escolha outra música ou reproduza novamente.');break;case 5:report('Pronto para reproduzir');break;default:report('Aguardando reprodução');}},
   onAutoplayBlocked:()=>{clearTimeout(item.timer);report('Seu navegador bloqueou o play automático. Pressione play no vídeo.')},
   onError:e=>{clearTimeout(item.timer);report([101,150].includes(e.data)?'O proprietário restringiu a reprodução incorporada. Abra no YouTube.':'Vídeo indisponível neste player. Tente abrir no YouTube.');}
  }});
 }).catch(()=>report('Não foi possível confirmar o estado do player. Use os controles do vídeo ou o link.'));
}
let soundOn=false;try{soundOn=localStorage.getItem('salve1:sound')==='1'}catch{};let audioCtx;function chime(){if(!soundOn)return;try{audioCtx??=new AudioContext();audioCtx.resume();const o=audioCtx.createOscillator(),g=audioCtx.createGain();o.type='sine';o.frequency.setValueAtTime(660,audioCtx.currentTime);o.frequency.exponentialRampToValueAtTime(880,audioCtx.currentTime+.12);g.gain.setValueAtTime(.035,audioCtx.currentTime);g.gain.exponentialRampToValueAtTime(.001,audioCtx.currentTime+.18);o.connect(g);g.connect(audioCtx.destination);o.start();o.stop(audioCtx.currentTime+.19)}catch{}}function updateSelection(y){const v=selected[y];$('status').textContent=v?'Você salvou: '+data[y].find(r=>r[2]===v)?.[0]+'. Pode mudar de ideia.':'Escolha apenas uma. Sem pressão…';for(const card of $('tracks').children){const chosen=card.dataset.vid===v;card.classList.toggle('selected',chosen);const b=card.querySelector('.choose');b.textContent=chosen?'✓ Música salva':'Salvar esta';b.setAttribute('aria-pressed',String(chosen))}progress()}
function move(i){if(i<0||i>=years.length)return;index=i;persist();render();window.scrollTo({top:0,behavior:'instant'})}
function render(){stopPreview();const y=years[index],era=String(Math.floor(y/10)*10).slice(-2),rows=data[y]||[];document.body.dataset.era=era;document.body.dataset.year=String(y);document.body.style.setProperty('--year-angle',(120+(y%10)*9)+'deg');$('round').hidden=false;$('results').hidden=true;$('era').textContent=eras[era][0];$('year').textContent=y;$('yearSelect').value=y;$('position').textContent='Ano '+(index+1)+' de '+years.length;$('context').textContent=eras[era][1]+' Qual dessas músicas você salvaria?';$('source').href=y===2026?'https://newsroom.spotify.com/2026-12-02/2026-retrospectiva-top-artistas-musicas-albuns-podcasts-audiolivros/':'https://maistocadas.mus.br/'+y+'/';$('source').textContent=y===2026?'Spotify Wrapped Brasil 2026 ↗':'Fonte histórica ↗';$('context').textContent=y===2026?'Seleção do Spotify Wrapped Brasil, divulgado em 2 de dezembro de 2026; critério de streaming, diferente das paradas históricas de rádio.':eras[era][1];$('tracks').replaceChildren();$('status').textContent=rows.length?'Escolha apenas uma. Sem pressão…':'2026 ainda não possui uma seleção anual validada. Volte em breve!';$('prev').disabled=index===0;$('next').textContent=index===years.length-1?'Ver minha seleção →':'Próximo ano →';
for(const [title,artist,vid,spotify,mediaInfo] of rows){const card=el('article','','track');card.dataset.vid=vid;const media=el('div','','media');const cover=el('div','','cover');const img=el('img');const video=mediaInfo&&Object.hasOwn(mediaInfo,'video')?mediaInfo.video:vid;const hasVideo=typeof video==='string'&&/^[A-Za-z0-9_-]{11}$/.test(video);if(hasVideo)img.src='https://i.ytimg.com/vi/'+video+'/hqdefault.jpg';img.alt='Miniatura do vídeo de '+title+' — '+artist;img.loading='lazy';img.decoding='async';const missing=()=>{img.hidden=true;cover.classList.add('missing');if(!cover.querySelector('span'))cover.append(el('span','♫'));cover.title='Miniatura indisponível'};img.addEventListener('error',missing,{once:true});img.addEventListener('load',()=>{if(img.naturalWidth<160)missing()},{once:true});if(hasVideo)cover.append(img);else{cover.classList.add('missing');cover.append(el('span','♫'));cover.title='Imagem ainda não verificada'}media.append(cover);const play=button('▶ Ouvir prévia',()=>playPreview(video,title,cover,play),'play');play.setAttribute('aria-label','Ouvir ou parar prévia de '+title+' — '+artist);play.setAttribute('aria-pressed','false');if(!hasVideo){play.disabled=true;play.textContent='Prévia não localizada';play.title=mediaInfo?.note||'Não encontramos uma gravação verificada'}const links=el('div','','links');links.append(link('YouTube ↗',hasVideo?'https://www.youtube.com/watch?v='+video:'https://www.youtube.com/results?search_query='+encodeURIComponent(artist+' '+title)),link('Spotify ↗',spotify?'https://open.spotify.com/track/'+spotify:'https://open.spotify.com/search/'+encodeURIComponent(artist+' '+title)));const choose=button('Salvar esta',()=>{selected[y]=vid;persist();updateSelection(y);chime();card.classList.remove('celebrate');void card.offsetWidth;card.classList.add('celebrate')},'choose');card.append(media,el('h3',title),el('p',artist),play,links,choose);if(mediaInfo?.note)card.title=mediaInfo.note;$('tracks').append(card)}if(rows.length)updateSelection(y);else progress()}
function results(){stopPreview();$('round').hidden=true;$('results').hidden=false;$('saved').replaceChildren();for(const y of years){if(!data[y])continue;const row=el('div','','saved-row');row.append(el('strong',String(y)),el('span',data[y].find(r=>r[2]===selected[y])?.slice(0,2).join(' — ')||'Ainda não escolhido'));$('saved').append(row)}$('results').scrollIntoView({block:'start'});progress()}
async function init(){try{const r=await fetch('/catalog.json');if(!r.ok)throw Error('catalog');data=await r.json();try{selected=JSON.parse(localStorage.getItem(storageKey)||'{}')||{};if(typeof selected!=='object'||Array.isArray(selected))selected={};for(const y of Object.keys(selected))if(!data[y]?.some(r=>r[2]===selected[y]))delete selected[y];if(!localStorage.getItem(storageKey)){const old=JSON.parse(localStorage.getItem('salve1:v1')||'{}')||{};if(Object.keys(old).length){const legacy=await fetch('/legacy.json').then(r=>r.json());for(const [y,i] of Object.entries(old)){const t=legacy[y]?.[i];const m=t&&data[y]?.find(r=>norm(r[0])===norm(t[0])&&norm(r[1])===norm(t[1]));if(m)selected[y]=m[2]}}}const stored=Number(localStorage.getItem('salve1:year'));if(years.includes(stored))index=years.indexOf(stored)}catch{}for(const y of years){const o=el('option',String(y)+(data[y]?'':' · pendente'));o.value=y;$('yearSelect').append(o)}$('yearSelect').onchange=e=>move(years.indexOf(Number(e.target.value)));$('prev').onclick=()=>move(index-1);$('next').onclick=()=>index===years.length-1?results():move(index+1);$('collection').onclick=results;$('back').onclick=render;$('share').onclick=async()=>{const text='Minha trilha Salve 1\n'+years.filter(y=>selected[y]).map(y=>y+': '+data[y].find(r=>r[2]===selected[y]).slice(0,2).join(' — ')).join('\n')+'\nhttps://salve1.faysk.dev';try{await navigator.clipboard.writeText(text);$('shareStatus').textContent='Seleção copiada!'}catch{$('shareStatus').textContent='Não foi possível copiar. Selecione o texto da lista.'}};persist();render()}catch{$('status').textContent='Não foi possível carregar o catálogo. Recarregue a página.'}}
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&active){const b=active.btn;stopPreview();b.focus()}});init();
let voteToken;function getToken(){try{let t=localStorage.getItem('salve1:voter');if(!t){t=crypto.randomUUID();localStorage.setItem('salve1:voter',t)}return t}catch{return voteToken??=crypto.randomUUID()}}
const rank=$('rankingDialog'),rankList=$('rankList'),rankMsg=$('rankMsg'),publish=$('publishVote');let rankYear;
async function loadRank(){const y=rankYear;rankList.replaceChildren();rankMsg.textContent='Carregando votação...';publish.disabled=!selected[y];try{const r=await fetch('/api/ranking?year='+y);if(!r.ok)throw Error('ranking');const a=await r.json();if(y!==rankYear||!rank.open)return;rankMsg.textContent=a.total?a.total+' voto(s) registrado(s) neste ano.':'Ainda não há votos neste ano. Seja o primeiro!';for(const [title,artist,id] of [...data[y]].sort((a1,b)=> (a.counts[b[2]]||0)-(a.counts[a1[2]]||0))){const n=a.counts[id]||0,row=el('div','','rank-row'),name=el('span',title+' — '+artist),pct=el('strong',a.total?Math.round(n/a.total*100)+'%':'0%'),bar=el('div','','rank-meter'),fill=el('i');fill.style.width=(a.total?n/a.total*100:0)+'%';bar.append(fill);row.append(name,pct,bar);rankList.append(row)}}catch{rankMsg.textContent='Ranking indisponível agora. Sua seleção local continua salva.'}}
$('rankButton').onclick=()=>{rankYear=years[index];if(!data[rankYear])return;stopPreview();$('rankTitle').textContent='O Brasil escolhe · '+rankYear;rank.showModal();loadRank()};
$('closeRank').onclick=()=>rank.close();publish.onclick=async()=>{const y=rankYear,track=selected[y];if(!track)return;publish.disabled=true;try{const r=await fetch('/api/vote?year='+y,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({token:getToken(),track})});if(!r.ok)throw Error('vote');await loadRank();if(rank.open&&rankYear===y)rankMsg.textContent='Voto publicado! '+rankMsg.textContent}catch{rankMsg.textContent='Não foi possível registrar o voto. Tente novamente.'}finally{publish.disabled=!selected[rankYear]}};
const snd=$('soundButton');function updateSound(){snd.textContent=soundOn?'♫ Som ligado':'♪ Som desligado';snd.setAttribute('aria-pressed',String(soundOn))}snd.onclick=()=>{soundOn=!soundOn;try{localStorage.setItem('salve1:sound',soundOn?'1':'0')}catch{};updateSound();chime()};updateSound();
$("removeVote").onclick=async()=>{const y=rankYear;try{const r=await fetch("/api/vote?year="+y,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({token:getToken(),remove:true})});if(!r.ok)throw Error();await loadRank();if(rank.open&&rankYear===y)rankMsg.textContent="Voto retirado. "+rankMsg.textContent}catch{rankMsg.textContent="Não foi possível retirar o voto."}};