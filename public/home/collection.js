'use strict';
(async () => {
 const root=document.getElementById('universal-collection');if(!root)return;
 const animeCatalog=window.SALVE_ANIME_CATALOG;const animeData=Object.fromEntries(animeCatalog.years.map(y=>[y,animeCatalog.items.filter(r=>r.year===y).map(r=>[r.storageId,r.title,r.format==='film'?'Filme':'Série de TV'])]));
 const categories=[
  {id:'music',name:'Músicas',href:'/musicas/',key:'salve1:v2',years:Array.from({length:77},(_,i)=>1950+i),valid:(y,id)=>/^[A-Za-z0-9_-]{11}$/.test(id)},
  {id:'games',name:'Games',href:'/games/',key:'salve1:games:v1',years:Array.from({length:55},(_,i)=>1972+i),valid:(y,id)=>/^[QM][1-9]\d{0,14}$/.test(id)},
  {id:'anime',name:'Animes',href:'/animes/',key:'salve1:animes:preview:v1',years:Object.keys(animeData).map(Number),valid:(y,id)=>animeData[y]?.some(r=>r[0]===id)}
 ];
 let movies=null,engine=null;
 try{
  const [m,e]=await Promise.all([import('/filmes/catalog.mjs?v=6'),import('/filmes/engine.mjs')]);
  movies=m.catalog;engine=e;
  const years=Object.keys(movies).map(Number);
  if(!years.length)throw Error('empty movie catalog');
  categories.push({id:'movies',name:'Filmes',href:'/filmes/',key:engine.STORAGE_KEY,years,valid:(year,id)=>movies[year]?.films.some(f=>f.id===id),choicesFrom:value=>value.choices??{},withChoices:(value,choices)=>({...value,choices})});
 }catch{movies=null;engine=null}
 const el=(tag,txt,cls)=>{const e=document.createElement(tag);if(txt!==undefined)e.textContent=txt;if(cls)e.className=cls;return e};
 function picks(c){try{const raw=JSON.parse(localStorage.getItem(c.key)||'{}');if(!raw||Array.isArray(raw)||typeof raw!=='object')return [];if(c.id==='movies')return Object.entries(engine.sanitize(movies,raw).choices).sort((a,b)=>+a[0]-+b[0]);return Object.entries(raw).filter(([y,id])=>/^\d{4}$/.test(y)&&c.years.includes(+y)&&typeof id==='string'&&c.valid(y,id)).sort((a,b)=>+a[0]-+b[0])}catch{return []}}
 const cache=new Map();
 function request(url){if(!cache.has(url)){const p=fetch(url,{signal:AbortSignal.timeout(10000)}).then(r=>{if(!r.ok)throw Error('catalog');return r.json()}).catch(e=>{cache.delete(url);throw e});cache.set(url,p)}return cache.get(url)}
 const total=root.querySelector('#universal-total'),groups=root.querySelector('#universal-groups'),percent=root.querySelector('#overall-percent'),started=root.querySelector('#started-count'),overall=root.querySelector('.overall-meter');
 const categoryFilter=root.querySelector('#collection-category'),decadeFilter=root.querySelector('#collection-decade'),reset=root.querySelector('#collection-reset'),filterStatus=root.querySelector('#collection-filter-status');
  const shareButton=root.querySelector('#collection-share'),exportButton=root.querySelector('#collection-export'),exportStatus=root.querySelector('#collection-export-status');
 const dialog=root.querySelector('#collection-share-dialog'),shareText=root.querySelector('#collection-share-text'),copy=root.querySelector('#collection-copy'),shareStatus=root.querySelector('#collection-share-status');
 const snapshot=()=>categories.map(c=>({c,rows:picks(c)}));
 const posterButton=root.querySelector('#collection-poster'),posterDialog=root.querySelector('#collection-poster-dialog'),posterFormat=root.querySelector('#collection-poster-format'),posterPreview=root.querySelector('#collection-poster-preview'),posterStatus=root.querySelector('#collection-poster-status'),posterSave=root.querySelector('#collection-poster-save');
 const posterType=root.querySelector('#collection-poster-type');
 let posterTicket=0,posterData=null,posterCanvas=null;
 async function renderPoster(){const ticket=++posterTicket;posterCanvas=null;posterSave.disabled=true;posterPreview.replaceChildren();posterStatus.textContent='Preparando cartão…';const format=posterFormat.value;
  try{
  if(posterType.value==='retro'){
    const [{summarize},{makeRetroPoster}]=await Promise.all([import('/home/collection-retro.mjs?v=19'),import('/home/collection-poster.mjs?v=21')]);
    const s=summarize(posterData),canvas=await makeRetroPoster(s,format);if(ticket!==posterTicket||!posterDialog.open)return;
    posterCanvas=canvas;canvas.setAttribute('role','img');canvas.setAttribute('aria-label','Minha retrospectiva: '+s.total+' de '+s.capacity+' escolhas; '+s.distinctYears+' anos distintos; '+s.decades.map(d=>d.year+': '+d.count+' de '+d.capacity).join('; '));posterPreview.append(canvas);posterStatus.textContent='Cartão pronto · '+canvas.width+' × '+canvas.height+' px';posterSave.disabled=false;return;
  }
const selected=posterData;const [{makeCollectionPoster},groups]=await Promise.all([import('/home/collection-poster.mjs?v=21'),Promise.all(selected.map(async({c,rows})=>{const last=rows.slice(-1);let feature=null;if(last.length){try{const names=await resolve(c,last);const [year]=last[0];feature={year,title:names.get(year)?.title||'Título indisponível'}}catch{feature={year:last[0][0],title:'Título indisponível'}}}return {id:c.id,name:c.name,count:rows.length,capacity:c.years.length,feature}}))]);if(ticket!==posterTicket||!posterDialog.open)return;
   const canvas=await makeCollectionPoster(groups,format);if(ticket!==posterTicket||!posterDialog.open)return;posterCanvas=canvas;canvas.setAttribute('role','img');canvas.setAttribute('aria-label','Minha coleção: '+groups.map(g=>g.name+' '+g.count+' de '+g.capacity+(g.feature?', '+g.feature.year+' '+g.feature.title:'')).join('; '));posterPreview.append(canvas);posterStatus.textContent='Cartão pronto · '+canvas.width+' × '+canvas.height+' px';posterSave.disabled=false;
  }catch{if(ticket===posterTicket&&posterDialog.open)posterStatus.textContent='Não foi possível gerar o cartão. Feche e tente novamente.'}
 }
 posterButton.addEventListener('click',()=>{posterData=snapshot();if(!posterData.some(g=>g.rows.length))return;posterType.value='collection';posterDialog.showModal();renderPoster()});
 posterType.addEventListener('change',()=>{if(posterDialog.open)renderPoster()});
 posterFormat.addEventListener('change',()=>{if(posterDialog.open)renderPoster()});
 posterDialog.addEventListener('close',()=>{posterTicket++;posterData=posterCanvas=null;posterPreview.replaceChildren();posterButton.focus()});
 posterSave.addEventListener('click',()=>{const canvas=posterCanvas,ticket=posterTicket,format=posterFormat.value;if(!canvas)return;posterSave.disabled=true;canvas.toBlob(blob=>{if(ticket!==posterTicket||!posterDialog.open)return;if(!blob){posterStatus.textContent='Não foi possível salvar. Tente novamente.';posterSave.disabled=false;return}const url=URL.createObjectURL(blob),a=el('a');a.href=url;a.download='salve1-'+(posterType.value==='retro'?'retrospectiva':'colecao')+'-'+format+'.png';document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),30000);posterStatus.textContent='PNG gerado.';posterSave.disabled=false},'image/png')});
 const importButton=root.querySelector('#collection-import'),importDialog=root.querySelector('#collection-import-dialog'),importFile=root.querySelector('#collection-import-file'),importPreview=root.querySelector('#collection-import-preview'),importList=root.querySelector('#collection-import-list'),importStatus=root.querySelector('#collection-import-status'),importApply=root.querySelector('#collection-import-apply');
 let importTicket=0,importPlan=null,importModule=null;
 function clearImport(){importTicket++;importPlan=null;importPreview.hidden=true;importList.replaceChildren();importApply.disabled=true;importStatus.textContent='';importFile.value=''}
 importButton.addEventListener('click',()=>{clearImport();importDialog.showModal()});
 importDialog.addEventListener('close',()=>{clearImport();importButton.focus()});
 importFile.addEventListener('change',async()=>{
  const ticket=++importTicket;importPlan=null;importApply.disabled=true;importPreview.hidden=true;importList.replaceChildren();const file=importFile.files[0];if(!file)return;
  importStatus.textContent='Conferindo arquivo e catálogos…';
  try{
   if(file.size>262144)throw Error('Arquivo grande demais.');
   const mod=await import('/home/collection-restore.mjs?v=movies-1'),parsed=mod.parseBackup(await file.text(),categories),state=mod.readState(categories,localStorage);
   const titles=new Map();const key=r=>r.c.id+':'+r.year+':'+r.id;
   // Resolve current catalog membership. On catalog failure do not guess or write.
   await Promise.all(categories.map(async c=>{const rows=parsed.rows.filter(r=>r.c.id===c.id);if(!rows.length)return;const names=await resolve(c,rows.map(r=>[r.year,r.id]));for(const r of rows)if(names.has(r.year))titles.set(key(r),names.get(r.year).title)}));
   if(ticket!==importTicket||!importDialog.open)return;
   importPlan=mod.planMerge(parsed,state,r=>titles.has(key(r)));importModule=mod;
   const labels={add:'Adicionar',same:'Já salva',conflict:'Manter escolha atual'};
   for(const [k,v] of Object.entries(importPlan.stats))root.querySelector('#import-'+k).textContent=v;
   for(const r of importPlan.entries){const line=el('div',undefined,'import-row');const body=el('div');body.append(el('small',r.c.name+' · '+r.year),el('strong',titles.get(key(r))));line.append(body,el('span',labels[r.kind],'import-'+r.kind));importList.append(line)}
   importPreview.hidden=false;importApply.disabled=!importPlan.stats.add;importStatus.textContent=importPlan.stats.add?'Revise as novas escolhas. Conflitos e itens não confirmados no catálogo serão ignorados.':'Nenhuma escolha nova confirmada. Nada será alterado.';
  }catch(e){if(ticket===importTicket&&importDialog.open)importStatus.textContent=e.message||'Não foi possível ler o arquivo.'}
 });
 importApply.addEventListener('click',()=>{
  if(!importPlan||!importModule)return;importApply.disabled=true;
  try{const n=importModule.applyMerge(importPlan,localStorage);importPlan=null;render();if(typeof refreshProgress==='function')refreshProgress();importStatus.textContent=n+' escolhas adicionadas. Suas escolhas anteriores foram mantidas.';exportStatus.textContent=n+' escolhas recuperadas.'}
  catch(e){importPlan=null;importStatus.textContent=e.message;render();if(typeof refreshProgress==='function')refreshProgress()}
 });
 const retroButton=root.querySelector('#collection-retro'),retroDialog=root.querySelector('#collection-retro-dialog'),retroStats=root.querySelector('#retro-stats'),retroDecades=root.querySelector('#retro-decades'),retroUniverses=root.querySelector('#retro-universes'),retroStatus=root.querySelector('#retro-status');
 let retroTicket=0,retroFocus=null;
 async function renderRetro(){
  const ticket=++retroTicket;retroStatus.textContent='Preparando retrospectiva…';retroStats.replaceChildren();retroDecades.replaceChildren();retroUniverses.replaceChildren();
  try{const {summarize}=await import('/home/collection-retro.mjs?v=19');if(ticket!==retroTicket||!retroDialog.open)return;const s=summarize(snapshot());
   const decadeLabel=d=>'Anos '+d;const stat=(label,value)=>{const a=el('div',undefined,'retro-stat');a.append(el('small',label),el('strong',value));retroStats.append(a)};
   stat('Escolhas salvas',s.total+' / '+s.capacity);stat('Anos distintos',String(s.distinctYears));stat('Período das obras',s.first===null?'—':s.first===s.last?String(s.first):s.first+'–'+s.last);stat('Mais escolhas',s.leaders.length?s.leaders.map(decadeLabel).join(' · '):'—');
   for(const d of s.decades){const row=el('div',undefined,'retro-row'),head=el('div',undefined,'retro-row-head'),label=el('span',decadeLabel(d.year)),num=el('span',d.count+' / '+d.capacity);head.append(label,num);row.append(head);
    const bar=el('div',undefined,'retro-bar');bar.setAttribute('role','img');bar.setAttribute('aria-label',decadeLabel(d.year)+': '+s.categories.map(c=>c.name+' '+(d.by[c.id]||0)).join(', ')+', '+d.count+' de '+d.capacity+' escolhas disponíveis');
    for(const c of s.categories){const fill=el('i',undefined,c.id);fill.style.width=(100*(d.by[c.id]||0)/d.capacity)+'%';bar.append(fill)}
    const action=el('button','Ver escolhas','retro-action');action.type='button';action.disabled=!d.count;action.addEventListener('click',()=>{retroFocus=categoryFilter;categoryFilter.value='all';decadeFilter.value=String(d.year);render();retroDialog.close()});row.append(bar,action);retroDecades.append(row);
   }
   for(const c of s.categories){const item=el('div',undefined,'retro-universe '+c.id);item.append(el('i'),el('span',c.name),el('strong',c.count+' / '+c.capacity+' · '+fmt(100*c.count/c.capacity)));retroUniverses.append(item)}
   retroStatus.textContent=s.total?(s.completed.length?'Décadas completas: '+s.completed.map(decadeLabel).join(', ')+'.':'Explore os anos ainda não preenchidos.'):'Nenhuma escolha ainda. Comece por um dos universos.';
  }catch{if(ticket===retroTicket&&retroDialog.open)retroStatus.textContent='Não foi possível carregar a retrospectiva. Feche e tente novamente.'}
 }
 retroButton.addEventListener('click',()=>{retroDialog.showModal();renderRetro()});
 retroDialog.addEventListener('close',()=>{retroTicket++;(retroFocus||retroButton).focus();retroFocus=null});
