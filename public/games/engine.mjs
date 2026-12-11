export const YEARS=Object.freeze(Array.from({length:55},(_,i)=>1972+i));
export const KEY='salve1:games:v1';
export const YEAR_KEY='salve1:games:year';
export const isId=s=>typeof s==='string'&&/^[QM][1-9]\d{0,14}$/.test(s);
export function safeUrl(s){if(typeof s!=='string')return null;try{const u=new URL(s);return u.protocol==='https:'&&!u.username&&!u.password?u.href:null}catch{return null}}
export function validateYear(y,rows){if(!YEARS.includes(y)||!Array.isArray(rows)||rows.length>10000)throw Error('catalog');const ids=new Set();let fixed=0;for(const r of rows){if(!r||!isId(r.id)||ids.has(r.id)||typeof r.title!=='string'||!r.title.trim()||r.title.length>300||!['fixed','rotation'].includes(r.tier)||r.reference!==null&&!safeUrl(r.reference)||r.cover!==null&&((!safeUrl(r.cover?.url)&&!(r.cover?.kind==='platform'&&/^\/games\/plataformas\/Q[0-9]+\.webp$/.test(r.cover.url)))||!Number.isInteger(r.cover.width)||!Number.isInteger(r.cover.height)||r.cover.width<=0||r.cover.height<=0))throw Error('catalog');if(r.cover?.credit&&(typeof r.cover.credit!=="string"||typeof r.cover.license!=="string"||!safeUrl(r.cover.source_page)||!safeUrl(r.cover.license_url)))throw Error("credit");ids.add(r.id);if(r.tier==='fixed')fixed++}if(fixed>5)throw Error('fixed');return rows}
export function sampleRound(rows,saved,previous=[],random=Math.random){const fixed=rows.filter(r=>r.tier==='fixed').slice(0,5),out=[...fixed],seen=new Set(out.map(r=>r.id));const savedRow=rows.find(r=>r.id===saved);if(savedRow&&!seen.has(saved)){out.push(savedRow);seen.add(saved)}const old=new Set(previous.map(r=>r.id));const shuffle=a=>{a=[...a];for(let i=a.length-1;i>0;i--){const j=Math.floor(random()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a};const rest=rows.filter(r=>!seen.has(r.id));for(const r of [...shuffle(rest.filter(r=>!old.has(r.id))),...shuffle(rest.filter(r=>old.has(r.id)))]){if(out.length>=10)break;out.push(r)}return out}
export function cleanSelection(value){const out={};if(value&&typeof value==='object'&&!Array.isArray(value))for(const y of YEARS)if(isId(value[y]))out[y]=value[y];return out}
export function parseBackup(value){if(value?.format!=='salve1-games-selection'||value.version!==1||value.category!=='games'||!value.selection||typeof value.selection!=='object'||Array.isArray(value.selection))throw Error('backup');const selection=cleanSelection(value.selection);if(Object.keys(selection).length!==Object.keys(value.selection).length)throw Error('backup');return selection}
export function shareFragment(selection){return '#mix='+encodeURIComponent(YEARS.filter(y=>selection[y]).map(y=>y+':'+selection[y]).join(','))}
export function readFragment(hash){if(!hash.startsWith('#mix='))return null;if(hash.length>4000)throw Error('link');const result={};for(const part of decodeURIComponent(hash.slice(5)).split(',')){const [y,id,...extra]=part.split(':');if(extra.length||!YEARS.includes(Number(y))||String(Number(y))!==y||!isId(id)||result[y])throw Error('link');result[y]=id}return result}

// Fair rotation: every eligible candidate is visited before a new cycle.
// Stored IDs are untrusted; reconstruct only from the current catalog.
export const ROTATION_KEY='salve1:games:rotation:v1';
export function nextRotation(rows,saved,state={},random=Math.random){
 const fixed=rows.filter(r=>r.tier==='fixed').slice(0,5),out=[...fixed],lookup=new Map(rows.map(r=>[r.id,r]));
 const keep=lookup.get(saved);if(keep&&!out.some(r=>r.id===saved))out.push(keep);
 const eligible=rows.filter(r=>r.tier==='rotation'&&r.id!==saved).map(r=>r.id),allowed=new Set(eligible);
 const prior=new Set(Array.isArray(state?.previous)?state.previous.filter(q=>lookup.has(q)):[]);
 const normalize=arr=>Array.isArray(arr)?[...new Set(arr.filter(q=>allowed.has(q)))]:[];
 let pending=normalize(state?.pending),known=normalize(state?.known);
 const shuffle=arr=>{const a=[...arr];for(let i=a.length-1;i>0;i--){const j=Math.floor(random()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a};
 const knownSet=new Set(known);
 pending.push(...shuffle(eligible.filter(q=>!knownSet.has(q)&&!pending.includes(q))));
 const used=new Set(out.map(r=>r.id));
 const ordered=arr=>[...arr.filter(q=>!prior.has(q)),...arr.filter(q=>prior.has(q))];
 pending=ordered(pending);
 while(out.length<Math.min(10,rows.length)){
  let i=pending.findIndex(q=>!used.has(q));
  if(i<0){pending=ordered(shuffle(eligible));i=pending.findIndex(q=>!used.has(q));if(i<0)break}
  const [q]=pending.splice(i,1);out.push(lookup.get(q));used.add(q);
 }
 return {rows:out,state:{known:eligible,pending,previous:out.map(r=>r.id)}};
}
export function restoreRotation(rows,saved,state){
 const lookup=new Map(rows.map(r=>[r.id,r])),ids=state?.previous;
 if(!Array.isArray(ids)||ids.length!==Math.min(10,rows.length)||new Set(ids).size!==ids.length||ids.some(q=>!lookup.has(q)))return null;
 if(rows.some(r=>r.tier==='fixed'&&!ids.includes(r.id))||(lookup.has(saved)&&!ids.includes(saved)))return null;
 return ids.map(q=>lookup.get(q));
}
export function readRotation(raw,version){
 try{const x=JSON.parse(raw||'{}');if(x.version!==version||!x.years||typeof x.years!=='object'||Array.isArray(x.years))return {};const out={};for(const y of YEARS){const a=x.years[y];if(a&&['known','pending','previous'].every(k=>Array.isArray(a[k])&&a[k].length<=10000&&a[k].every(isId)))out[y]={known:[...new Set(a.known)],pending:[...new Set(a.pending)],previous:[...new Set(a.previous)]}}return out}catch{return {}}
}

