'use strict';
const transferDialog=$('transferDialog');let restoreCandidate=null,restoreRead=0;
function downloadLocal(name,content,type){const url=URL.createObjectURL(new Blob([content],{type})),a=el('a');a.href=url;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),2000)}
function playlistRows(){return years.flatMap(y=>{const r=data[y]?.find(t=>t[2]===selected[y]);return r?[[y,...r]]:[]})}
function portableCsv(s){s=String(s);if(/^[\s]*[=+\-@]/.test(s))s="'"+s;return '"'+s.replace(/"/g,'""')+'"'}
function resetRestore(){restoreRead++;restoreCandidate=null;$('backupFile').value='';$('restoreOptions').hidden=true;$('restoreSummary').textContent='Nenhum arquivo selecionado.';document.querySelector('[name=restoreMode][value=merge]').checked=true}
$('transferButton').onclick=()=>{resetRestore();$('transferStatus').textContent='';for(const id of ['playlistExport','youtubeExport','textExport','linkbookExport'])$(id).disabled=!playlistRows().length;transferDialog.showModal()};
$('closeTransfer').onclick=()=>transferDialog.close();
transferDialog.addEventListener('close',resetRestore);
$('backupExport').onclick=()=>{const backup={format:'salve1-selection',version:1,year:years[index],selection:validMix(selected)};downloadLocal('salve1-backup.json',JSON.stringify(backup,null,2),'application/json');$('transferStatus').textContent='Backup gerado. Guarde em um lugar seguro.'};
$('playlistExport').onclick=()=>{const rows=playlistRows();if(!rows.length)return;downloadLocal('salve1-playlist.csv',['Title,Artist',...rows.map(r=>[r[1],r[2]].map(portableCsv).join(','))].join('\r\n')+'\r\n','text/csv;charset=utf-8');$('transferStatus').textContent=rows.length+' músicas exportadas em CSV.'};
$('youtubeExport').onclick=()=>{const rows=playlistRows();const links=rows.flatMap(r=>{const m=r[5],v=m&&Object.hasOwn(m,'video')?m.video:r[3];return typeof v==='string'&&/^[A-Za-z0-9_-]{11}$/.test(v)?['https://www.youtube.com/watch?v='+v]:[]});if(!links.length){$('transferStatus').textContent='Nenhum vídeo confirmado nesta seleção.';return}downloadLocal('salve1-youtube.txt',links.join('\r\n')+'\r\n','text/plain;charset=utf-8');$('transferStatus').textContent=links.length+' links exportados; '+(rows.length-links.length)+' músicas sem vídeo cadastrado foram omitidas.'};
$('textExport').onclick=()=>{const rows=playlistRows();if(!rows.length)return;downloadLocal('salve1-musicas.txt',rows.map(r=>r[2]+' - '+r[1]).join('\r\n')+'\r\n','text/plain;charset=utf-8');$('transferStatus').textContent=rows.length+' músicas exportadas em texto.'};
function validateBackup(b){if(!b||b.format!=='salve1-selection'||b.version!==1||!b.selection||typeof b.selection!=='object'||Array.isArray(b.selection)||!years.includes(b.year))throw Error('Formato de backup inválido.');const keys=Object.keys(b.selection);const m=validMix(b.selection);if(keys.length>77||keys.length!==Object.keys(m).length)throw Error('O backup contém anos ou músicas desconhecidos. Nenhuma escolha foi alterada.');return {year:b.year,selection:m}}
$('backupFile').onchange=async()=>{const id=++restoreRead;restoreCandidate=null;$('restoreOptions').hidden=true;const f=$('backupFile').files[0];if(!f){$('restoreSummary').textContent='Nenhum arquivo selecionado.';return}try{if(f.size>32768)throw Error('Arquivo grande demais.');const raw=await f.text();const b=validateBackup(JSON.parse(raw));if(id!==restoreRead||!transferDialog.open)return;const ys=Object.keys(b.selection),newCount=ys.filter(y=>!selected[y]).length,conflicts=ys.filter(y=>selected[y]&&selected[y]!==b.selection[y]).length;$('restoreSummary').textContent=ys.length+' escolhas válidas · '+newCount+' anos novos · '+conflicts+' escolhas diferentes das atuais.';restoreCandidate=b;$('restoreOptions').hidden=!ys.length}catch(e){if(id===restoreRead&&transferDialog.open)$('restoreSummary').textContent=e instanceof SyntaxError?'JSON inválido. Nenhuma escolha foi alterada.':e.message}};
$('applyRestore').onclick=()=>{if(!restoreCandidate)return;const replace=document.querySelector('[name=restoreMode]:checked').value==='replace';let changes=0;const next={...selected};for(const [y,id] of Object.entries(restoreCandidate.selection)){if((replace||!next[y])&&next[y]!==id){next[y]=id;changes++}}try{localStorage.setItem(storageKey,JSON.stringify(next))}catch{$('transferStatus').textContent='Não foi possível salvar neste navegador. Nenhuma escolha foi alterada.';return}selected=next;renderCollection();for(const id of ['playlistExport','youtubeExport','textExport','linkbookExport'])$(id).disabled=!playlistRows().length;resetRestore();$('transferStatus').textContent=changes+' escolhas restauradas. Seus votos públicos permanecem intactos.'};

function exportLinkbook(){
 const rows=playlistRows();if(!rows.length)return;
 const doc=document.implementation.createHTMLDocument('Minha trilha — Salve 1');doc.documentElement.lang='pt-BR';
 const charset=doc.createElement('meta');charset.setAttribute('charset','utf-8');doc.head.prepend(charset);
 const viewport=doc.createElement('meta');viewport.name='viewport';viewport.content='width=device-width,initial-scale=1';doc.head.append(viewport);
 const style=doc.createElement('style');style.textContent='*{box-sizing:border-box}body{font:16px/1.5 system-ui,sans-serif;background:#f6f2e9;color:#292521;margin:0;padding:24px}main{max-width:780px;margin:auto}h1{font-size:clamp(28px,6vw,48px);line-height:1.1}h2{border-bottom:1px solid #c9bfb1;padding-bottom:8px}article{padding:12px 0;border-bottom:1px solid #d5ccbd;display:grid;grid-template-columns:58px 1fr;gap:12px}article strong,article span{display:block}article span{font-size:14px}a{color:#842a30;margin-right:14px}small{display:block;margin:4px 0;color:#575047}@media(max-width:400px){body{padding:12px}}@media print{body{background:#fff}article{break-inside:avoid}}';doc.head.append(style);
 const make=(tag,txt,parent)=>{const e=doc.createElement(tag);e.textContent=txt;parent.append(e);return e};
 const addLink=(label,url,parent)=>{const a=make('a',label,parent);a.href=url;a.rel='noopener noreferrer';return a};
 const main=make('main','',doc.body);make('p','SALVE 1 • MINHA COLEÇÃO',main);make('h1','Minha trilha sonora',main);make('p',rows.length+' de 77 músicas escolhidas, de 1950 a 2026.',main);make('p','Arquivo independente: a lista funciona sem conexão; os links abrem serviços externos quando você clicar. Não contém áudio nem playlists cadastradas em contas.',main);
 let decade=null;
 for(const [year,title,artist,id,spotify,media] of rows){
 const d=Math.floor(year/10)*10;if(d!==decade){decade=d;make('h2','Anos '+d,main)}
 const item=make('article','',main);make('strong',String(year),item);const detail=make('div','',item);make('strong',title,detail);make('span',artist,detail);
 const video=media&&Object.hasOwn(media,'video')?media.video:id;
 const hasVideo=typeof video==='string'&&/^[A-Za-z0-9_-]{11}$/.test(video);
 addLink(hasVideo?'YouTube':'Buscar no YouTube',hasVideo?'https://www.youtube.com/watch?v='+video:'https://www.youtube.com/results?search_query='+encodeURIComponent(artist+' '+title),detail);
 const exact=typeof spotify==='string'&&/^[A-Za-z0-9]{22}$/.test(spotify);
 addLink(exact?'Spotify':'Buscar no Spotify',exact?'https://open.spotify.com/track/'+spotify:'https://open.spotify.com/search/'+encodeURIComponent(artist+' '+title),detail);
 if(!hasVideo)make('small','Gravação não localizada; link de pesquisa.',detail);
 }
 addLink('Voltar ao Salve 1','https://salve1.faysk.dev/',main);
 downloadLocal('salve1-minha-trilha.html','<!doctype html>'+doc.documentElement.outerHTML,'text/html;charset=utf-8');
 $('transferStatus').textContent=rows.length+' músicas exportadas em uma página HTML independente.';
}
$('linkbookExport').onclick=exportLinkbook;