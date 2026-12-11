// Descriptive statistics, not an inference about personality or listening habits.
export function summarize(snapshot){
 const decades=new Map(),years=new Set(),categories=[];let total=0,capacity=0;
 for(const {c,rows} of snapshot){
  const count=rows.length;categories.push({id:c.id,name:c.name,count,capacity:c.years.length});total+=count;capacity+=c.years.length;
  for(const year of c.years){const d=Math.floor(year/10)*10;let r=decades.get(d);if(!r){r={year:d,count:0,capacity:0,by:{}};decades.set(d,r)}r.capacity++}
  for(const [year] of rows){const y=Number(year),d=Math.floor(y/10)*10,r=decades.get(d);r.count++;r.by[c.id]=(r.by[c.id]||0)+1;years.add(y)}
 }
 const ordered=[...decades.values()].sort((a,b)=>a.year-b.year),peak=Math.max(0,...ordered.map(d=>d.count));
 const completed=ordered.filter(d=>d.count===d.capacity).map(d=>d.year);
 return {total,capacity,categories,decades:ordered,peak,leaders:peak?ordered.filter(d=>d.count===peak).map(d=>d.year):[],completed,distinctYears:years.size,first:years.size?Math.min(...years):null,last:years.size?Math.max(...years):null};
}
