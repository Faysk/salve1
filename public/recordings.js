'use strict';
let recordingNotes={};
function renderRecordingNotes(y){
 const list=$('recordingList');list.replaceChildren();const notes=recordingNotes[y]||[];$('recordingReview').hidden=!notes.length;
 for(const [id,note,source,sourceLabel,alternate,alternateLabel,extra,extraLabel] of notes){
 const row=data[y]?.find(r=>r[2]===id);if(!row)continue;
 const item=el('article','','recording-note');item.append(el('strong',row[0]+' — '+row[1]),el('p',note));
 const refs=el('div','','recording-links');if(source)refs.append(link(sourceLabel+' ↗',source));if(alternate)refs.append(link(alternateLabel+' ↗',alternate));if(extra)refs.append(link(extraLabel+' ↗',extra));if(refs.children.length)item.append(refs);list.append(item)
 }
}
async function loadRecordingNotes(){try{const r=await fetch('/recording-notes.json');if(!r.ok)throw Error();recordingNotes=await r.json();renderRecordingNotes(years[index])}catch{}}
loadRecordingNotes();