// Restore only unoccupied years; no replacement, deletion, or remote vote.
const object=v=>v!==null&&typeof v==='object'&&!Array.isArray(v);
const own=(o,k)=>Object.prototype.hasOwnProperty.call(o,k);
export function parseBackup(text,categories){
 if(typeof text!=='string'||text.length>262144)throw Error('Arquivo grande demais.');
 let data;try{data=JSON.parse(text)}catch{throw Error('JSON inválido.')}
 if(!object(data)||data.format!=='salve1.collection'||data.version!==1||!object(data.categories))throw Error('Formato de backup incompatível.');
 const known=new Map(categories.map(c=>[c.id,c]));
 const rows=[];let invalid=0;
 for(const [id,entry] of Object.entries(data.categories)){
  const c=known.get(id);
  if(!c||!object(entry)||entry.storageKey!==c.key||!object(entry.choices))throw Error('Categoria desconhecida ou incompatível no backup.');
  for(const [y,value] of Object.entries(entry.choices)){
   if(!/^\d{4}$/.test(y)||!c.years.includes(+y)||typeof value!=='string'||!c.valid(y,value)){invalid++;continue}
   rows.push({c,year:y,id:value})
  }
 }
 return {rows,invalid};
}
export function readState(categories,storage){
 return categories.map(c=>{const raw=storage.getItem(c.key);let value;try{value=JSON.parse(raw??'{}')}catch{throw Error('Coleção local inválida. Nenhuma escolha foi alterada.')}if(!object(value))throw Error('Coleção local incompatível. Nenhuma escolha foi alterada.');const choices=c.choicesFrom?c.choicesFrom(value):value;if(!object(choices))throw Error('Escolhas locais inválidas.');return {c,raw,value,choices}})
}
export function planMerge(parsed,state,confirmed){
 const stats={add:0,same:0,conflict:0,invalid:parsed.invalid};const entries=[];const changes=new Map();
 for(const r of parsed.rows){
  const found=state.find(s=>s.c.id===r.c.id);
  if(!confirmed(r)){stats.invalid++;continue}
  let kind;
  if(own(found.choices,r.year))kind=found.choices[r.year]===r.id?'same':'conflict';
  else{kind='add';if(!changes.has(r.c.key))changes.set(r.c.key,{...found,next:{...found.choices}});changes.get(r.c.key).next[r.year]=r.id}
  stats[kind]++;entries.push({...r,kind});
 }
 return {stats,entries,changes:[...changes.values()],state};
}
export function applyMerge(plan,storage){
 if(plan.state.some(s=>storage.getItem(s.c.key)!==s.raw))throw Error('As escolhas mudaram em outra aba. Reabra o arquivo para revisar novamente.');
 const written=[];
 try{
  for(const s of plan.changes){
   if(storage.getItem(s.c.key)!==s.raw)throw Error('Coleção alterada durante a recuperação.');
   const next=JSON.stringify(s.c.withChoices?s.c.withChoices(s.value,s.next):s.next);storage.setItem(s.c.key,next);written.push({s,next})
  }
 }catch(e){
  let restored=true;for(const {s,next} of written.reverse()){try{if(storage.getItem(s.c.key)!==next){restored=false;continue}if(s.raw===null)storage.removeItem(s.c.key);else storage.setItem(s.c.key,s.raw)}catch{restored=false}}
  throw Error(restored?'Não foi possível salvar. As alterações desta tentativa foram revertidas.':'Falha ao salvar. A reversão não pôde ser confirmada; confira sua coleção.');
 }
 return plan.stats.add;
}
