// Reviewed official recordings, selected editorially, not popularity-ranked.
export const tracks=Object.freeze({
 Q323862:{year:2011,title:'Dragonborn',artist:'Jeremy Soule',video:'813-3iL5OsE',start:0},
 Q49740:{year:2011,title:'Sweden',artist:'C418',video:'5w3rRFWzjcM',start:0},
 Q810662:{year:2011,title:"Build That Wall (Zia's Theme)",artist:'Darren Korb / Ashley Barrett',video:'o3SZee4YZX8',start:0},
 Q1986744:{year:2013,title:'The Last of Us',artist:'Gustavo Santaolalla',video:'Y2UOwvUQ8L0',start:0},
 Q28451532:{year:2018,title:'First Steps',artist:'Lena Raine',video:'YehZRWg14HA',start:0},
 Q27438121:{year:2018,title:'Unshaken',artist:"D'Angelo",video:'88-sq5MFx4o',start:0},
 Q276217:{year:2001,title:'Halo',artist:"Martin O'Donnell / Michael Salvatori",spotify:'https://open.spotify.com/album/2Zatj8FPmof2YCaUeSrYDt',spotifyKind:'album'},
 Q2377:{year:2005,title:'Baba Yetu',artist:'Christopher Tin / Soweto Gospel Choir',video:'IJiHDmyhE1A',start:0,version:'Versao oficial de Calling All Dawns, nao a gravacao original do jogo'},
 Q279446:{year:2011,title:'Want You Gone',artist:'Aperture Science Psychoacoustic Laboratories',spotify:'https://open.spotify.com/album/5l1BFWphq5XiWlpbYUjrhr',spotifyKind:'album'},
 Q4267401:{year:2015,title:'The Trail',artist:'Marcin Przyby\u0142owicz',spotify:'https://open.spotify.com/track/3PTnvifdJ0MAjFNJXghuTY',spotifyKind:'track'},
 Q513867:{year:2016,title:'BFG Division',artist:'Mick Gordon',video:'Jm932Sqwf5E',start:1988,end:2494},
 Q59756366:{year:2020,title:'Out of Tartarus',artist:'Darren Korb',video:'3GRKJ87S5cI',start:438}
});
const node=(tag,text='',cls='')=>{const e=document.createElement(tag);e.textContent=text;if(cls)e.className=cls;return e};
export function trackFor(id,year){const t=tracks[id];return t?.year===year?t:null}
export function bindSoundtrack(){
 const dialog=node('dialog','','soundtrack-dialog');dialog.setAttribute('aria-labelledby','soundtrack-title');
 const head=node('div','','poster-head'),title=node('h2','Trilha sonora');title.id='soundtrack-title';
 const close=node('button','\u00d7');close.type='button';close.setAttribute('aria-label','Fechar trilha sonora');head.append(title,close);
 const info=node('p','','soundtrack-info'),note=node('p','O player do YouTube carrega somente quando voc\u00ea autoriza. A reprodu\u00e7\u00e3o depende da disponibilidade e da regi\u00e3o.','soundtrack-note');
 const slot=node('div','','soundtrack-slot'),controls=node('div','','actions'),play=node('button','Reproduzir no player'),external=node('a','Abrir no YouTube'),spotify=node('a','Spotify'),version=node('p','','soundtrack-note');
 play.type='button';external.target='_blank';external.rel='noopener noreferrer';spotify.target='_blank';spotify.rel='noopener noreferrer';controls.append(play,external,spotify);dialog.append(head,info,version,note,slot,controls);document.querySelector('main').append(dialog);
 let active=null;
 const stop=()=>{slot.replaceChildren();active=null;if(dialog.open)dialog.close()};
 dialog.addEventListener('close',()=>{if(!dialog.open){slot.replaceChildren();active=null}});close.onclick=stop;
 play.onclick=()=>{if(!active?.video||slot.children.length)return;const frame=node('iframe');frame.title=active.title+' - YouTube';frame.src='https://www.youtube-nocookie.com/embed/'+active.video+'?autoplay=1&start='+active.start+'&rel=0'+(active.end?'&end='+active.end:'');frame.referrerPolicy='strict-origin-when-cross-origin';frame.allow='autoplay; encrypted-media; picture-in-picture; fullscreen';frame.allowFullscreen=true;slot.append(frame);play.disabled=true};
 function open(id,year){const t=trackFor(id,year);if(!t)return;stop();active=t;title.textContent=t.title;info.textContent=t.artist;version.textContent=t.version||'';version.hidden=!t.version;external.hidden=play.hidden=!t.video;note.hidden=!t.video;if(t.video)external.href='https://www.youtube.com/watch?v='+t.video+(t.start?'&t='+t.start+'s':'');else external.removeAttribute('href');spotify.hidden=!t.spotify;if(t.spotify){spotify.href=t.spotify;spotify.textContent=t.spotifyKind==='album'?'Abrir album no Spotify':'Ouvir no Spotify'}else spotify.removeAttribute('href');play.disabled=false;dialog.showModal();(t.video?play:spotify).focus()}
 return {open,stop};
}

