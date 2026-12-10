import {catalog} from './catalog.mjs?v=2';
import {STORAGE_KEY,sanitize,round,rotate,select,summary} from './engine.mjs';
const $=id=>document.getElementById(id),years=Object.keys(catalog).sort();
let state=sanitize(catalog,null),storageOK=true;
try{state=sanitize(catalog,JSON.parse(localStorage.getItem(STORAGE_KEY)||'null'))}catch{storageOK=false}
let year=years[0];
function persist(){try{localStorage.setItem(STORAGE_KEY,JSON.stringify(state));storageOK=true}catch{storageOK=false}}
function el(tag,txt){const x=document.createElement(tag);if(txt!==undefined)x.textContent=txt;return x}
function render(){
 $('yearSelect').value=year;$('yearTitle').textContent=year;$('prev').disabled=year===years[0];$('next').disabled=year===years.at(-1);
 $('shuffle').disabled=catalog[year].films.length<=10;document.body.dataset.era=String(Math.floor(Number(year)/10)*10);
 const chosen=catalog[year].films.find(f=>f.id===state.choices[year]);
 $('status').textContent=(chosen?'Salvo: '+chosen.title:'Escolha um favorito.')+(storageOK?'':' · Não foi possível gravar neste navegador.');
 $('clear').hidden=!chosen;$('count').textContent=summary(catalog,state).length+'/'+years.length;
 $('films').replaceChildren();
 round(catalog,year,state).forEach(f=>{
  const card=el('article');card.className='movie';card.dataset.selected=String(f.id===chosen?.id);
  const art=el('div');art.className='art';art.dataset.tone=String([...f.id].reduce((a,c)=>a+c.charCodeAt(0),0)%4);
  art.append(el('small',year+' / SALVE 1'),el('strong',f.title),el('span',f.genre));
  const info=el('div');info.className='info';info.append(el('p',f.original));
  const b=el('button',f.id===chosen?.id?'✓ Salvo':'Salvar');b.type='button';b.setAttribute('aria-label','Salvar '+f.title);b.setAttribute('aria-pressed',String(f.id===chosen?.id));
  b.addEventListener('click',()=>{select(catalog,year,f.id,state);persist();render();const buttons=[...$('films').querySelectorAll('button')];buttons.find(x=>x.getAttribute('aria-label')==='Salvar '+f.title)?.focus()});
  info.append(b);card.append(art,info);$('films').append(card)
 });
 $('sources').replaceChildren(...catalog[year].sources.map(url=>{const li=el('li'),a=el('a',new URL(url).hostname);a.href=url;a.target='_blank';a.rel='noopener noreferrer';li.append(a);return li}));
}
function move(y){if(!years.includes(y))return;year=y;render();$('yearTitle').focus()}
years.forEach(y=>{const o=el('option',y);o.value=y;$('yearSelect').append(o)});
$('yearSelect').onchange=e=>move(e.target.value);$('prev').onclick=()=>move(years[years.indexOf(year)-1]);$('next').onclick=()=>move(years[years.indexOf(year)+1]);$('shuffle').onclick=()=>{rotate(catalog,year,state);persist();render()};$('clear').onclick=()=>{delete state.choices[year];persist();render();$('yearTitle').focus()};
$('collection').onclick=()=>{const rows=summary(catalog,state);$('savedCount').textContent=rows.length+' de '+years.length+' anos da prévia';$('savedList').replaceChildren(...rows.map(({year,film})=>el('li',year+' · '+film.title)));$('saved').hidden=false;document.querySelector('.game').hidden=true;$('savedTitle').focus()};
$('back').onclick=()=>{$('saved').hidden=true;document.querySelector('.game').hidden=false;$('collection').focus()};
$('share').onclick=async()=>{const rows=summary(catalog,state);if(!rows.length){$('shareStatus').textContent='Salve pelo menos um filme.';return}const text='Meu cinema no Salve 1\n'+rows.map(({year,film})=>year+' · '+film.title).join('\n')+'\nhttps://salve1.faysk.dev/filmes/';try{if(navigator.share){await navigator.share({text});$('shareStatus').textContent='Seleção compartilhada.'}else{await navigator.clipboard.writeText(text);$('shareStatus').textContent='Seleção copiada.'}}catch(e){if(e.name!=='AbortError')$('shareStatus').textContent='Não foi possível compartilhar.'}};
render();
