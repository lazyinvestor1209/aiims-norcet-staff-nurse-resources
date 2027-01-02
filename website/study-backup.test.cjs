'use strict';
const assert=require('node:assert/strict');
const B=require('./study-backup.js'),S=require('./ssc-catalog.js');
const sourceOrigin='https://sarkaripe.pages.dev',destOrigin='https://www.justmockai.com';
const day='2026-12-29',path='Chapters/Nursing-Foundations/MCQs/Bank.md',paper='Mock-Tests/Archived-Paper.md',now=1798502400000;
const prefix='nursing-master-series-v1:',sscAttempts=S.storageKey,sscPractice=S.practiceKey;
function store(entries={}){
 const data=new Map(Object.entries(entries));return {get length(){return data.size},key:i=>[...data.keys()][i]??null,getItem:k=>data.get(k)??null,setItem:(k,v)=>data.set(k,String(v)),removeItem:k=>data.delete(k),dump:()=>Object.fromEntries(data)};
}
const J=JSON.stringify;
const history={id:'completed-nursing-test',path,mode:'timed',score:1,percentage:100,total:1,correct:1,wrong:0,skipped:0,completedAt:now};
const timing={path,fingerprint:'abc-3',attemptId:'a1',mode:'timed',outcome:'correct',completedAt:now,durationMs:1234};
const answer={day,path,fingerprint:'abc-3',attemptId:'a1',at:now,outcome:'correct'};
const attempt={signature:'v1-signature',selected:{a:'A'},answerActivity:{a:{day,at:now}},deadline:now+60000,finished:false,penalty:1/3,at:0,submitReason:'submitted',completedAt:null};
const master={id:'old-norcet',signature:'old-v1',start:now,lastSeen:now+60000,answers:{a:'B'},marked:{},answerActivity:{a:{day,at:now}},timing:{version:1,partial:false,questionMs:{a:1500},sectionMs:{0:1500}}};
const flexible={...master,id:'flex-norcet',mode:'flexible',pausedAt:now+60000,pausedMs:0,clockRevision:1};
function ssc(id,mode='strict',profile=S.profiles[0]){
 const questionOrder=Array.from({length:profile.questions},(_,i)=>({id:'ssc:fixture-'+i,text:'Synthetic question '+i,options:['a','b','c','d'],answer:0,rationale:'Synthetic rationale '+i,source:{kind:'original',reference:'Synthetic only'},chapterId:'arithmetic',topicId:'number-system',difficulty:'easy'}));
 return {schema:1,family:'ssc',id,profileId:profile.id,mockId:'fixture-mock',mockTitle:'Fixture',title:'Fixture',mockVersion:1,mode,profileSnapshot:JSON.parse(J(profile)),startedAt:now,revision:3,updatedAt:now,elapsedMs:0,activeSince:now,activeBaseMs:0,pausedAt:null,lastIndex:0,questionOrder,answers:{},marked:[],answerDays:{},lastAnswerDay:{},completedAt:null,result:null};
}
const strict=ssc('ssc-strict-fixture'),flex=ssc('ssc-flex-fixture','flexible'),complete=ssc('ssc-completed-fixture');
S.choose(strict,0,0,now);S.pause(flex,now+1000);S.choose(complete,0,0,now);S.finish(complete,now+1000);
assert.equal(S.historyStatus(store({[sscAttempts]:J([strict,flex,complete])})).valid,3);
const practice={id:'ssc:practice-fixture',day,answer:0,correct:true,chapterId:'arithmetic',topicId:'number-system'};
const keys={
 'nursing-theme':'dark','sarkaripe-theme-preset-v1':'midnight','sarkaripe-exam-v1':'ssc','nursing-reading-size':'large','nursing-studio-rail':'1','nursing-last':path,
 'nursing-marks-v1':J([{path,stem:'Source mark'}]),'nursing-recent-v1':J([{path}]),
 'nursing-video-done-v1':J(['abcdefghijk']),'nursing-video-recent-v1':J([{id:'abcdefghijk',title:'Synthetic',kind:'theory',chapter:'Nursing-Foundations'}]),
 'nursing-completion-v1':J({[path]:{mode:'done'}}),'nursing-routine-v1':J({goal:50,days:{[day]:{[path]:['abc-3']}},banks:{[path]:{questions:{'abc-3':{right:true,due:day}},total:1,last:day}},outcomes:{[day]:{[path]:{'abc-3':'correct'}}},streakDeferred:{[day]:{[path]:['abc-3']}}}),
 'nursing-daily-challenge-v1':J({day,path}),'nursing-local-weekly-mock-v1':J({week:'2026-W53',path:paper,signature:'old-v1'}),
 ['nursing-attempt-v1:'+path]:J(attempt),['nursing-test-history-v1:'+encodeURIComponent(path)+':'+history.id]:J(history),
 ['nursing-question-timing-v1:'+encodeURIComponent(path)+':abc-3:a1']:J(timing),
 ['nursing-study-streak-day-v1:manual:'+day]:'1',['sarkaripe-exam:ssc:study-day-v1:manual:'+day]:'1',
 ['justmockai-exam:railway:study-day-v1:manual:'+day]:'1',['justmockai-exam:all:study-day-v1:manual:'+day]:'1',
 ['nursing-study-streak-day-v1:'+day]:'1',['nursing-study-answer-v1:'+J([day,path,answer.fingerprint])]:J(answer),
 [prefix+'active:'+paper]:J(master),[prefix+'history:'+paper]:J([{...master,id:'completed-norcet',finishedAt:now+60000,outcome:{score:1,total:160,correct:1,wrong:0,skipped:159}}]),
 [prefix+'flex:active:'+paper]:J(flexible),[prefix+'flex:history:'+paper]:J([{...flexible,id:'completed-flex',finishedAt:now+60000,outcome:{score:1,total:160,correct:1,wrong:0,skipped:159}}]),
 ['sarkaripe-exam:ssc:study-day-v1:'+day]:'1',[sscPractice]:J([practice]),[sscAttempts]:J([strict,flex,complete])
};
const src=store({...keys,'foreign-auth-token':'EXCLUDED','nursing-weekly-shared-private-token-v1':'PRIVATE','sarkaripe-exam:ssc:token':'EXCLUDED','nursing-study-streak-day-v1:2026-02-31':'1'});
const before=src.dump(),file=B.snapshot(src,sourceOrigin,new Date(now)),decoded=B.decode(J(file));
assert.equal(decoded.version,2);assert.equal(decoded.entries.length,Object.keys(keys).length);assert.equal(decoded.omitted,0);
assert.deepEqual(src.dump(),before);assert.ok(!J(file).includes('EXCLUDED')&&!J(file).includes('PRIVATE'));
const dest=store(),empty=dest.dump(),p=B.plan(decoded,dest);
assert.deepEqual(dest.dump(),empty);assert.equal(p.summary.add,Object.keys(keys).length);
assert.equal(B.apply(p,dest),Object.keys(keys).length);assert.deepEqual(dest.dump(),keys);assert.deepEqual(src.dump(),before);
assert.equal(S.historyStatus(dest).valid,3);assert.equal(B.plan(decoded,dest).changes.length,0);
assert.equal(B.snapshot(dest,destOrigin,new Date(now)).origin,destOrigin);
// Optional Ember is a dark preset, exported and explicitly restored without
// overwriting an existing destination theme or weakening legacy compatibility.
const emberKeys={'nursing-theme':'dark','sarkaripe-theme-preset-v1':'ember'};
const emberBackup=B.decode(J(B.snapshot(store(emberKeys),sourceOrigin,new Date(now))));
assert.equal(emberBackup.entries.length,2);
const emberDest=store();B.apply(B.plan(emberBackup,emberDest),emberDest);
assert.deepEqual(emberDest.dump(),emberKeys);
const emberOnly=store({'sarkaripe-theme-preset-v1':'ember'});
B.apply(B.plan(emberBackup,emberOnly),emberOnly);assert.deepEqual(emberOnly.dump(),emberKeys);
const emberConflict=store({'nursing-theme':'light','sarkaripe-theme-preset-v1':'sky'});
assert.equal(B.plan(emberBackup,emberConflict).changes.length,0);
const changed={...complete,revision:99};
const p2={...practice,answer:2,correct:false};
const fresh=ssc('ssc-new-destination');
const conflict=store({'nursing-theme':'light','nursing-marks-v1':J([{path,stem:'Destination mark'}]),[sscPractice]:J([p2]),[sscAttempts]:J([changed,fresh]),[prefix+'active:'+paper]:J({...master,id:'destination-nursing'}),'nursing-routine-v1':J({days:{[day]:{[path]:['abc-3']}},banks:{},outcomes:{}})});
const c=B.plan(decoded,conflict);assert.ok(c.summary.conflicts>=4);B.apply(c,conflict);
assert.equal(conflict.getItem('nursing-theme'),'light');assert.equal(conflict.getItem('sarkaripe-theme-preset-v1'),null);
assert.equal(conflict.getItem(sscPractice),J([p2]));
assert.deepEqual(JSON.parse(conflict.getItem(sscAttempts)),[changed,fresh,strict,flex]);
assert.equal(JSON.parse(conflict.getItem(prefix+'active:'+paper)).id,'destination-nursing');
assert.deepEqual(JSON.parse(conflict.getItem('nursing-routine-v1')).streakDeferred[day][path],[]);
assert.equal(JSON.parse(conflict.getItem('nursing-marks-v1')).length,2);
const legacyRow={id:'legacy-summary',finishedAt:now,outcome:{score:15,total:160}};
const legacyStore=store({[prefix+'history:'+paper]:J([legacyRow])});
const legacyFile=B.decode(J(B.snapshot(legacyStore,sourceOrigin,new Date(now))));
assert.deepEqual(JSON.parse(legacyFile.entries[0].value),[legacyRow]);
const legacyDest=store();B.apply(B.plan(legacyFile,legacyDest),legacyDest);assert.deepEqual(legacyDest.dump(),legacyStore.dump());
const v1={...file,version:1,entries:file.entries.filter(x=>['nursing-theme','nursing-marks-v1'].includes(x.key))};
assert.equal(B.decode(J(v1)).entries.length,2);
const withEntry=e=>J({...file,entries:[e]});
for(const e of [
 {key:'foreign-auth-token',value:'evil'},
 {key:'nursing-study-streak-day-v1:2026-02-31',value:'1'},
 {key:'nursing-attempt-v1:Chapters/../secret.md',value:J(attempt)},
 {key:'nursing-marks-v1',value:'[{"path":"'+path+'","stem":"test","__proto__":{"polluted":true}}]'},
 {key:'nursing-marks-v1',value:J([{path,stem:'test',password:'secret'}])},
 {key:sscAttempts,value:J([{...strict,questionOrder:[]}])},
 {key:sscAttempts,value:J([strict,strict])},
 {key:sscPractice,value:J([practice,practice])},
 {key:'nursing-study-answer-v1:'+J([day,path,'different-1']),value:J(answer)},
 {key:prefix+'flex:active:'+paper,value:J(master)},
 {key:prefix+'history:'+paper,value:J([{...master,finishedAt:now,outcome:{}}])},
 {key:prefix+'history:'+paper,value:J([{id:'bad',finishedAt:now,outcome:{score:'oops',total:160}}])},
 {key:prefix+'active:'+paper,value:J({...master,finishedAt:now,outcome:{}})},
 {key:prefix+'active:'+paper,value:J({...master,timing:{version:1,questionMs:{a:1}}})},
 {key:prefix+'active:'+paper,value:J({...master,timing:{}})},
 {key:'nursing-attempt-v1:'+path,value:J({...attempt,penalty:9})},
 {key:'nursing-attempt-v1:'+path,value:J({...attempt,at:-1})},
 {key:'nursing-attempt-v1:'+path,value:J({...attempt,selected:{a:'Z'}})},
 {key:'nursing-marks-v1',value:J([{path,stem:'test',token:'SECRET'}])},
 {key:'nursing-recent-v1',value:J([{path,arbitrary:'SECRET'}])},
 {key:'nursing-routine-v1',value:J({days:{},banks:{[path]:{questions:{a:{right:true,due:day,arbitrary:'SECRET'}}}}})},
 {key:sscAttempts,value:J([{...strict,questionOrder:strict.questionOrder.map((q,i)=>i===0?{...q,source:{...q.source,arbitrary:'SECRET'}}:q)}])}
])assert.throws(()=>B.decode(withEntry(e)));
assert.throws(()=>B.decode(J({...file,entries:[file.entries[0],file.entries[0]]})));
assert.throws(()=>B.decode(J({...file,version:999})));
assert.throws(()=>B.decode(J({...file,omitted:-1})));
assert.throws(()=>B.decode(' '.repeat(B.MAX_BYTES+1)));
assert.throws(()=>B.decode('é'.repeat(B.MAX_BYTES/2+1)));
assert.equal(Object.prototype.polluted,undefined);
// Cross-key same-paper/mode identity conflicts cannot replace destination
// active or historical snapshots on import, or via a later finish.
const liveKey=prefix+'active:'+paper,historyKey=prefix+'history:'+paper;
const result={...master,finishedAt:now+60000,outcome:{score:1,total:160,correct:1,wrong:0,skipped:159}};
const only=(k,v)=>B.decode(withEntry({key:k,value:J(v)}));
const hasActive=store({[liveKey]:J(master)});
const incomingHistory=only(historyKey,[result]);const ph=B.plan(incomingHistory,hasActive);assert.equal(ph.summary.conflicts,1);assert.equal(ph.changes.length,0);assert.equal(hasActive.getItem(liveKey),J(master));
const hasHistory=store({[historyKey]:J([result])});const pa=B.plan(only(liveKey,master),hasHistory);assert.equal(pa.summary.conflicts,1);assert.equal(pa.changes.length,0);assert.equal(hasHistory.getItem(historyKey),J([result]));
const identical=B.decode(J({...file,entries:[{key:liveKey,value:J(result)},{key:historyKey,value:J([result])}]}));
const both=store();B.apply(B.plan(identical,both),both);assert.equal(both.getItem(liveKey),J(result));assert.equal(both.getItem(historyKey),J([result]));
const conflictingPair=B.decode(J({...file,entries:[{key:liveKey,value:J(master)},{key:historyKey,value:J([result])}]}));
const emptyPair=store(),pc=B.plan(conflictingPair,emptyPair);assert.equal(pc.summary.conflicts,1);B.apply(pc,emptyPair);assert.equal(emptyPair.getItem(liveKey),null);assert.equal(emptyPair.getItem(historyKey),J([result]));
const changedCounterpart=store(),counterPlan=B.plan(only(historyKey,[result]),changedCounterpart);changedCounterpart.setItem(liveKey,J(master));assert.throws(()=>B.apply(counterPlan,changedCounterpart));
const corrupt=store({[sscAttempts]:J([strict,{...flex,questionOrder:[]}])});
const rescued=B.snapshot(corrupt,sourceOrigin,new Date(now));assert.equal(rescued.omitted,1);assert.deepEqual(JSON.parse(rescued.entries[0].value),[strict]);
assert.equal(JSON.parse(corrupt.getItem(sscAttempts)).length,2);
const stale=store(),stalePlan=B.plan(decoded,stale);stale.setItem('nursing-theme','light');assert.throws(()=>B.apply(stalePlan,stale));assert.deepEqual(stale.dump(),{'nursing-theme':'light'});
const quota=store(),quotaPlan=B.plan(decoded,quota),put=quota.setItem;let writes=0;quota.setItem=(...a)=>{if(++writes===2)throw Error('Quota exceeded');put(...a)};assert.throws(()=>B.apply(quotaPlan,quota));assert.deepEqual(quota.dump(),{});
console.log('Study backup v2: all supported Nursing and SSC data, legacy compatibility, immutable conflicts, partial recovery, hostile input, preview and rollback passed.');

