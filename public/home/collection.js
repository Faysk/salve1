'use strict';
(() => {
 const root=document.getElementById('universal-collection');if(!root)return;
 const categories=[
  {id:'music',name:'Músicas',href:'/musicas/',key:'salve1:v2',first:1950,last:2026,valid:/^[A-Za-z0-9_-]{11}$/},
  {id:'games',name:'Games',href:'/games/',key:'salve1:games:v1',first:1972,last:2026,valid:/^[QM][1-9]\d{0,14}$/}
 ];
 const el=(tag,txt,cls)=>{const e=document.createElement(tag);if(txt!==undefined)e.textContent=txt;if(cls)e.className=cls;return e};
 function picks(c){try{const raw=JSON.parse(localStorage.getItem(c.key)||'{}');if(!raw||Array.isArray(raw)||typeof raw!=='object')return [];return Object.entries(raw).filter(([y,id])=>/^\d{4}$/.test(y)&&+y>=c.first&&+y<=c.last&&typeof id==='string'&&c.valid.test(id)).sort((a,b)=>+a[0]-+b[0])}catch{return []}}
 const request=async url=>{const r=await fetch(url);if(!r.ok)throw Error('catalog');return r.json()};
 const total=root.querySelector('#universal-total'),groups=root.querySelector('#universal-groups');
 const percent=root.querySelector('#overall-percent'),started=root.querySelector('#started-count');
 const overall=root.querySelector('.overall-meter');
 const fmt=n=>n.toLocaleString('pt-BR',{maximumFractionDigits:1})+'%';
 let generation=0;
 function render(){generation++;groups.replaceChildren();let n=0,active=0;const max=categories.reduce((s,c)=>s+c.last-c.first+1,0);
  for(const c of categories){const rows=picks(c);n+=rows.length;if(rows.length)active++;overall.querySelector('.'+c.id).style.width=(100*rows.length/max)+'%';const section=el('section',undefined,'collection-group '+c.id);const heading=el('h3',c.name);const count=el('span',rows.length+' / '+(c.last-c.first+1)+' · '+fmt(100*rows.length/(c.last-c.first+1)),'collection-count');heading.append(count);section.append(heading);
   const bar=el('div',undefined,'collection-meter'),fill=el('i');fill.style.width=100*rows.length/(c.last-c.first+1)+'%';bar.setAttribute('role','progressbar');bar.setAttribute('aria-label',c.name);bar.setAttribute('aria-valuemin','0');bar.setAttribute('aria-valuemax',String(c.last-c.first+1));bar.setAttribute('aria-valuenow',String(rows.length));bar.append(fill);section.append(bar);
   const link=el('a',rows.length?'Continuar escolhas ↗':'Começar ↗','collection-link');link.href=c.href;
   if(rows.length){const detail=el('details',undefined,'collection-details'),summary=el('summary','Ver '+rows.length+' escolhas');const list=el('div',undefined,'collection-list');detail.append(summary,list);section.append(detail);let started=false;detail.addEventListener('toggle',async()=>{if(!detail.open||started)return;started=true;const g=generation;list.textContent='Carregando títulos…';
    let names=new Map();try{if(c.id==='music'){const [base,pool,overrides]=await Promise.all([request('/catalog.json'),request('/pool.json'),request('/media-overrides.json').catch(()=>({}))]);for(const [y,id] of rows){const r=[...(base[y]||[]),...(pool[y]||[])].find(x=>x[2]===id);if(r){const o=overrides[y]?.[id]||{};names.set(y,{title:o.title||r[0],sub:o.artist||r[1]})}}}
    else{const index=await request('/games/catalog-index.json');if(!/^v[0-9]+(?:-[a-z0-9]+)*$/.test(index.version))throw Error('index');for(let i=0;i<rows.length;i+=6){await Promise.all(rows.slice(i,i+6).map(async([y,id])=>{try{const data=await request('/games/catalog/'+index.version+'/'+y+'.json');const r=data.find(x=>x.id===id);if(r)names.set(y,{title:r.title})}catch{}}))}}}catch{}
    if(g!==generation)return;list.replaceChildren();for(const [y] of rows){const item=el('div',undefined,'collection-item');item.append(el('span',y,'collection-year'));const body=el('div');const r=names.get(y);body.append(el('strong',r?.title||'Título indisponível'));if(r?.sub)body.append(el('small',r.sub));item.append(body);list.append(item)}if(names.size!==rows.length){const retry=el('button','Tentar carregar novamente','collection-retry');retry.type='button';retry.onclick=()=>{started=false;detail.open=false;setTimeout(()=>{detail.open=true},0)};list.append(retry)}
   })}
   section.append(link);groups.append(section)
  }total.textContent=n+' de '+max+' escolhas possíveis';percent.textContent=fmt(100*n/max);started.textContent=active+' de '+categories.length+' universos iniciados';
 }
 render();window.addEventListener('storage',e=>{if(e.key===null||categories.some(c=>c.key===e.key))render()});window.addEventListener('pageshow',e=>{if(e.persisted)render()});
})();
