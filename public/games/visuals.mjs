import {YEARS} from './engine.mjs';
const $=id=>document.getElementById(id);
const decades=[1970,1980,1990,2000,2010,2020];
const names={1970:'Arcade',1980:'8-bit',1990:'16-bit / 3D',2000:'Nova gera\u00e7\u00e3o',2010:'Mundo conectado',2020:'Nova era'};
const themeKey='salve1:games:theme';
function node(tag,text,cls){const e=document.createElement(tag);e.textContent=text;if(cls)e.className=cls;return e}
export function bindVisuals({getYear,getSelection,getAvailable,onYear}){
 const root=document.documentElement,dialog=$('timelineDialog'),button=$('themeButton'),media=matchMedia('(prefers-color-scheme: light)');
 let theme='dark';try{const stored=localStorage.getItem(themeKey);if(['dark','light','auto'].includes(stored))theme=stored}catch{}
 function apply(){const light=theme==='light'||theme==='auto'&&media.matches;root.dataset.theme=light?'light':'dark';button.setAttribute('aria-label','Tema '+({dark:'escuro',light:'claro',auto:'autom\u00e1tico'}[theme])+'. Alterar tema');button.title=button.getAttribute('aria-label');button.dataset.mode=theme;button.querySelector('path').setAttribute('d',light?'M12 2v2m0 16v2M2 12h2m16 0h2M5 5l2 2m10 10 2 2M5 19l2-2M17 7l2-2M17 12a5 5 0 1 1-10 0 5 5 0 0 1 10 0Z':'M20 15a9 9 0 0 1-11-11 9 9 0 1 0 11 11Z');document.querySelector('meta[name=theme-color]').content=light?'#f5f6fa':'#0b0e16'}
 button.onclick=()=>{theme=({dark:'light',light:'auto',auto:'dark'})[theme];try{localStorage.setItem(themeKey,theme)}catch{}apply()};media.addEventListener('change',()=>{if(theme==='auto')apply()});apply();
 function refresh(){if(!dialog.open)return;const container=$('timelineYears'),selection=getSelection(),available=new Set(getAvailable()),current=getYear();container.replaceChildren();for(const d of decades){const years=YEARS.filter(y=>Math.floor(y/10)*10===d);const group=node('section','','timeline-decade');group.dataset.decade=d;const header=node('div','','timeline-heading');header.append(node('strong',d+'s'),node('span',names[d]+' \u00b7 '+years.filter(y=>selection[y]).length+'/'+years.length));group.append(header);const grid=node('div','','timeline-grid');for(const y of years){const b=node('button',String(y),'timeline-year');b.type='button';b.disabled=!available.has(y);b.dataset.saved=String(!!selection[y]);b.setAttribute('aria-label',String(y)+(selection[y]?', escolha salva':', sem escolha'));if(y===current)b.setAttribute('aria-current','date');b.onclick=()=>{dialog.close();onYear(y)};grid.append(b)}group.append(grid);container.append(group)}const next=YEARS.find(y=>available.has(y)&&!selection[y]);$('resumeButton').disabled=next===undefined;$('resumeButton').textContent=next===undefined?'Cole\u00e7\u00e3o completa':'Continuar em '+next;$('resumeButton').onclick=()=>{if(next!==undefined){dialog.close();onYear(next)}}}
 $('timelineButton').onclick=()=>{dialog.showModal();refresh();dialog.querySelector('[aria-current=date]')?.focus()};
 $('timelineClose').onclick=()=>dialog.close();return {refresh}
}
export function renderCollectionFilters(container,items,picks){
 container.replaceChildren();const years=Object.keys(picks).map(Number);items.forEach((item,i)=>item.dataset.collectionYear=years[i]);container.hidden=!years.length;
 if(!years.length)return;const groups=decades.filter(d=>years.some(y=>Math.floor(y/10)*10===d));
 const buttons=[];const select=d=>{for(const b of buttons)b.setAttribute('aria-pressed',String(b.dataset.decade===String(d)));for(const item of items)item.hidden=d!=='all'&&Math.floor(Number(item.dataset.collectionYear)/10)*10!==d};
 for(const d of ['all',...groups]){const n=d==='all'?years.length:years.filter(y=>Math.floor(y/10)*10===d).length;const b=node('button',d==='all'?'Todos '+n:d+'s '+n,'era-filter');b.type='button';b.dataset.decade=d;b.onclick=()=>select(d);buttons.push(b);container.append(b)}select('all');
}