// Grouped-session MTS snapshot round-trip: qualifying and merit marks remain distinct.
const mtsProfile=S.profiles.find(p=>p.id==='mts-2025-cbe'),mtsStrict=ssc('mts-strict-fixture','strict',mtsProfile),mtsFlex=ssc('mts-flex-fixture','flexible',mtsProfile);
S.choose(mtsStrict,1,1,now);S.choose(mtsStrict,20,0,now);S.choose(mtsStrict,40,0,now+45*60000);S.choose(mtsStrict,41,1,now+45*60000);S.finish(mtsStrict,now+45*60000+1000);
S.choose(mtsFlex,20,0,now);S.choose(mtsFlex,41,1,now);S.pause(mtsFlex,now+1000);
const mtsStorage=store({[sscAttempts]:J([mtsStrict,mtsFlex,complete])}),mtsFile=B.decode(J(B.snapshot(mtsStorage,sourceOrigin,new Date(now)))),mtsDest=store();
B.apply(B.plan(mtsFile,mtsDest),mtsDest);assert.equal(mtsDest.getItem(sscAttempts),mtsStorage.getItem(sscAttempts));
const restored=S.load(mtsDest);assert.equal(restored.length,3);assert.equal(restored[0].result.score,2);assert.equal(restored[0].result.qualifying[1].score,3);assert.equal(S.attemptWindow(restored[1],now+60000).elapsedMs,1000);assert.equal(S.attemptWindow(restored[1],now+60000).paused,true);
const tampered=structuredClone(mtsStrict);tampered.profileSnapshot.timedWindows[0].private='not allowed';assert.throws(()=>B.decode(withEntry({key:sscAttempts,value:J([tampered])})));
const wrongMts=structuredClone(mtsStrict);wrongMts.profileSnapshot.subjectPenalties[0]=1;assert.throws(()=>B.decode(withEntry({key:sscAttempts,value:J([wrongMts])})));
console.log('MTS grouped-session backup round-trip and tampered snapshot rejection passed.');

