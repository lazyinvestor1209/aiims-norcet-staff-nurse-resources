/* Railway local-only regression. Uses the actual reviewed bilingual catalog, not synthetic questions. */
'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const S=require('./railway-catalog.js'),B=require('../deployment/railway/build-catalog.cjs');
const data=JSON.parse(B.compose({read:p=>fs.readFileSync(path.join(__dirname,'../content/railway',p),'utf8')}));
const id=data.mocks[0].id,copy=x=>JSON.parse(JSON.stringify(x));
const index=JSON.parse(fs.readFileSync(path.join(__dirname,'../content/railway/source-index.json'),'utf8'));assert.deepEqual(S.catalogCounts(data),{total:index.expectedCounts.questions,practice:0,mock:index.expectedCounts.questions,chapters:0,practiceChapters:0,mocks:index.expectedCounts.mocks});assert.equal(data.questionCount,100*data.mocks.length);
assert.deepEqual(S.profile.counts,[25,25,30,20]);assert.equal(S.profile.minutes,90);
assert.deepEqual([0,1,2,3].map(a=>data.questions.filter(q=>q.mockId===id&&q.answer===a).length),[25,25,25,25]);
assert.deepEqual(['easy','medium','difficult'].map(d=>data.questions.filter(q=>q.mockId===id&&q.difficulty===d).length),[45,45,10]);
for(const tamper of [x=>x.questions[0].translations.hi.options.pop(),x=>x.questions[0].translations.hi.rationale='missing',x=>x.questions[0].reviewed=false,x=>x.mocks[0].scoring.incorrect.denominator=100,x=>x.mocks[0].questionIds[1]=x.mocks[0].questionIds[0]]){const c=copy(data);tamper(c);assert.throws(()=>S.validate(c))}
const store=new Map([['sarkaripe-exam:ssc:attempts:v1','ssc untouched'],['nursing-test-history','nursing untouched']]),storage={getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,v)};
assert.throws(()=>S.makeAttempt(data,id,100000,'strict'),/Invalid Railway attempt start/);
const now=100000,a=S.makeAttempt(data,id,now,'strict','en');assert.equal(a.family,'railway');assert.equal(a.questionOrder.length,100);
assert.equal(S.attemptWindow(a,now+15*60000).first,0);assert.equal(S.attemptWindow(a,now+45*60000).last,100);assert.equal(S.canUse(a,99,now+45*60000),true);
const q=a.questionOrder[99];S.choose(a,99,q.answer,now+45*60000);const exactAnswer=a.answers[q.id],before=S.locale(q,'en').text;
S.setLanguage(a,'bilingual_en_hi');assert.equal(S.locale(q,a.language).options.length,4);assert.deepEqual(S.locale(q,a.language).options,q.options.map((v,i)=>v===q.translations.hi.options[i]?v:v+'\n'+q.translations.hi.options[i]));assert.ok(S.locale(q,a.language).text.includes(q.translations.hi.text));assert.equal(a.answers[q.id],exactAnswer);S.setLanguage(a,'hi');assert.notEqual(S.locale(q,'hi').text,before);assert.equal(a.answers[q.id],exactAnswer);assert.equal(q.answer,exactAnswer);
S.choose(a,0,(a.questionOrder[0].answer+1)%4,now+45*60000+1);S.mark(a,0,true,now+45*60000+1);assert.throws(()=>S.pause(a,now+45*60000+2));
S.save(storage,a);const loaded=S.load(storage)[0];assert.equal(loaded.language,'hi');assert.deepEqual(loaded.answers,a.answers);assert.equal(loaded.elapsedMs,a.elapsedMs);assert.equal(loaded.questionOrder[99].id,q.id);
const stale=copy(loaded);S.setLanguage(loaded,'en');S.save(storage,loaded);assert.throws(()=>S.save(storage,stale),/another tab/);
const result=S.finish(loaded,now+90*60000);assert.deepEqual([result.scoreThirds,result.score,result.right,result.wrong,result.blank],[2,2/3,1,1,98]);assert.equal(result.elapsedMs,90*60000);S.save(storage,loaded);
assert.equal(S.load(storage)[0].result.scoreThirds,2);assert.equal(S.canUse(loaded,99,now+90*60000),false);
S.setLanguage(loaded,'hi');S.save(storage,loaded);assert.equal(S.load(storage)[0].language,'hi');assert.deepEqual(S.load(storage)[0].result,result);
const corrupt=copy(loaded);corrupt.result.scoreThirds=3;assert.equal(S.validAttempt(corrupt),false);assert.throws(()=>S.save(storage,corrupt));
const flex=S.makeAttempt(data,id,now,'flexible','hi');S.choose(flex,60,flex.questionOrder[60].answer,now+1200);S.pause(flex,now+2000);assert.equal(S.attemptWindow(flex,now+200000).elapsedMs,2000);assert.equal(S.canUse(flex,0,now+200000),false);S.setLanguage(flex,'en');S.save(storage,flex);
const reopened=S.load(storage).find(x=>x.id===flex.id);S.resume(reopened,now+300000);assert.equal(S.attemptWindow(reopened,now+301000).elapsedMs,3000);assert.equal(S.canUse(reopened,0,now+301000),true);
const oldSnapshot=copy(reopened);oldSnapshot.questionOrder[0].text='Changed';assert.throws(()=>S.save(storage,oldSnapshot));assert.equal(store.get('sarkaripe-exam:ssc:attempts:v1'),'ssc untouched');assert.equal(store.get('nursing-test-history'),'nursing untouched');
for(const paper of data.mocks){const attempt=S.makeAttempt(data,paper.id,now,'strict','bilingual_en_hi');assert.deepEqual(attempt.questionOrder.map(q=>q.id),paper.questionIds);assert.ok(attempt.questionOrder.every(q=>q.mockId===paper.id&&q.translations.hi.options.length===4));S.choose(attempt,0,attempt.questionOrder[0].answer,now+1);S.choose(attempt,1,(attempt.questionOrder[1].answer+1)%4,now+2);assert.deepEqual([S.finish(attempt,now+3).scoreThirds,attempt.result.blank],[2,98]);}
const empty=S.makeAttempt(data,id,now,'strict','en');assert.deepEqual([S.finish(empty,now+90*60000).scoreThirds,empty.result.blank],[0,100]);
assert.equal(S.formatScore(-1/3),'-0.33');assert.equal(S.formatScore(2/3),'0.67');
const dup=JSON.stringify([loaded,loaded]);store.set(S.storageKey,dup);assert.equal(S.load(storage).length,0);assert.equal(S.historyStatus(storage).blockedNewSaves,true);assert.throws(()=>S.save(storage,flex));assert.equal(store.get(S.storageKey),dup);
console.log('Railway reviewed catalog, overall timer, exact thirds, bilingual parity and local isolation passed');
