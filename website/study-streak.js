'use strict';
// Local-only study streak and answer contributions: immutable civil dates, no account or network.
(function(root,factory){
 const api=factory();
 if(typeof module==='object'&&module.exports)module.exports=api;
 else root.NursingStreak=api;
})(typeof globalThis==='object'?globalThis:this,function(){
 const DAY_PREFIX='nursing-study-streak-day-v1:';
 const DAY_MS=86400000;
 // Durable, local-only contribution records. No answer letters or answer keys are stored here.
 // An immutable civil day accompanies the actual answer instant; later submit/reload never re-dates it.
 const ANSWER_PREFIX='nursing-study-answer-v1:';
 function answerFingerprint(q){
  let h=2166136261;const s=JSON.stringify([q.stem,q.options,q.key]);
  for(let i=0;i<s.length;i++){h^=s.charCodeAt(i);h=Math.imul(h,16777619)}
  return (h>>>0).toString(16)+'-'+s.length;
 }
 function jsonMasterId(path){return typeof path==='string'?(/^Mock-Tests\/(norcet-mains-(?:00[1-9]|0[1-9]\d|100|new-year-2027-special))-v1\.json$/.exec(path)?.[1]||null):null}
 function answerPath(path){return typeof path==='string'&&(jsonMasterId(path)||/^(?:Chapters\/[^/]+\/.+|Mock-Tests\/.+)\.md$/i.test(path))&&!/[?#%\\\u0000-\u001f]/.test(path)&&!path.split('/').some(x=>x==='..'||x==='.')}
 function validAnswerEvent(event){return event&&dayOrdinal(event.day)!==null&&Number.isFinite(event.at)&&event.at>=0}
 function captureAnswer(events,q,now=new Date()){
  if(!Object.hasOwn(events,q.id)){const day=localStudyDay(now);if(day)events[q.id]={day,at:now.getTime()}}
  return events[q.id]||null;
 }
 // Selections from versions without per-answer timestamps are not historical activity evidence.
 function restoreAnswerEvents(saved,items,selections){
  const events=Object.create(null);
  for(const q of items){const prior=saved?.[q.id];if(validAnswerEvent(prior))events[q.id]={day:prior.day,at:prior.at};
   else if(Object.hasOwn(saved||{},q.id)||['A','B','C','D'].includes(selections?.[q.id]))events[q.id]=null}
  return events;
 }
 function validAnswerRow(row,key){
  return validAnswerEvent(row)&&answerPath(row.path)&&typeof row.fingerprint==='string'&&/^[0-9a-f]+-\d+$/.test(row.fingerprint)&&typeof row.attemptId==='string'&&row.attemptId.length>0&&(!row.outcome||['correct','incorrect'].includes(row.outcome))&&key===ANSWER_PREFIX+JSON.stringify([row.day,row.path,row.fingerprint]);
 }
 function readRecordedAnswers(store){
  store=resolveStore(store);const out=[];
  try{for(let i=0;i<(store?.length||0);i++){const key=store.key(i);if(typeof key!=='string'||!key.startsWith(ANSWER_PREFIX))continue;
   try{const row=JSON.parse(store.getItem(key));if(validAnswerRow(row,key))out.push(row)}catch{}}}catch{}
  return out;
 }
 function saveAnswerEvent(path,q,event,attemptId,{store,outcome}={}){
  const paper=jsonMasterId(path);if(paper&&(!q||typeof q.id!=='string'||!q.id.startsWith(paper+'-q')||!/^(?:00[1-9]|0[1-9]\d|1[0-5]\d|160)$/.test(q.id.slice(paper.length+2))))return false;
  if(!answerPath(path)||!validAnswerEvent(event)||typeof attemptId!=='string'||!attemptId||!q||!Array.isArray(q.options)||!['A','B','C','D'].includes(q.key))return false;
  store=resolveStore(store);if(!store)return false;
  const fingerprint=answerFingerprint(q),key=ANSWER_PREFIX+JSON.stringify([event.day,path,fingerprint]);
  try{
   let prior=null;try{prior=JSON.parse(store.getItem(key))}catch{}
   if(!validAnswerRow(prior,key))prior=null;
   // One contribution per bank/question/day. An older attempt cannot overwrite later activity.
   if(prior&&(prior.at>event.at||(prior.at===event.at&&prior.attemptId!==attemptId)))return true;
   const row={day:event.day,at:event.at,path,fingerprint,attemptId};
   if(['correct','incorrect'].includes(outcome))row.outcome=outcome;
   else if(prior?.outcome)row.outcome=prior.outcome;
   const value=JSON.stringify(row);if(store.getItem(key)!==value)store.setItem(key,value);
   return store.getItem(key)===value;
  }catch{return false}
 }
 function persistAnswerEvents(path,items,events,attemptId,{store,selected,finished=false}={}){
  let saved=true;
  for(const q of items){const event=events?.[q.id];if(!validAnswerEvent(event))continue;
   const answer=selected?.[q.id],outcome=finished&&['A','B','C','D'].includes(answer)?(answer===q.key?'correct':'incorrect'):undefined;
   if(!saveAnswerEvent(path,q,event,attemptId,{store,outcome}))saved=false;
  }
  return saved;
 }
 function mergeRecordedAnswers(routine={},store){
  const rows=readRecordedAnswers(store);if(!rows.length)return routine;
  const merged={...routine,days:{...routine.days},outcomes:{...routine.outcomes},streakDeferred:{...routine.streakDeferred}};
  // Each invocation is a fresh storage snapshot. Clone touched days/banks once;
  // preserve insertion order, all untouched fields and the original inputs.
  const dayMaps=new Map(),outMaps=new Map(),deferredMaps=new Map();
  function bucket(maps,target,day){
   let state=maps.get(day);
   if(!state){state={row:target[day]={...target[day]},banks:new Map()};maps.set(day,state)}
   return state;
  }
  for(const {day,path,fingerprint,outcome} of rows){
   const d=bucket(dayMaps,merged.days,day);
   let bank=d.banks.get(path);
   if(!bank){
    // Set retains every original value and its first-occurrence position,
    // including unknown legacy entries. Only touched arrays are deduplicated.
    const set=new Set(Array.isArray(d.row[path])?d.row[path]:[]);
    bank={ids:[...set],set};d.row[path]=bank.ids;d.banks.set(path,bank);
   }
   if(!bank.set.has(fingerprint)){bank.set.add(fingerprint);bank.ids.push(fingerprint)}
   if(outcome){
    const out=bucket(outMaps,merged.outcomes,day);
    let answers=out.banks.get(path);
    if(!answers){answers=out.row[path]={...out.row[path]};out.banks.set(path,answers)}
    // Keep the original chronological application and historical precedence:
    // master rows overwrite, chapter rows fill missing/skipped outcomes only.
    if(path.startsWith('Mock-Tests/')||!answers[fingerprint]||answers[fingerprint]==='skipped')answers[fingerprint]=outcome;
   }
   if(Array.isArray(merged.streakDeferred[day]?.[path])){
    const defer=bucket(deferredMaps,merged.streakDeferred,day);
    let remove=defer.banks.get(path);
    if(!remove){remove=new Set();defer.banks.set(path,remove)}
    remove.add(fingerprint);
   }
  }
  // Filtering once is equivalent to sequential removals and leaves unrelated
  // values/other day and bank fields untouched.
  for(const {row,banks} of deferredMaps.values())for(const [path,remove] of banks)row[path]=row[path].filter(k=>!remove.has(k));
  return merged;
 }

 const ACTIONS=new Set(['answer','check-in','master-answer','timed-answer','mark-done']);
 function localStudyDay(now=new Date()){
  const d=now instanceof Date?now:new Date(now);
  if(!Number.isFinite(d.getTime()))return null;
  const y=d.getFullYear();if(y<1000||y>9999)return null;
  return [y,String(d.getMonth()+1).padStart(2,'0'),String(d.getDate()).padStart(2,'0')].join('-');
 }
 // Treat an already-recorded local day as a label, never reinterpret it as a timestamp.
 // UTC is used only to number civil dates and avoid 23/25-hour DST day arithmetic.
 function dayOrdinal(day){
  if(typeof day!=='string'||!/^\d{4}-\d{2}-\d{2}$/.test(day))return null;
  const [y,m,d]=day.split('-').map(Number);
  if(y<1000||y>9999||m<1||m>12||d<1||d>31)return null;
  const value=Date.UTC(y,m-1,d);
  const check=new Date(value);
  if(check.getUTCFullYear()!==y||check.getUTCMonth()!==m-1||check.getUTCDate()!==d)return null;
  return value/DAY_MS;
 }
 function ordinalDay(number){
  if(!Number.isSafeInteger(number))return null;
  const d=new Date(number*DAY_MS);
  if(!Number.isFinite(d.getTime())||d.getUTCFullYear()<1000||d.getUTCFullYear()>9999)return null;
  return d.toISOString().slice(0,10);
 }
 function answerCount(routine,day,forStreak=false){
  const row=routine?.days?.[day];
  if(!row||typeof row!=='object'||Array.isArray(row))return 0;
  let count=0;
  for(const [bank,ids] of Object.entries(row)){
   if(!Array.isArray(ids))continue;
   const excluded=routine?.streakDeferred?.[day]?.[bank];
   const deferred=forStreak&&Array.isArray(excluded)?new Set(excluded):null;
   count+=new Set(ids.filter(id=>typeof id==='string'&&id.trim()&&!deferred?.has(id))).size;
  }
  return count;
 }
 function resolveStore(store){
  if(store!==undefined)return store;
  try{return rootStorage()}catch{return null}
 }
 function rootStorage(){return typeof localStorage==='undefined'?null:localStorage}
 function streakStore(backing,prefix){
  const validDay=s=>dayOrdinal(s.replace(/^manual:/,''))!==null;
  const validKey=key=>typeof key==='string'&&key.startsWith(DAY_PREFIX)&&validDay(key.slice(DAY_PREFIX.length));
  const storageKey=key=>prefix+key.slice(DAY_PREFIX.length);
  return Object.freeze({
   // Translate keys lazily so scanning a long history stays linear.
   get length(){try{return backing?.length||0}catch{return 0}},
   key(index){
    const key=backing?.key(index);
    if(!key?.startsWith(prefix))return null;
    const day=key.slice(prefix.length);
    return validDay(day)?DAY_PREFIX+day:null;
   },
   getItem(key){if(!validKey(key))return null;try{return backing?.getItem(storageKey(key))??null}catch{return null}},
   removeItem(key){if(validKey(key)&&key.startsWith(DAY_PREFIX+'manual:'))backing.removeItem(storageKey(key))},
   setItem(key,value){if(!validKey(key)||value!=='1'||!backing)throw Error('Invalid study day');backing.setItem(storageKey(key),value)}
  });
 }
 function readRecordedDays(store){
  store=resolveStore(store);const days=new Set();
  try{for(let i=0;i<(store?.length||0);i++){
   const key=store.key(i);if(typeof key!=='string'||!key.startsWith(DAY_PREFIX))continue;
   const day=key.slice(DAY_PREFIX.length).replace(/^manual:/,"");
   if(dayOrdinal(day)!==null&&store.getItem(key)==='1')days.add(day);
  }}catch{/* storage can be unavailable; existing in-memory routine still works */}
  return [...days];
 }
 function recordStudyDay(kind,{store,now=new Date()}={}){
  const day=localStudyDay(now);
  if(!ACTIONS.has(kind)||!day)return {saved:false,already:false,day};
  store=resolveStore(store);
  if(!store)return {saved:false,already:false,day};
  const key=DAY_PREFIX+day;
  try{
   if(store.getItem(key)==='1')return {saved:true,already:true,day};
   // Per-day keys avoid read/modify/write loss between tabs; date labels and past days never change.
   store.setItem(key,'1');
   const saved=store.getItem(key)==='1';
   return {saved,already:false,day};
  }catch{return {saved:false,already:false,day}}
 }
 // The annual calendar and streak summary use the same actual study-day provenance.
 function studyDayOrdinals(routine,store,upperBound){
  routine=mergeRecordedAnswers(routine,store);
  const dates=new Set(readRecordedDays(store)),days=routine?.days;
  if(days&&typeof days==='object'&&!Array.isArray(days)){
   for(const day of Object.keys(days))if(dayOrdinal(day)!==null&&answerCount(routine,day,true)>0)dates.add(day);
  }
  return [...dates].map(dayOrdinal).filter(n=>n!==null&&n<=upperBound).sort((a,b)=>a-b);
 }
 function getStudyActivityYear({routine={},store,now=new Date(),year}={}){
  const today=localStudyDay(now),todayOrd=dayOrdinal(today);
  if(todayOrd===null)return {year:null,today:null,start:null,end:null,days:[],studiedDays:0,years:[]};
  const currentYear=Number(today.slice(0,4));
  const ordinals=studyDayOrdinals(routine,store,todayOrd);
  const years=[...new Set([currentYear,...(currentYear>1000?[currentYear-1]:[]),...ordinals.map(n=>Number(ordinalDay(n).slice(0,4)))])].sort((a,b)=>b-a);
  const chosen=Number.isInteger(year)&&years.includes(year)?year:currentYear;
  const start=dayOrdinal(chosen+'-01-01'),end=dayOrdinal(chosen+'-12-31');
  // Future local-day records may exist after travel. Preserve them in storage but never show unearned activity.
  const counted=new Set(ordinals);
  const days=Array.from({length:end-start+1},(_,i)=>{
   const n=start+i;return {day:ordinalDay(n),done:counted.has(n),today:n===todayOrd,future:n>todayOrd};
  });
  return {year:chosen,today,start:ordinalDay(start),end:ordinalDay(end),days,studiedDays:days.filter(d=>d.done).length,years};
 }
 function getStudyStreak({routine={},store,now=new Date()}={}){
  const today=localStudyDay(now),todayOrd=dayOrdinal(today);
  if(todayOrd===null)return {current:0,longest:0,today:null,todayDone:false,solvedToday:0,recentDays:[],travelAhead:false};
  // Accept one recorded future civil day to preserve a streak after westbound date-line travel.
  // Do not accept distant future records or invent missing days.
  const ordinals=studyDayOrdinals(routine,store,todayOrd+1);
  const unique=new Set(ordinals);let longest=0,run=0,previous=null;
  for(const n of ordinals){run=previous!==null&&n===previous+1?run+1:1;longest=Math.max(longest,run);previous=n}
  const latest=ordinals.length?ordinals[ordinals.length-1]:null;
  let current=0;
  if(latest!==null&&latest>=todayOrd-1){
   for(let n=latest;unique.has(n);n--)current++;
  }
  const recentDays=Array.from({length:7},(_,i)=>{
   const n=todayOrd-6+i;return {day:ordinalDay(n),done:unique.has(n),today:n===todayOrd};
  });
  return {current,longest,today,todayDone:unique.has(todayOrd),solvedToday:answerCount(mergeRecordedAnswers(routine,store),today),recentDays,travelAhead:latest===todayOrd+1};
 }
 function createStudyActivityCalendar(doc,countValue,countLabel){
  const make=(tag,cls,text)=>{const n=doc.createElement(tag);if(cls)n.className=cls;if(text!==undefined)n.textContent=text;return n};
  const container=make('div','streak-year'),header=make('div','streak-year-header');
  const heading=make('h4','streak-year-heading','Study activity'),pickerLabel=make('label','streak-year-picker');
  const pickerText=make('span','streak-year-sr','Activity year'),picker=make('select','streak-year-select');
  picker.setAttribute('aria-label','Activity year');pickerLabel.append(pickerText,picker);header.append(heading,pickerLabel);container.append(header);
  const range=make('p','streak-year-range');container.append(range);
  const scroll=make('div','streak-year-scroll');scroll.tabIndex=0;scroll.setAttribute('role','region');
  scroll.setAttribute('aria-label','Daily study activity calendar; scroll horizontally to see all months');
  const chart=make('div','streak-year-chart'),months=make('div','streak-year-months'),weekdays=make('div','streak-year-weekdays');
  months.setAttribute('aria-hidden','true');weekdays.setAttribute('aria-hidden','true');
  for(const [row,name] of [[1,'Mon'],[3,'Wed'],[5,'Fri']]){
   const label=make('span',null,name);label.style.gridRow=String(row);weekdays.append(label);
  }
  const list=make('ol','streak-year-grid');list.setAttribute('role','list');
  chart.append(months,weekdays,list);scroll.append(chart);container.append(scroll);
  const legend=make('p','streak-year-legend'),active=make('span','streak-year-swatch streak-year-swatch-done','✓'),empty=make('span','streak-year-swatch'),future=make('span','streak-year-swatch streak-year-swatch-future');
  for(const n of [active,empty,future])n.setAttribute('aria-hidden','true');
  legend.append(active,make('span',null,'Studied'),empty,make('span',null,'No recorded study'),future,make('span',null,'Upcoming'),make('span','streak-year-scroll-hint','Swipe or scroll to see all months'));
  container.append(legend);
  const dateLabel=new Intl.DateTimeFormat('en-IN',{weekday:'long',day:'numeric',month:'long',year:'numeric',timeZone:'UTC'});
  const rangeLabel=new Intl.DateTimeFormat('en-IN',{day:'numeric',month:'short',year:'numeric',timeZone:'UTC'});
  const monthLabels=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
  const dateObj=day=>new Date(dayOrdinal(day)*DAY_MS);
  let renderedKey=null,renderedYear=null,optionsKey=null,selectedYear=null,lastArgs=null,alignPending=false,alignCell=null,visibilityObserver=null;
  function alignCalendar(){
   if(!alignPending)return;
   if(scroll.isConnected===false){visibilityObserver?.disconnect();visibilityObserver=null;return;}
   if(!scroll.clientWidth){
    if(!visibilityObserver&&typeof ResizeObserver==='function'){
     visibilityObserver=new ResizeObserver(()=>{if(scroll.clientWidth||scroll.isConnected===false)alignCalendar()});
     visibilityObserver.observe(scroll);
    }
    return;
   }
   visibilityObserver?.disconnect();visibilityObserver=null;alignPending=false;
   if(alignCell&&scroll.scrollWidth>scroll.clientWidth&&typeof alignCell.getBoundingClientRect==='function'){
    const cell=alignCell.getBoundingClientRect(),viewport=scroll.getBoundingClientRect();
    scroll.scrollLeft=Math.max(0,Math.min(scroll.scrollWidth-scroll.clientWidth,scroll.scrollLeft+cell.left-viewport.left-scroll.clientWidth+cell.width+12));
   }else scroll.scrollLeft=0;
  }
  function draw(args){
   lastArgs=args;
   let data=getStudyActivityYear({...args,year:selectedYear});
   const nextOptions=data.years.join('|');
   if(optionsKey!==nextOptions){
    picker.replaceChildren();for(const y of data.years){const option=make('option',null,String(y));option.value=String(y);picker.append(option)}
    optionsKey=nextOptions;
   }
   picker.value=String(data.year);picker.disabled=!data.days.length;
   countLabel.textContent='Days studied'+(data.year?' · '+data.year:'');
   countValue.textContent=data.studiedDays.toLocaleString('en-IN')+' / '+data.days.length;
   countValue.setAttribute('aria-label',countValue.textContent+' days studied');
   range.textContent=data.start?rangeLabel.format(dateObj(data.start))+' – '+rangeLabel.format(dateObj(data.end)):'No recorded dates available.';
   if(data.days.some(d=>d.today))range.textContent+=' · Today: '+rangeLabel.format(dateObj(data.today));
   list.setAttribute('aria-label','Local calendar dates in '+data.year);
   const key=data.year+'|'+data.today+'|'+data.days.map(day=>day.done?'1':'0').join('');
   if(key===renderedKey){if(alignPending&&typeof requestAnimationFrame==='function')requestAnimationFrame(alignCalendar);return;}
   const align=renderedYear!==data.year;
   renderedKey=key;renderedYear=data.year;list.replaceChildren();months.replaceChildren();
   if(!data.days.length)return;
   const offset=(dateObj(data.start).getUTCDay()+6)%7;
   const weekCount=Math.ceil((offset+data.days.length)/7);
   chart.style.setProperty('--streak-week-count',String(weekCount));
   let todayCell=null;
   for(const [i,day] of data.days.entries()){
    const date=dateObj(day.day),column=Math.floor((offset+i)/7)+1,row=(offset+i)%7+1;
    if(date.getUTCDate()===1){
     const label=make('span',null,monthLabels[date.getUTCMonth()]);label.style.gridColumn=String(column);months.append(label);
    }
    const item=make('li','streak-year-day'),status=day.done?'done':day.today?'today':day.future?'future':'empty';
    item.dataset.day=day.day;item.dataset.status=status;item.style.gridColumn=String(column);item.style.gridRow=String(row);
    const label=dateLabel.format(date)+': '+(day.done?'Studied':day.future?'Upcoming':'No recorded study')+(day.today?' (today)':'');
    item.title=label;item.setAttribute('role','listitem');if(day.today){item.setAttribute('aria-current','date');todayCell=item}
    const accessible=make('span','streak-year-sr',label),check=make('span','streak-year-mark',day.done?'✓':'');
    check.setAttribute('aria-hidden','true');item.append(accessible,check);list.append(item);
   }
   // Full-width desktop starts at January. On small screens, reveal the current date rather than future December.
   // Re-renders within the same selected year preserve the learner's chosen scroll position.
   if(align||alignPending){alignPending=true;alignCell=todayCell;if(typeof requestAnimationFrame==='function')requestAnimationFrame(alignCalendar)}
  }
  picker.onchange=()=>{selectedYear=Number(picker.value);if(lastArgs)draw(lastArgs)};
  return {container,draw};
 }
 function renderStudyStreak({routine={},getRoutine,store,now,readOnly=false,annual=false}={}){
  const doc=typeof document==='object'?document:null;if(!doc)return null;
  const el=(tag,text,cls)=>{const n=doc.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n};
  const section=el('section',undefined,'study-streak');section.setAttribute('aria-label','Daily study streak');
  const title=el('h3','Daily study streak','streak-title');section.append(title);
  const counts=el('div',undefined,'streak-counts'),current=el('div',undefined,'streak-stat'),longest=el('div',undefined,'streak-stat');
  const currentValue=el('strong','0'),longestValue=el('strong','0');
  current.append(el('span','Current streak'),currentValue);longest.append(el('span','Best streak'),longestValue);counts.append(current,longest);section.append(counts);
  let year=null;
  if(readOnly&&annual){
   section.className+=' study-streak-annual';
   // A third stat keeps the selected calendar's denominator beside both streak counters.
   const studied=el('div',undefined,'streak-stat streak-year-stat'),label=el('span','Days studied'),value=el('strong','0 / 0','streak-year-count');
   studied.append(label,value);counts.append(studied);
   year=createStudyActivityCalendar(doc,value,label);
  }
  const week=year?null:el('ol',undefined,'streak-week');
  if(year)section.append(year.container);else{week.setAttribute('aria-label','Last seven local calendar days');section.append(week)}
  const detail=el('p',undefined,'streak-detail'),status=el('p',undefined,'streak-status');
  status.setAttribute('role','status');status.setAttribute('aria-live','polite');status.setAttribute('aria-atomic','true');
  const action=readOnly?null:el('button','I studied today','streak-check-in');
  section.append(detail);if(action){action.type='button';section.append(action)}section.append(status);
  const fmtDay=new Intl.DateTimeFormat('en-IN',{weekday:'short',timeZone:'UTC'});
  const fmtDate=new Intl.DateTimeFormat('en-IN',{day:'numeric',month:'short',timeZone:'UTC'});
  const dayDate=day=>new Date(dayOrdinal(day)*DAY_MS);
  const plural=n=>n+' '+(n===1?'day':'days');
  // Keep check-ins separate so undo can never delete a real answer or a legacy day.
  const backing=resolveStore(store);
  let state,manualKey,checked;
  function refresh(){
   const source=typeof getRoutine==='function'?getRoutine():routine;
   const instant=typeof now==='function'?now():now||new Date();
   state=getStudyStreak({routine:source,store,now:instant});
   currentValue.textContent=plural(state.current);longestValue.textContent=plural(state.longest);
   if(year)year.draw({routine:source,store,now:instant});
   if(week){week.replaceChildren();
   for(const day of state.recentDays){
    const item=el('li',undefined,'streak-day');item.dataset.status=day.done?'done':day.today?'today':'empty';
    if(day.today)item.setAttribute('aria-current','date');
    const text=day.done?'Studied':day.today?'Today, not yet checked in':'No recorded study';
    item.setAttribute('aria-label',fmtDay.format(dayDate(day.day))+' '+fmtDate.format(dayDate(day.day))+': '+text);
    item.append(el('span',fmtDay.format(dayDate(day.day)),'streak-weekday'),el('span',day.done?'✓':day.today?'○':'–','streak-symbol'),el('span',fmtDate.format(dayDate(day.day)),'streak-date'));
    for(const child of item.children)child.setAttribute('aria-hidden','true');
    week.append(item);
   }}
   detail.textContent=state.solvedToday.toLocaleString('en-IN')+' '+(state.solvedToday===1?'answer':'answers')+' recorded today.';
   manualKey=DAY_PREFIX+'manual:'+state.today;
   try{checked=backing?.getItem(manualKey)==='1'}catch{checked=false}
   if(action){
    action.textContent=state.todayDone?'Today counted ✓':'I studied today';
    action.setAttribute('aria-pressed',String(state.todayDone));
    action.setAttribute('aria-disabled',String(state.todayDone&&!checked));
   }
   status.textContent=checked&&!readOnly?'Tap again to undo your check-in.':state.todayDone?'Study recorded today.':state.travelAhead?'Previously recorded local study date preserved.':readOnly?'No study recorded for today.':'Answer a question or check in after studying.';
  }
  if(action)action.onclick=()=>{
   refresh();
   if(!state.today||state.todayDone&&!checked)return;
   const undo=checked;
   try{
    if(undo)backing.removeItem(manualKey);
    else backing.setItem(manualKey,'1');
    refresh();
    if(checked===undo)throw Error();
   }catch{status.textContent='Could not update your check-in on this device. Your answers are unchanged.';return}
   action.classList?.remove('streak-check-in-success');
   if(undo){
    section.querySelector?.('.study-celebration')?.remove();
    section.querySelector?.('.study-confetti')?.remove();
    status.textContent=state.todayDone?'Check-in removed. Your study activity still counts.':'Check-in removed.';
    return;
   }
   if(typeof matchMedia==='function'&&matchMedia('(prefers-reduced-motion: reduce)').matches)return;
   action.classList?.add('streak-check-in-success');
   action.addEventListener?.('animationend',()=>action.classList?.remove('streak-check-in-success'),{once:true});
   if(typeof window!=='undefined')window.JustMockAICelebrate?.(section);
  };
  // Exposed for an existing page lifecycle refresh; no global listeners are attached per render.
  section.refreshStudyStreak=refresh;refresh();
  return section;
 }
 return {DAY_PREFIX,ANSWER_PREFIX,streakStore,answerFingerprint,restoreAnswerEvents,captureAnswer,saveAnswerEvent,persistAnswerEvents,mergeRecordedAnswers,readRecordedAnswers,localStudyDay,dayOrdinal,ordinalDay,answerCount,readRecordedDays,recordStudyDay,getStudyStreak,getStudyActivityYear,renderStudyStreak};
});
