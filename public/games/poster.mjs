export function compareSelections(local,shared){let same=0,different=0,localOnly=0,guestOnly=0;const years=[];for(let y=1972;y<=2026;y++){const a=local[y],b=shared[y];if(a&&b){const match=a===b;match?same++:different++;years.push({year:y,local:a,guest:b,match})}else if(a)localOnly++;else if(b)guestOnly++}return {same,different,localOnly,guestOnly,years}}
const palette={1970:'#ffcb83',1980:'#ffb1d6',1990:'#b4c6ff',2000:'#91f4df',2010:'#d1bbff',2020:'#b9ff7b'};
const accent=y=>palette[Math.floor(y/10)*10]||palette[2020];
function fit(ctx,t,x,y,w){let s=String(t);while(s.length>1&&ctx.measureText(s+(s===t?'':'\u2026')).width>w)s=s.slice(0,-1);ctx.fillText(s+(s===t?'':'\u2026'),x,y)}
function rounded(ctx,x,y,w,h,r){ctx.beginPath();ctx.roundRect(x,y,w,h,r);ctx.fill()}
function controller(ctx,x,y,scale,color){
 ctx.save();ctx.translate(x,y);ctx.scale(scale,scale);ctx.strokeStyle=color;ctx.fillStyle=color;ctx.lineWidth=5;ctx.lineJoin='round';ctx.lineCap='round';
 ctx.beginPath();ctx.moveTo(-48,-24);ctx.lineTo(48,-24);ctx.bezierCurveTo(68,-24,76,-2,81,22);ctx.bezierCurveTo(86,45,65,56,48,38);ctx.lineTo(25,16);ctx.lineTo(-25,16);ctx.lineTo(-48,38);ctx.bezierCurveTo(-65,56,-86,45,-81,22);ctx.bezierCurveTo(-76,-2,-68,-24,-48,-24);ctx.closePath();ctx.stroke();
 ctx.beginPath();ctx.moveTo(-42,-9);ctx.lineTo(-42,19);ctx.moveTo(-56,5);ctx.lineTo(-28,5);ctx.stroke();
 for(const [a,b] of [[37,-6],[53,10]]){ctx.beginPath();ctx.arc(a,b,5,0,Math.PI*2);ctx.fill()}ctx.restore();
}
function tile(ctx,row,x,y,w,h){const c=accent(row.year);ctx.fillStyle='#19212e';rounded(ctx,x,y,w,h,22);ctx.fillStyle=c;rounded(ctx,x+17,y+18,6,h-36,3);ctx.font='800 52px system-ui';ctx.fillText(String(row.year),x+38,y+74);controller(ctx,x+w-70,y+62,.35,c);ctx.fillStyle='#f6f7ff';ctx.font='750 29px system-ui';fit(ctx,row.title,x+38,y+h-35,w-66)}
export function drawPoster(canvas,rows,kind='collection'){const ctx=canvas.getContext('2d');canvas.width=1080;canvas.height=1350;const w=1080,h=1350;const c=kind==='single'?accent(rows[0]?.year):palette[2020];const bg=ctx.createRadialGradient(550,110,30,550,110,1100);bg.addColorStop(0,'#273445');bg.addColorStop(1,'#0b0e16');ctx.fillStyle=bg;ctx.fillRect(0,0,w,h);
 ctx.strokeStyle='#ffffff0a';ctx.lineWidth=1;for(let i=0;i<w;i+=54){ctx.beginPath();ctx.moveTo(i,0);ctx.lineTo(i,h);ctx.stroke()}for(let i=0;i<h;i+=54){ctx.beginPath();ctx.moveTo(0,i);ctx.lineTo(w,i);ctx.stroke()}
 ctx.fillStyle=c;rounded(ctx,64,61,72,72,18);controller(ctx,100,95,.32,'#101a0c');ctx.font='800 43px system-ui';ctx.fillStyle='#f7f8ff';ctx.fillText('Salve 1.',155,113);ctx.font='700 25px system-ui';ctx.fillStyle=c;ctx.fillText('GAMES',830,105);
 ctx.fillStyle='#f7f8ff';ctx.font='900 72px system-ui';fit(ctx,kind==='single'?'Minha escolha':'Minha hist\u00f3ria gamer',64,225,952);
 if(kind==='single'&&rows[0]){const r=rows[0];ctx.fillStyle='#19212e';rounded(ctx,64,288,952,725,38);ctx.fillStyle=c;ctx.font='900 200px system-ui';ctx.fillText(String(r.year),112,535);ctx.fillStyle='#f7f8ff';ctx.font='800 64px system-ui';fit(ctx,r.title,112,670,840);controller(ctx,540,838,2.1,c);ctx.fillStyle=c;ctx.font='700 38px system-ui';ctx.fillText('E voc\u00ea, qual salvaria?',64,1125)}
 else{ctx.fillStyle=c;ctx.font='900 99px system-ui';ctx.fillText(rows.length+' / 55',64,350);ctx.fillStyle='#a9b5c8';ctx.font='700 28px system-ui';ctx.fillText('JOGOS SALVOS',66,397);
  const chosen=[];for(const r of rows){if(chosen.length>=6)break;if(!chosen.some(t=>Math.floor(t.year/10)===Math.floor(r.year/10)))chosen.push(r)}for(const r of rows){if(chosen.length>=6)break;if(!chosen.includes(r))chosen.push(r)}chosen.sort((a,b)=>a.year-b.year);
  chosen.forEach((r,i)=>tile(ctx,r,64+(i%2)*484,435+Math.floor(i/2)*243,468,220));
  if(!chosen.length){ctx.fillStyle='#a9b5c8';ctx.font='38px system-ui';ctx.fillText('Sua hist\u00f3ria come\u00e7a com uma escolha.',64,535)}
 }
 ctx.fillStyle='#303b4b';ctx.fillRect(64,1235,952,2);ctx.fillStyle=c;ctx.font='700 34px system-ui';ctx.fillText('salve1.faysk.dev/games',64,1298);canvas.setAttribute('aria-label',kind==='single'?'Cart\u00e3o da escolha de '+rows[0]?.year:'Cart\u00e3o de '+rows.length+' jogos salvos');return canvas}
