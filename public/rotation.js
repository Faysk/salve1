'use strict';
let coreCatalog={},roundYear=null,roundRows=[],roundBags=new Map(),poolEvidence={},poolMediaStatus={};
async function loadPool(base){
 try{
 const [r,m,s]=await Promise.all([fetch('/pool.json'),fetch('/media-overrides.json'),fetch('/pool-media-status.json')]);
 if(!r.ok||!m.ok||!s.ok)throw Error();const pool=await r.json(),overrides=await m.json(),status=await s.json();
 const apply=(y,row)=>{const p=overrides[y]?.[row[2]];if(!p)return row;return [p.title??row[0],p.artist??row[1],row[2],row[3]??null,{...(row[4]||{}),...(Object.hasOwn(p,'video')?{video:p.video}:{}),note:p.note,sourceTitle:row[0],sourceArtist:row[1]}]};
 for(const y of Object.keys(base)){if(!Array.isArray(pool[y])||!status[y]||pool[y].some(row=>!['title_match','review','unconfirmed','no_recording'].includes(status[y][row[2]])))throw Error()}poolMediaStatus=status;
 coreCatalog=Object.fromEntries(Object.entries(base).map(([y,rows])=>[y,rows.map(row=>apply(y,row))]));loadPoolEvidence();
 return Object.fromEntries(Object.entries(coreCatalog).map(([y,rows])=>[y,[...rows,...pool[y].map(row=>apply(y,row))]]))
 }catch{throw Error("pool or media unavailable")}
}
async function loadPoolEvidence(){try{const r=await fetch('/pool-evidence.json');if(!r.ok)throw Error();poolEvidence=await r.json();if(Object.keys(data).length)renderPoolControls(years[index])}catch{}}
function eligibleRotation(y,r){const status=poolMediaStatus[y]?.[r[2]];return r[4]?.video!==null&&!['review','unconfirmed','no_recording'].includes(status)}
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
 function take(tier,preferEvidence=false){const candidates=extra.filter((r,i)=>(i<15?0:1)===tier&&!chosen.has(r[2])&&eligibleRotation(y,r));if(!candidates.length)return false;
 const valid=new Set(candidates.map(r=>r[2]));let bag=bags[tier].filter(id=>valid.has(id));if(!bag.length)bag=shuffled(candidates).map(r=>r[2]);
 let idx=preferEvidence?bag.findIndex(id=>!previous.has(id)&&poolMediaStatus[y]?.[id]==='title_match'&&Object.hasOwn(poolEvidence[y]?.matches||{},id)):-1;if(idx<0)idx=bag.findIndex(id=>!previous.has(id));const id=bag.splice(idx<0?0:idx,1)[0];bags[tier]=bag;const r=candidates.find(t=>t[2]===id);out.push(r);chosen.add(id);return true}
 while(out.length<10){const tier=out.length<7?0:1;if(!take(tier,out.length===7)&&!take(1-tier,out.length===7))break}
 roundYear=y;roundRows=out;
 return out
}
function refreshRound(){const y=years[index];sampleRound(y,true);setRoundTab('play');render();$('shuffleTracks').focus({preventScroll:true})}
function renderPoolControls(y){const n=data[y]?.length||0;$('shuffleTracks').disabled=n<=10;$('shuffleTracks').textContent=n>10?'↻ Outras':'10 músicas';$('shuffleTracks').title=n+' músicas no acervo deste ano';$('poolCount').textContent=n+' músicas no acervo · 5 fixas + até 5 rotativas';if(n<=10)$('poolCount').textContent=n+' músicas no acervo · lista completa';const m=Object.values(poolMediaStatus[y]||{}),extra=n-(coreCatalog[y]?.length||0);$('poolMediaSummary').textContent=extra?m.length+' de '+extra+' faixas adicionais com status de auditoria: '+m.filter(s=>s==='title_match').length+' títulos compatíveis, '+m.filter(s=>s==='no_recording').length+' sem gravação e '+m.filter(s=>s==='review'||s==='unconfirmed').length+' em revisão. Metadados não comprovam reprodução.':'';const e=poolEvidence[y];$('poolEvidenceSummary').textContent=e?.status==='ok'?Object.keys(e.matches).length+' de '+e.compared+' faixas adicionais aparecem também na lista Playback.fm. A origem dos dados pode ser compartilhada.':y===2026?'Lista de 2026 preservada no recorte oficial.':'Comparação adicional do acervo ainda não confirmada para este ano.';renderPoolList(y)}
function renderPoolList(y){const list=$('poolList');list.replaceChildren();if(!$('poolPanel').open)return;const query=$('poolSearch').value.trim().toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'');const rows=(data[y]||[]).filter(r=>[r[0],r[1],r[4]?.sourceTitle||'',r[4]?.sourceArtist||''].join(' ').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').includes(query));$('poolMatches').textContent=rows.length+' música(s)';for(const [title,artist,id] of rows){const row=el('div','','pool-row'),name=el('div');name.append(el('strong',title),el('small',artist));const media=data[y].find(r=>r[2]===id)?.[4];if(media?.video===null)name.append(el('small','Gravação não localizada · busca externa','pool-media-note'));else if(poolMediaStatus[y]?.[id]==='review'||poolMediaStatus[y]?.[id]==='unconfirmed')name.append(el('small','Metadados em revisão · fora do sorteio automático','pool-media-note'));else if(poolMediaStatus[y]?.[id]==='title_match')name.append(el('small','Título compatível nos metadados','pool-media-note'));if(media?.note){const details=el('details','','pool-recording-note');details.append(el('summary','Nota da gravação'),el('p',media.note));name.append(details)}if(Object.hasOwn(poolEvidence[y]?.matches||{},id)){const ref=link('Correspondência Playback.fm ↗','https://playback.fm/charts/brasil/'+y);ref.className='pool-evidence-link';name.append(ref)}const b=button('Ver no jogo',()=>{sampleRound(y,true,id);setRoundTab('play');render();$('year').focus({preventScroll:true})});b.setAttribute('aria-label','Ver no jogo: '+title+' — '+artist);row.append(name,b);list.append(row)}}
document.getElementById('shuffleTracks').onclick=refreshRound;document.getElementById('poolPanel').addEventListener('toggle',()=>renderPoolList(years[index]));document.getElementById('poolSearch').oninput=()=>renderPoolList(years[index]);