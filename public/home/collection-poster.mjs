// Original, local-only share card. No external images, identifiers or tracking.
const colors={music:'#f6bf66',games:'#55c7fb',anime:'#ed9fea',movies:'#fb8588'};
const arts={music:'/home/music-art.webp',games:'/home/games-art.webp',anime:'/home/anime-art.webp',movies:'/home/movies-art.webp'};
function image(url){return new Promise(resolve=>{const img=new Image();let done=false;const finish=v=>{if(done)return;done=true;clearTimeout(timer);resolve(v)};const timer=setTimeout(()=>finish(null),3000);img.onload=()=>finish(img);img.onerror=()=>finish(null);img.src=url})}
function crop(x,im,a,b,w,h){if(!im)return;const ratio=Math.max(w/im.naturalWidth,h/im.naturalHeight),iw=w/ratio,ih=h/ratio;x.drawImage(im,(im.naturalWidth-iw)/2,(im.naturalHeight-ih)/2,iw,ih,a,b,w,h)}
function round(x,a,b,w,h,r){x.beginPath();x.roundRect(a,b,w,h,r)}
function text(x,t,a,b,size,color='#f8f6f1',weight=700,max=900){t=String(t);x.font=weight+' '+size+'px system-ui,sans-serif';while(x.measureText(t).width>max&&size>24){size-=2;x.font=weight+' '+size+'px system-ui,sans-serif'}if(x.measureText(t).width>max){const chars=Array.from(t);while(chars.length&&x.measureText(chars.join('')+'…').width>max)chars.pop();t=chars.join('')+'…'}x.fillStyle=color;x.fillText(t,a,b)}
const pct=(n,total)=>(total?100*n/total:0).toLocaleString('pt-BR',{maximumFractionDigits:1})+'%';
export async function makeCollectionPoster(groups,format){
 const story=format==='story';const W=1080,H=story?1920:1350,c=document.createElement('canvas');c.width=W;c.height=H;const x=c.getContext('2d');
 const total=groups.reduce((n,g)=>n+g.count,0),max=groups.reduce((n,g)=>n+g.capacity,0),active=groups.filter(g=>g.count>0).length;
 const bg=x.createLinearGradient(0,0,W,H);bg.addColorStop(0,'#1c1926');bg.addColorStop(.6,'#11131e');bg.addColorStop(1,'#28202d');x.fillStyle=bg;x.fillRect(0,0,W,H);
 const [hero,...images]=await Promise.all([image('/home/panorama.webp'),...groups.map(g=>image(arts[g.id]))]);
 x.save();x.globalAlpha=.55;crop(x,hero,0,0,W,story?440:320);x.restore();const fade=x.createLinearGradient(0,0,0,story?450:330);fade.addColorStop(0,'#11131e66');fade.addColorStop(1,'#1b1925');x.fillStyle=fade;x.fillRect(0,0,W,story?450:330);
 const top=story?190:60; x.textBaseline='alphabetic';text(x,'salve1.',64,top+38,53,'#f3cd77',900);text(x,'MINHA COLEÇÃO',64,top+108,39,'#f8f6f1',750);
 text(x,String(total),64,top+222,112,'#ffffff',900,360);text(x,'escolhas salvas',350,top+176,39,'#f3cd77',750,650);text(x,pct(total,max)+' de '+max+' escolhas possíveis',350,top+222,30,'#f0ebf4',500,650);
 const bx=64,by=top+255,bw=952;x.fillStyle='#41404e';round(x,bx,by,bw,12,6);x.fill();let offset=0;for(const g of groups){const width=bw*g.count/max;if(width>0){x.fillStyle=colors[g.id]||'#f3cd77';x.fillRect(bx+offset,by,width,12);offset+=width}}
 text(x,active+' de '+groups.length+' universos iniciados',64,top+315,29,'#c7c4d2',500);
 const first=story?540:414, bottom=H-(story?410:138),gap=16,row=Math.floor((bottom-first-(groups.length-1)*gap)/groups.length);
 for(let i=0;i<groups.length;i++){
  const g=groups[i],y=first+i*(row+gap),accent=colors[g.id]||'#f3cd77';x.save();round(x,64,y,952,row,22);x.clip();x.fillStyle='#222532';x.fillRect(64,y,952,row);crop(x,images[i],64,y,318,row);const shade=x.createLinearGradient(64,y,410,y);shade.addColorStop(0,'#11131e00');shade.addColorStop(1,'#222532');x.fillStyle=shade;x.fillRect(64,y,346,row);x.restore();round(x,64,y,952,row,22);x.strokeStyle='#55515f';x.lineWidth=2;x.stroke();
  const tx=410;const mid=y+row/2;text(x,g.name,tx,mid-41,42,accent,800,550);text(x,g.count+' / '+g.capacity+' anos · '+pct(g.count,g.capacity),tx,mid+4,30,'#f8f6f1',650,550);
  text(x,g.feature?g.feature.year+' · '+g.feature.title:'Ainda sem escolhas',tx,mid+43,28,'#d7d4e0',500,550);
  x.fillStyle='#484a59';round(x,tx,y+row-24,550,6,3);x.fill();if(g.count){x.fillStyle=accent;round(x,tx,y+row-24,550*g.count/g.capacity,6,3);x.fill()}
 }
 if(story){
  const y=H-365; text(x,'Cada ano, uma memória.',64,y,36,'#f8f6f1',700);
  text(x,'Qual obra você salvaria?',64,y+46,30,'#d7d4e0',500);
 }
 const footer=H-(story?250:42);x.strokeStyle='#7d694d';x.lineWidth=2;x.beginPath();x.moveTo(64,footer-49);x.lineTo(1016,footer-49);x.stroke();text(x,'salve1.faysk.dev',64,footer,31,'#f3cd77',750);x.textAlign='right';text(x,'UMA ESCOLHA POR ANO',1016,footer,22,'#d7d4e0',650,425);x.textAlign='left';
 return c;
}