const Rail=require('./railway-catalog.js'),RailBuilder=require('../deployment/railway/build-catalog.cjs'),fs=require('node:fs'),nodePath=require('node:path');
const railData=JSON.parse(RailBuilder.compose({read:p=>fs.readFileSync(nodePath.join(__dirname,'../content/railway',p),'utf8')}));
const railStore=store({'nursing-last':path,'sarkaripe-exam-v1':'railway'});
const rail=Rail.makeAttempt(railData,railData.mocks[0].id,now,'strict','bilingual_en_hi');
Rail.choose(rail,0,rail.questionOrder[0].answer,now);Rail.choose(rail,1,(rail.questionOrder[1].answer+1)%4,now);Rail.finish(rail,now+2000);Rail.save(railStore,rail);
const railFile=B.decode(J(B.snapshot(railStore,sourceOrigin,new Date(now)))),railDest=store({'nursing-last':paper});
B.apply(B.plan(railFile,railDest),railDest);
assert.equal(railDest.getItem(Rail.storageKey),railStore.getItem(Rail.storageKey));
assert.equal(railDest.getItem('nursing-last'),paper);
assert.equal(Rail.load(railDest)[0].result.scoreThirds,2);
assert.equal(railDest.getItem('sarkaripe-exam-v1'),'railway');
const railCorrupt=structuredClone(rail);railCorrupt.questionOrder[0].private='not allowed';assert.throws(()=>B.decode(withEntry({key:Rail.storageKey,value:J([railCorrupt])})));
assert.throws(()=>B.decode(withEntry({key:Rail.storageKey,value:J([rail,rail])})));
console.log('Railway real bilingual local snapshot backup and duplicate/unknown field rejection passed.');


