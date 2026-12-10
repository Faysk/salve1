// Isolated prototype; not wired into the production site.
// Input: approved candidates with id, year, score [0,100], anchor.
// Caller persists nextSeenIds per year and retains savedId independently.
export function animeRound(candidates, year, savedId=null, seenIds=[], random=Math.random){
  const pool=candidates.filter(x=>x.year===year&&x.approved===true);
  if(new Set(pool.map(x=>x.id)).size!==pool.length)throw Error("Duplicate anime identity");
  if(pool.some(x=>typeof x.id!=="string"||!Number.isFinite(x.score)||x.score<0||x.score>100))throw Error("Invalid candidate");
  const order=(a,b)=>b.score-a.score||(a.id<b.id?-1:a.id>b.id?1:0);
  const fixed=pool.filter(x=>x.anchor===true).sort(order).slice(0,4);
  const selected=[...fixed];
  const saved=pool.find(x=>x.id===savedId);
  if(saved&&!selected.some(x=>x.id===saved.id))selected.push(saved);
  const seen=new Set(seenIds);
  const fresh=()=>pool.filter(x=>!selected.some(y=>y.id===x.id)&&!seen.has(x.id));
  const remaining=()=>pool.filter(x=>!selected.some(y=>y.id===x.id));
  while(selected.length<Math.min(10,pool.length)){
    let options=fresh();
    if(!options.length){seen.clear();options=remaining();}
    if(!options.length)break;
    options.sort(order);
    let point=random()*options.reduce((s,x)=>s+Math.max(1,x.score),0);
    let choice=options[options.length-1];
    for(const x of options){point-=Math.max(1,x.score);if(point<0){choice=x;break;}}
    selected.push(choice);seen.add(choice.id);
  }
  return {items:selected,nextSeenIds:[...seen].filter(id=>pool.some(x=>x.id===id)),savedUnavailable:Boolean(savedId&&!saved)};
}