const achievementButton=root.querySelector('#collection-achievements'),achievementDialog=root.querySelector('#achievement-dialog'),achievementFilter=root.querySelector('#achievement-filter'),achievementStatus=root.querySelector('#achievement-status'),achievementTotal=root.querySelector('#achievement-total'),achievementGrid=root.querySelector('#achievement-grid'),achievementRefresh=root.querySelector('#achievement-refresh');
 let achievementTicket=0,achievementData=null,achievementModule=null;
 function showAchievements(){if(!achievementData||!achievementModule)return;achievementModule.renderAchievements(achievementGrid,achievementData,achievementFilter.value);achievementTotal.textContent=achievementData.rows.filter(r=>r.earned).length+' / '+achievementData.rows.length+' trof\u00e9us'}
 async function refreshAchievements(){
  const ticket=++achievementTicket;achievementData=null;achievementGrid.replaceChildren();achievementTotal.textContent='';achievementStatus.textContent='Conferindo suas escolhas e batalhas\u2026';achievementRefresh.disabled=true;
  try{const mod=await import('/home/achievements.mjs?v=1'),result=await mod.collectAchievements(snapshot(),resolve,localStorage);if(ticket!==achievementTicket||!achievementDialog.open)return;achievementModule=mod;achievementData=result;showAchievements();achievementStatus.textContent=result.missing?result.missing+' registros n\u00e3o confirmados; os trof\u00e9us correspondentes podem estar incompletos. Tente atualizar.':'Progresso confirmado no cat\u00e1logo atual.'}
  catch{if(ticket===achievementTicket&&achievementDialog.open)achievementStatus.textContent='N\u00e3o foi poss\u00edvel conferir os trof\u00e9us. Tente novamente.'}
  finally{if(ticket===achievementTicket)achievementRefresh.disabled=false}
 }
 achievementButton.addEventListener('click',()=>{achievementFilter.value='all';achievementDialog.showModal();refreshAchievements()});
 achievementFilter.addEventListener('change',showAchievements);achievementRefresh.addEventListener('click',refreshAchievements);
 achievementDialog.addEventListener('close',()=>{achievementTicket++;achievementData=null;achievementGrid.replaceChildren();achievementButton.focus()});
 window.addEventListener('storage',e=>{if(achievementDialog.open&&(e.key===null||categories.some(c=>c.key===e.key||'salve1:battle:v1:'+c.id===e.key)))refreshAchievements()});
 let shareGeneration=0;
 exportButton.addEventListener('click',()=>{
  const selected=snapshot();if(!selected.some(x=>x.rows.length))return;
  const data={format:'salve1.collection',version:1,exportedAt:new Date().toISOString(),categories:Object.fromEntries(selected.map(({c,rows})=>[c.id,{storageKey:c.key,choices:Object.fromEntries(rows)}]))};
  const url=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)+'\n'],{type:'application/json'}));const a=el('a');a.href=url;a.download='salve1-colecao-'+data.exportedAt.slice(0,10)+'.json';document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),30000);exportStatus.textContent='Exportação gerada. Guarde o arquivo para recuperar sua coleção.';
 });
 shareButton.addEventListener('click',async()=>{
  const selected=snapshot().filter(x=>x.rows.length);if(!selected.length)return;const ticket=++shareGeneration;
  shareText.value='';shareStatus.textContent='Carregando títulos…';copy.disabled=true;dialog.showModal();
  const sections=await Promise.all(selected.map(async({c,rows})=>{let names=new Map();try{names=await resolve(c,rows)}catch{}return c.name+' ('+rows.length+'/'+c.years.length+')\n'+rows.map(([y,id])=>{const r=names.get(y);return y+' — '+(r?.title||'Título indisponível')+(r?.sub?' · '+r.sub:'')}).join('\n')}));
  if(ticket!==shareGeneration||!dialog.open)return;
  shareText.value='Minha coleção no Salve 1\n'+selected.reduce((sum,x)=>sum+x.rows.length,0)+' escolhas salvas\n\n'+sections.join('\n\n')+'\n\nhttps://salve1.faysk.dev/';shareStatus.textContent='Confira o texto antes de compartilhar.';copy.disabled=false;
 });
 dialog.addEventListener('close',()=>{shareGeneration++;shareButton.focus()});
 copy.addEventListener('click',async()=>{if(!shareText.value)return;try{await navigator.clipboard.writeText(shareText.value);shareStatus.textContent='Texto copiado.'}catch{shareText.focus();shareText.select();shareStatus.textContent='Seleção pronta. Use Ctrl+C ou a opção Copiar do dispositivo.'}});
 const fmt=n=>n.toLocaleString('pt-BR',{maximumFractionDigits:1})+'%';
 const max=categories.reduce((s,c)=>s+c.years.length,0);
 let generation=0;
 function safeCommons(url,hosts){try{const u=new URL(url);return u.protocol==='https:'&&hosts.includes(u.hostname)?u.href:null}catch{return null}}
 function renderItem(c,y,r){const item=el('div',undefined,'collection-item');const media=el('div',undefined,'collection-thumb');const img=el('img');img.src='/home/'+c.id+'-art.webp';img.alt='';img.loading='lazy';img.decoding='async';img.width=64;img.height=48;img.dataset.kind='category';media.append(img);
  const body=el('div',undefined,'collection-item-body');body.append(el('span',y,'collection-year'),el('strong',r?.title||'Título indisponível'));if(r?.sub)body.append(el('small',r.sub));
  if(c.id==='games'&&r?.cover){const cover=r.cover;const url=safeCommons(cover.url,['upload.wikimedia.org','thumb.wikimedia.org']),source=safeCommons(cover.source_page,['commons.wikimedia.org']);if(url&&source&&cover.credit&&cover.license){const real=el('img');real.alt='';real.loading='eager';real.decoding='async';real.referrerPolicy='no-referrer';real.width=64;real.height=48;real.dataset.kind='reviewed';const credit=el('a',cover.kind==='logo'?'Créditos do logotipo':'Créditos da imagem','collection-credit');credit.href=source;credit.target='_blank';credit.rel='noopener noreferrer';credit.title=cover.credit+' · '+cover.license;real.addEventListener('load',()=>{img.replaceWith(real);body.append(credit)},{once:true});real.addEventListener('error',()=>real.remove(),{once:true});real.src=url}}
  item.append(media,body);return item;
 }
 async function resolve(c,rows){const names=new Map();
  if(c.id==='movies'){for(const [y,id] of rows){const film=movies[y]?.films.find(f=>f.id===id);if(film)names.set(y,{title:film.title,sub:film.original})}return names}
  if(c.id==='anime'){for(const [y,id] of rows){const r=animeData[y].find(x=>x[0]===id);if(r)names.set(y,{title:r[1],sub:r[2]})}return names}
  if(c.id==='music'){const [base,pool,overrides]=await Promise.all([request('/catalog.json'),request('/pool.json'),request('/media-overrides.json').catch(()=>({}))]);for(const [y,id] of rows){const r=[...(base[y]||[]),...(pool[y]||[])].find(x=>x[2]===id);if(r){const o=overrides[y]?.[id]||{};names.set(y,{title:o.title||r[0],sub:o.artist||r[1]})}}}
  else{const index=await request('/games/catalog-index.json');if(!/^v[0-9]+(?:-[a-z0-9]+)*$/.test(index.version))throw Error('index');for(let i=0;i<rows.length;i+=6)await Promise.all(rows.slice(i,i+6).map(async([y,id])=>{try{const data=await request('/games/catalog/'+index.version+'/'+y+'.json');const r=data.find(x=>x.id===id);if(r)names.set(y,{title:r.title,cover:r.cover})}catch{}}))}
  return names
 }
 function render(){const g=++generation;groups.replaceChildren();let n=0,active=0,shown=0;const category=categoryFilter.value,decade=decadeFilter.value,filtered=category!=='all'||decade!=='all';
  for(const c of categories){const all=picks(c);n+=all.length;if(all.length)active++;overall.querySelector('.'+c.id).style.width=(100*all.length/max)+'%';
   if(category!=='all'&&category!==c.id)continue;const rows=all.filter(([y])=>decade==='all'||Math.floor(+y/10)*10===+decade);shown+=rows.length;
   const section=el('section',undefined,'collection-group '+c.id),heading=el('h3',c.name),count=el('span',all.length+' / '+c.years.length+' · '+fmt(100*all.length/c.years.length),'collection-count');heading.append(count);section.append(heading);
   const bar=el('div',undefined,'collection-meter'),fill=el('i');fill.style.width=100*all.length/c.years.length+'%';bar.setAttribute('role','progressbar');bar.setAttribute('aria-label',c.name);bar.setAttribute('aria-valuemin','0');bar.setAttribute('aria-valuemax',String(c.years.length));bar.setAttribute('aria-valuenow',String(all.length));bar.append(fill);section.append(bar);
   const link=el('a',all.length?'Continuar escolhas ↗':'Começar ↗','collection-link');link.href=c.href;
   if(rows.length){const detail=el('details',undefined,'collection-details'),summary=el('summary','Ver '+rows.length+' '+(rows.length===1?'escolha':'escolhas')),list=el('div',undefined,'collection-list');detail.append(summary,list);section.append(detail);let loading=false,loaded=false;
    const load=async()=>{if(!detail.open||loading||loaded)return;loading=true;list.textContent='Carregando títulos…';let names=new Map();try{names=await resolve(c,rows)}catch{}if(g!==generation)return;list.replaceChildren();for(const [y] of rows)list.append(renderItem(c,y,names.get(y)));loading=false;loaded=true;if(names.size!==rows.length){const retry=el('button','Tentar carregar novamente','collection-retry');retry.type='button';retry.onclick=()=>{loaded=false;load()};list.append(retry)}};
    detail.addEventListener('toggle',load);if(filtered){detail.open=true;load()}
   }else if(filtered)section.append(el('p','Nenhuma escolha neste filtro.','collection-empty'));
   section.append(link);groups.append(section)
  }total.textContent=n+' de '+max+' escolhas possíveis';percent.textContent=fmt(100*n/max);started.textContent=active+' de '+categories.length+' universos iniciados';filterStatus.textContent=filtered?shown+' '+(shown===1?'escolha encontrada':'escolhas encontradas'):'';reset.hidden=!filtered;posterButton.disabled=shareButton.disabled=exportButton.disabled=!n;
  const anime=picks(categories.find(c=>c.id==='anime')).length;document.getElementById('anime-progress').textContent=anime?anime+' de '+categories[2].years.length+' anos salvos':categories[2].years.length+' anos na prévia';const meter=document.getElementById('anime-meter');meter.hidden=!anime;meter.firstElementChild.style.width=(100*anime/categories[2].years.length)+'%';
 }
 categoryFilter.addEventListener('change',render);decadeFilter.addEventListener('change',render);reset.addEventListener('click',()=>{categoryFilter.value='all';decadeFilter.value='all';render();categoryFilter.focus()});
 render();window.addEventListener('storage',e=>{if(e.key===null||categories.some(c=>c.key===e.key))render()});window.addEventListener('pageshow',e=>{if(e.persisted)render()});
})();
