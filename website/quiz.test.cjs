'use strict';
const assert=require('node:assert/strict');
const {parseBank,scoreBank,bankSignature,validateAttempt}=require('./quiz.js');
const q=(n,key,opts='A. alpha\nB. beta\nC. gamma\nD. delta',hint='')=>`### Q${n}. Example ${n}?\n${opts}\n${hint}<details><summary>Answer</summary>\n\n**Correct answer: ${key}. Explanation**\n\nOriginal rationale.\n</details>\n`;
const md=q(1,'A')+q(2,'B','- **A.** alpha\n- **B.** beta\n- **C.** gamma\n- **D.** delta','<details><summary>Hint</summary>Only a hint.</details>\n')+q(3,'D');
const bank=parseBank(md);
assert.equal(bank.items.length,3);
assert.equal(bank.items[1].key,'B');
assert(!bank.items[1].explanation.includes('Only a hint'));
assert.deepEqual(scoreBank(bank.items,{'1-0':'A','2-1':'D'},0),{correct:1,wrong:1,skipped:1,score:1,total:3});
assert(Math.abs(scoreBank(bank.items,{'1-0':'A','2-1':'D'},1/3).score-2/3)<1e-10);
assert.equal(parseBank(q(1,'A','A. alpha\nB. beta\nD. delta')).items.length,0);
assert.equal(parseBank(q(1,'A','A. alpha\ncontinued option\nB. beta\nC. gamma\nD. delta')).items.length,0);
assert.equal(parseBank(q(1,'A').replace('Original rationale.','**Correct answer: C. Contradiction**')).items.length,0);
console.log('All quiz parser and scoring regression tests passed.');

const saved={signature:bankSignature(bank.items),deadline:Date.now()+60000,penalty:1/3,at:1,finished:false,selected:{'1-0':'A','2-1':'D'}};
assert.deepEqual(validateAttempt(saved,bank.items),saved);
assert.equal(validateAttempt({...saved,selected:{'1-0':'E'}},bank.items),null);
assert.equal(validateAttempt({...saved,selected:{'missing':'A'}},bank.items),null);
assert.equal(validateAttempt({...saved,at:3},bank.items),null);
assert.equal(validateAttempt({...saved,deadline:NaN},bank.items),null);
assert.equal(validateAttempt({...saved,penalty:1},bank.items),null);
assert.equal(validateAttempt(saved,parseBank(md.replace('Example 1?','Updated question?')).items),null);
assert.deepEqual(validateAttempt({...saved,finished:true},bank.items),{...saved,finished:true});
console.log('Saved-attempt validation tests passed.');

const {resultMetrics,answerStatus}=require('./quiz.js');
const result=resultMetrics(bank.items,{'1-0':'A','2-1':'D'},1/3);
assert.equal(result.answered,2);assert.equal(result.accuracy,50);assert(Math.abs(result.percentage-100*result.score/3)<1e-10);
assert.equal(resultMetrics(bank.items,{},1/3).accuracy,null);
assert.equal(resultMetrics(bank.items,{'1-0':'B'},1/3).percentage<0,true);
assert.equal(answerStatus(bank.items[0],{'1-0':'A'}),'correct');
assert.equal(answerStatus(bank.items[0],{'1-0':'B'}),'incorrect');
assert.equal(answerStatus(bank.items[0],{}),'skipped');
assert.equal(bank.items[0].explanation,'**Correct answer: A. Explanation**\n\nOriginal rationale.');
console.log('Results, classification and original rationale preservation tests passed.');

const {performanceFeedback}=require('./quiz.js');
for(const [score,level,celebrate] of [[100,'perfect',true],[80,'strong',true],[79.9,'good',false],[60,'good',false],[59.9,'developing',false],[40,'developing',false],[39.9,'review',false],[20,'review',false],[0,'review',false],[-5,'review',false]]){const f=performanceFeedback(score);assert.equal(f.level,level);assert.equal(f.celebrate,celebrate);assert(f.greeting&&f.advice)}
console.log('Score-based learning and exam feedback boundaries passed.');

// Legacy attempts explicitly without deductions must remain valid after the new default.
assert.deepEqual(validateAttempt({...saved,penalty:0},bank.items),{...saved,penalty:0});


