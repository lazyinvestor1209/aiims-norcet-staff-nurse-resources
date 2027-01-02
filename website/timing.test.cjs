'use strict';
const assert=require('node:assert/strict');
const {recordQuestionTiming,readQuestionTimings,formatStudyDuration,timedAttemptElapsed,questionTimingSummary,createActiveQuestionClock}=require('./timing.js');
const map=new Map(),store={get length(){return map.size},key:i=>[...map.keys()][i],getItem:k=>map.get(k)??null,setItem:(k,v)=>map.set(k,v)};
const path='Chapters/Test/MCQs/Practice.md',row={path,fingerprint:'abc-17',attemptId:'session-1',mode:'learning',outcome:'correct',completedAt:1000,durationMs:12345};
assert(recordQuestionTiming(row,store));assert(recordQuestionTiming({...row,durationMs:99999},store));assert.equal(readQuestionTimings(path,'abc-17',store)[0].durationMs,12345);
assert(recordQuestionTiming({...row,attemptId:'session-2',outcome:'incorrect',completedAt:2000,durationMs:null},store));assert.equal(readQuestionTimings(path,null,store).length,2);
assert(recordQuestionTiming({...row,path:'Mock-Tests/Example.md',attemptId:'master-1',mode:'master',durationMs:5000},store));
assert.equal(readQuestionTimings(null,null,store).length,3);
assert.equal(recordQuestionTiming({...row,path:'Chapters/../secret'},store),false);
assert.equal(recordQuestionTiming({...row,attemptId:'bad',durationMs:-5},store),false);
assert.deepEqual(questionTimingSummary(readQuestionTimings(path,null,store)),{attempted:2,correct:1,incorrect:1,accuracy:50,known:1,unknown:1,totalMs:12345,averageMs:12345});
assert.equal(formatStudyDuration(null),'Duration unavailable');assert.equal(formatStudyDuration(0),'<1s');assert.equal(formatStudyDuration(754000),'12m 34s');assert.equal(formatStudyDuration(3661000),'1h 1m 1s');
assert.equal(timedAttemptElapsed(1000,3000,5000),2000);assert.equal(timedAttemptElapsed(1000,9000,5000),4000);assert.equal(timedAttemptElapsed(null,3000,5000),null);assert.equal(timedAttemptElapsed(5000,1000,9000),null);
let now=0,visible=true,clock=createActiveQuestionClock({now:()=>now,visible:()=>visible});
assert(clock.enter('q1'));now=500;assert.equal(clock.elapsed('q1'),500);assert.deepEqual(clock.snapshot(),{q1:500});assert.deepEqual(clock.snapshot(),{q1:500});
clock.pause();now=1500;assert.equal(clock.elapsed('q1'),500);clock.resume();now=2000;clock.enter('q2');assert.equal(clock.elapsed('q1'),1000);
now=2250;visible=false;clock.pause();now=5000;clock.resume();assert.equal(clock.elapsed('q2'),250);visible=true;clock.resume();now=5250;assert.equal(clock.leave(),500);
const saved=clock.snapshot();assert.deepEqual(saved,{q1:1000,q2:500});clock=createActiveQuestionClock({now:()=>now,visible:()=>visible});clock.restore(saved);now=8000;assert.equal(clock.elapsed('q1'),1000);clock.enter('q1');now=8250;assert.equal(clock.leave(),1250);
assert.equal(clock.elapsed('unknown'),null);
console.log('Immutable per-question timing, unknown legacy, active intervals, pause/resume, and deadline-capped attempt duration passed.');
const {timeWasteSummary,createQuestionVisitTracker}=require('./result-share.js');
const paceRows=[
 {number:1,outcome:'correct',durationMs:75000,budgetMs:36000},
 {number:2,outcome:'incorrect',durationMs:120000,budgetMs:36000},
 {number:3,outcome:'unanswered',durationMs:60000,budgetMs:36000},
 {number:4,outcome:'correct',durationMs:36000,budgetMs:36000},
 {number:5,outcome:'unanswered',durationMs:undefined,budgetMs:36000},
 {number:6,outcome:'correct',durationMs:36500,budgetMs:36000}
];
const pace=timeWasteSummary(paceRows,true);
assert.deepEqual(pace.flagged.map(r=>r.number),[2,1,3]);
assert.equal(pace.excessMs,147000);assert.equal(pace.known,5);assert.equal(pace.unknown,1);assert.equal(pace.partial,true);
assert.deepEqual(timeWasteSummary([]).flagged,[]);
const t={questionMs:{}},tracker=createQuestionVisitTracker();
tracker.enter(t,'q1',0,1000);tracker.checkpoint(t,500);tracker.checkpoint(t,500);tracker.leave(t,700);
tracker.enter(t,'q2',900,1000);tracker.checkpoint(t,1500);assert.deepEqual(t.questionMs,{q1:700,q2:100});
tracker.enter(t,'q1',1600,3000);tracker.leave(t,2000);assert.equal(t.questionMs.q1,1100);
tracker.checkpoint(t,3000);assert.equal(t.questionMs.q1,1100);
console.log('Time-wasted questions: rank, excess time, outcomes, legacy timing and visit deadline handling passed.');
const {mountTimeWaste}=require('./result-share.js');
const fakeDoc={createElement(tag){return {tag,children:[],textContent:'',setAttribute(){},append(...children){this.children.push(...children)}}}};
const parent={ownerDocument:fakeDoc,children:[],append(...children){this.children.push(...children)}};
const panel=mountTimeWaste(parent,paceRows,true),list=panel.children.find(n=>n.tag==='ol');
assert.equal(list.children.length,3);assert.equal(list.children[0].children[0].textContent,'Question 2 · Incorrect');
assert.match(mountTimeWaste(parent,[]).children[1].textContent,/not recorded/);

{
 const {paceRows,mountPace}=require('./result-share.js');
 const row=(question,group=0,durationMs=80000)=>({question,group,durationMs,baseMs:60000,outcome:'correct'});
 const easy={difficulty:'easy',text:'What is the term?'};
 const calc={difficulty:'difficult',text:'Calculate the required dose.'};
 const data=paceRows([row(easy),row(calc),row(easy,1),row(easy,1,20000),row(easy,1,50000),row(easy,1,40000)]);
 assert(data[0].budgetMs<data[1].budgetMs);
 assert.equal(data[0].budgetMs+data[1].budgetMs,120000);
 assert.equal(data[1].type,'Numerical');
 assert.equal(data[2].budgetMs,60000);
 const mock=()=>({dataset:{},children:[],append(child){this.children.push(child)},ownerDocument:{createElement:mock}});
 const host=mock();
 mountPace(host,data[2],data.slice(2));
 assert.equal(host.children[0].dataset.pace,'over');
 const text=host.children[0].children.map(n=>n.textContent).join(' ');
 assert.match(text,/median for 3 similar correct answers was 0m 40s/);
 assert.match(text,/0m 20s over/);
 assert.match(text,/key fact/);
 const [manual]=paceRows([row({id:'norcet-mains-new-year-2027-special-q004'})]);
 assert.equal(manual.budgetMs,120000);
 assert.equal(manual.authored,true);
 const missing=mock();
 mountPace(missing,{...manual,durationMs:undefined},data);
 assert.equal(missing.children[0].children.at(-1).textContent,'No recorded visit');
 assert.equal(paceRows([{...row(calc),untimed:true}])[0].budgetMs,109000);
 console.log('Pace targets, isolated windows, numerical items, personal medians and missing visits passed.');
}
