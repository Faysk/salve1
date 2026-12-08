'use strict';
let friendMix=null;
const compareDialog=$('compareDialog');
function parseFriendLink(raw){
 const value=raw.trim();if(value.length>4096)throw Error('Link muito longo.');
 let u;try{u=new URL(value)}catch{throw Error('Cole um link completo do Salve 1.')}
 if(u.origin!==location.origin||!['/','/trilha','/trilha.html','/escolha','/escolha.html'].includes(u.pathname)||u.username||u.password||!u.hash.startsWith('#mix='))throw Error('Use um link de trilha deste site.');
 let parts;try{parts=decodeURIComponent(u.hash.slice(5)).split(',')}catch{throw Error('Link inválido.')}
 const m={};for(const part of parts){const [y,id,...extra]=part.split(':');if(extra.length||!/^\d{4}$/.test(y)||!id||Object.hasOwn(m,y)||!data[y]?.some(r=>r[2]===id))throw Error('O link contém uma escolha desconhecida ou repetida.');m[y]=id}
 if(!Object.keys(m).length)throw Error('O link não contém escolhas.');
 return m;
}
function compareSelections(mine,other){
 const rows=years.filter(y=>mine[y]||other[y]).map(y=>({y,mine:mine[y]||null,other:other[y]||null,kind:mine[y]&&other[y]?mine[y]===other[y]?'same':'different':'missing'}));
 const same=rows.filter(r=>r.kind==='same').length,overlap=rows.filter(r=>r.kind!=='missing').length;
 return {rows,same,overlap};
}
function trackName(y,id){const r=data[y]?.find(t=>t[2]===id);return r?r[0]+' — '+r[1]:'Ainda não escolheu'}
function renderCompare(){
 if(!friendMix)return;
 const s=compareSelections(validMix(selected),friendMix),filter=$('compareFilter').value;
 $('compareScore').textContent=s.overlap?Math.round(s.same/s.overlap*100)+'%':'—';
 $('compareMatches').textContent=String(s.same);$('compareOverlap').textContent=String(s.overlap);
 $('compareSummary').textContent=s.overlap?s.same+' de '+s.overlap+' anos com a mesma escolha':'Vocês ainda não têm anos comparáveis';
 $('compareStatus').textContent=s.overlap?'Resultado baseado somente nas escolhas em comum por ano.':'Escolham pelo menos um mesmo ano para calcular a coincidência.';
 const list=$('compareRows');list.replaceChildren();
 for(const r of s.rows.filter(r=>filter==='all'||r.kind===filter)){
 const row=el('div','','compare-row');row.dataset.kind=r.kind;const head=el('div','','compare-row-head');
 head.append(el('strong',String(r.y)),el('span',r.kind==='same'?'Mesma música':r.kind==='different'?'Escolhas diferentes':'Escolha pendente','compare-kind'));
 const pair=el('div','','compare-pair');for(const [label,id] of [['Você',r.mine],['Amigo',r.other]]){const col=el('div');col.append(el('small',label),el('p',trackName(r.y,id)));pair.append(col)}
 row.append(head,pair);list.append(row)}
 if(!list.children.length)list.append(el('p','Nenhum ano nesta categoria.','note'));
 $('compareInvite').disabled=!Object.keys(validMix(selected)).length;
 $('compareResults').hidden=false;
}
function openCompare(m=null){
 friendMix=m?validMix(m):null;$('friendLink').value=friendMix?mixLink(friendMix):'';$('compareFilter').value='all';$('compareResults').hidden=true;$('compareStatus').textContent='';
 if(!compareDialog.open)compareDialog.showModal();
 if(friendMix)renderCompare();
}
$('compareButton').onclick=()=>openCompare();
$('compareGuest').onclick=()=>{const m=shownMix;mixDialog.close();openCompare(m)};
$('closeCompare').onclick=()=>compareDialog.close();
$('compareForm').onsubmit=e=>{e.preventDefault();try{friendMix=parseFriendLink($('friendLink').value);$('compareFilter').value='all';renderCompare()}catch(err){friendMix=null;$('compareResults').hidden=true;$('compareStatus').textContent=err.message}};
$('compareFilter').onchange=renderCompare;
$('compareInvite').onclick=()=>{compareDialog.close();openMix(selected)};