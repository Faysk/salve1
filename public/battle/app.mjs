import {bindChampionRanking} from './ranking.mjs';
import {create,replay,choose,undo,key} from './engine.mjs';
import {makePoster} from './poster.mjs';
const $=id=>document.getElementById(id);
const requested=new URLSearchParams(location.search).get('edition');
const games=requested==='games',anime=requested==='anime';
const edition=games?'games':anime?'anime':'music',sourceKey=games?'salve1:games:v1':anime?'salve1:animes:preview:v1':'salve1:v2',battleKey='salve1:battle:v1:'+edition;
$('edition').textContent=games?'GAMES':anime?'ANIMES':'M\u00daSICAS';$('back').href=games?'/games/':anime?'/animes/':'/musicas/';document.querySelector('.salve-edition-nav a[href="'+(games?'/battle/?edition=games':anime?'/battle/?edition=anime':'/battle/')+'"]').setAttribute('aria-current','page');
let state=null,available=[],records=new Map(),playing=null,musicData=null;
const el=(tag,text='',cls='')=>{const x=document.createElement(tag);x.textContent=text;if(cls)x.className=cls;return x};
async function json(url){const r=await fetch(url);if(!r.ok)throw Error('fetch');return r.json()}
function read(k){try{return JSON.parse(localStorage.getItem(k)||'null')}catch{return null}}
function save(s){try{localStorage.setItem(battleKey,JSON.stringify(s));state=s;return true}catch{$('status').textContent='N\u00e3o foi poss\u00edvel salvar a batalha. Tente novamente.';return false}}
function stop(){if(playing){playing.frame.remove();playing.button.textContent='Ouvir';playing=null}}
function display(ref){return records.get(key(ref))||{...ref,title:'Escolha indispon\u00edvel',sub:'',video:null}}
async function resolve(refs){
 if(anime){
  const rows=await json('/battle/anime-catalog.json');
  for(const r of refs){const row=rows[r.year]?.find(x=>x[0]===r.id);if(row)records.set(key(r),{...r,title:row[1],sub:row[2],video:null,image:null})}
 }else if(games){
  const idx=await json('/games/catalog-index.json');if(!/^v[0-9]+(?:-[a-z0-9]+)*$/.test(idx.version))throw Error('version');
  const years=[...new Set(refs.map(r=>r.year))].filter(y=>idx.years.includes(y));
  // Sequential requests avoid loading more than the saved years.
  for(const year of years){const rows=await json('/games/catalog/'+idx.version+'/'+year+'.json');for(const r of refs.filter(r=>r.year===year)){const row=rows.find(x=>x.id===r.id);if(row){const image=/^https:\/\/(?:upload|thumb)\.wikimedia\.org\//.test(row.cover?.url||'')?row.cover.url:null;records.set(key(r),{...r,title:row.title,sub:'',image,video:null})}}}
 }else{
  const [base,pool,over,status]=musicData??=await Promise.all(['/catalog.json','/pool.json','/media-overrides.json','/pool-media-status.json'].map(json));
  for(const r of refs){const row=[...(base[r.year]||[]),...(pool[r.year]||[])].find(x=>x[2]===r.id);if(!row)continue;const p=over[r.year]?.[r.id]||{},raw=Object.hasOwn(p,'video')?p.video:(row[4]?.video===null?null:row[4]?.video||r.id),st=status[r.year]?.[r.id];const video=/^[A-Za-z0-9_-]{11}$/.test(raw||'')&&!['review','unconfirmed','no_recording'].includes(st)?raw:null;
   records.set(key(r),{...r,title:p.title||row[0],sub:p.artist||row[1],video,image:video?'https://i.ytimg.com/vi/'+video+'/hqdefault.jpg':null});
  }
 }
}
function card(ref,champ=false){
 const r=display(ref),a=el('article','',champ?'duelist champion':'duelist'),art=el('div','','artwork');art.append(el('span',r.title,'fallback'));
 if(r.image){const img=el('img');img.alt='';img.referrerPolicy='no-referrer';img.onerror=()=>img.remove();img.src=r.image;art.append(img)}
 a.append(art,el('h2',r.title),el('p',r.year+(r.sub?' \u00b7 '+r.sub:'')));
 if(r.video){const b=el('button','Ouvir','listen');b.type='button';b.setAttribute('aria-label','Ouvir '+r.title);b.onclick=()=>{if(playing?.button===b){stop();return}stop();const f=el('iframe');f.title='Reproduzir '+r.title;f.src='https://www.youtube-nocookie.com/embed/'+r.video+'?autoplay=1&playsinline=1&rel=0';f.allow='autoplay; encrypted-media; picture-in-picture';f.allowFullscreen=true;art.append(f);playing={frame:f,button:b};b.textContent='Parar'};a.append(b)}
 else if(!games&&!anime){const link=el('a','Buscar grava\u00e7\u00e3o');link.href='https://www.youtube.com/results?search_query='+encodeURIComponent(r.title+' '+r.sub);link.target='_blank';link.rel='noopener noreferrer';a.append(link)}
 if(!champ){const b=el('button','Salvar esta','pick');b.setAttribute('aria-label','Salvar '+r.title+' de '+r.year);b.onclick=()=>{if(!b.isConnected)return;try{const next=choose(state,key(ref));if(save(next)){render();if(!$('arena').hidden)$('phase').focus({preventScroll:true})}}catch{$('status').textContent='Duelo indispon\u00edvel.'}};a.append(b)}
 return a;
}
function intro(){stop();$('intro').hidden=false;$('arena').hidden=true;$('victory').hidden=true;$('history').hidden=true;$('start').hidden=!!state;$('start').disabled=available.length<2;$('resume').hidden=!state;$('restart').hidden=!state;$('restart').disabled=available.length<2;$('status').textContent=available.length+' escolhas anuais v\u00e1lidas'+(available.length<2?' \u00b7 Salve pelo menos duas para jogar.':' \u00b7 '+(available.length-1)+' duelos poss\u00edveis.');if(state)$('resume').textContent=replay(state).winner?'Ver campe\u00e3':'Continuar batalha'}
function render(){stop();const r=replay(state);$('intro').hidden=true;$('arena').hidden=!!r.winner;$('victory').hidden=!r.winner;$('history').hidden=!r.history.length;$('status').textContent='Batalha independente da cole\u00e7\u00e3o original.';$('log').replaceChildren(...r.history.map(h=>el('li','Fase '+h.round+': '+display(h.winner).title+' venceu '+display(h.loser).title)));
 if(r.winner){$('champion').replaceChildren(card(r.winner,true));$('again').disabled=available.length<2;$('share').focus({preventScroll:true});return}
 $('phase').textContent=r.remaining===2?'Final':'Fase '+r.round;$('counter').textContent=r.history.length+' / '+(state.seed.length-1)+' duelos';$('progress').max=state.seed.length-1;$('progress').value=r.history.length;$('pair').replaceChildren(card(r.pair[0]),el('span','VS','versus'),card(r.pair[1]));$('undo').disabled=!state.decisions.length;
}
function start(){if(available.length<2)return;if(save(create(available)))render()}
$('start').onclick=start;$('resume').onclick=render;$('pause').onclick=intro;$('undo').onclick=()=>{if(save(undo(state)))render()};
$('restart').onclick=$('again').onclick=()=>{$('resetDialog').showModal()};$('cancelReset').onclick=()=>$('resetDialog').close();$('confirmReset').onclick=()=>{$('resetDialog').close();start()};
$('downloadPoster').onclick=()=>{const r=display(replay(state).winner);makePoster(r,games?'Games':anime?'Animes':'M\u00fasicas',state.seed.length).toBlob(blob=>{if(!blob){$('status').textContent='Cart\u00e3o indispon\u00edvel.';return}const url=URL.createObjectURL(blob),a=el('a');a.href=url;a.download='salve1-campea-'+edition+'.png';document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),2000)},'image/png')};
$('share').onclick=async()=>{const r=display(replay(state).winner);const text='Minha campe\u00e3 no Salve 1: '+r.title+' ('+r.year+'). Qual seria a sua?';const url=location.origin+'/battle/?edition='+edition;try{if(navigator.share){await navigator.share({title:'Batalha Final',text,url});return}await navigator.clipboard.writeText(text+' '+url);$('status').textContent='Resultado copiado!'}catch(e){if(e.name!=='AbortError')window.prompt('Copie o resultado:',text+' '+url)}};
document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()});window.addEventListener('pagehide',stop);
async function init(){
 try{const raw=read(battleKey);if(raw){try{replay(raw);state=raw}catch{$('status').textContent='Batalha anterior inv\u00e1lida; escolha uma nova.'}}
 const saved=read(sourceKey)||{},refs=Object.entries(saved).filter(([y,id])=>/^\d{4}$/.test(y)&&Number(y)>=(games?1972:anime?1900:1950)&&Number(y)<=2026&&typeof id==='string'&&/^[A-Za-z0-9_-]{1,80}$/.test(id)).map(([y,id])=>({year:Number(y),id}));
 await resolve([...new Map([...refs,...(state?.seed||[])].map(r=>[key(r),r])).values()]);available=refs.filter(r=>records.has(key(r)));
 const stale=state&&state.seed.some(r=>!records.has(key(r)));if(stale)state=null;
 intro();if(stale)$('status').textContent+=' Batalha anterior cont\u00e9m escolhas indispon\u00edveis; inicie outra.';
 }catch{$('status').textContent='N\u00e3o foi poss\u00edvel carregar o cat\u00e1logo. Recarregue a p\u00e1gina. Seu progresso foi preservado.'}
}
if(edition==='music')bindChampionRanking({winner:()=>state?replay(state).winner:null,resolve,display});
init();
