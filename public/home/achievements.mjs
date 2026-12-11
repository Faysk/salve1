import {achievements,completedBattle} from './achievement-engine.mjs';
export async function collectAchievements(snapshot,resolve,storage){
 let missing=0;
 const groups=await Promise.all(snapshot.map(async({c,rows})=>{
  let battle=null;
  try{battle=completedBattle(storage.getItem('salve1:battle:v1:'+c.id),c)}catch{}
  const confirmed=async entries=>{
   if(!entries.length)return new Map();
   try{const names=await resolve(c,entries);missing+=entries.length-names.size;return names}catch{missing+=entries.length;return new Map()}
  };
  const names=await confirmed(rows);
  const battleNames=battle?await confirmed(battle.seed.map(r=>[String(r.year),r.id])):new Map();
  return {id:c.id,name:c.name,capacity:c.years,years:rows.filter(([y])=>names.has(y)).map(([y])=>Number(y)),champion:!!battle&&battleNames.size===battle.seed.length};
 }));
 return {groups,rows:achievements(groups),missing};
}
const el=(tag,text,cls)=>{const e=document.createElement(tag);if(text!==undefined)e.textContent=text;if(cls)e.className=cls;return e};
const symbols={bronze:'\u2726',silver:'\u2727',gold:'\u2605'};
export function renderAchievements(container,data,filter){
 container.replaceChildren();
 const rows=data.rows.filter(r=>filter==='all'||r.group===filter);
 for(const r of rows){
  const card=el('article',undefined,'achievement-card '+r.tier+(r.earned?' earned':' locked'));card.dataset.achievement=r.id;card.dataset.earned=String(r.earned);
  const icon=el('span',symbols[r.tier],'achievement-icon');icon.setAttribute('aria-hidden','true');
  const body=el('div',undefined,'achievement-body');
  body.append(el('strong',r.title),el('small',(r.group==='all'?'Geral':data.groups.find(g=>g.id===r.group)?.name)+' \u00b7 '+r.description),el('span',r.earned?'Desbloqueado':r.value+' / '+r.target+' \u00b7 Bloqueado','achievement-state'));
  const progress=el('progress');progress.max=r.target;progress.value=r.value;progress.setAttribute('aria-label',r.title+' - '+r.description);
  body.append(progress);card.append(icon,body);container.append(card);
 }
}