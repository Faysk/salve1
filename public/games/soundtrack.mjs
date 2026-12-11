// Reviewed official recordings, selected editorially, not popularity-ranked.
export const tracks=Object.freeze({
 Q323862:{year:2011,title:'Dragonborn',artist:'Jeremy Soule',video:'813-3iL5OsE',start:0},
 Q49740:{year:2011,title:'Sweden',artist:'C418',video:'5w3rRFWzjcM',start:0},
 Q810662:{year:2011,title:"Build That Wall (Zia's Theme)",artist:'Darren Korb / Ashley Barrett',video:'o3SZee4YZX8',start:0},
 Q1986744:{year:2013,title:'The Last of Us',artist:'Gustavo Santaolalla',video:'Y2UOwvUQ8L0',start:0},
 Q28451532:{year:2018,title:'First Steps',artist:'Lena Raine',video:'YehZRWg14HA',start:0},
 Q27438121:{year:2018,title:'Unshaken',artist:"D'Angelo",video:'88-sq5MFx4o',start:0},
 Q59756366:{year:2020,title:'Out of Tartarus',artist:'Darren Korb',video:'3GRKJ87S5cI',start:438}
});
const node=(tag,text='',cls='')=>{const e=document.createElement(tag);e.textContent=text;if(cls)e.className=cls;return e};
export function trackFor(id,year){const t=tracks[id];return t?.year===year?t:null}
export function bindSoundtrack(){
 const dialog=node('dialog','','soundtrack-dialog');dialog.setAttribute('aria-labelledby','soundtrack-title');
 const head=node('div','','poster-head'),title=node('h2','Trilha sonora');title.id='soundtrack-title';
 const close=node('button','\u00d7');close.type='button';close.setAttribute('aria-label','Fechar trilha sonora');head.append(title,close);
 const info=node('p','','soundtrack-info'),note=node('p','O player do YouTube carrega somente quando voc\u00ea autoriza. A reprodu\u00e7\u00e3o depende da disponibilidade e da regi\u00e3o.','soundtrack-note');
 const slot=node('div','','soundtrack-slot'),controls=node('div','','actions'),play=node('button','Reproduzir no player'),external=node('a','Abrir no YouTube');
 play.type='button';external.target='_blank';external.rel='noopener noreferrer';controls.append(play,external);dialog.append(head,info,note,slot,controls);document.querySelector('main').append(dialog);
 let active=null;
 const stop=()=>{slot.replaceChildren();active=null;if(dialog.open)dialog.close()};
 dialog.addEventListener('close',()=>{if(!dialog.open){slot.replaceChildren();active=null}});close.onclick=stop;
 play.onclick=()=>{if(!active||slot.children.length)return;const frame=node('iframe');frame.title=active.title+' - YouTube';frame.src='https://www.youtube-nocookie.com/embed/'+active.video+'?autoplay=1&start='+active.start+'&rel=0';frame.referrerPolicy='strict-origin-when-cross-origin';frame.allow='autoplay; encrypted-media; picture-in-picture; fullscreen';frame.allowFullscreen=true;slot.append(frame);play.disabled=true};
 function open(id,year){const t=trackFor(id,year);if(!t)return;stop();active=t;title.textContent=t.title;info.textContent=t.artist;external.href='https://www.youtube.com/watch?v='+t.video+(t.start?'&t='+t.start+'s':'');play.disabled=false;dialog.showModal();play.focus()}
 return {open,stop};
}

