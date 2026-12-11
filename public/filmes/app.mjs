import {historicalPosters} from './historical-posters.mjs';
import {relatedImages} from './related-images.mjs';
import {albums} from './albums.mjs';
import {catalog} from './catalog.mjs?v=6';
import {STORAGE_KEY,sanitize,round,rotate,select,summary} from './engine.mjs';
const $=id=>document.getElementById(id),years=Object.keys(catalog).sort();
let state=sanitize(catalog,null),storageOK=true;
try{state=sanitize(catalog,JSON.parse(localStorage.getItem(STORAGE_KEY)||'null'))}catch{storageOK=false}
let year=years[0];
const eras={
 '1920':['Cinema mudo','Piano, gestos e luz entre as sombras.'],
 '1930':['A era de ouro','A magia dos grandes estúdios.'],
 '1940':['Cinema em tempos de guerra','Sombras, suspense e grandes romances.'],
 '1950':['Cinema em grande escala','Cores, musicais e histórias épicas.'],
 '1960':['Cinema em transformação','Novas linguagens, novos horizontes.'],
 '1970':['Nova Hollywood','Aventura, liberdade e o nascimento dos blockbusters.'],
 '1980':['A era das fitas VHS','Neon, aventura e trilhas inesquecíveis.'],
 '1990':['Sessão de nostalgia','O cinema que marcou uma geração.'],
 '2000':['O espetáculo digital','Novos mundos nas telonas.'],
 '2010':['Cinema contemporâneo','Grandes universos e histórias de todo o mundo.'],
 '2020':['Novos horizontes','Da sala de cinema ao streaming: mundos em transformação.']
};
const posters={
  "film-1921-the-kid": {
    "src": "/filmes/posters/film-1921-the-kid.webp",
    "source": "https://commons.wikimedia.org/wiki/File:The_Kid_(1921)_poster.jpg",
    "credit": "First National / Wikimedia Commons (digitalização Heritage Auctions)",
    "width": 260,
    "height": 384
  },
  "film-1921-orphans": {
    "src": "/filmes/posters/film-1921-orphans.webp",
    "source": "https://commons.wikimedia.org/wiki/File:Orphans_of_the_Storm_1921_poster.jpg",
    "credit": "D.W. Griffith Productions / Wikimedia Commons",
    "width": 260,
    "height": 358
  },
  "film-1921-tolable-david": {
    "src": "/filmes/posters/film-1921-tolable-david.webp",
    "source": "https://commons.wikimedia.org/wiki/File:Tol%27able_David-Poster.JPG",
    "credit": "Autor desconhecido / Inspiration Pictures / Wikimedia Commons",
    "width": 260,
    "height": 387
  }
};
const tracks={
 'film-1939-wizard-oz':{title:'Over the Rainbow',artist:'Judy Garland',id:'XW5nIlIfR5s'},
 'film-1977-saturday-night':{title:"Stayin' Alive",artist:'Bee Gees',id:'fNFzfwLM72c'},
 'film-1968-west':{title:'Once Upon a Time in the West (álbum oficial)',artist:'Ennio Morricone',id:'QLnW6IBGINI'},
 'film-2002-two-towers':{title:'The Riders of Rohan',artist:'Howard Shore',id:'ZNx5uPWbBIc'},
 'film-2019-endgame':{title:'Portals',artist:'Alan Silvestri',id:'5zfu8C-Cmpo'},
 'film-1993-jurassic-park':{title:'Theme From Jurassic Park',artist:'John Williams',id:'lDlU08RU7Tk'},
 'film-1985-back-future':{title:'Back To The Future',artist:'Alan Silvestri · The Outatime Orchestra',id:'AG4Za5MOcgw'},
 'film-1994-lion-king':{title:'Circle of Life',artist:'Carmen Twillie · Lebo M.',id:'XuQoLC3iDj4'},
 'film-2010-inception':{title:'Time (ao vivo)',artist:'Hans Zimmer · The Disruptive Collective',id:'qLMRTPr2gSo'}
};
const trailers={
 'film-2014-interstellar':{title:'Interestelar — trailer original',artist:'Interstellar Movie / Paramount Movies',id:'2LqzF5WauAw'},
 'film-2022-top-gun':{title:'Top Gun: Maverick — trailer oficial',artist:'Paramount Pictures',id:'g4U4BQW9OEk'},
 'film-2022-avatar-water':{title:'Avatar: O Caminho da Água — trailer oficial',artist:'Avatar / 20th Century Studios',id:'d9MyW72ELq0'},
 'film-2022-everything':{title:'Tudo em Todo o Lugar ao Mesmo Tempo — trailer oficial',artist:'A24',id:'wxN1T1uxQ2g'}
};
const decades=[...new Set(years.map(y=>String(Math.floor(+y/10)*10)))];
let soundTrigger=null;
function genreStyle(genre){const g=genre.toLowerCase();return g.includes('ficção')?'scifi':g.includes('terror')||g.includes('suspense')?'thriller':g.includes('animação')?'animation':g.includes('faroeste')?'western':g.includes('musical')||g.includes('música')?'music':g.includes('guerra')?'war':g.includes('ação')||g.includes('aventura')?'action':g.includes('fantasia')?'fantasy':g.includes('comédia')?'comedy':'drama'}
function openSound(f,trigger,kind='sound'){
 const track=kind==='trailer'?trailers[f.id]:tracks[f.id] || albums[f.id];
 if(!track)return;
 const album=track===albums[f.id];
 soundTrigger=trigger;
 $('mediaKind').textContent=kind==='trailer'?'TRAILER OFICIAL':'TRILHA SONORA';
 $('closeSound').setAttribute('aria-label',kind==='trailer'?'Fechar trailer':'Fechar trilha');
 $('trackTitle').textContent=track.title;$('trackArtist').textContent=f.title+' · '+track.artist;
 $('trackSource').href=album?track.url:'https://www.youtube.com/watch?v='+track.id;
 $('trackSource').textContent='Abrir no '+(album?track.provider:'YouTube')+' ↗';
 const frame=el('iframe');frame.title='Player oficial: '+track.title;frame.src=album?track.embed:'https://www.youtube-nocookie.com/embed/'+track.id;
 frame.allow='encrypted-media; picture-in-picture; fullscreen';frame.allowFullscreen=true;frame.loading='eager';frame.referrerPolicy='strict-origin-when-cross-origin';
 $('soundFrame').replaceChildren(frame);$('soundDialog').showModal();$('closeSound').focus()
}
$('closeSound').onclick=()=>$('soundDialog').close();
$('soundDialog').addEventListener('close',()=>{$('soundFrame').replaceChildren();soundTrigger?.focus();soundTrigger=null});
function renderRail(){
 const decade=String(Math.floor(+year/10)*10);
 $('decadeSelect').value=decade;
 $('yearRail').replaceChildren(...years.filter(y=>y.startsWith(decade.slice(0,3))).map(y=>{
  const b=el('button',y);b.type='button';b.className='year-chip';b.setAttribute('aria-pressed',String(y===year));
  if(state.choices[y])b.dataset.saved='true';
  b.onclick=()=>move(y);return b
 }));
 const era=eras[decade]||['Cinema','Uma escolha por ano.'];
 $('eraLabel').textContent=decade+'s · '+era[0];$('eraCaption').textContent=era[1];
 $('yearCount').textContent=catalog[year].films.length+' filmes no acervo · '+round(catalog,year,state).length+' nesta sessão';
 const trailerCount=catalog[year].films.filter(f=>trailers[f.id]).length;
 const soundtrackCount=catalog[year].films.filter(f=>tracks[f.id] || albums[f.id]).length;
 $('soundCount').textContent=soundtrackCount===1?'1 trilha no acervo deste ano':soundtrackCount+' trilhas no acervo deste ano';
 if(trailerCount)$('soundCount').textContent+=' · '+trailerCount+(trailerCount===1?' trailer':' trailers');
}

