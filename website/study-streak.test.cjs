'use strict';
const assert=require('node:assert/strict');
const {DAY_PREFIX,localStudyDay,dayOrdinal,ordinalDay,recordStudyDay,getStudyStreak,getStudyActivityYear,renderStudyStreak}=require('./study-streak.js');
const {emptyRoutine,updateRoutine}=require('./routine.js');
class Store {
 constructor(){this.rows=new Map();this.writes=0}
 get length(){return this.rows.size}
 key(i){return [...this.rows.keys()][i]??null}
 getItem(k){return this.rows.get(k)??null}
 removeItem(k){this.rows.delete(k)}
 setItem(k,v){this.writes++;this.rows.set(k,String(v))}
}
const at=(d)=>new Date(d+'T12:00:00');
const store=new Store(),routine=emptyRoutine(),now=at('2026-12-27');
let s=getStudyStreak({routine,store,now});
assert.equal(s.current,0);assert.equal(s.longest,0);assert.equal(s.solvedToday,0);assert.equal(s.recentDays.length,7);
assert.equal(store.writes,0);assert.equal(recordStudyDay('page-load',{store,now}).saved,false);
assert.equal(recordStudyDay('check-in',{store,now}).saved,true);
assert.equal(recordStudyDay('master-answer',{store,now}).already,true);
assert.equal(store.writes,1);
s=getStudyStreak({routine,store,now});assert.equal(s.current,1);assert.equal(s.todayDone,true);assert.equal(s.solvedToday,0);
const bank='Chapters/A/MCQs/One.md',items=[{id:'1',stem:'Question 1',options:['a','b','c','d'],key:'B'}];
updateRoutine(routine,bank,items,{'1':'B'},'2026-12-21');
updateRoutine(routine,bank,items,{'1':'A'},'2026-12-22');
updateRoutine(routine,bank,items,{'1':'B'},'2026-12-23');
updateRoutine(routine,bank,items,{},'2026-12-24',true);
updateRoutine(routine,bank,items,{'1':'B'},'2026-12-25');
updateRoutine(routine,bank,items,{'1':'A'},'2026-12-26');
const before=JSON.stringify(routine);
let grace=getStudyStreak({routine,store:new Store(),now});assert.equal(grace.current,2);assert.equal(grace.todayDone,false);assert.equal(grace.longest,3);
s=getStudyStreak({routine,store,now});assert.equal(s.current,3);assert.equal(s.longest,3);assert.equal(s.recentDays[3].done,false);
assert.equal(JSON.stringify(routine),before);
updateRoutine(routine,bank,items,{'1':'B'},'2026-12-27');updateRoutine(routine,bank,items,{'1':'B'},'2026-12-27');
s=getStudyStreak({routine,store,now});assert.equal(s.solvedToday,1);assert.equal(s.current,3);
s=getStudyStreak({routine,store,now:at('2026-12-28')});assert.equal(s.current,3);assert.equal(s.todayDone,false);
s=getStudyStreak({routine,store,now:at('2026-12-29')});assert.equal(s.current,0);assert.equal(s.longest,3);
assert.equal(recordStudyDay('timed-answer',{store,now:at('2026-12-29')}).saved,true);
assert.equal(getStudyStreak({routine,store,now:at('2026-12-29')}).current,1);
store.setItem(DAY_PREFIX+'2099-12-29','1');store.setItem(DAY_PREFIX+'2026-02-31','1');store.setItem(DAY_PREFIX+'2026-12-30','garbage');
assert.equal(getStudyStreak({routine,store,now:at('2026-12-29')}).current,1);
const travel=new Store();recordStudyDay('answer',{store:travel,now:at('2026-12-28')});
s=getStudyStreak({store:travel,now});assert.equal(s.travelAhead,true);assert.equal(s.current,1);assert.equal(s.todayDone,false);
recordStudyDay('check-in',{store:travel,now});s=getStudyStreak({store:travel,now});assert.equal(s.current,2);assert.equal(s.todayDone,true);assert.equal(travel.writes,2);
assert.equal(recordStudyDay('check-in',{store:{getItem(){throw Error('Storage blocked')}},now}).saved,false);
assert.equal(dayOrdinal('2026-02-29'),null);assert.equal(ordinalDay(dayOrdinal('2024-02-29')+1),'2024-03-01');assert.equal(ordinalDay(dayOrdinal('2026-12-31')+1),'2027-01-01');
const savedTZ=process.env.TZ;
try{
 process.env.TZ='America/New_York';
 assert.equal(localStudyDay(new Date('2026-03-08T04:59:00Z')),'2026-03-07');
 assert.equal(localStudyDay(new Date('2026-03-08T05:01:00Z')),'2026-03-08');
 assert.equal(localStudyDay(new Date('2026-11-01T05:30:00Z')),'2026-11-01');
 assert.equal(localStudyDay(new Date('2026-11-01T06:30:00Z')),'2026-11-01');
 assert.equal(ordinalDay(dayOrdinal('2026-03-08')+1),'2026-03-09');
 process.env.TZ='Asia/Kolkata';
 assert.equal(localStudyDay(new Date('2026-12-27T18:29:00Z')),'2026-12-27');
 assert.equal(localStudyDay(new Date('2026-12-27T18:30:00Z')),'2026-12-28');
}finally{if(savedTZ===undefined)delete process.env.TZ;else process.env.TZ=savedTZ}
console.log('Daily streak: actual answers, explicit check-in, one day per date, missed day, storage failure, date-line travel and DST passed.');

 // A new timed answer's study day is its persisted selection day, not completion.
 const midnightStore=new Store(), midnightRoutine=emptyRoutine();
 recordStudyDay('timed-answer',{store:midnightStore,now:at('2026-12-26')});
 updateRoutine(midnightRoutine,bank,items,{'1':'B'},'2026-12-27',true,false);
 s=getStudyStreak({routine:midnightRoutine,store:midnightStore,now});
 assert.equal(s.current,1);assert.equal(s.todayDone,false);assert.equal(s.solvedToday,1);
 assert.equal(s.recentDays.find(x=>x.day==='2026-12-26').done,true);
 assert.equal(s.recentDays.find(x=>x.day==='2026-12-27').done,false);
 // Repeat/finalize and skipped-only auto-expiry cannot add a day; day counts retained.
 updateRoutine(midnightRoutine,bank,items,{'1':'B'},'2026-12-27',true,false);
 updateRoutine(midnightRoutine,'skipped-bank',items,{},'2026-12-27',true,false);
 assert.equal(getStudyStreak({routine:midnightRoutine,store:midnightStore,now}).todayDone,false);
 assert.equal(midnightRoutine.days['2026-12-27'][bank].length,1);
 // A genuine learning answer on the finish date makes that day count, even for same bank/key.
 updateRoutine(midnightRoutine,bank,items,{'1':'A'},'2026-12-27',false,true);
 assert.equal(getStudyStreak({routine:midnightRoutine,store:midnightStore,now}).current,2);
 // A prior legitimate same-day entry is never marked as deferred by a later timed finish.
 const old=emptyRoutine();updateRoutine(old,bank,items,{'1':'B'},'2026-12-26');
 const legacySnapshot=JSON.stringify(old.days);
 updateRoutine(old,bank,items,{'1':'A'},'2026-12-26',true,false);
 assert.equal(JSON.stringify(old.days),legacySnapshot);assert.equal(old.streakDeferred,undefined);
 assert.equal(getStudyStreak({routine:old,store:new Store(),now}).current,1);
 // Conscious Mark done counts once, with no answer count or fabricated prior date.
 const marked=new Store();assert.equal(recordStudyDay('mark-done',{store:marked,now}).saved,true);
 assert.equal(recordStudyDay('mark-done',{store:marked,now}).already,true);
 assert.equal(getStudyStreak({store:marked,now}).current,1);
 assert.equal(getStudyStreak({store:marked,now}).solvedToday,0);
 console.log('Midnight timed submission provenance, skipped expiry, legacy history, genuine same-day learning and mark-done streak passed.');

 // Annual activity uses the same historical provenance and never writes or invents dates.
 const yearStore=new Store(),yearRoutine=emptyRoutine(),yearNow=at('2026-12-27');
 recordStudyDay('check-in',{store:yearStore,now:yearNow});
 recordStudyDay('timed-answer',{store:yearStore,now:at('2026-12-25')});
 recordStudyDay('mark-done',{store:yearStore,now:at('2025-12-28')});
 recordStudyDay('answer',{store:yearStore,now:at('2025-12-27')});
 recordStudyDay('answer',{store:yearStore,now:at('2024-02-29')}); // older history selectable
 recordStudyDay('answer',{store:yearStore,now:at('2026-12-28')}); // preserved travel date, not today's cell
 yearStore.setItem(DAY_PREFIX+'2026-02-30','1');
 yearStore.setItem(DAY_PREFIX+'2099-01-01','1');
 updateRoutine(yearRoutine,bank,items,{'1':'A'},'2026-12-21');
 updateRoutine(yearRoutine,bank,items,{},'2026-12-22',true);
 updateRoutine(yearRoutine,bank,items,{'1':'A'},'2026-12-24',true,false); // deferred finish, not an actual study day
 const yearBefore=JSON.stringify(yearRoutine),yearWrites=yearStore.writes;
 let activity=getStudyActivityYear({routine:yearRoutine,store:yearStore,now:yearNow});
 assert.equal(activity.year,2026);assert.equal(activity.start,'2026-01-01');assert.equal(activity.end,'2026-12-31');assert.equal(activity.today,'2026-12-27');
 assert.equal(activity.days.length,365);assert.equal(activity.studiedDays,3);
 assert.deepEqual(activity.years,[2026,2025,2024]);
 assert.deepEqual(activity.days.filter(x=>x.done).map(x=>x.day),['2026-12-21','2026-12-25','2026-12-27']);
 assert.equal(activity.days.filter(x=>x.today).length,1);assert.equal(activity.days.find(x=>x.today).done,true);
 assert.equal(activity.days.filter(x=>x.future).length,4);assert.equal(activity.days.find(x=>x.day==='2026-12-28').done,false);
 assert.equal(new Set(activity.days.map(x=>x.day)).size,365);
 assert.equal(activity.days.every((x,i)=>!i||dayOrdinal(x.day)===dayOrdinal(activity.days[i-1].day)+1),true);
 const past=getStudyActivityYear({routine:yearRoutine,store:yearStore,now:yearNow,year:2025});
 assert.equal(past.start,'2025-01-01');assert.equal(past.end,'2025-12-31');assert.equal(past.studiedDays,2);
 assert.equal(past.days.some(x=>x.today||x.future),false);assert.equal(past.days.length,365);
 const older=getStudyActivityYear({routine:yearRoutine,store:yearStore,now:yearNow,year:2024});
 assert.equal(older.days.length,366);assert.equal(older.studiedDays,1);assert.equal(older.days.find(x=>x.day==='2024-02-29').done,true);
 assert.equal(getStudyActivityYear({store:yearStore,now:yearNow,year:2099}).year,2026);
 assert.equal(JSON.stringify(yearRoutine),yearBefore);assert.equal(yearStore.writes,yearWrites);
 activity=getStudyActivityYear({store:new Store(),now:at('2024-02-29')});
 assert.equal(activity.start,'2024-01-01');assert.equal(activity.days.length,366);
 assert.equal(activity.days.at(-1).day,'2024-12-31');assert.equal(activity.studiedDays,0);
 assert.equal(activity.days.find(x=>x.day==='2024-02-29').today,true);
 assert.equal(activity.days.find(x=>x.day==='2024-03-01').future,true);
 activity=getStudyActivityYear({store:new Store(),now:at('2024-03-01')});
 assert.equal(activity.start,'2024-01-01');assert.equal(activity.days.length,366);
 assert.equal(activity.days.filter(x=>x.day==='2024-02-29').length,1);
 const newYear=getStudyActivityYear({store:yearStore,now:at('2027-01-01')});
 assert.equal(newYear.start,'2027-01-01');assert.equal(newYear.days[0].today,true);assert.equal(newYear.studiedDays,0);
 assert.equal(newYear.days.filter(x=>x.future).length,364);assert.equal(newYear.years.includes(2026),true);
 assert.deepEqual(getStudyActivityYear({store:new Store(),now:new Date(NaN)}).days,[]);
 const calendarTZ=process.env.TZ;
 try{
  process.env.TZ='Asia/Kolkata';
  const beforeMidnight=getStudyActivityYear({store:yearStore,now:new Date('2026-12-27T18:29:00Z')});
  const afterMidnight=getStudyActivityYear({store:yearStore,now:new Date('2026-12-27T18:30:00Z')});
  assert.equal(beforeMidnight.today,'2026-12-27');assert.equal(afterMidnight.today,'2026-12-28');
  assert.equal(afterMidnight.days.find(x=>x.today).done,true); // actual local date previously recorded, not manufactured
  process.env.TZ='America/New_York';
  const spring=getStudyActivityYear({store:new Store(),now:new Date('2026-03-08T08:00:00Z')});
  assert.equal(spring.today,'2026-03-08');assert.equal(spring.days.length,365);
  assert.equal(spring.days.every((x,i)=>!i||dayOrdinal(x.day)===dayOrdinal(spring.days[i-1].day)+1),true);
 }finally{if(calendarTZ===undefined)delete process.env.TZ;else process.env.TZ=calendarTZ}
 console.log('Calendar-year activity: Jan–Dec, 365/366 contiguous civil dates, prior years, upcoming dates, real ledger, legacy history, deferred/skip exclusions, travel, local midnight, DST, no writes passed.');

 // Tiny document fixture verifies rendered semantics without touching browser learner storage.
 class ElementFixture{
  constructor(tag){this.tagName=tag;this.children=[];this.attributes={};this.dataset={};this.style={setProperty:(k,v)=>{this.style[k]=v}};this.className='';this.textContent='';this.scrollWidth=0;this.scrollLeft=0;this.clientWidth=0;this.events={};this.classList={add:c=>{this.className+=' '+c},remove:c=>{this.className=this.className.split(' ').filter(x=>x!==c).join(' ')}}}
  addEventListener(event,fn){this.events[event]=fn}
  append(...nodes){this.children.push(...nodes)}
  replaceChildren(...nodes){this.children=[...nodes]}
  setAttribute(key,value){this.attributes[key]=String(value)}
 }
 const previousDocument=global.document;
 try{
  global.document={createElement:tag=>new ElementFixture(tag)};
  const query=(root,cls)=>[...(root.className.split(' ').includes(cls)?[root]:[]),...root.children.flatMap(n=>query(n,cls))];
  const readonly=renderStudyStreak({routine:yearRoutine,store:yearStore,now:yearNow,readOnly:true,annual:true});
  const cells=query(readonly,'streak-year-day');
  assert.equal(cells.length,365);assert.equal(cells.filter(x=>x.dataset.status==='done').length,3);
  assert.equal(cells[0].dataset.day,'2026-01-01');assert.equal(cells.at(-1).dataset.day,'2026-12-31');
  assert.equal(cells.filter(x=>x.dataset.status==='future').length,4);
  const todayCell=cells.find(x=>x.attributes['aria-current']==='date');
  assert.equal(todayCell.dataset.day,'2026-12-27');assert.equal(todayCell.dataset.status,'done');
  assert.match(todayCell.children[0].textContent,/Studied.*today/);assert.equal(todayCell.children[1].textContent,'✓');
  assert.match(cells.at(-1).children[0].textContent,/Upcoming/);
  assert.equal(query(readonly,'streak-year-scroll')[0].tabIndex,0);
  assert.equal(query(readonly,'streak-stat').length,3);
  assert.equal(query(readonly,'streak-year-count')[0].textContent,'3 / 365');
  assert.equal(query(readonly,'streak-year-count')[0].attributes['aria-label'],'3 / 365 days studied');
  assert.equal(query(readonly,'streak-year-months')[0].children.map(x=>x.textContent).join(','),'Jan,Feb,Mar,Apr,May,Jun,Jul,Aug,Sep,Oct,Nov,Dec');
  const picker=query(readonly,'streak-year-select')[0];assert.equal(picker.value,'2026');
  picker.value='2025';picker.onchange();
  assert.equal(query(readonly,'streak-year-count')[0].textContent,'2 / 365');
  assert.equal(query(readonly,'streak-year-day')[0].dataset.day,'2025-01-01');
  assert.equal(query(readonly,'streak-year-day').some(x=>x.attributes['aria-current']==='date'),false);
  picker.value='2024';picker.onchange();
  assert.equal(query(readonly,'streak-year-day').length,366);
  assert.equal(query(readonly,'streak-year-count')[0].textContent,'1 / 366');
  readonly.refreshStudyStreak();assert.equal(picker.value,'2024');
  assert.equal(query(readonly,'streak-check-in').length,0);assert.equal(query(readonly,'streak-day').length,0);
  const ordinary=renderStudyStreak({routine:yearRoutine,store:yearStore,now:yearNow});
  assert.equal(query(ordinary,'streak-day').length,7);assert.equal(query(ordinary,'streak-year-day').length,0);
  assert.equal(query(ordinary,'streak-stat').length,2);
  assert.equal(query(ordinary,'streak-check-in').length,1);
  assert.equal(yearStore.writes,yearWrites);
  const newStore=new Store(),fresh=renderStudyStreak({store:newStore,now:yearNow});
  const action=query(fresh,'streak-check-in')[0];assert.equal(action.attributes['aria-disabled'],'false');
  action.onclick();assert.equal(newStore.writes,1);assert.equal(action.attributes['aria-pressed'],'true');assert.equal(action.attributes['aria-disabled'],'false');
  assert.match(action.className,/streak-check-in-success/);action.events.animationend();
  assert.doesNotMatch(action.className,/streak-check-in-success/);action.onclick();assert.equal(newStore.writes,1);
  assert.equal(action.attributes['aria-pressed'],'false');
  assert.equal(newStore.length,0);
  action.onclick();
  const key=newStore.key(0).replace('manual:','');
  newStore.setItem(key,'1');
  action.onclick();
  assert.equal(newStore.length,1);assert.equal(newStore.getItem(key),'1');
  assert.equal(action.attributes['aria-disabled'],'true');
  assert.doesNotMatch(action.className,/streak-check-in-success/);
  const previousMedia=global.matchMedia;
  try{global.matchMedia=()=>({matches:true});const quietStore=new Store(),quiet=renderStudyStreak({store:quietStore,now:yearNow});
   const quietAction=query(quiet,'streak-check-in')[0];quietAction.onclick();assert.equal(quietStore.writes,1);assert.doesNotMatch(quietAction.className,/streak-check-in-success/);
  }finally{if(previousMedia===undefined)delete global.matchMedia;else global.matchMedia=previousMedia}
 }finally{if(previousDocument===undefined)delete global.document;else global.document=previousDocument}
 console.log('Calendar-year read-only Metrics navigation and Home one-shot check-in confirmation passed.');

 // Individual answer contributions use the actual saved answer instant, not submission.
 {
 const {ANSWER_PREFIX,answerFingerprint,restoreAnswerEvents,captureAnswer,saveAnswerEvent,persistAnswerEvents,mergeRecordedAnswers}=require('./study-streak.js');
 const master='Mock-Tests/NORCET-Mains-Test-Series-001-160.md',chapter='Chapters/A/Mock-Tests/Mock.md';
 const questions=[{id:'1',stem:'First',options:['a','b','c','d'],key:'B'},{id:'2',stem:'Second',options:['a','b','c','d'],key:'C'},{id:'3',stem:'Skipped',options:['a','b','c','d'],key:'D'}];
 const clockStore=new Store(),events=restoreAnswerEvents(null,questions,{}),d1=at('2026-12-27'),d2=at('2026-12-28');
 assert.equal(getStudyStreak({store:clockStore,now:d1}).solvedToday,0);
 const first=captureAnswer(events,questions[0],d1);
 assert.equal(clockStore.writes,0); // unsaved choice is not activity
 assert.equal(saveAnswerEvent(master,questions[0],first,'strict-1',{store:clockStore}),true);
 assert.equal(getStudyStreak({store:clockStore,now:d1}).solvedToday,1);
 assert.equal(getStudyStreak({store:clockStore,now:d1}).todayDone,true);
 let merged=mergeRecordedAnswers(emptyRoutine(),clockStore);
 assert.equal(merged.outcomes['2026-12-27'],undefined); // no grade before submission
 const originalWrites=clockStore.writes;
 captureAnswer(events,questions[0],d2); // changing selection never re-dates a question
 assert.equal(persistAnswerEvents(master,questions,events,'strict-1',{store:clockStore}),true);
 assert.equal(clockStore.writes,originalWrites);
 assert.equal(getStudyStreak({store:clockStore,now:d2}).solvedToday,0);
 captureAnswer(events,questions[1],d2);
 persistAnswerEvents(master,questions,events,'strict-1',{store:clockStore});
 assert.equal(getStudyStreak({store:clockStore,now:d2}).solvedToday,1);
 // A resumed active attempt retains authentic dates and old selections without dates are not credited.
 const resumed=restoreAnswerEvents(JSON.parse(JSON.stringify(events)),questions,{'1':'B','2':'A','3':'D'});
 assert.equal(resumed['3'],null);
 persistAnswerEvents(master,questions,resumed,'strict-1',{store:clockStore,selected:{'1':'B','2':'A','3':'D'},finished:true});
 merged=mergeRecordedAnswers(emptyRoutine(),clockStore);
 assert.equal(merged.outcomes['2026-12-27'][master][answerFingerprint(questions[0])],'correct');
 assert.equal(merged.outcomes['2026-12-28'][master][answerFingerprint(questions[1])],'incorrect');
 assert.equal(getStudyStreak({routine:merged,store:clockStore,now:d2}).solvedToday,1);
 const sameDayFlex={};captureAnswer(sameDayFlex,questions[1],new Date(d2.getTime()+1000));
 persistAnswerEvents(master,questions,sameDayFlex,'flex-2',{store:clockStore});
 assert.equal(getStudyStreak({store:clockStore,now:d2}).solvedToday,1);
 const chapterEvents={};captureAnswer(chapterEvents,questions[0],d2);
 persistAnswerEvents(chapter,questions,chapterEvents,'chapter-1',{store:clockStore});
 const practice=emptyRoutine();updateRoutine(practice,chapter,questions,{'1':'B'},'2026-12-28');
 const both=mergeRecordedAnswers(practice,clockStore);
 assert.equal(getStudyStreak({routine:both,store:clockStore,now:d2}).solvedToday,2);
 assert.equal([...clockStore.rows.keys()].filter(k=>k.startsWith(ANSWER_PREFIX)).length,3);
 recordStudyDay('check-in',{store:clockStore,now:at('2026-12-29')});
 assert.equal(getStudyStreak({store:clockStore,now:at('2026-12-29')}).solvedToday,0);
 assert.equal(getStudyStreak({store:clockStore,now:at('2026-12-29')}).todayDone,true);
 console.log('Actual answer contribution: incomplete timed, wrong/correct after submit, date retention, legacy unknown, dedup, learning overlap and theory check-in passed.');
 }

 // Exact old/new merge parity, including a realistic multi-bank answer ledger.
 {
 const {ANSWER_PREFIX,readRecordedAnswers,mergeRecordedAnswers}=require('./study-streak.js');
 // Frozen reference of the pre-optimization reducer. Keep this test-specific,
 // never a runtime fallback or an additional storage path.
 function referenceMerge(routine={},store){
  const rows=readRecordedAnswers(store);if(!rows.length)return routine;
  const merged={...routine,days:{...routine.days},outcomes:{...routine.outcomes},streakDeferred:{...routine.streakDeferred}};
  for(const row of rows){const {day,path,fingerprint,outcome}=row;
   const dayRows=merged.days[day]={...merged.days[day]};dayRows[path]=[...new Set([...(Array.isArray(dayRows[path])?dayRows[path]:[]),fingerprint])];
   if(outcome){const dayOut=merged.outcomes[day]={...merged.outcomes[day]},bank=dayOut[path]={...dayOut[path]};
    if(path.startsWith('Mock-Tests/')||!bank[fingerprint]||bank[fingerprint]==='skipped')bank[fingerprint]=outcome}
   if(Array.isArray(merged.streakDeferred[day]?.[path])){const deferred=merged.streakDeferred[day]={...merged.streakDeferred[day]};deferred[path]=deferred[path].filter(k=>k!==fingerprint)}
  }
  return merged;
 }
 const d1='2026-12-25',d2='2026-12-26',chapter='Chapters/A/MCQs/Bank.md',master='Mock-Tests/NORCET-Mains-Test-Series-001-160.md',other='Chapters/B/MCQs/Other.md';
 const row=(day,path,fingerprint,outcome,at=1)=>({day,path,fingerprint,attemptId:'fixture-'+at,at,...(outcome===undefined?{}:{outcome})});
 const key=r=>ANSWER_PREFIX+JSON.stringify([r.day,r.path,r.fingerprint]);
 function readOnlyStore(records){
  const entries=records.map(r=>[key(r),JSON.stringify(r)]);
  entries.push(['unrelated-unknown-key','retain'],[ANSWER_PREFIX+'malformed','{broken'],[ANSWER_PREFIX+'["2026-02-31","Chapters/A/MCQs/Bank.md","ff-1"]',JSON.stringify(row('2026-02-31',chapter,'ff-1','correct'))]);
  const keys=entries.map(([k])=>k),values=new Map(entries);
  return {length:keys.length,key:i=>keys[i]??null,getItem:k=>values.get(k)??null,setItem(){throw Error('Merge must be read-only')},removeItem(){throw Error('Merge must be read-only')},entries};
 }
 function deepFreeze(v){if(v&&typeof v==='object'&&!Object.isFrozen(v)){Object.freeze(v);for(const x of Object.values(v))deepFreeze(x)}return v}
 const legacy=deepFreeze({
  days:{[d1]:{[chapter]:['a-1','a-1','legacy-extra',null,'b-1'],[master]:['a-1'],[other]:['keep','keep'],unknown:'retain'},[d2]:['preserve-array-field'],unknown:'retain-day'},
  outcomes:{[d1]:{[chapter]:{'a-1':'correct','b-1':'skipped','c-1':'unrecognized-old-value',unknown:'retain'},[master]:{'a-1':'correct'},[other]:{unknown:'retain'}},[d2]:{[chapter]:['legacy-numeric-field']},unknown:'retain-outcome-day'},
  streakDeferred:{[d1]:{[chapter]:['a-1','a-1','b-1','c-1','untouched',null],[master]:['a-1'],[other]:['keep','keep'],unknown:'retain'},[d2]:{[chapter]:'not-an-array'},unknown:'retain-deferred-day'},
  banks:{keep:{opaque:'retain'}},opaque:{nested:['keep']}
 });
 const interleaved=readOnlyStore([
  row(d1,chapter,'a-1','incorrect',1),row(d2,chapter,'d-1','correct',2),row(d1,master,'a-1','incorrect',3),
  row(d1,chapter,'b-1','correct',4),row(d2,other,'e-1',undefined,5),row(d1,chapter,'c-1','incorrect',6),
  row(d1,chapter,'f-1',undefined,7),row(d2,chapter,'a-1','correct',8)
 ]);
 const before=JSON.stringify(legacy),rawBefore=JSON.stringify(interleaved.entries);
 const next=mergeRecordedAnswers(legacy,interleaved);
 assert.deepEqual(next,referenceMerge(legacy,interleaved));
 assert.equal(JSON.stringify(next),JSON.stringify(referenceMerge(legacy,interleaved)));
 assert.equal(JSON.stringify(legacy),before);assert.equal(JSON.stringify(interleaved.entries),rawBefore);
 assert.deepEqual(next.days[d1][chapter],['a-1','legacy-extra',null,'b-1','c-1','f-1']);
 assert.deepEqual(next.days[d1][other],['keep','keep']);assert.equal(next.outcomes[d1][chapter]['a-1'],'correct');
 assert.equal(next.outcomes[d1][chapter]['b-1'],'correct');assert.equal(next.outcomes[d1][chapter]['c-1'],'unrecognized-old-value');
 assert.equal(next.outcomes[d1][chapter]['f-1'],undefined);assert.equal(next.outcomes[d1][master]['a-1'],'incorrect');
 assert.deepEqual(next.streakDeferred[d1][chapter],['untouched',null]);assert.deepEqual(next.streakDeferred[d1][other],['keep','keep']);
 assert.equal(next.streakDeferred[d2][chapter],'not-an-array');
 assert.strictEqual(mergeRecordedAnswers(legacy,new Store()),legacy);
 assert.equal(JSON.stringify(mergeRecordedAnswers(next,interleaved)),JSON.stringify(next));
 // A second invocation sees current store contents immediately; nothing is
 // globally cached or written, including cross-tab additions.
 const newer=readOnlyStore([...interleaved.entries.slice(0,8).map(([,v])=>JSON.parse(v)),row(d2,chapter,'10-1','incorrect',9)]);
 assert.equal(mergeRecordedAnswers(legacy,newer).outcomes[d2][chapter]['10-1'],'incorrect');
 const largeRows=[],large={days:{},banks:{metadata:{unchecked:'retain'}},outcomes:{},streakDeferred:{},unknown:'preserve'};
 for(let i=0;i<3200;i++){
  const day=ordinalDay(dayOrdinal('2026-01-01')+i%20),group=Math.floor(i/20),p=group%2?chapter:master,fingerprint=(i+1).toString(16)+'-123';
  const outcome=i%4===0?undefined:i%2?'correct':'incorrect';
  largeRows.push(row(day,p,fingerprint,outcome,i+1));
  if(i%3===0){
   const ids=((large.days[day]||={})[p]||=[]);ids.push(fingerprint);if(i%9===0)ids.push(fingerprint);
   ((large.outcomes[day]||={})[p]||={})[fingerprint]=i%2?'incorrect':'skipped';
   ((large.streakDeferred[day]||={})[p]||=[]).push(fingerprint);
  }
 }
 deepFreeze(large);const largeBefore=JSON.stringify(large),largeStore=readOnlyStore(largeRows);
 const expected=referenceMerge(large,largeStore),actual=mergeRecordedAnswers(large,largeStore);
 assert.equal(JSON.stringify(actual),JSON.stringify(expected));assert.equal(JSON.stringify(large),largeBefore);
 assert.equal(readRecordedAnswers(largeStore).length,3200);
 assert.deepEqual(getStudyStreak({routine:actual,store:largeStore,now:at('2026-01-20')}),getStudyStreak({routine:expected,store:largeStore,now:at('2026-01-20')}));
 assert.deepEqual(getStudyActivityYear({routine:actual,store:largeStore,now:at('2026-01-20')}),getStudyActivityYear({routine:expected,store:largeStore,now:at('2026-01-20')}));
 console.log('Grouped answer merge parity: exact legacy precedence/order/unknown fields, deferred shapes, fresh read-only storage, 3,200-row interleaved ledger and streak/calendar passed.');
 }

