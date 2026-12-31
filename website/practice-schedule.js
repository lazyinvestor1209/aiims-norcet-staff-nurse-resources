/* Fixed IST practice release calendar. This is a browser UX lock, not a secure contest or ranking system. */
(function(root){
 'use strict';
 const anchor=Date.parse('2026-12-31T11:00:00+05:30'),windowMs=48*60*60*1000;
 // Explicit reviewed published identities; never auto-select held or future inventory.
 const groups=Object.freeze({
  'norcet-mains-practice':Object.freeze(['mock-010','mock-011','mock-012','mock-013']),
  'cgl-2026-tier1':Object.freeze(['cgl-2026-tier1-mock-09','cgl-2026-tier1-mock-10','cgl-2026-tier1-mock-11','cgl-2026-tier1-mock-12']),
  'chsl-2026-tier1':Object.freeze(['chsl-2026-tier1-mock-05','chsl-2026-tier1-mock-06','chsl-2026-tier1-mock-07']),
  'mts-2025-cbe':Object.freeze(['mts-2025-cbe-mock-03'])
 });
 function state(group,id,now=Date.now()){
  const index=Object.hasOwn(groups,group)?groups[group].indexOf(id):-1;
  if(index<0)return {phase:'past',scheduled:false};
  const start=anchor+index*windowMs,end=start+windowMs;
  return {phase:!Number.isFinite(now)||now<start?'upcoming':now<end?'live':'past',scheduled:true,start,end};
 }
 function partition(records,identify,now=Date.now()){
  const out={live:[],upcoming:[],past:[]};
  for(const record of records){const [group,id]=identify(record),slot=state(group,id,now);out[slot.phase].push({record,slot,id});}
  for(const phase of ['live','upcoming'])out[phase].sort((a,b)=>a.slot.start-b.slot.start||String(a.id).localeCompare(String(b.id)));
  out.past.sort((a,b)=>(b.slot.end||0)-(a.slot.end||0)||String(b.id).localeCompare(String(a.id),undefined,{numeric:true}));
  return out;
 }
 const dateFormat=new Intl.DateTimeFormat('en-IN',{timeZone:'Asia/Kolkata',day:'numeric',month:'short',year:'numeric',hour:'numeric',minute:'2-digit',hour12:true});
 const date=ms=>dateFormat.format(new Date(ms))+' IST';
 function remaining(ms){const mins=Math.max(0,Math.ceil(ms/60000)),d=Math.floor(mins/1440),h=Math.floor(mins%1440/60),m=mins%60;return (d?d+'d ':'')+(h?h+'h ':'')+m+'m';}
 function description(slot,now=Date.now()){
  if(slot.phase==='live')return 'Ends in '+remaining(slot.end-now)+' · Ends '+date(slot.end);
  if(slot.phase==='upcoming')return 'Starts in '+remaining(slot.start-now)+' · Opens '+date(slot.start);
  return slot.scheduled?'Ended '+date(slot.end)+' · Available for practice':'Available for practice';
 }
 function badge(doc,group,id){
  const el=doc.createElement('p');el.className='practice-window';el.dataset.practiceGroup=group;el.dataset.practiceId=id;paint(el);return el;
 }
 function paint(el,now=Date.now()){
  const slot=state(el.dataset.practiceGroup,el.dataset.practiceId,now),copy=description(slot,now);if(el.dataset.practicePhase!==slot.phase)el.dataset.practicePhase=slot.phase;
  if(el.textContent!==copy)el.textContent=copy;return slot.phase;
 }
 // Update time copy in place. Rebuild only if a slot changes phase, on a
 // mounted idle catalogue; never repaint an active attempt or open dialog.
 function watch(container,onChange,{canRefresh=()=>true}={}){
  let timer=null,disposed=false,pending=false;
  function stop(){disposed=true;if(timer!==null)clearInterval(timer);root.document?.removeEventListener('visibilitychange',tick);}
  function tick(){if(disposed)return;if(!container.isConnected){stop();return;}if(root.document?.visibilityState==='hidden')return;
   const now=Date.now();for(const el of container.querySelectorAll('[data-practice-group][data-practice-id]')){const old=el.dataset.practicePhase;if(paint(el,now)!==old)pending=true;}
   if(pending&&canRefresh()){pending=false;onChange();}
  }
  timer=setInterval(tick,1000);root.document?.addEventListener('visibilitychange',tick);return stop;
 }
 const api=Object.freeze({anchor,windowMs,groups,state,partition,description,badge,watch,formatDate:date,canStart:(g,id,now)=>state(g,id,now).phase!=='upcoming'});
 if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.SarkariPePracticeSchedule=api;
})(typeof window==='undefined'?globalThis:window);
