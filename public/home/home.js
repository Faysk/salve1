'use strict';
function legacyMix(){if(location.hash.startsWith('#mix='))location.replace('/musicas/'+location.search+location.hash)};legacyMix();window.addEventListener('hashchange',legacyMix);
const theme=document.getElementById('theme');
function applyTheme(v){document.documentElement.dataset.theme=v;theme.setAttribute('aria-pressed',String(v==='light'))}
let current='dark';try{if(localStorage.getItem('salve1:home:theme')==='light')current='light'}catch{}
applyTheme(current);theme.onclick=()=>{current=current==='dark'?'light':'dark';applyTheme(current);try{localStorage.setItem('salve1:home:theme',current)}catch{}};
function progress(category,key,first,last,pattern){try{const raw=JSON.parse(localStorage.getItem(key)||'{}');if(!raw||typeof raw!=='object'||Array.isArray(raw))return;let n=0;for(let y=first;y<=last;y++)if(typeof raw[y]==='string'&&pattern.test(raw[y]))n++;if(!n)return;document.getElementById(category+'-progress').textContent=n+' de '+(last-first+1)+' anos salvos';const meter=document.getElementById(category+'-meter');meter.hidden=false;meter.firstElementChild.style.width=(100*n/(last-first+1))+'%'}catch{}}
progress('music','salve1:v2',1950,2026,/^[A-Za-z0-9_-]{11}$/);progress('games','salve1:games:v1',1972,2026,/^[QM][1-9]\d{0,14}$/);
