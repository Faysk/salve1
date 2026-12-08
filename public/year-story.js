'use strict';
let milestones={};
const yearName=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/&/g,' e ').replace(/[^a-z0-9 ]/g,' ').replace(/\s+/g,' ').trim();
function showYearStory(y){
 const box=$('annualStory');if(!box||!data[y]?.length)return;
 const rows=coreCatalog[y],names=new Map(rows.map(r=>[yearName(r[1]),r[1]])),before=new Set(years.filter(n=>n<y).flatMap(n=>(coreCatalog[n]||[]).map(r=>yearName(r[1]))));
 const returning=[...names].filter(([key])=>before.has(key)).map(([,name])=>name);
 $('annualTitle').textContent='Retrato de '+y;
 $('annualFirst').textContent=rows[0][0]+' — '+rows[0][1];
 $('annualCredits').textContent=String(names.size);
 $('annualReturning').textContent=String(returning.length);
 $('annualNote').textContent=y===1950?'Primeira rodada do catálogo. A contagem começa aqui.':returning.length?'Créditos que também aparecem em rodadas anteriores: '+returning.join(', ')+'.':'Nenhum crédito idêntico aos de rodadas anteriores.';
 const list=$('annualTop');list.replaceChildren();
 for(const r of rows.slice(0,3)){const li=el('li');li.append(el('strong',r[0]),document.createTextNode(' — '+r[1]));list.append(li)}
 const event=milestones[y];$('annualMilestone').hidden=!event;
 if(event){$('milestoneTitle').textContent=event[0];$('milestoneText').textContent=event[1];const a=$('milestoneSource');a.textContent=event[2]+' ↗';a.href=event[3]}
 $('yearDetailsLabel').textContent='Sobre '+y+' e as fontes';renderMilestoneTimeline(y);
}
async function loadMilestones(){try{const r=await fetch('/milestones.json');if(!r.ok)throw Error();milestones=await r.json();if(Object.keys(data).length)showYearStory(years[index])}catch{}}
loadMilestones();
function renderMilestoneTimeline(y){const list=$('milestoneTimeline');list.replaceChildren();const all=Object.entries(milestones).sort((a,b)=>Number(a[0])-Number(b[0])),filter=$('milestoneFilter').value,decade=filter==='current'?Math.floor(y/10)*10:Number(filter),entries=all.filter(([year])=>filter==='all'||Math.floor(Number(year)/10)*10===decade);$('milestoneCount').textContent='· '+all.length+' anos';for(const [year,event] of entries){const b=button(year+' · '+event[0],()=>{move(years.indexOf(Number(year)));$('yearDetailsLabel').focus({preventScroll:true})},'milestone-jump');if(Number(year)===y)b.setAttribute('aria-current','date');list.append(b)}}
$('milestoneFilter').onchange=()=>renderMilestoneTimeline(years[index]);