'use strict';
const assert=require('node:assert/strict');
const {DAY_PREFIX,localStudyDay,dayOrdinal,ordinalDay,recordStudyDay,getStudyStreak}=require('./study-streak.js');
const {emptyRoutine,updateRoutine}=require('./routine.js');
class Store {
 constructor(){this.rows=new Map();this.writes=0}
 get length(){return this.rows.size}
 key(i){return [...this.rows.keys()][i]??null}
 getItem(k){return this.rows.get(k)??null}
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
