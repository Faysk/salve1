'use strict';
let lastAnimatedYear=null;
function animateRound(y){
 const prev=lastAnimatedYear;lastAnimatedYear=y;
 if(prev===null||prev===y||matchMedia('(prefers-reduced-motion: reduce)').matches)return;
 const direction=y>prev?1:-1,decadeChanged=Math.floor(prev/10)!==Math.floor(y/10);
 const title=$('year');title.getAnimations().forEach(a=>a.cancel());
 title.animate([{opacity:.55,transform:'translateX('+direction*8+'px)'},{opacity:1,transform:'none'}],{duration:220,easing:'ease-out'});
 if(decadeChanged){const motif=$('eraMotif');motif.getAnimations().forEach(a=>a.cancel());motif.animate([{opacity:.4,transform:'scale(.88)'},{opacity:1,transform:'none'}],{duration:300,easing:'ease-out'})}
}
function playChoiceFeedback(y,card,previous){
 if(previous===selected[y])return;
 const ys=years.filter(n=>Math.floor(n/10)===Math.floor(y/10)),completed=ys.every(n=>selected[n]),all=years.every(n=>selected[n]);
 if(!previous&&completed){$('status').textContent=all?'Trilha completa! 77 músicas salvas.':'Década completa! '+ys.length+' de '+ys.length+' músicas salvas.'}
 if(!matchMedia('(prefers-reduced-motion: reduce)').matches){card.classList.remove('celebrate');void card.offsetWidth;card.classList.add('celebrate')}
}
function syncChoiceStamps(){
 for(const card of $('tracks').children){
  const chosen=card.classList.contains('selected'),media=card.querySelector('.media');let stamp=media.querySelector('.choice-stamp');
  if(chosen&&!stamp){stamp=el('span','✓ SALVA','choice-stamp');stamp.setAttribute('aria-hidden','true');media.append(stamp)}
  if(!chosen&&stamp)stamp.remove()
 }
}