export function pngBlob(canvas){return new Promise((resolve,reject)=>canvas.toBlob(b=>b?resolve(b):reject(Error('PNG indispon\u00edvel')),'image/png'))}


// Expand the original artwork into a full-bleed story without stretching it.
export function drawStoryPoster(canvas,rows,kind){
 const base=document.createElement('canvas');drawPoster(base,rows,kind);
 canvas.width=1080;canvas.height=1920;const ctx=canvas.getContext('2d');
 const bg=ctx.createLinearGradient(0,0,1080,1920);bg.addColorStop(0,'#1c2635');bg.addColorStop(1,'#0b0e16');ctx.fillStyle=bg;ctx.fillRect(0,0,1080,1920);
 ctx.drawImage(base,0,240);const c=kind==='single'?accent(rows[0]?.year):palette[2020];
 ctx.fillStyle=c;ctx.font='750 30px system-ui';ctx.textAlign='center';ctx.fillText('1972  /  2026',540,160);
 ctx.strokeStyle=c;ctx.lineWidth=3;ctx.beginPath();ctx.moveTo(430,185);ctx.lineTo(650,185);ctx.stroke();
 ctx.fillStyle='#f7f8ff';ctx.font='800 44px system-ui';ctx.fillText('Uma escolha por ano.',540,1750);
 ctx.fillStyle=c;ctx.font='650 30px system-ui';ctx.fillText('Qual jogo voc\u00ea salvaria?',540,1806);
 canvas.setAttribute('aria-label',base.getAttribute('aria-label')+' (Story)');return canvas
}
