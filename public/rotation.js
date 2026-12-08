'use strict';
let coreCatalog={},roundYear=null,roundRows=[],roundBags=new Map();
async function loadPool(base){
 coreCatalog=base;
 try{const r=await fetch('/pool.json');if(!r.ok)throw Error();const pool=await r.json();for(const y of Object.keys(base))if(!Array.isArray(pool[y]))throw Error();return Object.fromEntries(Object.entries(base).map(([y,rows])=>[y,[...rows,...pool[y]]]))}
 catch{throw Error("pool unavailable")}
}
function shuffled(rows){const a=[...rows];for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a}
function sampleRound(y,force=false,requested=null){
 const all=data[y]||[],fixed=(coreCatalog[y]||all).slice(0,5),ids=new Set(fixed.map(r=>r[2])),saved=all.find(r=>r[2]===selected[y]),extra=all.filter(r=>!ids.has(r[2]));
 if(!force&&roundYear===y&&roundRows.length&&(!saved||roundRows.some(r=>r[2]===saved[2])))return roundRows;
 if(all.length<=10){roundYear=y;roundRows=[...all];return roundRows}const out=[...fixed];if(saved&&!ids.has(saved[2]))out.push(saved);
 const chosen=new Set(out.map(r=>r[2]));
 if(requested&&!chosen.has(requested)){const r=extra.find(t=>t[2]===requested);if(r){out.push(r);chosen.add(requested)}}
 // Two rotating tiers: positions 6–20 get two chances, the rest three.
 let bags=roundBags.get(y);if(!bags){bags=[[],[]];roundBags.set(y,bags)}
 const previous=new Set(roundYear===y?roundRows.map(r=>r[2]):[]);
 function take(tier){const candidates=extra.filter((r,i)=>(i<15?0:1)===tier&&!chosen.has(r[2]));if(!candidates.length)return false;
 const valid=new Set(candidates.map(r=>r[2]));let bag=bags[tier].filter(id=>valid.has(id));if(!bag.length)bag=shuffled(candidates).map(r=>r[2]);
 const idx=bag.findIndex(id=>!previous.has(id));const id=bag.splice(idx<0?0:idx,1)[0];bags[tier]=bag;const r=candidates.find(t=>t[2]===id);out.push(r);chosen.add(id);return true}
 while(out.length<10){const tier=out.length<7?0:1;if(!take(tier)&&!take(1-tier))break}
 roundYear=y;roundRows=out;
 return out
}
function refreshRound(){const y=years[index];sampleRound(y,true);setRoundTab('play');render();$('shuffleTracks').focus({preventScroll:true})}
function renderPoolControls(y){const n=data[y]?.length||0;$('shuffleTracks').disabled=n<=10;$('shuffleTracks').textContent=n>10?'↻ Outras':'10 músicas';$('shuffleTracks').title=n+' músicas no acervo deste ano';$('poolCount').textContent=n+' músicas no acervo · 5 fixas + até 5 rotativas';if(n<=10)$('poolCount').textContent=n+' músicas no acervo · lista completa';renderPoolList(y)}
function renderPoolList(y){const list=$('poolList');list.replaceChildren();if(!$('poolPanel').open)return;const query=$('poolSearch').value.trim().toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'');const rows=(data[y]||[]).filter(r=>r.slice(0,2).join(' ').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').includes(query));$('poolMatches').textContent=rows.length+' música(s)';for(const [title,artist,id] of rows){const row=el('div','','pool-row'),name=el('div');name.append(el('strong',title),el('small',artist));const b=button('Ver no jogo',()=>{sampleRound(y,true,id);setRoundTab('play');render();$('year').focus({preventScroll:true})});b.setAttribute('aria-label','Ver no jogo: '+title+' — '+artist);row.append(name,b);list.append(row)}}
document.getElementById('shuffleTracks').onclick=refreshRound;document.getElementById('poolPanel').addEventListener('toggle',()=>renderPoolList(years[index]));document.getElementById('poolSearch').oninput=()=>renderPoolList(years[index]);