const {questionDifficulty,difficultyCounts,filterDifficulty,historyRow,saveHistoryRow,readHistoryRows,weakTopicRows}=require('./quiz.js');
const levels=['**Difficulty:** Easy','Difficulty: 🟡 Medium','Difficulty: Hard','No label'].map((x,i)=>({...bank.items[0],id:String(i),extra:x}));
assert.deepEqual(difficultyCounts(levels),{all:4,easy:1,medium:1,difficult:1,unknown:1});
assert.equal(filterDifficulty(levels,'medium')[0].id,'1');
assert.equal(questionDifficulty({extra:'This is an easy question.'}),'unknown');
const p='Chapters/Test/MCQs/Example.md',m=new Map(),store={get length(){return m.size},key:i=>[...m.keys()][i],getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,v)};
const first=historyRow(p,'first','timed',bank.items,{'1-0':'A'},1/3,null);
assert(saveHistoryRow(first,store));assert(saveHistoryRow({...first,score:999},store));
assert(saveHistoryRow(historyRow(p,'second','learning',bank.items,{'1-0':'A','2-1':'B'},0,123),store));
assert.deepEqual(readHistoryRows(store).map(x=>x.score),[2,1]);
assert.equal(saveHistoryRow(first,{getItem(){throw Error('storage unavailable')} }),false);
const outcomes={'2026-11-30':{[p]:{a:'correct',b:'incorrect',c:'incorrect',d:'incorrect',e:'incorrect',f:'skipped'}},'2026-12-01':{[p]:{b:'correct',c:'skipped'}}};
assert.deepEqual(weakTopicRows({outcomes,banks:{}}),[{path:p,attempted:5,correct:2,accuracy:40}]);
assert.equal(weakTopicRows({outcomes,banks:{}},6).length,0);
console.log('Difficulty, additive test history and weak topic checks passed.');

// The displayed clock always follows the deadline, not navigation or interval tick counts.
const {timedClock}=require('./quiz.js');
assert.deepEqual(timedClock(600000,600000,0),{seconds:600,text:'10:00',percent:100,urgency:'normal'});
assert.deepEqual(timedClock(600000,600000,300000),{seconds:300,text:'5:00',percent:50,urgency:'urgent'});
assert.deepEqual(timedClock(600000,600000,540000),{seconds:60,text:'1:00',percent:10,urgency:'critical'});
assert.equal(timedClock(600000,600000,599999).text,'0:01');
assert.deepEqual(timedClock(600000,600000,600001),{seconds:0,text:'0:00',percent:0,urgency:'critical'});
assert.equal(timedClock(600000,300000,0).percent,100);
assert.equal(timedClock(600000,undefined,300000).percent,100);
console.log('Canonical timed clock, ring fill and urgency states passed.');

assert.equal(historyRow(p,'elapsed','timed',bank.items,{'1-0':'A'},0,3000,2000).elapsedMs,2000);
assert.equal(Object.hasOwn(historyRow(p,'legacy','timed',bank.items,{'1-0':'A'},0,null),'elapsedMs'),false);
require('./timing.test.cjs');

// Run the root master-paper regression with the existing required quiz test entry point.
require('./master-mocks.test.cjs');