/** Retrospective card: counts and current available slots, not consumption history. */
export async function makeRetroPoster(s,format){
 const story=format==='story',W=1080,H=story?1920:1350,c=document.createElement('canvas');c.width=W;c.height=H;const x=c.getContext('2d');
 const bg=x.createLinearGradient(0,0,W,H);bg.addColorStop(0,'#26202e');bg.addColorStop(.55,'#11131e');bg.addColorStop(1,'#251e2b');x.fillStyle=bg;x.fillRect(0,0,W,H);
 const hero=await image('/home/panorama.webp');x.save();x.globalAlpha=.42;crop(x,hero,0,0,W,story?450:330);x.restore();
 const shade=x.createLinearGradient(0,0,0,story?470:350);shade.addColorStop(0,'#17152080');shade.addColorStop(1,'#191824');x.fillStyle=shade;x.fillRect(0,0,W,story?470:350);
 const top=story?176:54;const margin=64;
 text(x,'salve1.',margin,top+42,52,'#f3cd77',900);
 text(x,'MINHA RETROSPECTIVA',margin,top+104,44,'#ffffff',800);
 text(x,String(s.total),margin,top+220,112,'#ffffff',900,270);
 text(x,'escolhas salvas',350,top+174,38,'#f3cd77',750,640);
 text(x,s.distinctYears+' anos distintos · '+(s.first===null?'—':s.first===s.last?s.first:s.first+'–'+s.last),350,top+218,31,'#e4e0ea',600,640);
 text(x,'Mais escolhas: '+(s.leaders.length?s.leaders.map(d=>String(d)).join(' · '):'—'),margin,top+270,30,'#f8f6f1',650,952);
 const chartTop=story?555:390,footer=H-(story?250:48),chartBottom=footer-(story?250:170);
 text(x,'ESCOLHAS POR DÉCADA',margin,chartTop-22,28,'#f3cd77',750);
 const step=(chartBottom-chartTop)/Math.max(1,s.decades.length);
 for(let i=0;i<s.decades.length;i++){
  const d=s.decades[i],y=chartTop+i*step,by=y+26,bw=675;
  text(x,String(d.year),margin,y+48,33,'#f8f6f1',750,130);
  x.fillStyle='#41404e';round(x,205,by,bw,20,10);x.fill();
  x.save();round(x,205,by,bw,20,10);x.clip();let offset=0;
  for(const g of s.categories){const w=bw*(d.by[g.id]||0)/d.capacity;if(w>0){x.fillStyle=colors[g.id]||'#f3cd77';x.fillRect(205+offset,by,w,20);offset+=w}}
  x.restore();x.textAlign='right';text(x,d.count+'/'+d.capacity,1016,y+44,27,'#f8f6f1',650,120);x.textAlign='left';
 }
 const ly=chartBottom+38,cell=952/s.categories.length;
 for(let i=0;i<s.categories.length;i++){const g=s.categories[i],left=margin+i*cell; x.fillStyle=colors[g.id]||'#f3cd77';round(x,left,ly-17,14,14,5);x.fill();text(x,g.name,left+25,ly,28,'#f8f6f1',700,cell-30);text(x,g.count+' / '+g.capacity,left+25,ly+36,29,'#d7d4e0',550,cell-30)}
 text(x,'Anos de lançamento das obras',margin,footer-70,25,'#d7d4e0',500,952);
 x.strokeStyle='#7d694d';x.lineWidth=2;x.beginPath();x.moveTo(margin,footer-49);x.lineTo(1016,footer-49);x.stroke();
 text(x,'salve1.faysk.dev',margin,footer,31,'#f3cd77',750);x.textAlign='right';text(x,'UMA ESCOLHA POR ANO',1016,footer,22,'#d7d4e0',650,425);x.textAlign='left';return c;
}
