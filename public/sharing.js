'use strict';
const mixDialog=$('shareDialog'),mixCanvas=$('mixPoster'),mixList=$('mixList');
let shownMix={},isGuestMix=false;
function validMix(m){const clean={};if(!m||typeof m!=='object'||Array.isArray(m))return clean;for(const y of years){if(typeof m[y]==='string'&&data[y]?.some(r=>r[2]===m[y]))clean[y]=m[y]}return clean}
function mixLink(m){const value=years.filter(y=>m[y]).map(y=>y+':'+m[y]).join(',');return location.origin+(Object.keys(m).length===1?'/escolha.html':'/trilha.html')+'#mix='+encodeURIComponent(value)}
function readMix(){if(!location.hash.startsWith('#mix='))return null;if(location.hash.length>4000)return {};try{const m={};for(const part of decodeURIComponent(location.hash.slice(5)).split(',')){const [y,id,...extra]=part.split(':');if(!extra.length&&/^\d{4}$/.test(y)&&id)m[y]=id}return validMix(m)}catch{return {}}}
function fitText(ctx,text,x,y,max){const full=String(text);let s=full;while(s.length>1&&ctx.measureText(s+(s===full?'':'…')).width>max)s=s.slice(0,-1);ctx.fillText(s+(s===full?'':'…'),x,y)}
let posterFile=null,posterGeneration=0;
const posterArt={};
function refreshPosterFile(){
 const generation=++posterGeneration;posterFile=null;$('sharePoster').hidden=true;
 mixCanvas.toBlob(blob=>{if(generation!==posterGeneration||!blob||!Object.keys(shownMix).length)return;const file=new File([blob],'salve1-cartao.png',{type:'image/png'});try{if(navigator.canShare?.({files:[file]})){posterFile=file;$('sharePoster').hidden=false}}catch{}},'image/png');
}
function drawPoster(m){
 const c=mixCanvas.getContext('2d'),w=1080,h=1350,ys=years.filter(y=>m[y]),single=ys.length===1,kind=single?'escolha':'trilha';
 const navy='#09243c',cream='#fcf1e4',coral='#e94f3d';c.fillStyle=cream;c.fillRect(0,0,w,h);
 const art=posterArt[kind];if(art?.complete&&art.naturalWidth)c.drawImage(art,0,0,1080,567);else{
 c.fillStyle=navy;c.font='bold 80px Arial';c.fillText('Salve 1',64,125);c.font='bold 72px Arial';fitText(c,single?'Eu salvaria essa música.':'Minha trilha sonora',64,235,950);
 c.fillStyle=navy;c.beginPath();c.arc(540,405,135,0,Math.PI*2);c.fill();c.strokeStyle='#fcf1e4';c.lineWidth=7;for(const r of [110,91,72]){c.beginPath();c.arc(540,405,r,0.2,5.7);c.stroke()}c.fillStyle=coral;c.beginPath();c.arc(540,405,49,0,Math.PI*2);c.fill();c.fillStyle=cream;c.beginPath();c.moveTo(530,385);c.lineTo(530,425);c.lineTo(565,405);c.fill();
 }
 c.fillStyle=navy;
 if(single){const y=ys[0],[title,artist]=data[y].find(r=>r[2]===m[y]);c.font='bold 120px Arial';c.fillText(String(y),64,730);c.fillStyle=coral;c.fillRect(64,760,126,9);c.fillStyle=navy;c.font='bold 78px Arial';fitText(c,title,64,900,950);c.font='42px Arial';fitText(c,artist,64,974,950);c.font='30px Arial';c.fillText('Uma música. Um ano. Uma memória.',64,1110)}
 else{c.font='bold 104px Arial';c.fillText(String(ys.length)+' / 77',64,714);c.font='36px Arial';c.fillText('músicas salvas',68,771);c.fillStyle='#ded3c7';c.fillRect(64,805,952,18);c.fillStyle=coral;c.fillRect(64,805,952*ys.length/77,18);
 const featured=[];for(const y of ys){if(featured.length>=4)break;if(!featured.some(z=>Math.floor(y/10)===Math.floor(z/10)))featured.push(y)}for(const y of ys){if(featured.length>=4)break;if(!featured.includes(y))featured.push(y)}featured.sort((a,b)=>a-b);
 featured.forEach((y,i)=>{const [title,artist]=data[y].find(r=>r[2]===m[y]),top=871+i*84;c.fillStyle=coral;c.font='bold 28px Arial';c.fillText(String(y),64,top+29);c.fillStyle=navy;c.font='bold 29px Arial';fitText(c,title,184,top+29,820);c.font='23px Arial';fitText(c,artist,184,top+59,820)});
 }
 c.fillStyle=navy;c.fillRect(0,1255,w,95);c.fillStyle=cream;c.font='bold 33px Arial';c.textAlign='center';c.fillText('salve1.faysk.dev',540,1314);c.textAlign='left';
 mixCanvas.setAttribute('aria-label',single?'Cartão da escolha musical de '+ys[0]:'Cartão de '+ys.length+' músicas salvas, com até quatro destaques.');refreshPosterFile();
 if(!art){const img=new Image();posterArt[kind]=img;img.onload=()=>{if(mixDialog.open&&kind===(Object.keys(shownMix).length===1?'escolha':'trilha'))drawPoster(shownMix)};img.src='/og-'+kind+'-v32.jpg'}
}
function openMix(m,guest=false){shownMix=validMix(m);isGuestMix=guest;const count=Object.keys(shownMix).length;$('shareTitle').textContent=count===1?(guest?'Escolha musical compartilhada':'Compartilhar minha escolha'):(guest?'Trilha musical compartilhada':'Compartilhar minha trilha');$('shareDescription').textContent=guest?'Confira as escolhas deste jogador. Sua própria seleção continua intacta.':'Crie um cartão e um link com suas escolhas. Nada será publicado automaticamente.';$('mixStatus').textContent=count?'':'Nenhuma escolha válida neste link.';$('mixUrl').hidden=true;$('compareGuest').hidden=!guest||!count;$('nativeMix').hidden=!count||typeof navigator.share!=='function';$('copyMix').disabled=!count;$('downloadMix').disabled=!count;mixList.replaceChildren();for(const y of years){if(!shownMix[y])continue;const row=data[y].find(r=>r[2]===shownMix[y]);const item=el('div','','mix-row');item.append(el('strong',String(y)),el('span',row[0]+' — '+row[1]));mixList.append(item)}drawPoster(shownMix);if(!mixDialog.open)mixDialog.showModal()}
$('shareMix').onclick=()=>openMix(selected);
$('closeShare').onclick=()=>mixDialog.close();
$('copyMix').onclick=async()=>{const url=mixLink(shownMix);try{await navigator.clipboard.writeText(url);$('mixStatus').textContent='Link copiado!'}catch{const field=$('mixUrl');field.value=url;field.hidden=false;field.focus();field.select();$('mixStatus').textContent='Copie o link selecionado.'}};
$('downloadMix').onclick=()=>mixCanvas.toBlob(blob=>{if(!blob){$('mixStatus').textContent='Não foi possível gerar o cartão.';return}const url=URL.createObjectURL(blob),a=el('a');a.href=url;a.download='salve1-minha-trilha.png';document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),2000);$('mixStatus').textContent='Cartão PNG gerado.'},'image/png');
function checkSharedMix(){const m=readMix();if(m!==null)openMix(m,true)}
window.addEventListener('hashchange',()=>{if(Object.keys(data).length)checkSharedMix()});

