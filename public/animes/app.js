import {animeRound} from './engine.mjs';
const catalog=window.SALVE_ANIME_CATALOG;
if(!catalog||catalog.version!=='editorial-pilot-1')throw Error('Missing anime catalog');
const {items,years}=catalog, key='salve1:animes:preview:v1', rotationKey='salve1:animes:rotation:v1';
const $=id=>document.getElementById(id);
let raw={}, rotation={}, storageOK=true, writable=true, round=[], activeYear=1986;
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
function render(){
 const y=activeYear,selected=itemFor(y,raw[y]),pool=items.filter(r=>r.year===y);
 $('round').textContent=y;$('year').value=String(y);$('round-meta').textContent=pool.length+' '+(pool.length===1?'obra disponível':'obras disponíveis');
 $('cards').replaceChildren();
 round.forEach((r,i)=>{
  const b=make('button','card');b.type='button';b.dataset.id=r.storageId;b.setAttribute('aria-pressed',String(selected?.id===r.id));
  const art=make('span','cover');art.style.setProperty('--tone',['#bd6350','#a76e91','#527c83','#897949','#79619c','#477b75'][i%6]);art.setAttribute('aria-hidden','true');
  art.append(make('span','cover-mark',r.format==='film'?'映画':'アニメ'),make('span','cover-year',String(r.year)));
  const cap=make('span','caption');cap.append(make('strong','',r.title),make('small','',r.format==='film'?'Filme':'Série de TV'),make('small','choice-label',selected?.id===r.id?'✓ Salvo':'Salvar'));
  b.append(art,cap);b.onclick=()=>{raw={...raw,[y]:r.storageId};write(key,raw);render();$('cards').querySelector('[data-id="'+r.storageId+'"]').focus()};$('cards').append(b)
 });
 $('status').textContent=(selected?'Salvo: '+selected.title:'Escolha um anime deste ano.')+(storageOK?'':' Armazenamento indisponível: alterações temporárias.');
 $('saved').replaceChildren();
 const picks=validChoices();for(const [year,id] of picks){const r=itemFor(year,id);const li=make('li');const link=make('button','collection-jump',year+' · '+r.title);link.type='button';link.onclick=()=>changeYear(Number(year));li.append(link);$('saved').append(li)}
 $('count').textContent=picks.length+' / '+years.length;$('undo').disabled=!selected;$('next').disabled=y===years.at(-1);$('previous').disabled=y===years[0];$('shuffle').disabled=pool.length<=10;
 $('catalog-summary').textContent=items.length+' obras · '+years.length+' anos · edição editorial';
}
function changeYear(y){if(!years.includes(y))return;activeYear=y;makeRound();render()}
for(const y of years){const o=make('option','',String(y));o.value=String(y);$('year').append(o)}
$('year').onchange=()=>changeYear(Number($('year').value));
$('next').onclick=()=>changeYear(years[years.indexOf(activeYear)+1]);
$('previous').onclick=()=>changeYear(years[years.indexOf(activeYear)-1]);
$('shuffle').onclick=()=>{makeRound(true);render()};
$('undo').onclick=()=>{const copy={...raw};delete copy[activeYear];raw=copy;write(key,raw);render();$('year').focus()};
const sourceList=$('sources');for(const r of items){const li=make('li');const a=make('a','',r.year+' · '+r.title);a.href=r.source;a.target='_blank';a.rel='noopener noreferrer';li.append(a);sourceList.append(li)}
changeYear(1986);