/* Explicit learner backup transfer: no network, no credential keys and no destructive conflicts. */
{
 const Backup=require('./study-backup.js');
 class Store{constructor(rows={}){this.m=new Map(Object.entries(rows));this.failKey=null}get length(){return this.m.size}key(i){return [...this.m.keys()][i]??null}getItem(k){return this.m.get(k)??null}setItem(k,v){if(this.failKey===k)throw Error('Quota');this.m.set(k,String(v))}removeItem(k){this.m.delete(k)}}
 const md='Chapters/Respiratory-System/MCQs/Bank.md',paper='Mock-Tests/NORCET-Mains-Test-Series-001-160.md',timing='nursing-question-timing-v1:'+encodeURIComponent(md)+':fp:visit1',history='nursing-test-history-v1:'+encodeURIComponent(md)+':row1';
 const j=JSON.stringify,record={id:'r1',signature:'sig',start:10,lastSeen:30,answers:{q:'A'},marked:{},finishedAt:30,outcome:{score:1,total:1,correct:1,wrong:0,skipped:0}};
 const source=new Store({'nursing-theme':'dark','nursing-reading-size':'large','nursing-studio-rail':'1','nursing-last':md,'nursing-marks-v1':j([{path:md,stem:'Question one\ncontinued'}]),'nursing-recent-v1':j([{path:md}]),'nursing-routine-v1':j({goal:50,days:{'2026-12-26':{[md]:['fp']}},banks:{[md]:{questions:{fp:{right:true,due:'2026-12-29'}},last:'2026-12-26',total:20}},outcomes:{'2026-12-26':{[md]:{fp:'correct'}}}}),'nursing-completion-v1':j({[md]:{slots:20,signature:'s',at:'2026-12-26T00:00:00.000Z'}}),'nursing-video-done-v1':j(['abcdefghijk']),'nursing-video-recent-v1':j([{id:'abcdefghijk',title:'Respiration',kind:'theory',chapter:'Respiratory-System'}]),'nursing-daily-challenge-v1':j({day:'2026-12-26',path:md}),'nursing-local-weekly-mock-v1':j({week:'2026-12-21',path:paper,signature:'sig'}),['nursing-attempt-v1:'+md]:j({signature:'sig',selected:{q:'A'},finished:false,deadline:99999,penalty:0,at:0}),[history]:j({path:md,id:'row1',mode:'timed',score:1,total:1,correct:1,wrong:0,skipped:0,percentage:100,completedAt:null}),[timing]:j({path:md,fingerprint:'fp',attemptId:'visit1',mode:'timed',outcome:'correct',completedAt:1234,durationMs:300}),['nursing-master-series-v1:active:'+paper]:j(record),['nursing-master-series-v1:history:'+paper]:j([record]),'nursing-weekly-shared-private-token-v1':'SECRET','sb-private-auth-token':'TOKEN','unrelated':'NO'});
 const raw=j(Backup.snapshot(source,'https://old.example',new Date('2026-12-26T00:00:00Z'))),file=Backup.decode(raw);
 assert.equal(file.entries.length,17);assert.equal(file.omitted,0);assert.ok(!raw.includes('SECRET')&&!raw.includes('TOKEN')&&!raw.includes('unrelated'));
 const blank=new Store(),blankPlan=Backup.plan(file,blank);assert.equal(blankPlan.summary.add,17);assert.equal(Backup.apply(blankPlan,blank),17);for(const e of file.entries)assert.equal(blank.getItem(e.key),source.getItem(e.key));assert.equal(Backup.plan(file,blank).changes.length,0);
 const target=new Store({'nursing-theme':'light','nursing-marks-v1':j([{path:md,stem:'Target bookmark'}]),'nursing-video-done-v1':j(['zzzzzzzzzzz']),'nursing-routine-v1':j({goal:50,days:{'2026-12-26':{[md]:['target']}},banks:{[md]:{questions:{target:{right:false,due:'2026-12-27'}},last:'2026-12-26',total:20}},outcomes:{'2026-12-26':{[md]:{target:'incorrect'}}}}),['nursing-attempt-v1:'+md]:j({signature:'sig',selected:{q:'B'},finished:false,deadline:88888,penalty:0,at:0}),['nursing-master-series-v1:history:'+paper]:j([{...record,id:'r2'}]),'sb-private-auth-token':'TARGET'});
 const mixed=Backup.plan(file,target);assert.ok(mixed.summary.conflicts>=2);assert.ok(mixed.summary.merge>=4);Backup.apply(mixed,target);assert.equal(target.getItem('nursing-theme'),'light');assert.equal(JSON.parse(target.getItem('nursing-attempt-v1:'+md)).selected.q,'B');assert.equal(target.getItem('sb-private-auth-token'),'TARGET');assert.equal(JSON.parse(target.getItem('nursing-marks-v1')).length,2);assert.equal(JSON.parse(target.getItem('nursing-master-series-v1:history:'+paper)).length,2);assert.deepEqual(JSON.parse(target.getItem('nursing-routine-v1')).days['2026-12-26'][md],['target','fp']);assert.deepEqual(Object.keys(JSON.parse(target.getItem('nursing-routine-v1')).banks[md].questions),['target','fp']);assert.equal(source.getItem('nursing-theme'),'dark');
 const malicious={...file,entries:[...file.entries,{key:'sb-private-auth-token',value:'oops'}]};assert.throws(()=>Backup.decode(j(malicious)),/unsupported/);assert.throws(()=>Backup.decode(j({...file,entries:[file.entries[0],file.entries[0]]})),/Duplicate/);assert.throws(()=>Backup.decode(j({...file,entries:[{key:'nursing-completion-v1',value:'{"__proto__":{}}'}]})),/Invalid property/);
 const rollback=new Store(),rp=Backup.plan(file,rollback);rollback.failKey=rp.changes[1].key;assert.throws(()=>Backup.apply(rp,rollback),/rolled back/);assert.equal(rollback.length,0);
 const race=new Store(),pp=Backup.plan(file,race);race.setItem(pp.changes[0].key,'changed');assert.throws(()=>Backup.apply(pp,race),/Preview again/);assert.equal(race.length,1);
 console.log('Study backup allowlist, round trip, compatible merge, conflicts, tamper, quota rollback and concurrent-write protection passed.');
}

