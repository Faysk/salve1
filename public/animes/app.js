import {animeRound} from './engine.mjs';
import {themes,stills} from './themes.mjs?v=4';
import {editorialArt} from './editorial-art.mjs?v=1';
import {editionMedia} from './edition-media.mjs?v=14';
function playableTheme(r) {
 const selected=themes[r.id];
 return selected?.video ? selected : editionMedia[r.id]?.song || selected;
}
const catalog=window.SALVE_ANIME_CATALOG;
if(!catalog||catalog.version!=='editorial-pilot-1')throw Error('Missing anime catalog');
const {items,years}=catalog, key='salve1:animes:preview:v1', rotationKey='salve1:animes:rotation:v1';
const $=id=>document.getElementById(id);
let raw={}, rotation={}, storageOK=true, writable=true, round=[], activeYear=1986, previews=false;
function read(key){try{const value=JSON.parse(localStorage.getItem(key)||'{}');if(!value||typeof value!=='object'||Array.isArray(value))throw Error('invalid storage');return value}catch{storageOK=false;if(key==='salve1:animes:preview:v1')writable=false;return {}}}
raw=read(key);rotation=read(rotationKey);
function write(key,value){if(key==='salve1:animes:preview:v1'&&!writable){storageOK=false;return}try{localStorage.setItem(key,JSON.stringify(value))}catch{storageOK=false}}
const itemFor=(y,id)=>items.find(r=>r.year===Number(y)&&r.storageId===id);
const validChoices=()=>Object.entries(raw).filter(([y,id])=>/^\d{4}$/.test(y)&&itemFor(y,id)).sort((a,b)=>+a[0]-+b[0]);
const make=(tag,cls,content)=>{const e=document.createElement(tag);if(cls)e.className=cls;if(content!==undefined)e.textContent=content;return e};
function makeRound(rotate=false){
 const saved=itemFor(activeYear,raw[activeYear]);
 const cached=rotation[activeYear], seen=Array.isArray(cached?.seen)?cached.seen:[];
 const pool=items.filter(r=>r.year===activeYear);
 const previous=Array.isArray(cached?.items)?cached.items.map(id=>pool.find(r=>r.id===id)).filter(Boolean):[];
 if(!rotate&&previous.length===Math.min(10,pool.length)&&new Set(previous.map(r=>r.id)).size===previous.length&&(!saved||previous.some(r=>r.id===saved.id))){round=previous;return}
 const out=animeRound(items,activeYear,saved?.id||null,seen);
 round=out.items;rotation[activeYear]={seen:out.nextSeenIds,items:round.map(r=>r.id)};write(rotationKey,rotation);
}
const eras={1960:'MANGÁ E TV CLÁSSICA',1970:'ERA DOS GRANDES ROBÔS',1980:'ERA SHŌNEN CLÁSSICA',1990:'ERA VHS E NOSTALGIA',2000:'ERA DIGITAL',2010:'ERA CINEMATOGRÁFICA',2020:'NOVA GERAÇÃO'};
const search=(r,platform)=>{const t=playableTheme(r),q=t?[t.title,t.artist,r.title].filter(Boolean).join(' ')+(t.language==='pt-BR'?' '+r.title+' Brasil':''):r.title+' '+(r.format==='film'?'trilha sonora':'abertura anime');return platform==='spotify'?'https://open.spotify.com/search/'+encodeURIComponent(q):'https://www.youtube.com/results?search_query='+encodeURIComponent(q)};
function external(label,url){const a=make('a','',label);a.href=url;a.target='_blank';a.rel='noopener noreferrer';return a}
function stopPlayer(){ $('player-slot').replaceChildren() }
function listen(r){
 const t=playableTheme(r);if(!t?.video)return;
 stopPlayer();$('player-title').textContent=t.title;$('player-credit').textContent=[r.title,t.artist,t.version,t.publisher].filter(Boolean).join(' · ');
 $('player-external').href='https://www.youtube.com/watch?v='+t.video;
 const frame=make('iframe');frame.title='Reprodução: '+t.title;frame.allow='autoplay; encrypted-media; picture-in-picture; fullscreen';frame.allowFullscreen=true;frame.referrerPolicy='strict-origin-when-cross-origin';frame.src='https://www.youtube-nocookie.com/embed/'+t.video+'?autoplay=1&rel=0';$('player-slot').append(frame);$('player-dialog').showModal()
}
function render(){
 const y=activeYear,selected=itemFor(y,raw[y]),pool=items.filter(r=>r.year===y),era=Math.floor(y/10)*10;
 document.documentElement.dataset.era=String(era);
 $('era-name').textContent=eras[era];$('round').textContent=y;$('year').value=String(y);$('round-meta').textContent=pool.length+' '+(pool.length===1?'obra disponível':'obras disponíveis');
 $('year-position').textContent='Ano '+(years.indexOf(y)+1)+' de '+years.length;$('timeline').max=years.length;$('timeline').value=years.indexOf(y)+1;
 $('cards').replaceChildren();
 round.forEach((r,i)=>{
  const chosen=selected?.id===r.id,t=playableTheme(r),media=editionMedia[r.id],still=stills[r.id];
  const b=make('article','card'+(chosen?' selected':''));b.dataset.id=r.storageId;
  const art=make('div','cover');art.style.setProperty('--tone',['#bd6350','#a76e91','#527c83','#897949','#79619c','#477b75'][i%6]);
  const design=editorialArt(r), artwork=make('img','editorial-art');artwork.src=design.url;artwork.alt='';artwork.dataset.motif=design.kind;art.append(artwork,make('span','cover-title',r.title),make('span','cover-year',String(r.year)),make('span','cover-tag'+(chosen?' saved':''),chosen?'✓ SALVO':'ARTE EDITORIAL'));
  if(still||media?.cover){const img=make('img','official-still');img.referrerPolicy='no-referrer';img.src=still?'/animes/'+still.file:media.cover;img.alt='';img.loading='lazy';img.decoding='async';img.addEventListener('load',()=>art.classList.add('has-still'),{once:true});img.addEventListener('error',()=>img.remove(),{once:true});art.prepend(img)}
  if(!still&&previews&&t?.video){const preview=make('button','video-preview');preview.type='button';preview.setAttribute('aria-label','Reproduzir '+t.title+' no YouTube');const img=make('img');img.alt='';img.referrerPolicy='no-referrer';img.src='https://i.ytimg.com/vi/'+t.video+'/hqdefault.jpg';preview.hidden=true;img.addEventListener('load',()=>{if(img.naturalWidth>120){art.classList.add('has-preview');preview.hidden=false}else preview.remove()},{once:true});img.addEventListener('error',()=>preview.remove(),{once:true});preview.append(img,make('span','video-mark','YouTube ▶'));preview.onclick=()=>listen(r);art.append(preview)}
  const cap=make('div','caption');cap.append(make('strong','',r.title),make('small','',r.subtype==='short'?'Curta-metragem':(r.format==='film'?'Filme':(r.format==='SPECIAL'?'Especial de TV':r.format==='OVA'?'OVA':(r.format==='ONA'?'Série online':'Série de TV')))));if(t?.language==='pt-BR')cap.append(make('small','theme-language',t.version));if(t)cap.append(make('small','',[t.title,t.artist,t.version].filter(Boolean).join(' · ')));
  const actions=make('div','card-actions');
  if(t?.video){const sound=make('button','listen','▶ Ouvir tema');sound.type='button';sound.setAttribute('aria-label','Ouvir '+t.title+' — '+r.title);sound.onclick=()=>listen(r);actions.append(sound)}
  else if(t?.url){const sound=external('▶ '+t.service+' ↗',t.url);sound.className='listen';sound.setAttribute('aria-label','Ouvir '+t.title+' em '+t.service);actions.append(sound)}
  else{const sound=external('↗ Buscar '+(r.format==='film'?'trilha':'abertura'),search(r,'youtube'));actions.append(sound)}
  const save=make('button','save',chosen?'✓ Anime salvo':'Salvar este');save.type='button';save.setAttribute('aria-pressed',String(chosen));save.setAttribute('aria-label',(chosen?'Anime salvo: ':'Salvar ')+r.title);save.onclick=()=>{raw={...raw,[y]:r.storageId};write(key,raw);render();$('cards').querySelector('[data-id="'+r.storageId+'"] .save').focus()};actions.append(save);
  const links=make('div','card-links');links.append(external(t?.video?'YouTube ↗':'Buscar YouTube ↗',t?.video?'https://www.youtube.com/watch?v='+t.video:search(r,'youtube')),external('Spotify · busca ↗',search(r,'spotify')));
  if(still){const credit=external(still.credit,still.source);credit.className='image-credit';credit.title='Imagem de cena disponibilizada pelo estúdio';cap.append(credit)}
  if(!still&&media?.catalog){const credit=external(media.coverCredit||'Capa · MyAnimeList',media.coverSource||media.catalog);credit.className='image-credit';cap.append(credit)}
  const localTheme=themes[r.id];
  if(localTheme&&localTheme!==t){links.append(external(localTheme.title+' · '+localTheme.version+' ↗',localTheme.source))}
  b.append(art,cap,actions,links);$('cards').append(b)
 });
 $('status').textContent=(selected?'Você salvou: '+selected.title+'. Pode mudar de ideia.':'Escolha um anime deste ano.')+(storageOK?'':' Armazenamento indisponível: alterações temporárias.');
 $('saved').replaceChildren();
 const picks=validChoices();for(const [year,id] of picks){const r=itemFor(year,id);const li=make('li');const link=make('button','collection-jump',year+' · '+r.title);link.type='button';link.onclick=()=>{$('collection-dialog').close();changeYear(Number(year))};li.append(link);$('saved').append(li)}
 $('count').textContent=picks.length+' / '+years.length;$('undo').disabled=!selected;$('next').disabled=y===years.at(-1);$('previous').disabled=y===years[0];$('shuffle').disabled=pool.length<=10;
 $('catalog-summary').textContent=items.length+' obras · '+years.length+' anos · edição editorial';
 $('source-heading').textContent='Sobre '+y+' e as fontes';$('sources').replaceChildren();
 for(const r of pool){const li=make('li');li.append(external(r.title,r.source));const t=playableTheme(r);if(t)li.append(external('Fonte da música',t.source));$('sources').append(li)}
}
function changeYear(y){if(!years.includes(y))return;activeYear=y;makeRound();render()}
for(const y of years){const o=make('option','',String(y));o.value=String(y);$('year').append(o)}
$('year').onchange=()=>changeYear(Number($('year').value));
$('next').onclick=()=>changeYear(years[years.indexOf(activeYear)+1]);
$('previous').onclick=()=>changeYear(years[years.indexOf(activeYear)-1]);
$('shuffle').onclick=()=>{makeRound(true);render()};
$('undo').onclick=()=>{const copy={...raw};delete copy[activeYear];raw=copy;write(key,raw);render();$('year').focus()};
$('play').onclick=()=>$('cards').querySelector('.save')?.focus();
$('preview-toggle').onclick=()=>{previews=!previews;$('preview-toggle').setAttribute('aria-pressed',String(previews));$('preview-toggle').textContent=previews?'Prévias YouTube: ligadas':'Prévias YouTube: desligadas';render()};
$('collection-open').onclick=()=>$('collection-dialog').showModal();
$('about').onclick=()=>$('source-dialog').showModal();
document.querySelectorAll('[data-close]').forEach(b=>b.onclick=()=>$(b.dataset.close).close());
$('player-dialog').addEventListener('close',stopPlayer);
window.addEventListener('pagehide',stopPlayer);
changeYear(1986);
