/* Fixed IST practice release calendar. This is a browser UX lock, not a secure contest or ranking system. */
(function(root){
 'use strict';
 const anchor=Date.parse('2026-12-31T11:00:00+05:30'),windowMs=48*60*60*1000;
 // Explicit reviewed published identities; never auto-select held or future inventory.
 // Owner-approved one-time chronological correction. The anchor and 48-hour
 // windows stay fixed. Existing local attempts/results retain their own identity.
 // Once a corrected slot ends it is past permanently; never recycle automatically.
 const groups=Object.freeze({
  'norcet-mains-practice':Object.freeze(['mock-005','mock-006','mock-007','mock-008','mock-009','mock-010','mock-011','mock-012','mock-013']),
  'cgl-2026-tier1':Object.freeze(['cgl-2026-tier1-mock-05','cgl-2026-tier1-mock-06','cgl-2026-tier1-mock-07','cgl-2026-tier1-mock-08','cgl-2026-tier1-mock-09','cgl-2026-tier1-mock-10','cgl-2026-tier1-mock-11','cgl-2026-tier1-mock-12']),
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
 function remaining(ms){const seconds=Number.isFinite(ms)?Math.max(0,Math.ceil(ms/1000)):0,d=Math.floor(seconds/86400),h=Math.floor(seconds%86400/3600),m=Math.floor(seconds%3600/60),s=seconds%60,pad=n=>String(n).padStart(2,'0');return(d?d+'d ':'')+((d||h)?(d?pad(h):h)+'h ':'')+((d||h)?pad(m):m)+'m '+pad(s)+'s';}
 function description(slot,now=Date.now()){
  if(slot.phase==='live')return 'Ends in '+remaining(slot.end-now)+' · Ends '+date(slot.end);
  if(slot.phase==='upcoming')return 'Starts in '+remaining(slot.start-now)+' · Opens '+date(slot.start);
  return slot.scheduled?'Ended '+date(slot.end)+' · Available for practice':'Available for practice';
 }
 function badge(doc,group,id){
  const el=doc.createElement('p');el.className='practice-window';el.dataset.practiceGroup=group;el.dataset.practiceId=id;paint(el);return el;
 }
 function piece(doc,tag,cls){const el=doc.createElement(tag);el.className=cls;return el;}
 function lockIcon(doc){
  const ns='http://www.w3.org/2000/svg',svg=doc.createElementNS(ns,'svg');
  svg.setAttribute('viewBox','0 0 24 24');svg.setAttribute('width','16');svg.setAttribute('height','16');svg.setAttribute('fill','none');svg.setAttribute('stroke','currentColor');svg.setAttribute('stroke-width','1.8');svg.setAttribute('stroke-linecap','round');svg.setAttribute('stroke-linejoin','round');svg.setAttribute('aria-hidden','true');svg.setAttribute('focusable','false');svg.classList.add('practice-lock-icon');
  const body=doc.createElementNS(ns,'rect');for(const [k,v] of Object.entries({x:'5',y:'10',width:'14',height:'11',rx:'3'}))body.setAttribute(k,v);
  const shackle=doc.createElementNS(ns,'path');shackle.setAttribute('d','M8 10V7a4 4 0 0 1 8 0v3M12 14v3');svg.append(body,shackle);return svg;
 }
 function renderBadge(el,slot){
  const doc=el.ownerDocument;el.dataset.practicePhase=slot.phase;el.hidden=slot.phase==='past'&&!slot.scheduled;
  if(slot.phase==='past'){el.textContent=slot.scheduled?'Ended '+date(slot.end):'';return;}
  const status=piece(doc,'span','practice-window-status');status.dataset.practiceStatus=slot.phase;
  if(slot.phase==='upcoming')status.append(lockIcon(doc),'Locked');
  else {const dot=piece(doc,'span','practice-live-dot');dot.setAttribute('aria-hidden','true');status.append(dot,'LIVE');}
  const counter=piece(doc,'span','practice-window-countdown');counter.dataset.practiceCountdown='true';counter.setAttribute('aria-hidden','true');
  const context=piece(doc,'span','practice-window-date'),time=doc.createElement('time'),boundary=slot.phase==='upcoming'?slot.start:slot.end;
  time.dateTime=new Date(boundary).toISOString();time.textContent=date(boundary);context.append(slot.phase==='upcoming'?'Opens ':'Ends ',time);
  el.replaceChildren(status,' ',counter,' ',context);
 }
 function paint(el,now=Date.now()){
  const slot=state(el.dataset.practiceGroup,el.dataset.practiceId,now);
  if(el.dataset.practicePhase!==slot.phase||(slot.phase!=='past'&&!el.querySelector('[data-practice-countdown]')))renderBadge(el,slot);
  const counter=el.querySelector('[data-practice-countdown]');
  if(counter){const copy=(slot.phase==='upcoming'?'Starts in '+remaining(slot.start-now):'Ends in '+remaining(slot.end-now));if(counter.textContent!==copy)counter.textContent=copy;}
  return slot.phase;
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
 const api=Object.freeze({anchor,windowMs,groups,state,partition,description,badge,refreshBadge:paint,watch,formatDate:date,canStart:(g,id,now)=>state(g,id,now).phase!=='upcoming'});
 if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.SarkariPePracticeSchedule=api;
})(typeof window==='undefined'?globalThis:window);
