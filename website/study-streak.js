'use strict';
// Local-only study streak: immutable civil dates, no account, network or question identity data.
(function(root,factory){
 const api=factory();
 if(typeof module==='object'&&module.exports)module.exports=api;
 else root.NursingStreak=api;
})(typeof globalThis==='object'?globalThis:this,function(){
 const DAY_PREFIX='nursing-study-streak-day-v1:';
 const DAY_MS=86400000;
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
 function readRecordedDays(store){
  store=resolveStore(store);const days=[];
  try{for(let i=0;i<(store?.length||0);i++){
   const key=store.key(i);if(typeof key!=='string'||!key.startsWith(DAY_PREFIX))continue;
   const day=key.slice(DAY_PREFIX.length);
   if(dayOrdinal(day)!==null&&store.getItem(key)==='1')days.push(day);
  }}catch{/* storage can be unavailable; existing in-memory routine still works */}
  return days;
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
 function getStudyStreak({routine={},store,now=new Date()}={}){
  const today=localStudyDay(now),todayOrd=dayOrdinal(today);
  if(todayOrd===null)return {current:0,longest:0,today:null,todayDone:false,solvedToday:0,recentDays:[],travelAhead:false};
  const dates=new Set(readRecordedDays(store));
  const days=routine?.days;
  if(days&&typeof days==='object'&&!Array.isArray(days)){
   for(const day of Object.keys(days))if(dayOrdinal(day)!==null&&answerCount(routine,day,true)>0)dates.add(day);
  }
  // Accept one recorded future civil day to preserve a streak after westbound date-line travel.
  // Do not accept distant future records or invent missing days.
  const ordinals=[...dates].map(dayOrdinal).filter(n=>n!==null&&n<=todayOrd+1).sort((a,b)=>a-b);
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
  return {current,longest,today,todayDone:unique.has(todayOrd),solvedToday:answerCount(routine,today),recentDays,travelAhead:latest===todayOrd+1};
 }
 function renderStudyStreak({routine={},getRoutine,store,now,readOnly=false}={}){
  const doc=typeof document==='object'?document:null;if(!doc)return null;
  const el=(tag,text,cls)=>{const n=doc.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n};
  const section=el('section',undefined,'study-streak');section.setAttribute('aria-label','Daily study streak');
  const title=el('h3','Daily study streak','streak-title');section.append(title);
  const counts=el('div',undefined,'streak-counts'),current=el('div',undefined,'streak-stat'),longest=el('div',undefined,'streak-stat');
  const currentValue=el('strong','0'),longestValue=el('strong','0');
  current.append(el('span','Current streak'),currentValue);longest.append(el('span','Best streak'),longestValue);counts.append(current,longest);section.append(counts);
  const week=el('ol',undefined,'streak-week');week.setAttribute('aria-label','Last seven local calendar days');section.append(week);
  const detail=el('p',undefined,'streak-detail'),status=el('p',undefined,'streak-status');
  status.setAttribute('role','status');status.setAttribute('aria-live','polite');status.setAttribute('aria-atomic','true');
  const action=readOnly?null:el('button','I studied today','streak-check-in');
  section.append(detail);if(action){action.type='button';section.append(action)}section.append(status);
  const fmtDay=new Intl.DateTimeFormat('en-IN',{weekday:'short',timeZone:'UTC'});
  const fmtDate=new Intl.DateTimeFormat('en-IN',{day:'numeric',month:'short',timeZone:'UTC'});
  const dayDate=day=>new Date(dayOrdinal(day)*DAY_MS);
  const plural=n=>n+' '+(n===1?'day':'days');
  let state;
  function refresh(){
   const source=typeof getRoutine==='function'?getRoutine():routine;
   state=getStudyStreak({routine:source,store,now:typeof now==='function'?now():now||new Date()});
   currentValue.textContent=plural(state.current);longestValue.textContent=plural(state.longest);
   week.replaceChildren();
   for(const day of state.recentDays){
    const item=el('li',undefined,'streak-day');item.dataset.status=day.done?'done':day.today?'today':'empty';
    if(day.today)item.setAttribute('aria-current','date');
    const text=day.done?'Studied':day.today?'Today, not yet checked in':'No recorded study';
    item.setAttribute('aria-label',fmtDay.format(dayDate(day.day))+' '+fmtDate.format(dayDate(day.day))+': '+text);
    item.append(el('span',fmtDay.format(dayDate(day.day)),'streak-weekday'),el('span',day.done?'✓':day.today?'○':'–','streak-symbol'),el('span',fmtDate.format(dayDate(day.day)),'streak-date'));
    for(const child of item.children)child.setAttribute('aria-hidden','true');
    week.append(item);
   }
   detail.textContent=state.solvedToday.toLocaleString('en-IN')+' '+(state.solvedToday===1?'answer':'answers')+' recorded today.';
   if(action){action.textContent=state.todayDone?'Today counted ✓':'I studied today';action.setAttribute('aria-disabled',String(state.todayDone))}
   status.textContent=readOnly?(state.todayDone?'Study recorded today.':state.travelAhead?'Previously recorded local study date preserved.':'No study recorded for today.'):state.todayDone?'You studied today. Keep your routine going at your own pace.':state.travelAhead?'Your previously recorded study date is preserved. Check in after studying on your local date.':state.current?'Study a question or check in after studying to keep your streak.':'Start with one question or check in after studying.';
  }
  if(action)action.onclick=()=>{
   refresh();
   if(state?.todayDone)return;
   const result=recordStudyDay('check-in',{store,now:typeof now==='function'?now():now||new Date()});
   refresh();
   if(!result.saved)status.textContent='Could not save your check-in on this device. Your study answers are unchanged.';
  };
  // Exposed for an existing page lifecycle refresh; no global listeners are attached per render.
  section.refreshStudyStreak=refresh;refresh();
  return section;
 }
 return {DAY_PREFIX,localStudyDay,dayOrdinal,ordinalDay,answerCount,readRecordedDays,recordStudyDay,getStudyStreak,renderStudyStreak};
});
