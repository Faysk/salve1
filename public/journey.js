'use strict';
function summarizeJourney(m){
 const rows=years.flatMap(y=>{const r=data[y]?.find(t=>t[2]===m[y]);return r?[[y,r]]:[]}),credits=new Map();
 for(const [y,r] of rows){const key=yearName(r[1]);const entry=credits.get(key)||{name:r[1],count:0};entry.count++;credits.set(key,entry)}
 const decades=Array.from({length:8},(_,i)=>{const start=1950+i*10,ys=years.filter(y=>y>=start&&y<start+10);return {start,total:ys.length,count:rows.filter(([y])=>ys.includes(y)).length}});
 const max=Math.max(0,...[...credits.values()].map(v=>v.count));
 return {count:rows.length,distinct:credits.size,complete:decades.filter(d=>d.count===d.total).length,first:rows[0]?.[0],last:rows.at(-1)?.[0],max,repeat:[...credits.values()].filter(v=>v.count===max&&max>1).map(v=>v.name),decades};
}
function renderJourney(){
 const s=summarizeJourney(selected),finished=s.count===years.length,box=$('journeySummary');box.classList.toggle('journey-finished',finished);
 $('journeyKicker').textContent=finished?'JORNADA CONCLUÍDA':'SUA VIAGEM MUSICAL';
 $('journeyTitle').textContent=finished?'77 anos. 77 músicas. A sua história.':s.count?'Sua trilha está ganhando forma':'Uma história em construção';
 $('journeySubtitle').textContent=finished?'Você escolheu uma música de cada ano, de 1950 a 2026. Volte quando quiser para mudar sua seleção.':s.count+' de 77 músicas salvas · '+(77-s.count)+' anos para explorar.';
 $('journeyPercent').textContent=Math.round(100*s.count/77)+'%';box.style.setProperty('--journey-progress',100*s.count/77+'%');
 $('journeyArtists').textContent=String(s.distinct);$('journeyCompleteDecades').textContent=s.complete+'/8';
 $('journeyRange').textContent=s.count?s.first===s.last?String(s.first):s.first+'–'+s.last:'—';
 $('journeyRepeat').textContent=s.max>1?'Créditos mais recorrentes: '+s.repeat.join(', ')+' · '+s.max+' escolhas cada.':s.count?'Nenhum crédito artístico repetido nesta seleção.':'Escolha sua primeira música para descobrir suas estatísticas.';
 const list=$('journeyDecades');list.replaceChildren();for(const d of s.decades){const item=el('div','','journey-decade');const fill=el('i');fill.style.width=100*d.count/d.total+'%';const bar=el('span','','journey-meter');bar.append(fill);item.append(el('strong',String(d.start)),bar,el('small',d.count+'/'+d.total));list.append(item)}
 $('journeyShare').hidden=!finished;
}
$('journeyShare').onclick=()=>openMix(selected);