// Typed JSON Mains v1 keeps exact strict and flexible saved attempts and answer ledger through explicit transfer.
for(const id of ['norcet-mains-014','norcet-mains-new-year-2027-special']){
 const typedPath='Mock-Tests/'+id+'-v1.json',qid=id+'-q001',signature='a'.repeat(64)+'-160';
 const base={id:'typed-active',signature,start:now,lastSeen:now+1000,answers:{[qid]:'A'},marked:{[qid]:true},answerActivity:{[qid]:{day,at:now}},timing:{version:1,partial:false,questionMs:{[qid]:500},sectionMs:{0:500}},current:0};
 const flex={...base,id:'typed-flex',mode:'flexible',pausedAt:now+1000,pausedMs:0,clockRevision:1};
 const done={...base,id:'typed-complete',finishedAt:now+1000,outcome:{score:1,total:160,correct:1,wrong:0,skipped:159}};
 const flexDone={...flex,id:'typed-flex-complete',finishedAt:now+1000,outcome:done.outcome};
 const typedAnswer={...answer,path:typedPath,fingerprint:'abc-9',attemptId:base.id};
 const typedKeys={[prefix+'active:'+typedPath]:J(base),[prefix+'history:'+typedPath]:J([done]),[prefix+'flex:active:'+typedPath]:J(flex),[prefix+'flex:history:'+typedPath]:J([flexDone]),['nursing-study-answer-v1:'+J([day,typedPath,typedAnswer.fingerprint])]:J(typedAnswer)};
 const typedSource=store(typedKeys),typedDest=store();
 const typedFile=B.decode(J(B.snapshot(typedSource,sourceOrigin,new Date(now))));
 assert.equal(typedFile.omitted,0);assert.equal(typedFile.entries.length,5);
 const plan=B.plan(typedFile,typedDest);assert.deepEqual(typedDest.dump(),{});B.apply(plan,typedDest);
 assert.deepEqual(typedDest.dump(),typedKeys);assert.deepEqual(typedSource.dump(),typedKeys);
 for(const e of [
  {key:prefix+'active:'+typedPath,value:J({...base,answers:{'norcet-mains-015-q001':'A'}})},
  {key:prefix+'history:'+typedPath,value:J([{...done,signature:'unknown'}])},
  {key:prefix+'active:'+typedPath.replace('-v1','-v2'),value:J(base)},
  {key:prefix+'active:Mock-Tests/arbitrary.json',value:J(base)},
  {key:prefix+'history:'+typedPath,value:J([{...done,outcome:{...done.outcome,total:159,skipped:158}}])}
 ])assert.throws(()=>B.decode(withEntry(e)));
}