async function shareLink(title,text,url,status){
 if(typeof navigator.share==='function'){try{await navigator.share({title,text,url});status.textContent='Compartilhamento concluído.';return}catch(e){if(e.name==='AbortError')return}}
 try{await navigator.clipboard.writeText(url);status.textContent='Link copiado!'}catch{const field=$('mixUrl');if(mixDialog.open){field.value=url;field.hidden=false;field.focus();field.select();status.textContent='Copie o link selecionado.'}else{window.prompt('Copie o link do jogo:',url)}}
}
$('shareSite').onclick=()=>shareLink('Salve 1','Qual música você salvaria de cada ano?',location.origin+'/',$('siteShareStatus'));
$('nativeMix').onclick=()=>shareLink(Object.keys(shownMix).length===1?'Salve 1 — Minha escolha':'Salve 1 — Minha trilha sonora','Qual música você salvaria?',mixLink(shownMix),$('mixStatus'));
$('sharePoster').onclick=async()=>{if(!posterFile)return;try{await navigator.share({files:[posterFile],title:'Salve 1',text:'Minha escolha no Salve 1',url:mixLink(shownMix)});$('mixStatus').textContent='Cartão compartilhado.'}catch(e){if(e.name!=='AbortError')$('mixStatus').textContent='Não foi possível compartilhar diretamente. Use Salvar cartão PNG.'}};