// A typed Mains answer earns only its actual civil day; invalid path/version/ID cannot write.
for(const id of ['norcet-mains-014','norcet-mains-new-year-2027-special']){
 const api=require('./study-streak.js'),store=new Store(),p='Mock-Tests/'+id+'-v1.json';
 const q={id:id+'-q001',stem:'Synthetic JSON fixture',options:['a','b','c','d'],key:'A'},event={day:'2026-12-27',at:at('2026-12-27').getTime()};
 assert.equal(api.saveAnswerEvent(p,q,event,'typed-attempt',{store,outcome:'correct'}),true);
 assert.equal(api.readRecordedAnswers(store).length,1);
 assert.equal(api.getStudyStreak({store,now:at('2026-12-27')}).solvedToday,1);
 const writes=store.writes;assert.equal(api.saveAnswerEvent(p,q,event,'typed-other',{store,outcome:'correct'}),true);assert.equal(store.writes,writes);
 for(const invalid of ['Mock-Tests/arbitrary.json',p.replace('-v1','-v2'),p.replace(id,'norcet-mains-101')])assert.equal(api.saveAnswerEvent(invalid,q,event,'invalid',{store}),false);
 assert.equal(api.saveAnswerEvent(p,{...q,id:'norcet-mains-015-q001'},event,'invalid',{store}),false);assert.equal(store.writes,writes);
}
