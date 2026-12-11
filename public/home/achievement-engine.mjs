import {replay} from '../battle/engine.mjs';
export function achievements(groups){
 const rows=[];
 const add=(id,group,title,description,value,target,tier)=>rows.push({id,group,title,description,value:Math.min(value,target),target,tier,earned:value>=target});
 const total=groups.reduce((n,g)=>n+g.years.length,0);
 for(const t of [1,10,25,50,100])add('total-'+t,'all',t===1?'Primeiro passo':t===100?'Centen\u00e1rio':'Colecionador '+t,'Escolhas confirmadas',total,t,t===100?'gold':t>=25?'silver':'bronze');
 add('universes','all','Multiverso','Universos iniciados',groups.filter(g=>g.years.length).length,groups.length,'gold');
 for(const g of groups){
  const years=new Set(g.years),capacity=g.capacity.length;
  add(g.id+'-first',g.id,'Primeira escolha','Escolha confirmada',years.size,1,'bronze');
  add(g.id+'-half',g.id,'Meio caminho','Metade dos anos dispon\u00edveis',years.size,Math.ceil(capacity/2),'silver');
  add(g.id+'-all',g.id,'Cole\u00e7\u00e3o completa','Todos os anos do cat\u00e1logo atual',years.size,capacity,'gold');
  if(g.id!=='movies')add(g.id+'-battle',g.id,'Grande campe\u00e3o','Batalha salva conclu\u00edda',g.champion?1:0,1,'gold');
  for(const d of [...new Set(g.capacity.map(y=>Math.floor(y/10)*10))]){
   const available=g.capacity.filter(y=>y>=d&&y<d+10);
   if(available.length===10)add(g.id+'-'+d,g.id,'D\u00e9cada de '+d,'Dez anos consecutivos',available.filter(y=>years.has(y)).length,10,'silver');
  }
 }
 return rows;
}
export function completedBattle(raw,category){
 try{const s=typeof raw==='string'?JSON.parse(raw):raw;const r=replay(s);
 if(!r.winner||s.seed.some(x=>!category.years.includes(x.year)||!category.valid(x.year,x.id)))return null;
 return {seed:s.seed,winner:r.winner};
 }catch{return null}
}