// Generated browser banks preserve the parser output, existing IDs and rationales.
{
 const {compileQuestionBank,isCompiledBank,sourceFingerprint}=require('./quiz.js');
 const path='Chapters/Test/MCQs/Example.md',compiled=compileQuestionBank(md,path);
 assert.deepEqual(compiled.bank,bank);
 assert.equal(isCompiledBank(JSON.parse(JSON.stringify(compiled)),path,md),true);
 assert.equal(isCompiledBank(compiled,path),true);
 assert.equal(isCompiledBank(compiled,path,md+'\nChanged source'),false);
 assert.equal(isCompiledBank(compiled,path+'-renamed',md),false);
 const changed=JSON.parse(JSON.stringify(compiled));
 changed.bank.items[0].explanation+=' Modified rationale.';
 assert.equal(isCompiledBank(changed,path),false);
 assert.equal(compiled.cacheFingerprint,sourceFingerprint(JSON.stringify(compiled.bank)));
 console.log('Structured cache preserves full parser output and rejects stale or altered payloads.');
}

 
// Local export accepts only complete, internally consistent aggregate results.
{
 const share=require('./result-share.js'),base={completed:true,title:'NORCET Mains — Full Mock 001',mode:'strict',score:0,maximum:160,expectedQuestions:160,correct:0,wrong:0,unanswered:160,durationMs:0,attemptId:'private-id',name:'private-name',answers:{q:'A'}};
 const zero=share.normalize(base);assert.ok(zero);assert.equal(zero.accuracy,null);assert.equal(zero.duration,0);
 assert.match(share.summary(zero),/Score: 0 \/ 160/);assert.match(share.summary(zero),/no answers/);assert.doesNotMatch(JSON.stringify(zero),/private|answers|attemptId/);
 const minus=share.normalize({...base,mode:'flexible',score:-1/3,wrong:1,unanswered:159,durationMs:undefined});assert.equal(minus.accuracy,0);assert.equal(minus.duration,null);assert.match(share.summary(minus),/Score: -0.33 \/ 160/);
 const grouped=share.normalize({...base,title:'SSC MTS full mock',mode:'strict',score:54,maximum:150,expectedQuestions:90,correct:20,wrong:6,unanswered:64,scoreLabel:'Session II merit practice score'});assert.equal(grouped.accuracy,77);assert.match(share.summary(grouped),/Session II merit practice score: 54 \/ 150/);
 assert.equal(share.normalize({...base,completed:false}),null);assert.equal(share.normalize({...base,correct:-1}),null);assert.equal(share.normalize({...base,score:Infinity}),null);assert.equal(share.normalize({...base,mode:'unknown'}),null);assert.equal(share.normalize({...base,title:'https://example.invalid/private'}),null);
 assert.equal(share.normalize({...base,durationMs:NaN}).duration,null);
 assert.equal(share.normalize({...base,wrong:1}),null);assert.equal(share.normalize({...base,expectedQuestions:159}),null);assert.equal(share.normalize({...base,expectedQuestions:undefined}),null);
 const timed=share.normalize({...base,mode:'timed',score:1,correct:2,wrong:1,unanswered:157});assert.equal(timed.accuracy,66.7);assert.match(share.summary(timed),/Accuracy 66.7%/);
 console.log('Result export aggregate validation, complete-only gating, zero/negative scores, no-answer accuracy and privacy passed.');
}
