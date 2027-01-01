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
  'cgl-2026-tier1':Object.freeze(['cgl-2026-tier1-mock-05','cgl-2026-tier1-mock-06','cgl-2026-tier1-mock-07','cgl-2026-tier1-mock-08','cgl-2026-tier1-mock-09','cgl-2026-tier1-mock-10','cgl-2026-tier1-mock-11','cgl-2026-tier1-mock-12','cgl-2026-tier1-mock-15','cgl-2026-tier1-mock-16','cgl-2026-tier1-mock-17']),
  'chsl-2026-tier1':Object.freeze(['chsl-2026-tier1-mock-05','chsl-2026-tier1-mock-06','chsl-2026-tier1-mock-07','chsl-2026-tier1-mock-09','chsl-2026-tier1-mock-10','chsl-2026-tier1-mock-11']),
  'cpo-2026-paper1':Object.freeze(['cpo-2026-paper1-mock-02','cpo-2026-paper1-mock-03']),
  'mts-2025-cbe':Object.freeze(['mts-2025-cbe-mock-03','mts-2025-cbe-mock-04','mts-2025-cbe-mock-05'])
 });
 // Reserved identities are inert until every exact paper/deployment gate is approved.
 // They must never be inserted into a regular 48-hour group.
 const SPECIAL_ID='new-year-special-2027',specialWindowMs=5*24*60*60*1000;
 const specialCandidates=Object.freeze([
  Object.freeze({group:'norcet-mains-practice',id:'norcet-mains-new-year-2027-special',family:'nursing',questions:160,minutes:180,marks:160}),
  Object.freeze({group:'cgl-2026-tier1',id:'cgl-2026-tier1-mock-14',family:'ssc',questions:100,minutes:60,marks:200}),
  Object.freeze({group:'chsl-2026-tier1',id:'chsl-2026-tier1-mock-08',family:'ssc',questions:100,minutes:60,marks:200}),
  Object.freeze({group:'mts-2025-cbe',id:'mts-2025-cbe-new-year-2027',family:'ssc',questions:90,minutes:90,marks:270}),
  Object.freeze({group:'cpo-2026-paper1',id:'cpo-2026-paper1-new-year-2027',family:'ssc',questions:100,minutes:60,marks:100})
 ]);
 // HELD. This value may be replaced only by an independently reviewed,
 // build-verified release after all five native papers, language policies,
 // checks, deployment proof and explicit future IST window are approved.
 // Do not populate it from URL/localStorage, external data, or a timer.
 // Prospective owner-approved stage-2 candidate. Evidence flags attest exact source/admission and native preview checks, not production deployment; fresh CI/provider verification remains required before merge.
 const SPECIAL_RELEASE={"eventId":"new-year-special-2027","start":"2027-01-01T11:00:00+05:30","end":"2027-01-06T11:00:00+05:30","approvedAt":"2026-12-31T19:43:31Z","verifiedAt":"2026-12-31T21:47:33Z","integrationCommit":"99a8623793f36d4dcdf1c8d964aa302fc6bc2df4","admissions":[{"group":"norcet-mains-practice","id":"norcet-mains-new-year-2027-special","route":"/norcet/mock-tests/norcet-mains-new-year-2027-special/","resultRoute":"/norcet/mock-tests/norcet-mains-new-year-2027-special/result/","questions":160,"minutes":180,"marks":160,"manifestSha256":"8755443d7ce41b7000ccb3584349084bc9012ed19062b4a0ef63403e0593c6f4","paperSha256":"f660c4339c3e023a28935999e8f60931356b0acda33cdd1cf4634a99d96069cf","reviewCommit":"8df2c2c3327ef16ee9b3023283098e0ff9bd18cf","reviewed":true,"nativeVerified":true,"languageVerified":true,"scoringVerified":true,"releaseVerified":true},{"group":"cgl-2026-tier1","id":"cgl-2026-tier1-mock-14","route":"/ssc/mock-tests/cgl-2026-tier1-mock-14/","resultRoute":"/ssc/mock-tests/cgl-2026-tier1-mock-14/result/","questions":100,"minutes":60,"marks":200,"manifestSha256":"d71518df1adbe13373da93fd544a948df921a699296d83f2549c12bbcc059041","paperSha256":"8c18a3793695e07534e13097fc5cfa629a9347bfeab08de8afdd08b43838c34e","reviewCommit":"1646ad36950ee38597b24f24a3427bdbbe747e4f","reviewed":true,"nativeVerified":true,"languageVerified":true,"scoringVerified":true,"releaseVerified":true},{"group":"chsl-2026-tier1","id":"chsl-2026-tier1-mock-08","route":"/ssc/mock-tests/chsl-2026-tier1-mock-08/","resultRoute":"/ssc/mock-tests/chsl-2026-tier1-mock-08/result/","questions":100,"minutes":60,"marks":200,"manifestSha256":"c0cc05497a8b1229a86bbdd707a16f528158f048aa69a77131a71a2c988a2650","paperSha256":"dc8e604a6043dae0f31d03fc58f2d2e14ce53de31af3d52dbc9e8f1aee15a5f4","reviewCommit":"1646ad36950ee38597b24f24a3427bdbbe747e4f","reviewed":true,"nativeVerified":true,"languageVerified":true,"scoringVerified":true,"releaseVerified":true},{"group":"mts-2025-cbe","id":"mts-2025-cbe-new-year-2027","route":"/ssc/mock-tests/mts-2025-cbe-new-year-2027/","resultRoute":"/ssc/mock-tests/mts-2025-cbe-new-year-2027/result/","questions":90,"minutes":90,"marks":270,"manifestSha256":"f4b31825b4c86725b44cdde8387cd261ed3fc3a5b3b758db17c477aad801d9d2","paperSha256":"cbe07e751b4d399520d457579fbc414ad215530354aec5de2313292df7263611","reviewCommit":"d9f815380578477a5bcd6d89a9553b913b0c33fe","reviewed":true,"nativeVerified":true,"languageVerified":true,"scoringVerified":true,"releaseVerified":true},{"group":"cpo-2026-paper1","id":"cpo-2026-paper1-new-year-2027","route":"/ssc/mock-tests/cpo-2026-paper1-new-year-2027/","resultRoute":"/ssc/mock-tests/cpo-2026-paper1-new-year-2027/result/","questions":100,"minutes":60,"marks":100,"manifestSha256":"6ce0c6d002537ef290576497f654ec4afd868c3e772ffed5b0c303918da02007","paperSha256":"c8488937333f99d520da7f51790133b7d566369e57b97e2c2286a780be0bc82b","reviewCommit":"d9f815380578477a5bcd6d89a9553b913b0c33fe","reviewed":true,"nativeVerified":true,"languageVerified":true,"scoringVerified":true,"releaseVerified":true}]};
 const hex64=v=>typeof v==='string'&&/^[a-f0-9]{64}$/.test(v);
 const hex40=v=>typeof v==='string'&&/^[a-f0-9]{40}$/.test(v);
 function exactKeys(value,names){
  return value!==null&&typeof value==='object'&&!Array.isArray(value)
    &&Object.keys(value).sort().join('|')===names.slice().sort().join('|');
 }
 function nativeSpecialRoute(row,result=false){
  return '/'+(row.family==='nursing'?'norcet':'ssc')+'/mock-tests/'+row.id+'/'+(result?'result/':'');
 }
 function validateSpecialRelease(release){
  if(!exactKeys(release,['eventId','start','end','approvedAt','verifiedAt','integrationCommit','admissions']))return null;
  if(release.eventId!==SPECIAL_ID||!hex40(release.integrationCommit)||!Array.isArray(release.admissions)||release.admissions.length!==specialCandidates.length)return null;
  const ist=x=>typeof x==='string'&&/^2027-01-[0-9]{2}T[0-9]{2}:[0-9]{2}:00\+05:30$/.test(x);
  if(!ist(release.start)||!ist(release.end))return null;
  const start=Date.parse(release.start),end=Date.parse(release.end);
  const timestamp=x=>typeof x==='string'&&/^202[67]-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,3})?(?:Z|\+05:30)$/.test(x);
  if(!timestamp(release.approvedAt)||!timestamp(release.verifiedAt))return null;
  const approved=Date.parse(release.approvedAt),verified=Date.parse(release.verifiedAt);
  if(![start,end,approved,verified].every(Number.isFinite)||end-start!==specialWindowMs||start<Date.parse('2027-01-01T11:00:00+05:30')||Math.max(approved,verified)>=start)return null;
  if(Object.values(groups).some(ids=>specialCandidates.some(row=>ids.includes(row.id))))return null;
  for(const row of specialCandidates){
   const matches=release.admissions.filter(x=>x?.id===row.id);
   if(matches.length!==1)return null;
   const item=matches[0];
   if(!exactKeys(item,['group','id','route','resultRoute','questions','minutes','marks','manifestSha256','paperSha256','reviewCommit','reviewed','nativeVerified','languageVerified','scoringVerified','releaseVerified']))return null;
   if(item.group!==row.group||item.route!==nativeSpecialRoute(row)||item.resultRoute!==nativeSpecialRoute(row,true)
     ||item.questions!==row.questions||item.minutes!==row.minutes||item.marks!==row.marks
     ||!hex64(item.manifestSha256)||!hex64(item.paperSha256)||!hex40(item.reviewCommit)
     ||!['reviewed','nativeVerified','languageVerified','scoringVerified','releaseVerified'].every(key=>item[key]===true))return null;
  }
  return Object.freeze({eventId:SPECIAL_ID,start,end});
 }
 function makeCalendar(release){
 const special=validateSpecialRelease(release);
 function state(group,id,now=Date.now()){
  const candidate=specialCandidates.find(x=>x.id===id);
  if(candidate){
   if(!special||candidate.group!==group)return {phase:'held',scheduled:false,special:true};
   const {start,end,eventId}=special;
   return {phase:!Number.isFinite(now)||now<start?'upcoming':now<end?'live':'past',scheduled:true,special:true,eventId,start,end};
  }
  const index=Object.hasOwn(groups,group)?groups[group].indexOf(id):-1;
  if(index<0)return {phase:'past',scheduled:false};
  const start=anchor+index*windowMs,end=start+windowMs;
  return {phase:!Number.isFinite(now)||now<start?'upcoming':now<end?'live':'past',scheduled:true,start,end};
 }
 function partition(records,identify,now=Date.now()){
  const out={live:[],upcoming:[],past:[]};
  const specialCounts=new Map();
  for(const record of records){const [,id]=identify(record);if(specialCandidates.some(x=>x.id===id))specialCounts.set(id,(specialCounts.get(id)||0)+1);}
  for(const record of records){const [group,id]=identify(record),slot=state(group,id,now);if(slot.phase==='held'||slot.special&&specialCounts.get(id)!==1)continue;out[slot.phase].push({record,slot,id});}
  for(const phase of ['live','upcoming'])out[phase].sort((a,b)=>a.slot.start-b.slot.start||Number(Boolean(a.slot.special))-Number(Boolean(b.slot.special))||String(a.id).localeCompare(String(b.id)));
  out.past.sort((a,b)=>(b.slot.end||0)-(a.slot.end||0)||String(b.id).localeCompare(String(a.id),undefined,{numeric:true}));
  return out;
 }
 const dateFormat=new Intl.DateTimeFormat('en-IN',{timeZone:'Asia/Kolkata',day:'numeric',month:'short',year:'numeric',hour:'numeric',minute:'2-digit',hour12:true});
 const date=ms=>dateFormat.format(new Date(ms))+' IST';
 function remaining(ms){const seconds=Number.isFinite(ms)?Math.max(0,Math.ceil(ms/1000)):0,d=Math.floor(seconds/86400),h=Math.floor(seconds%86400/3600),m=Math.floor(seconds%3600/60),s=seconds%60,pad=n=>String(n).padStart(2,'0');return(d?d+'d ':'')+((d||h)?(d?pad(h):h)+'h ':'')+((d||h)?pad(m):m)+'m '+pad(s)+'s';}
 function description(slot,now=Date.now()){
  if(slot.phase==='held')return 'Release unavailable';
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
  const doc=el.ownerDocument;el.dataset.practicePhase=slot.phase;
  el.hidden=slot.phase==='held'||slot.phase==='past'&&!slot.scheduled;
  el.classList.toggle('practice-special',Boolean(slot.special&&slot.scheduled));
  if(slot.special&&slot.scheduled)el.dataset.practiceSpecial='new-year';else delete el.dataset.practiceSpecial;
  if(slot.phase==='held'){el.textContent='';return;}
  const festive=slot.special?piece(doc,'span','practice-special-label'):null;
  if(festive)festive.textContent='New Year Special 2027';
  if(slot.phase==='past'){const note=slot.scheduled?'Ended '+date(slot.end):'';el.replaceChildren(...(festive?[festive,' ']:[]),note);return;}
  const status=piece(doc,'span','practice-window-status');status.dataset.practiceStatus=slot.phase;
  if(slot.phase==='upcoming')status.append(lockIcon(doc),'Locked');
  else {const dot=piece(doc,'span','practice-live-dot');dot.setAttribute('aria-hidden','true');status.append(dot,'LIVE');}
  const counter=piece(doc,'span','practice-window-countdown');counter.dataset.practiceCountdown='true';counter.setAttribute('aria-hidden','true');
  const context=piece(doc,'span','practice-window-date'),time=doc.createElement('time'),boundary=slot.phase==='upcoming'?slot.start:slot.end;
  time.dateTime=new Date(boundary).toISOString();time.textContent=date(boundary);context.append(slot.phase==='upcoming'?'Opens ':'Ends ',time);
  el.replaceChildren(...(festive?[festive,' ']:[]),status,' ',counter,' ',context);
 }
 function paint(el,now=Date.now()){
  const slot=state(el.dataset.practiceGroup,el.dataset.practiceId,now);
  if(el.dataset.practicePhase!==slot.phase||((slot.phase==='live'||slot.phase==='upcoming')&&!el.querySelector('[data-practice-countdown]')))renderBadge(el,slot);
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
 const api=Object.freeze({anchor,windowMs,groups,specialCandidates,specialWindowMs,state,partition,description,badge,refreshBadge:paint,watch,formatDate:date,canStart:(g,id,now)=>!['upcoming','held'].includes(state(g,id,now).phase)});
 return api;
 }
 const api=makeCalendar(SPECIAL_RELEASE);
 if(typeof module!=='undefined'&&module.exports)module.exports=Object.freeze({...api,makeTestCalendar:makeCalendar,nativeSpecialRoute,validateSpecialRelease});else root.SarkariPePracticeSchedule=api;
})(typeof window==='undefined'?globalThis:window);
