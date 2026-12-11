export const STORAGE_KEY='salve1:movies:v1';
export function sanitize(catalog,raw){
 const out={choices:{},offsets:{}};
 if(!raw||typeof raw!=='object'||Array.isArray(raw))return out;
 for(const [year,entry] of Object.entries(catalog)){
  const choice=raw.choices?.[year], offset=raw.offsets?.[year];
  if(entry.films.some(f=>f.id===choice))out.choices[year]=choice;
  if(Number.isSafeInteger(offset)&&offset>=0)out.offsets[year]=offset%Math.max(1,entry.films.filter(f=>!f.fixed).length);
 }
 return out;
}
export function round(catalog,year,state){
 const films=catalog[year]?.films||[], fixed=films.filter(f=>f.fixed).slice(0,4), pool=films.filter(f=>!f.fixed);
 const count=Math.min(10-fixed.length,pool.length),offset=(state.offsets[year]||0)%Math.max(1,pool.length);
 const rotating=Array.from({length:count},(_,i)=>pool[(offset+i)%pool.length]);
 const saved=pool.find(f=>f.id===state.choices[year]);
 if(saved&&rotating.length&&!rotating.some(f=>f.id===saved.id))rotating[rotating.length-1]=saved;
 return [...fixed,...rotating];
}
export function rotate(catalog,year,state){
 const n=catalog[year]?.films.filter(f=>!f.fixed).length||0;
 if(n)state.offsets[year]=((state.offsets[year]||0)+1)%n;
}
export function select(catalog,year,id,state){
 if(!catalog[year]?.films.some(f=>f.id===id))return false;
 state.choices[year]=id;return true;
}
export function summary(catalog,state){
 return Object.keys(catalog).sort().flatMap(year=>{
  const film=catalog[year].films.find(f=>f.id===state.choices[year]);
  return film?[{year,film}]:[];
 });
}
