// Original winner card, with no third-party artwork or network requests.
export function makePoster(record,edition,total){
 const c=document.createElement('canvas');c.width=1080;c.height=1350;
 const x=c.getContext('2d');const bg=x.createLinearGradient(0,0,1080,1350);bg.addColorStop(0,'#102238');bg.addColorStop(1,'#291e2b');x.fillStyle=bg;x.fillRect(0,0,1080,1350);
 x.strokeStyle='#4b4d57';x.lineWidth=2;for(let i=0;i<5;i++){x.beginPath();x.arc(540,480,200+i*45,0,Math.PI*2);x.stroke()}
 x.fillStyle='#f3cc83';x.beginPath();x.arc(540,480,210,0,Math.PI*2);x.fill();
 x.fillStyle='#102238';x.textAlign='center';x.font='900 215px system-ui';x.fillText('1',540,553);
 x.fillStyle='#f3cc83';x.font='bold 54px system-ui';x.fillText('salve1.',540,112);
 x.font='700 36px system-ui';x.fillText('BATALHA FINAL  /  '+edition.toUpperCase(),540,190);
 function fit(text,y,max,size,bold=true){x.font=(bold?'800 ':'500 ')+size+'px system-ui';while(x.measureText(text).width>max&&size>24){size-=2;x.font=(bold?'800 ':'500 ')+size+'px system-ui'}if(x.measureText(text).width>max){while(text.length&&x.measureText(text+'\u2026').width>max)text=text.slice(0,-1);text+='\u2026'}x.fillText(text,540,y)}
 x.fillStyle='#f9f3e8';x.font='600 40px system-ui';x.fillText('A GRANDE CAMPE\u00c3',540,780);
 fit(record.title,880,930,76);x.fillStyle='#f3cc83';fit(record.year+(record.sub?' \u00b7 '+record.sub:''),960,900,42,false);
 x.fillStyle='#e7e2db';x.font='500 33px system-ui';x.fillText(total+' escolhas \u00b7 '+(total-1)+' duelos',540,1090);
 x.strokeStyle='#f3cc83';x.beginPath();x.moveTo(100,1170);x.lineTo(980,1170);x.stroke();
 x.fillStyle='#f3cc83';x.font='600 32px system-ui';x.fillText('salve1.faysk.dev',540,1240);
 return c;
}