function persist(){try{localStorage.setItem(STORAGE_KEY,JSON.stringify(state));storageOK=true}catch{storageOK=false}}
function el(tag,txt){const x=document.createElement(tag);if(txt!==undefined)x.textContent=txt;return x}
function render(){
 $('yearSelect').value=year;$('yearTitle').textContent=year;$('prev').disabled=year===years[0];$('next').disabled=year===years.at(-1);
 $('shuffle').disabled=catalog[year].films.length<=10;document.body.dataset.era=String(Math.floor(Number(year)/10)*10);
 const chosen=catalog[year].films.find(f=>f.id===state.choices[year]);
 $('status').textContent=(chosen?'Salvo: '+chosen.title:'Escolha um favorito.')+(storageOK?'':' · Não foi possível gravar neste navegador.');
 $('clear').hidden=!chosen;$('count').textContent=summary(catalog,state).length+'/'+years.length;
 renderRail();
 $('films').replaceChildren();
 round(catalog,year,state).forEach(f=>{
  const card=el('article');card.className='movie';card.dataset.selected=String(f.id===chosen?.id);
  const art=el('div');art.className='art';art.dataset.genre=genreStyle(f.genre);art.dataset.tone=String([...f.id].reduce((a,c)=>a+c.charCodeAt(0),0)%4);
  const motif=el('i');motif.className='genre-motif';motif.setAttribute('aria-hidden','true');art.append(motif,el('small',year+' / SALVE 1'),el('strong',f.title),el('span',f.genre));
  const album=albums[f.id];
  const museumPoster=posters[f.id] || historicalPosters[f.id];
  const related=relatedImages[f.id];
  const artwork=museumPoster || related || (album && {src:album.cover,source:album.url,credit:album.artist,width:250,height:250});
  const label=museumPoster?'Cartaz histórico':related?.label || 'Capa da trilha';
  if(artwork){
   const image=el('img');image.className='historical-poster';image.alt=label+' · '+f.title;
   if(related?.kind==='Logotipo' && !museumPoster)art.classList.add(related.darkMatte?'logo-art-dark':'logo-art');
   image.width=artwork.width;image.height=artwork.height;image.loading='lazy';image.decoding='async';
   image.addEventListener('load',()=>{art.dataset.posterReady='true'},{once:true});
   image.addEventListener('error',()=>{image.remove();delete art.dataset.posterReady},{once:true});
   art.prepend(image);image.src=artwork.src;
  }
  const info=el('div');info.className='info';const meta=el('p',f.original);meta.title=f.original;info.append(meta);
  if(artwork){
   const credit=el('a',label+' ↗');credit.className='poster-credit';credit.href=artwork.source;credit.target='_blank';credit.rel='noopener noreferrer';
   credit.title=artwork.credit;credit.setAttribute('aria-label',label+' · '+f.title+' · '+artwork.credit);info.append(credit);
   if(related?.license && !museumPoster){
    const details=el('details');details.className='art-attribution';details.append(el('summary','Créditos da imagem'));
    const license=el('a',related.license);license.href=related.licenseUrl;license.target='_blank';license.rel='noopener noreferrer';
    details.append(el('span',related.credit+' · '),license,el('small',' · Imagem redimensionada em WebP'));info.append(details);
   }
  }
  const actions=el('div');actions.className='card-actions';
  const b=el('button',f.id===chosen?.id?'✓ Salvo':'Salvar');b.type='button';b.setAttribute('aria-label','Salvar '+f.title);b.setAttribute('aria-pressed',String(f.id===chosen?.id));
  b.addEventListener('click',()=>{select(catalog,year,f.id,state);persist();render();const buttons=[...$('films').querySelectorAll('button')];buttons.find(x=>x.getAttribute('aria-label')==='Salvar '+f.title)?.focus()});
  actions.append(b);if(tracks[f.id] || albums[f.id]){const sound=el('button','♫ Trilha');sound.type='button';sound.className='sound-button';sound.setAttribute('aria-label','Ouvir trilha de '+f.title);sound.title='Ouvir trilha sonora';sound.onclick=()=>openSound(f,sound);actions.append(sound)}if(trailers[f.id]){const trailer=el('button','▶ Trailer');trailer.type='button';trailer.className='trailer-button';trailer.setAttribute('aria-label','Ver trailer de '+f.title);trailer.onclick=()=>openSound(f,trailer,'trailer');actions.append(trailer)}info.append(actions);card.append(art,info);$('films').append(card)
 });
 $('sources').replaceChildren(...catalog[year].sources.map(url=>{const li=el('li'),a=el('a',new URL(url).hostname);a.href=url;a.target='_blank';a.rel='noopener noreferrer';li.append(a);return li}));
}
function move(y){if(!years.includes(y))return;year=y;render();$('yearTitle').focus()}
years.forEach(y=>{const o=el('option',y);o.value=y;$('yearSelect').append(o)});
decades.forEach(d=>{const o=el('option',d+'s');o.value=d;$('decadeSelect').append(o)});$('decadeSelect').onchange=e=>move(years.find(y=>y.startsWith(e.target.value.slice(0,3))));
$('yearSelect').onchange=e=>move(e.target.value);$('prev').onclick=()=>move(years[years.indexOf(year)-1]);$('next').onclick=()=>move(years[years.indexOf(year)+1]);$('shuffle').onclick=()=>{rotate(catalog,year,state);persist();render()};$('clear').onclick=()=>{delete state.choices[year];persist();render();$('yearTitle').focus()};
$('collection').onclick=()=>{const rows=summary(catalog,state);$('savedCount').textContent=rows.length+' de '+years.length+' anos da prévia';$('savedList').replaceChildren(...rows.map(({year,film})=>el('li',year+' · '+film.title)));$('saved').hidden=false;document.querySelector('.game').hidden=true;$('savedTitle').focus()};
$('back').onclick=()=>{$('saved').hidden=true;document.querySelector('.game').hidden=false;$('collection').focus()};
$('share').onclick=async()=>{const rows=summary(catalog,state);if(!rows.length){$('shareStatus').textContent='Salve pelo menos um filme.';return}const text='Meu cinema no Salve 1\n'+rows.map(({year,film})=>year+' · '+film.title).join('\n')+'\nhttps://salve1.faysk.dev/filmes/';try{if(navigator.share){await navigator.share({text});$('shareStatus').textContent='Seleção compartilhada.'}else{await navigator.clipboard.writeText(text);$('shareStatus').textContent='Seleção copiada.'}}catch(e){if(e.name!=='AbortError')$('shareStatus').textContent='Não foi possível compartilhar.'}};
render();
