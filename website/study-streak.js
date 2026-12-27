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
 // The annual calendar and streak summary use the same actual study-day provenance.
 function studyDayOrdinals(routine,store,upperBound){
  const dates=new Set(readRecordedDays(store)),days=routine?.days;
  if(days&&typeof days==='object'&&!Array.isArray(days)){
   for(const day of Object.keys(days))if(dayOrdinal(day)!==null&&answerCount(routine,day,true)>0)dates.add(day);
  }
  return [...dates].map(dayOrdinal).filter(n=>n!==null&&n<=upperBound).sort((a,b)=>a-b);
 }
 function getStudyActivityYear({routine={},store,now=new Date()}={}){
  const today=localStudyDay(now),todayOrd=dayOrdinal(today);
  if(todayOrd===null)return {today:null,start:null,days:[],studiedDays:0};
  const [year,month,date]=today.split('-').map(Number);
  // Count the complete preceding civil year through today, including a leap day when present.
  // If today is Feb 29, the previous-year anniversary is Feb 28.
  const lastDay=new Date(Date.UTC(year-1,month,0)).getUTCDate();
  const anniversary=Date.UTC(year-1,month-1,Math.min(date,lastDay))/DAY_MS;
  const first=Math.max(anniversary+1,dayOrdinal('1000-01-01'));
  // Future-dated travel records remain in the ledger, but are not displayed as past/today activity.
  const counted=new Set(studyDayOrdinals(routine,store,todayOrd));
  const days=Array.from({length:todayOrd-first+1},(_,i)=>{
   const n=first+i;return {day:ordinalDay(n),done:counted.has(n),today:n===todayOrd};
  });
  return {today,start:ordinalDay(first),days,studiedDays:days.filter(d=>d.done).length};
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
  return {current,longest,today,todayDone:unique.has(todayOrd),solvedToday:answerCount(routine,today),recentDays,travelAhead:latest===todayOrd+1};
 }
 function createStudyActivityCalendar(doc){
  const make=(tag,cls,text)=>{const n=doc.createElement(tag);if(cls)n.className=cls;if(text!==undefined)n.textContent=text;return n};
  const container=make('div','streak-year'),header=make('div','streak-year-header');
  const heading=make('h4','streak-year-heading','Study activity · past year'),count=make('strong','streak-year-count');
  header.append(heading,count);container.append(header);
  const range=make('p','streak-year-range');container.append(range);
  const scroll=make('div','streak-year-scroll');scroll.tabIndex=0;scroll.setAttribute('role','region');
  scroll.setAttribute('aria-label','Daily activity calendar, scroll horizontally for earlier dates');
  const chart=make('div','streak-year-chart'),months=make('div','streak-year-months'),weekdays=make('div','streak-year-weekdays');
  months.setAttribute('aria-hidden','true');weekdays.setAttribute('aria-hidden','true');
  for(const [row,name] of [[1,'Mon'],[3,'Wed'],[5,'Fri']]){
   const label=make('span',null,name);label.style.gridRow=String(row);weekdays.append(label);
  }
  const list=make('ol','streak-year-grid');list.setAttribute('role','list');list.setAttribute('aria-label','Local calendar dates in the past year');
  chart.append(months,weekdays,list);scroll.append(chart);container.append(scroll);
  const legend=make('p','streak-year-legend'),active=make('span','streak-year-swatch streak-year-swatch-done','✓'),empty=make('span','streak-year-swatch');
  active.setAttribute('aria-hidden','true');empty.setAttribute('aria-hidden','true');
  legend.append(active,make('span',null,'Studied'),empty,make('span',null,'No recorded study'),make('span','streak-year-scroll-hint','Swipe or scroll for earlier dates'));
  container.append(legend);
  const dateLabel=new Intl.DateTimeFormat('en-IN',{weekday:'long',day:'numeric',month:'long',year:'numeric',timeZone:'UTC'});
  const rangeLabel=new Intl.DateTimeFormat('en-IN',{day:'numeric',month:'short',year:'numeric',timeZone:'UTC'});
  const monthLabel=new Intl.DateTimeFormat('en-IN',{month:'short',timeZone:'UTC'});
  const dateObj=day=>new Date(dayOrdinal(day)*DAY_MS);
  let renderedKey=null;
  function draw(data){
   count.textContent=data.studiedDays.toLocaleString('en-IN')+' / '+data.days.length+' days studied';
   range.textContent=data.start?rangeLabel.format(dateObj(data.start))+' – '+rangeLabel.format(dateObj(data.today)):'No recorded dates available.';
   const key=data.start+'|'+data.days.map(day=>day.done?'1':'0').join('');
   if(key===renderedKey)return;
   const keepRecent=renderedKey===null||scroll.scrollWidth-scroll.clientWidth-scroll.scrollLeft<24;
   renderedKey=key;list.replaceChildren();months.replaceChildren();
   if(!data.days.length)return;
   const offset=(dateObj(data.start).getUTCDay()+6)%7;
   const weekCount=Math.ceil((offset+data.days.length)/7);
   chart.style.setProperty('--streak-week-count',String(weekCount));
   let lastMonthColumn=-10;
   for(const [i,day] of data.days.entries()){
    const date=dateObj(day.day),column=Math.floor((offset+i)/7)+1,row=(offset+i)%7+1;
    if(((i===0&&date.getUTCDate()<=14)||date.getUTCDate()===1)&&column-lastMonthColumn>=3){
     const label=make('span',null,monthLabel.format(date));label.style.gridColumn=String(column);months.append(label);lastMonthColumn=column;
    }
    const item=make('li','streak-year-day'),status=day.done?'done':day.today?'today':'empty';
    item.dataset.day=day.day;item.dataset.status=status;item.style.gridColumn=String(column);item.style.gridRow=String(row);
    const label=dateLabel.format(date)+': '+(day.done?'Studied':'No recorded study')+(day.today?' (today)':'');
    item.title=label;item.setAttribute('role','listitem');if(day.today)item.setAttribute('aria-current','date');
    const accessible=make('span','streak-year-sr',label),check=make('span','streak-year-mark',day.done?'✓':'');
    check.setAttribute('aria-hidden','true');item.append(accessible,check);list.append(item);
   }
   // On narrow screens, initially reveal the most recent dates. Preserve the user's scroll on refresh.
   if(keepRecent&&typeof requestAnimationFrame==='function')requestAnimationFrame(()=>{scroll.scrollLeft=scroll.scrollWidth});
  }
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
  const year=readOnly&&annual?createStudyActivityCalendar(doc):null;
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
  let state;
  function refresh(){
   const source=typeof getRoutine==='function'?getRoutine():routine;
   const instant=typeof now==='function'?now():now||new Date();
   state=getStudyStreak({routine:source,store,now:instant});
   currentValue.textContent=plural(state.current);longestValue.textContent=plural(state.longest);
   if(year)year.draw(getStudyActivityYear({routine:source,store,now:instant}));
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
 return {DAY_PREFIX,localStudyDay,dayOrdinal,ordinalDay,answerCount,readRecordedDays,recordStudyDay,getStudyStreak,getStudyActivityYear,renderStudyStreak};
});
