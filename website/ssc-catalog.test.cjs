const assert=require('node:assert/strict');
const S=require('./ssc-catalog.js');
const empty={schema:1,exam:'ssc',chapters:[],questions:[],mocks:[],questionCount:0};
assert.equal(S.validate(empty).questionCount,0);
const reviewed=S.validate(require('./ssc-catalog.json'));
assert.deepEqual(S.catalogCounts(reviewed),{total:620,practice:220,mock:400,chapters:19,practiceChapters:19,mocks:4});
assert.equal(reviewed.questionCount,620);assert.equal(reviewed.practiceQuestionCount,220);assert.equal(reviewed.mockQuestionCount,400);
assert.equal(reviewed.mocks[0].id,'cgl-2026-tier1-mock-01');assert.equal(reviewed.mocks[0].version,1);
const p01Ids=Array.from({length:20},(_,i)=>'ssc:arith-p01-'+String(i+1).padStart(3,'0'));
const p02Ids=[1,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21].map(i=>'ssc:arith-p02-'+String(i).padStart(3,'0'));
const r02Ids=[1,2,21,22,5,23,7,8,9,24,11,25,26,14,15,16,17,18,19,20].map(i=>'ssc:reasoning-practice-001-'+String(i).padStart(3,'0'));
const e01Ids=Array.from({length:20},(_,i)=>'ssc:english-p01-'+String(i+1).padStart(3,'0'));
const ga01Ids=Array.from({length:20},(_,i)=>'ssc:ga-p01-'+String(i+1).padStart(3,'0'));
const qf01Ids=Array.from({length:20},(_,i)=>'ssc:quant-foundation-p01-'+String(i+1).padStart(3,'0'));
const r03Ids=Array.from({length:20},(_,i)=>'ssc:reasoning-practice-002-'+String(i+1).padStart(3,'0'));
const gaNewIds=['neighbours','static'].flatMap(ch=>Array.from({length:10},(_,i)=>'ssc:ga-'+ch+'-p01-'+String(i+1).padStart(3,'0')));
const geoTrigIds=Array.from({length:20},(_,i)=>'ssc:quant-geo-trig-p01-'+String(i+1).padStart(3,'0'));
const p620EnglishIds=Array.from({length:20},(_,i)=>'ssc:english-comprehension-vocabulary-p01-'+String(i+1).padStart(3,'0'));
const p620GAIds=['polity','culture'].flatMap(ch=>Array.from({length:10},(_,i)=>'ssc:ga-'+ch+'-p01-'+String(i+1).padStart(3,'0')));
const p620Rows=reviewed.questions.slice(580,620);
assert.deepEqual(p620Rows.map(q=>q.id),[...p620EnglishIds,...p620GAIds]);
assert.equal(p620Rows.slice(0,20).map(q=>'ABCD'[q.answer]).join(''),'CADBBCADDCBACABDCBAD');
assert.equal(p620Rows.slice(20).map(q=>'ABCD'[q.answer]).join(''),'CBADACDBDABCDABCDABC');
for(const [rows,profiles] of [[p620Rows.slice(0,20),['cgl-2026-tier1','chsl-2026-tier1']],[p620Rows.slice(20),['cgl-2026-tier1']]]){
 assert.deepEqual(['easy','medium','difficult'].map(level=>rows.filter(q=>q.difficulty===level).length),[8,8,4]);
 assert.deepEqual([0,1,2,3].map(answer=>rows.filter(q=>q.answer===answer).length),[5,5,5,5]);
 assert.ok(rows.every(q=>q.reviewed===true&&q.purpose==='practice'&&q.mockId===undefined&&q.source.kind==='original'&&!/pending|synthetic|test only/i.test(q.source.reference)&&JSON.stringify(q.examProfiles)===JSON.stringify(profiles)&&q.optionRationales.length===4&&q.rationale===q.optionRationales.map((r,i)=>'ABCD'[i]+'. '+(i===q.answer?'Correct.':'Incorrect.')+' '+r).join('\n\n')));
}
assert.deepEqual(S.practiceQuestions(reviewed).map(x=>x.id),[...p01Ids,...p02Ids,...r02Ids,...e01Ids,...ga01Ids,...qf01Ids,...r03Ids,...gaNewIds,...geoTrigIds,...p620EnglishIds,...p620GAIds]);
const addedPractice=reviewed.questions.slice(440,480);
assert.deepEqual(addedPractice.map(q=>q.id),[...gaNewIds,...geoTrigIds]);
assert.equal(addedPractice.slice(0,20).map(q=>'ABCD'[q.answer]).join(''),'BACDABDCADCBDAACBDCB');
assert.equal(addedPractice.slice(20).map(q=>'ABCD'[q.answer]).join(''),'BADCBDACCBDACABDADCB');
for(const [rows,profiles] of [[addedPractice.slice(0,20),['cgl-2026-tier1']],[addedPractice.slice(20),['cgl-2026-tier1','chsl-2026-tier1']]]){
 assert.deepEqual(['easy','medium','difficult'].map(level=>rows.filter(q=>q.difficulty===level).length),[8,8,4]);
 assert.deepEqual([0,1,2,3].map(answer=>rows.filter(q=>q.answer===answer).length),[5,5,5,5]);
 assert.ok(rows.every(q=>q.reviewed===true&&q.purpose==='practice'&&q.mockId===undefined&&q.source.kind==='original'&&!/pending|synthetic|test only/i.test(q.source.reference)&&JSON.stringify(q.examProfiles)===JSON.stringify(profiles)&&q.optionRationales.length===4));
}
const newestPractice=reviewed.questions.slice(300,340);
assert.deepEqual(newestPractice.map(q=>q.id),[...qf01Ids,...r03Ids]);
assert.equal(newestPractice.slice(0,20).map(q=>'ABCD'[q.answer]).join(''),'BADCBDACCBDACABDADCB');
assert.equal(newestPractice.slice(20).map(q=>'ABCD'[q.answer]).join(''),'BDACDBACCADBDCABDBAC');
assert.ok(newestPractice.every(q=>JSON.stringify(q.examProfiles)==='["cgl-2026-tier1"]'));
const additions=reviewed.questions.slice(120,160),latest=reviewed.questions.slice(160,200);
assert.deepEqual(additions.map(x=>x.id),[...p02Ids,...r02Ids]);
assert.deepEqual(additions.slice(0,20).map(x=>'ABCD'[x.answer]).join(''),'CDBBDACACBDDBCACABDA');
assert.deepEqual(additions.slice(20).map(x=>'ABCD'[x.answer]).join(''),'CADBBDACDBADCABCBCDA');
assert.deepEqual(latest.map(x=>x.id),[...e01Ids,...ga01Ids]);
assert.equal(latest.slice(0,20).map(x=>'ABCD'[x.answer]).join(''),'BDACABDCCADBACBDBDCA');
assert.equal(latest.slice(20).map(x=>'ABCD'[x.answer]).join(''),'DBACADBCBDACCBDAACBD');
assert.ok(latest.every(q=>JSON.stringify(q.examProfiles)==='["cgl-2026-tier1"]'));
for(const rows of [additions.slice(0,20),additions.slice(20),latest.slice(0,20),latest.slice(20),newestPractice.slice(0,20),newestPractice.slice(20)]){
 assert.deepEqual(['easy','medium','difficult'].map(level=>rows.filter(q=>q.difficulty===level).length),[8,8,4]);
 assert.deepEqual([0,1,2,3].map(answer=>rows.filter(q=>q.answer===answer).length),[5,5,5,5]);
 assert.ok(rows.every(q=>q.reviewed===true&&q.purpose==='practice'&&q.mockId===undefined&&q.source.kind==='original'&&!/pending|synthetic|test only/i.test(q.source.reference)&&q.optionRationales.length===4&&q.rationale===q.optionRationales.map((r,i)=>'ABCD'[i]+'. '+(i===q.answer?'Correct.':'Incorrect.')+' '+r).join('\n\n')));
}
assert.equal(new Set(reviewed.questions.map(q=>q.objective.normalize('NFKC').toLowerCase().replace(/[^\p{L}\p{N}]/gu,''))).size,620);
assert.equal(new Set(reviewed.questions.map(q=>q.text.normalize('NFKC').toLowerCase().replace(/[^\p{L}\p{N}]/gu,''))).size,620);
assert.deepEqual(S.practiceQuestions(reviewed).filter(q=>q.chapterId==='quant-arithmetic'&&q.topicId==='time-distance').length,11);
assert.equal(S.practiceQuestions(reviewed).filter(q=>q.chapterId==='quant-arithmetic').length,40);
assert.equal(S.practiceQuestions(reviewed).filter(q=>q.chapterId==='reasoning-logical').length,40);
for(const [id,count] of Object.entries({'quant-number-system':6,'quant-algebra':4,'quant-geometry':12,'quant-mensuration':4,'quant-trigonometry':11,'quant-data-interpretation':3}))assert.equal(S.practiceQuestions(reviewed).filter(q=>q.chapterId===id).length,count);
assert.deepEqual(S.practiceQuestions(reviewed).filter(q=>q.chapterId==='reasoning-logical'&&q.topicId==='date-city-matching').map(q=>q.id),[r03Ids[4]]);
for(const [id,count] of Object.entries({'english-grammar':10,'english-vocabulary':16,'english-comprehension':14,'ga-history':4,'ga-polity':13,'ga-economy':4,'ga-science':4,'ga-geography':3,'ga-culture':12,'ga-neighbours':10,'ga-static':10}))assert.equal(S.practiceQuestions(reviewed).filter(q=>q.chapterId===id).length,count);
const cglOnly=new Set(r02Ids.filter(id=>Number(id.slice(-3))>=21));
for(const q of additions.slice(20)){assert.deepEqual(q.examProfiles,cglOnly.has(q.id)?['cgl-2026-tier1']:['cgl-2026-tier1','chsl-2026-tier1','cgl-2026-tier2-paper1-session1','chsl-2026-tier2-session1'])}
const manifestText=require('node:fs').readFileSync(require('node:path').join(__dirname,'ssc-catalog.json'),'utf8');
const originalStart=manifestText.indexOf('  "questions": [')+'  "questions": ['.length;
const firstMockStart=manifestText.indexOf('\n    {\n      "id": "ssc:cgl-t1-m01-r01"');
assert.ok(originalStart>0&&firstMockStart>originalStart&&manifestText[firstMockStart-1]===',');
const originalPracticeText=manifestText.slice(originalStart,firstMockStart-1);
assert.equal(require('node:crypto').createHash('sha256').update(originalPracticeText).digest('hex'),'c1a4aa766fc1f5bbcbe07b6f2f1a93605099879ffaf8f85e4fa30c6b5dc9e3d3');
const firstNewPracticeStart=manifestText.indexOf('\n    {\n      "id": "ssc:arith-p02-001"');
assert.ok(firstNewPracticeStart>firstMockStart&&manifestText[firstNewPracticeStart-1]===',');
const original120Text=manifestText.slice(originalStart,firstNewPracticeStart-1),originalMockText=manifestText.slice(firstMockStart,firstNewPracticeStart-1);
assert.equal(require('node:crypto').createHash('sha256').update(original120Text).digest('hex'),'a688c6b9960f2233142613b183ef549aed8fa67edcd186d43a3a2a128a1c09a6');
assert.equal(require('node:crypto').createHash('sha256').update(originalMockText).digest('hex'),'dc346c7c12be5dabcef8513c2bc39d101fe75bcba0d89bfe23e2f40936bcb1a2');
const nextPracticeStart=manifestText.indexOf('\n    {\n      "id": "ssc:english-p01-001"');
assert.ok(nextPracticeStart>firstNewPracticeStart&&manifestText[nextPracticeStart-1]===',');
assert.equal(require('node:crypto').createHash('sha256').update(manifestText.slice(originalStart,nextPracticeStart-1)).digest('hex'),'92003b387f2897cb905c79d9e8336055732516e7bf73059daa5f160c019cbd53');
const secondMockStart=manifestText.indexOf('\n    {\n      "id": "ssc:cgl-t1-m02-r01"');
assert.ok(secondMockStart>nextPracticeStart&&manifestText[secondMockStart-1]===',');
assert.equal(require('node:crypto').createHash('sha256').update(manifestText.slice(originalStart,secondMockStart-1)).digest('hex'),'e359c55de529864ae18343afab18921a392078d1f653e9beb33ea807916fbb71');
const mocksStart=manifestText.indexOf('  "mocks": [')+'  "mocks": ['.length;
const newManifestStart=manifestText.indexOf('\n    {\n      "id": "cgl-2026-tier1-mock-02"');
assert.ok(mocksStart>secondMockStart&&newManifestStart>mocksStart&&manifestText[newManifestStart-1]===',');
assert.equal(require('node:crypto').createHash('sha256').update(manifestText.slice(mocksStart,newManifestStart-1)).digest('hex'),'3622235bc0679cfac722366ac64e3965d3360204e71e3f9eb380918aef48bfc4');
const newestPracticeStart=manifestText.indexOf('\n    {\n      "id": "ssc:quant-foundation-p01-001"');
assert.ok(newestPracticeStart>secondMockStart&&manifestText[newestPracticeStart-1]===',');
assert.equal(require('node:crypto').createHash('sha256').update(manifestText.slice(originalStart,newestPracticeStart-1)).digest('hex'),'7d897caf8fbdc2f32ca587f1bf640f66043b5a4dc70a6780491e5b8ce52e2f56');
const thirdMockStart=manifestText.indexOf('\n    {\n      "id": "ssc:cgl-t1-m03-r01"');
assert.ok(thirdMockStart>newestPracticeStart&&manifestText[thirdMockStart-1]===',');
assert.equal(require('node:crypto').createHash('sha256').update(manifestText.slice(originalStart,thirdMockStart-1)).digest('hex'),'e101792e88639c550ae884d279931f3b7cb5949f7593b34e0f188d9a226ca45c');
const thirdManifestStart=manifestText.indexOf('\n    {\n      "id": "cgl-2026-tier1-mock-03"');
assert.ok(thirdManifestStart>newManifestStart&&manifestText[thirdManifestStart-1]===',');
assert.equal(require('node:crypto').createHash('sha256').update(manifestText.slice(mocksStart,thirdManifestStart-1)).digest('hex'),'176e363138a2dd21b0939d81d58d0da65559005b5132367ea06aafdfdbdcba8b');
const newPracticeStart=manifestText.indexOf('\n    {\n      "id": "ssc:ga-neighbours-p01-001"');
assert.ok(newPracticeStart>thirdMockStart&&manifestText[newPracticeStart-1]===',');
assert.equal(require('node:crypto').createHash('sha256').update(manifestText.slice(originalStart,newPracticeStart-1)).digest('hex'),'9cc292c83aaadca6f7c879db7f262fe703cb8b09efbaf51d45779af3b8ab0180');
const fourthMockStart=manifestText.indexOf('\n    {\n      "id": "ssc:cgl-t1-m04-r01"');
assert.ok(fourthMockStart>newPracticeStart&&manifestText[fourthMockStart-1]===',');
assert.equal(require('node:crypto').createHash('sha256').update(manifestText.slice(originalStart,fourthMockStart-1)).digest('hex'),'96bf86f912382406153172d16ed9c5b493e6e4d477e7d31ebdc6165f60ac1a19');
const fourthManifestStart=manifestText.indexOf('\n    {\n      "id": "cgl-2026-tier1-mock-04"');
assert.ok(fourthManifestStart>thirdManifestStart&&manifestText[fourthManifestStart-1]===',');
assert.equal(require('node:crypto').createHash('sha256').update(manifestText.slice(mocksStart,fourthManifestStart-1)).digest('hex'),'6877cf779f516538f1bcbde5a73c79bfd80beac7bf32c5b7a45955f02aa57c86');
const p620Start=manifestText.indexOf('\n    {\n      "id": "ssc:english-comprehension-vocabulary-p01-001"');
assert.ok(p620Start>fourthMockStart&&manifestText[p620Start-1]===',');
assert.equal(require('node:crypto').createHash('sha256').update(manifestText.slice(originalStart,p620Start-1)).digest('hex'),'c2d62d6a588be99f6aaea54bf4facb012adca3b5600262613d1ebd5281089a14');
const p620MockEnd=manifestText.indexOf('\n  ],\n  "practiceQuestionCount"');
assert.ok(p620MockEnd>fourthManifestStart);
assert.equal(require('node:crypto').createHash('sha256').update(manifestText.slice(mocksStart,p620MockEnd)).digest('hex'),'6f77d1a5334ae34dfb8883976823fd2de1500b01d508a98163cef41880b33a70');
const expectedKey='ADBCBADCACBDABCDABDCADBCA'+'DBACCADBCABDCABDACDBCADBA'+'CADBBDACDABCADBCCBADBACDA'+'DACBBDCADBCAADCBDACBACBDA';
assert.equal(reviewed.mocks[0].questionIds.length,100);
const publishedMockQuestions=reviewed.questions.filter(q=>q.purpose==='mock'&&q.mockId===reviewed.mocks[0].id);
assert.deepEqual(reviewed.mocks[0].questionIds,publishedMockQuestions.map(x=>x.id));
assert.equal(publishedMockQuestions.map(q=>'ABCD'[q.answer]).join(''),expectedKey);
assert.ok(publishedMockQuestions.every(x=>x.purpose==='mock'&&x.mockId===reviewed.mocks[0].id&&x.source.kind==='original'&&!/synthetic|test only/i.test(x.text)));
const actualMockAttempt=S.makeAttempt(reviewed,reviewed.mocks[0].id,1000,'strict');
assert.equal(actualMockAttempt.questionOrder[0].id,'ssc:cgl-t1-m01-r01');assert.equal(actualMockAttempt.questionOrder[99].id,'ssc:cgl-t1-m01-e25');
S.choose(actualMockAttempt,0,actualMockAttempt.questionOrder[0].answer,1001);S.choose(actualMockAttempt,1,(actualMockAttempt.questionOrder[1].answer+1)%4,1002);
const actualMockResult=S.finish(actualMockAttempt,1003);
assert.deepEqual([actualMockResult.score,actualMockResult.right,actualMockResult.wrong,actualMockResult.blank],[1.5,1,1,98]);
const mock02=reviewed.mocks[1],mock02Qs=reviewed.questions.slice(200,300);
const mock02Ids=['r','g','q','e'].flatMap(prefix=>Array.from({length:25},(_,i)=>'ssc:cgl-t1-m02-'+prefix+String(i+1).padStart(2,'0')));
const mock02Keys=['CBACDABCDCBADBACDABCBDACD','CADBBACDACDBACBDCABDADCBA','BDACBADBCBDABCDBACDABCADC','DBACADCBDACBDABCDCABDACBD'];
assert.equal(mock02.id,'cgl-2026-tier1-mock-02');assert.equal(mock02.version,1);
for(const key of ['profileId','seriesId','seriesTitle','stage','questions','minutes','correctMarks','penalty','seriesHref'])assert.equal(mock02[key],reviewed.mocks[0][key]);
assert.deepEqual(mock02.questionIds,mock02Ids);assert.deepEqual(mock02Qs.map(q=>q.id),mock02Ids);
assert.ok(mock02Qs.every(q=>q.reviewed===true&&q.purpose==='mock'&&q.mockId===mock02.id&&q.source.kind==='original'&&!/pending|synthetic|test only/i.test(q.source.reference)&&JSON.stringify(q.examProfiles)==='["cgl-2026-tier1"]'));
assert.equal(new Set(reviewed.questions.map(q=>q.id)).size,620);
assert.equal(new Set([...reviewed.mocks[0].questionIds,...mock02.questionIds]).size,200);
assert.equal(S.practiceQuestions(reviewed).some(q=>mock02.questionIds.includes(q.id)),false);
for(let i=0;i<4;i++){const rows=mock02Qs.slice(i*25,i*25+25);assert.equal(rows.map(q=>'ABCD'[q.answer]).join(''),mock02Keys[i]);assert.deepEqual(['easy','medium','difficult'].map(level=>rows.filter(q=>q.difficulty===level).length),[10,10,5]);}
assert.deepEqual([0,1,2,3].map(a=>mock02Qs.filter(q=>q.answer===a).length),[25,25,25,25]);
const secondActual=S.makeAttempt(reviewed,mock02.id,2000,'strict');
assert.deepEqual(secondActual.questionOrder.map(q=>q.id),mock02Ids);
S.choose(secondActual,0,secondActual.questionOrder[0].answer,2001);S.choose(secondActual,1,(secondActual.questionOrder[1].answer+1)%4,2002);
const secondResult=S.finish(secondActual,2003);assert.deepEqual([secondResult.score,secondResult.right,secondResult.wrong,secondResult.blank],[1.5,1,1,98]);
const mock03=reviewed.mocks[2],mock03Qs=reviewed.questions.slice(340,440);
const mock03Ids=['r','g','q','e'].flatMap(prefix=>Array.from({length:25},(_,i)=>'ssc:cgl-t1-m03-'+prefix+String(i+1).padStart(2,'0')));
const mock03Keys=['BADCBDACBDABCDBADCBACDBAC','ACDBBADCCDABDCBACADBBDCAC','BDACACBDACDBACBDCADBACDBA','ACDBDCADBDCABCDBACBDDACBA'];
assert.equal(mock03.id,'cgl-2026-tier1-mock-03');assert.equal(mock03.version,1);
for(const k of ['profileId','seriesId','seriesTitle','stage','questions','minutes','correctMarks','penalty','seriesHref'])assert.equal(mock03[k],reviewed.mocks[0][k]);
assert.deepEqual(mock03.questionIds,mock03Ids);assert.deepEqual(mock03Qs.map(q=>q.id),mock03Ids);
assert.ok(mock03Qs.every(q=>q.reviewed===true&&q.purpose==='mock'&&q.mockId===mock03.id&&q.source.kind==='original'&&!/pending|synthetic|test only/i.test(q.source.reference)&&JSON.stringify(q.examProfiles)==='["cgl-2026-tier1"]'));
assert.equal(new Set(reviewed.mocks.flatMap(m=>m.questionIds)).size,400);
assert.equal(S.practiceQuestions(reviewed).some(q=>mock03.questionIds.includes(q.id)),false);
for(let i=0;i<4;i++){const rows=mock03Qs.slice(i*25,i*25+25);assert.equal(rows.map(q=>'ABCD'[q.answer]).join(''),mock03Keys[i]);assert.deepEqual(['easy','medium','difficult'].map(level=>rows.filter(q=>q.difficulty===level).length),[10,10,5]);}
assert.deepEqual([0,1,2,3].map(a=>mock03Qs.filter(q=>q.answer===a).length),[25,25,25,25]);
{
 const kv=new Map,storage={getItem:k=>kv.get(k)||null,setItem:(k,v)=>kv.set(k,v)};
 S.save(storage,actualMockAttempt);S.save(storage,secondActual);
 const prior=S.load(storage);
 for(const [mode,indices,start] of [['strict',[0,1],3000],['flexible',[98,99],4000]]){
  const a=S.makeAttempt(reviewed,mock03.id,start,mode);
  assert.deepEqual(a.questionOrder.map(q=>q.id),mock03Ids);
  if(mode==='strict')assert.equal(S.canUse(a,98,start),false);else assert.equal(S.canUse(a,98,start),true);
  S.choose(a,indices[0],a.questionOrder[indices[0]].answer,start+1);
  S.choose(a,indices[1],(a.questionOrder[indices[1]].answer+1)%4,start+2);
  const result=S.finish(a,start+3);assert.deepEqual([result.score,result.right,result.wrong,result.blank],[1.5,1,1,98]);S.save(storage,a);
  assert.deepEqual(S.load(storage).find(x=>x.id===a.id).result,result);
 }
 const after=S.load(storage);assert.equal(after.length,4);for(const a of prior)assert.deepEqual(after.find(x=>x.id===a.id),a);
}
const mock04=reviewed.mocks[3],mock04Qs=reviewed.questions.slice(480,580);
const mock04Ids=['r','g','q','e'].flatMap(prefix=>Array.from({length:25},(_,i)=>'ssc:cgl-t1-m04-'+prefix+String(i+1).padStart(2,'0')));
const mock04Keys=['BDABCCDADBACBDABCDABCDBAC','BACDCABADCADBCACDBACBDCDB','ADBCABDCBACDABDCABDCACBDA','CBADBCADCDABCDBADCABDCBAD'];
assert.equal(mock04.id,'cgl-2026-tier1-mock-04');assert.equal(mock04.version,1);
for(const k of ['profileId','seriesId','seriesTitle','stage','questions','minutes','correctMarks','penalty','seriesHref'])assert.equal(mock04[k],reviewed.mocks[0][k]);
assert.deepEqual(mock04.questionIds,mock04Ids);assert.deepEqual(mock04Qs.map(q=>q.id),mock04Ids);
assert.ok(mock04Qs.every(q=>q.reviewed===true&&q.purpose==='mock'&&q.mockId===mock04.id&&q.source.kind==='original'&&!/pending|synthetic|test only/i.test(q.source.reference)&&JSON.stringify(q.examProfiles)==='["cgl-2026-tier1"]'));
assert.equal(S.practiceQuestions(reviewed).some(q=>mock04.questionIds.includes(q.id)),false);
for(let i=0;i<4;i++){const rows=mock04Qs.slice(i*25,i*25+25);assert.equal(rows.map(q=>'ABCD'[q.answer]).join(''),mock04Keys[i]);assert.deepEqual(['easy','medium','difficult'].map(level=>rows.filter(q=>q.difficulty===level).length),[10,10,5]);}
assert.deepEqual([0,1,2,3].map(a=>mock04Qs.filter(q=>q.answer===a).length),[25,25,25,25]);
for(const q of reviewed.questions){assert.equal(q.optionRationales.length,4);assert.equal(q.optionRationales.every(x=>typeof x==='string'&&x.trim().length>0),true);assert.equal(q.rationale.includes(String.fromCharCode(65+q.answer)+'. Correct.'),true)}
for(const p of S.profiles){
 const chapters=p.subjects.map(id=>({id,name:id,subject:id,topics:[{id:'fixture',name:'Test fixture'}]}));
 let pos=0;const questions=p.counts.flatMap((n,i)=>Array.from({length:n},(_,k)=>{const j=pos++,optionRationales=['synthetic correct','synthetic wrong B','synthetic wrong C','synthetic wrong D'];return {id:'ssc:q-'+j,chapterId:p.subjects[i],topicId:'fixture',text:'Synthetic fixture only '+j,objective:'Synthetic objective '+j,difficulty:k<Math.round(n*.4)?'easy':k<2*Math.round(n*.4)?'medium':'difficult',options:['a','b','c','d'],answer:0,rationale:optionRationales.map((r,l)=>'ABCD'[l]+'. '+(l===0?'Correct.':'Incorrect.')+' '+r).join('\n\n'),optionRationales,reviewed:true,source:{kind:'original',reference:'synthetic fixture'},examProfiles:[p.id],purpose:'mock',mockId:'fixture'}}));
 const mock={id:'fixture',title:'Fixture',profileId:p.id,version:1,questionIds:questions.map(q=>q.id),seriesId:p.id,seriesTitle:'Fixture series',stage:'Fixture stage',questions:p.questions,minutes:p.minutes,correctMarks:p.mark,penalty:p.penalty,seriesHref:'./exams.html?exam=ssc&mocks=1&series='+p.id};
 const d={...empty,chapters,questions,mocks:[mock],questionCount:questions.length,practiceQuestionCount:0,mockQuestionCount:questions.length};S.validate(d);
 const a=S.makeAttempt(d,mock.id,1000);S.choose(a,0,0,1001);S.choose(a,1,1,1002);
 assert.throws(()=>S.choose(a,p.counts[0],0,1002),/closed/);
 assert.equal(S.canUse(a,0,1000+p.mins[0]*60000),false);assert.equal(S.canUse(a,p.counts[0],1000+p.mins[0]*60000),true);
 assert.equal(S.finish(a).score,p.mark-p.penalty);questions[0].options[0]='changed';assert.equal(a.questionOrder[0].options[0],'a');
 let value='';const storage={getItem:k=>{assert.equal(k,S.storageKey);return value},setItem:(k,v)=>{assert.equal(k,S.storageKey);value=v}};S.save(storage,a);assert.equal(S.load(storage)[0].mockId,mock.id);
 const bad=structuredClone(d);bad.questions[1].text=bad.questions[0].text;assert.throws(()=>S.validate(bad),/duplicate/);bad.questions[1].text='Unique';bad.questions[1].reviewed=false;assert.throws(()=>S.validate(bad),/Unreviewed/);
}
const q={id:'ssc:actual-fixture',chapterId:'a',topicId:'b',reviewed:true,answer:0};let kv=new Map,storage={getItem:k=>kv.get(k)||null,setItem:(k,v)=>kv.set(k,v)};const date=new Date(2026,11,28,12);S.recordPractice(storage,q,1,date);S.recordPractice(storage,q,0,date);assert.equal(S.practiceSummary(storage,{questions:[q]},date).unique,1);assert.equal(S.practiceSummary(storage,{questions:[q]},date).daily.correct,1);assert.equal(kv.get('sarkaripe-exam:ssc:study-day-v1:2026-12-28'),'1');assert.equal([...kv.keys()].every(k=>k.startsWith('sarkaripe-exam:ssc:')),true);
console.log('SSC first real catalog, four official profiles, unique reviewed questions, difficulty/section gates, scoring, snapshot and namespace passed');

// Isolated mixed inventory: retain the twenty original practice objects unchanged.
const real=structuredClone(reviewed),p=S.profiles[0],id='fixture-cgl';
real.questions=S.practiceQuestions(real).filter(q=>p01Ids.includes(q.id));
assert.deepEqual(real.questions.map(q=>q.id),p01Ids);
const practiceTopicKeys=new Set(real.questions.map(q=>q.chapterId+':'+q.topicId));
real.chapters=real.chapters.filter(c=>real.questions.some(q=>q.chapterId===c.id)).map(c=>({...c,topics:c.topics.filter(t=>practiceTopicKeys.has(c.id+':'+t.id))}));
real.mocks=[];real.questionCount=20;real.practiceQuestionCount=20;real.mockQuestionCount=0;
S.validate(real);
function synthetic(){
 const data=structuredClone(real),chapters=p.subjects.map(subject=>({id:'fixture-'+subject,name:'Synthetic '+subject,subject,topics:[{id:'fixture',name:'Synthetic fixture only'}]}));
 const questions=p.subjects.flatMap((subject,i)=>Array.from({length:25},(_,j)=>{
  const index=i*25+j,answer=index%4,optionRationales=['Explanation A','Explanation B','Explanation C','Explanation D'];
  return {id:'ssc:synthetic-'+index,chapterId:'fixture-'+subject,topicId:'fixture',objective:'Synthetic objective '+index,difficulty:j<10?'easy':j<20?'medium':'difficult',text:'Synthetic test question '+index,options:['A text','B text','C text','D text'],answer,rationale:optionRationales.map((r,k)=>'ABCD'[k]+'. '+(k===answer?'Correct.':'Incorrect.')+' '+r).join('\n\n'),optionRationales,reviewed:true,source:{kind:'original',reference:'Synthetic unit fixture only'},examProfiles:[p.id],purpose:'mock',mockId:id};
 }));
 data.chapters.push(...chapters);data.questions.push(...questions);data.mocks.push({id,title:'Synthetic test only',profileId:p.id,version:1,questionIds:questions.map(q=>q.id),seriesId:p.id,seriesTitle:'Synthetic series',stage:'Tier I',questions:100,minutes:60,correctMarks:2,penalty:.5,seriesHref:'./exams.html?exam=ssc&mocks=1&series='+p.id});data.questionCount=120;data.practiceQuestionCount=20;data.mockQuestionCount=100;return data;
}
const m=synthetic();S.validate(m);assert.deepEqual(S.practiceQuestions(m),real.questions);assert.deepEqual(S.catalogCounts(m),{total:120,practice:20,mock:100,chapters:5,practiceChapters:1,mocks:1});assert.deepEqual(S.catalogCounts(real),{total:20,practice:20,mock:0,chapters:1,practiceChapters:1,mocks:0});
const invalid=(change,re)=>{const d=synthetic();change(d);assert.throws(()=>S.validate(d),re)};
invalid(d=>d.mocks[0].questionIds[0]=d.questions[0].id,/section|exclusive/);
invalid(d=>d.mocks[0].questionIds[1]=d.mocks[0].questionIds[0],/size/);
invalid(d=>d.questions[20].text='  '+d.questions[0].text.toUpperCase()+'  ',/duplicate/);
invalid(d=>d.questions[20].objective=d.questions[0].objective.toUpperCase(),/Duplicate mock learning objective/);
invalid(d=>d.questions[20].purpose='practice',/mock owner|exclusive/);
invalid(d=>d.questions[20].mockId='another-mock',/membership/);
invalid(d=>{d.mocks=[]},/Orphan/);
invalid(d=>d.questions[20].optionRationales.pop(),/Four mock option rationales/);
invalid(d=>d.questions[20].rationale='Misaligned',/alignment/);
invalid(d=>d.questions[20].source.kind='official-reference',/Mock-exclusive original/);
invalid(d=>d.questions[20].reviewed=false,/Unreviewed/);
invalid(d=>d.mocks[0].seriesHref='https://example.invalid/',/manifest route/);
invalid(d=>d.mocks[0].minutes=59,/manifest route/);
invalid(d=>d.mockQuestionCount=99,/count mismatch/);
invalid(d=>d.questionCount=121,/count does not match/);
invalid(d=>{d.questions[20].difficulty='medium';d.questions[55].difficulty='easy'},/Section editorial/);
invalid(d=>{const a=d.mocks[0].questionIds;[a[0],a[25]]=[a[25],a[0]]},/Wrong fixed section/);
invalid(d=>d.mocks.push({...d.mocks[0],id:'another-mock'}),/membership/);
const store=()=>{const map=new Map;return {map,getItem:k=>map.get(k)||null,setItem:(k,v)=>map.set(k,v)}};
{
 // Learner data created against the exact preserved 120 questions must survive catalog growth.
 const prior=structuredClone(reviewed),storage=store(),day=new Date(2026,11,28,12),start=+day;
 prior.questions=prior.questions.slice(0,120);prior.questionCount=120;prior.practiceQuestionCount=20;prior.mockQuestionCount=100;prior.mocks=prior.mocks.slice(0,1);
 S.validate(prior);
 S.recordPractice(storage,prior.questions[0],prior.questions[0].answer,day);
 const old=S.makeAttempt(prior,prior.mocks[0].id,start,'strict');
 S.choose(old,0,old.questionOrder[0].answer,start+1);S.recordMockActivity(storage,old,0,start+1);S.finish(old,start+2);S.save(storage,old);
 const before=[...storage.map],oldPractice=S.practiceSummary(storage,prior,day),oldActivity=S.activitySummary(storage,prior,day);
 assert.deepEqual(S.practiceSummary(storage,reviewed,day),oldPractice);
 assert.deepEqual(S.activitySummary(storage,reviewed,day),oldActivity);
 assert.deepEqual([...storage.map],before);
 const newMock=S.makeAttempt(reviewed,prior.mocks[0].id,start+1000,'strict');
 assert.deepEqual(newMock.questionOrder,old.questionOrder);
 for(const id of [p02Ids[0],r02Ids[0]]){const q=reviewed.questions.find(q=>q.id===id);S.recordPractice(storage,q,q.answer,day);S.recordPractice(storage,q,q.answer,day)}
 assert.equal(S.practiceSummary(storage,reviewed,day).daily.solved,3);
 assert.equal(S.activitySummary(storage,reviewed,day).daily.solved,4);
 assert.deepEqual(S.load(storage)[0],old);
}
{
 // A completed M01 attempt and practice history from the exact prior 200-question catalog survive adding an independent second mock.
 const prior=structuredClone(reviewed),storage=store(),day=new Date(2026,11,28,12),start=+day;
 prior.questions=prior.questions.slice(0,200);prior.questionCount=200;prior.practiceQuestionCount=100;prior.mockQuestionCount=100;prior.mocks=prior.mocks.slice(0,1);S.validate(prior);
 const p=prior.questions.find(q=>q.id===e01Ids[0]);S.recordPractice(storage,p,p.answer,day);
 const m1=S.makeAttempt(prior,prior.mocks[0].id,start,'strict');S.choose(m1,0,m1.questionOrder[0].answer,start+1);S.finish(m1,start+2);S.save(storage,m1);
 const before=[...storage.map],priorSummary=S.activitySummary(storage,prior,day);
 assert.deepEqual(S.activitySummary(storage,reviewed,day),priorSummary);assert.deepEqual([...storage.map],before);
 assert.deepEqual(S.makeAttempt(reviewed,m1.mockId,start+1000,'strict').questionOrder,m1.questionOrder);
 const m2=S.makeAttempt(reviewed,mock02.id,start+2000,'strict');S.choose(m2,0,m2.questionOrder[0].answer,start+2001);S.finish(m2,start+2002);S.save(storage,m2);
 const attempts=S.load(storage);assert.equal(attempts.length,2);assert.deepEqual(attempts.find(x=>x.mockId===m1.mockId),m1);assert.deepEqual(attempts.find(x=>x.mockId===m2.mockId),m2);
 assert.equal(S.practiceSummary(storage,reviewed,day).daily.solved,1);assert.equal(S.activitySummary(storage,reviewed,day).daily.solved,3);
}
{
 // Exact prior 300-question learner history, including both full mocks, survives practice-bank growth.
 const prior=structuredClone(reviewed),storage=store(),day=new Date(2026,11,28,12),start=+day;
 prior.questions=prior.questions.slice(0,300);prior.questionCount=300;prior.practiceQuestionCount=100;prior.mockQuestionCount=200;prior.mocks=prior.mocks.slice(0,2);S.validate(prior);
 const oldPractice=prior.questions.find(q=>q.id===e01Ids[0]);S.recordPractice(storage,oldPractice,oldPractice.answer,day);
 const savedMocks=prior.mocks.map((mock,i)=>{const a=S.makeAttempt(prior,mock.id,start+i*1000,'strict');S.choose(a,0,a.questionOrder[0].answer,start+i*1000+1);S.finish(a,start+i*1000+2);S.save(storage,a);return a;});
 const before=[...storage.map],summary=S.activitySummary(storage,prior,day);
 assert.deepEqual(S.activitySummary(storage,reviewed,day),summary);assert.deepEqual([...storage.map],before);
 for(const a of savedMocks)assert.deepEqual(S.makeAttempt(reviewed,a.mockId,start+5000,'strict').questionOrder,a.questionOrder);
 const beforeMocks=storage.getItem(S.storageKey);
 for(const id of [qf01Ids[0],r03Ids[0]]){const q=reviewed.questions.find(q=>q.id===id);S.recordPractice(storage,q,q.answer,day);S.recordPractice(storage,q,q.answer,day);}
 assert.equal(storage.getItem(S.storageKey),beforeMocks);assert.equal(S.practiceSummary(storage,reviewed,day).daily.solved,3);assert.equal(S.activitySummary(storage,reviewed,day).daily.solved,5);
}
const st=store(),day0=new Date(2026,11,28,12),start=+day0;
const strict=S.makeAttempt(m,id,start,'strict');
assert.equal(strict.mockTitle,'Synthetic test only');assert.equal(strict.result,null);assert.equal(strict.profileSnapshot.minutes,60);
assert.deepEqual(S.attemptWindow(strict,start),{section:0,first:0,last:25,remainingMs:3600000,expired:false,paused:false,elapsedMs:0,sectionRemainingMs:900000});
assert.throws(()=>S.choose(strict,25,0,start),/closed/);assert.throws(()=>S.mark(strict,25,true,start),/closed/);assert.throws(()=>S.pause(strict,start),/flexible/);
S.choose(strict,0,0,start+1000);assert.equal(S.recordMockActivity(st,strict,0,start+1000),true);S.choose(strict,0,0,start+2000);S.recordMockActivity(st,strict,0,start+2000);
S.choose(strict,1,0,start+3000);S.recordMockActivity(st,strict,1,start+3000);S.mark(strict,1,true,start+3000);assert.deepEqual(strict.marked,['ssc:synthetic-1']);S.mark(strict,1,false,start+3000);assert.deepEqual(strict.marked,[]);
S.choose(strict,2,2,start+4000);S.recordMockActivity(st,strict,2,start+4000);S.choose(strict,2,null,start+5000);assert.equal(S.recordMockActivity(st,strict,2,start+5000),false);
S.recordPractice(st,m.questions[0],m.questions[0].answer,day0);assert.throws(()=>S.recordPractice(st,m.questions[20],0,day0),/practice/);S.save(st,strict);
assert.equal(S.practiceSummary(st,m,day0).daily.solved,1);let aStats=S.activitySummary(st,m,day0);assert.deepEqual(aStats.daily,{solved:4,correct:1,incorrect:0,graded:1,accuracy:1,unanswered:0,unknown:3});assert.equal(aStats.days['2026-12-28'].length,4);
const restored=S.load(st)[0];const locked=S.attemptWindow(restored,start+900000);assert.equal(locked.section,1);assert.equal(locked.first,25);assert.equal(locked.last,50);assert.equal(locked.sectionRemainingMs,900000);
assert.equal(S.canUse(restored,0,start+900000),false);assert.equal(S.canUse(restored,25,start+900000),true);
assert.equal(S.attemptWindow(restored,start+1000).section,1); // clock rollback never reopens a locked section
S.choose(restored,25,1,start+900000);S.recordMockActivity(st,restored,25,start+900000);
assert.equal(S.attemptWindow(restored,start+1800000).section,2);assert.equal(S.attemptWindow(restored,start+2700000).section,3);assert.equal(S.attemptWindow(restored,start+3600000).expired,true);
assert.throws(()=>S.choose(restored,99,0,start+3600000),/closed/);
const result=S.finish(restored,start+3600000);
assert.equal(result.score,3.5);assert.deepEqual([result.right,result.wrong,result.blank,result.elapsedMs],[2,1,97,3600000]);
const expectedResult=structuredClone(result);result.sections[0].right=99;assert.deepEqual(S.finish(restored,start+9000000),expectedResult);assert.throws(()=>S.choose(restored,0,1,start+1),/closed/);S.save(st,restored);
assert.throws(()=>S.save(st,strict),/another tab|completed/); // stale in-progress tab cannot replace completed snapshot
assert.deepEqual(S.load(st)[0].result,expectedResult);aStats=S.activitySummary(st,m,day0);assert.deepEqual(aStats.daily,{solved:5,correct:3,incorrect:1,graded:4,accuracy:.75,unanswered:0,unknown:1});
assert.equal([...st.map.keys()].every(k=>k.startsWith('sarkaripe-exam:ssc:')),true);
const flexStore=store(),flex=S.makeAttempt(m,id,start,'flexible');
assert.equal(S.attemptWindow(flex,start).section,-1);assert.equal(S.canUse(flex,99,start),true);S.choose(flex,99,3,start+120000);S.recordMockActivity(flexStore,flex,99,start+120000);
S.pause(flex,start+120000);assert.equal(S.attemptWindow(flex,start+3600000).remainingMs,3480000);assert.throws(()=>S.choose(flex,0,0,start+3600000),/closed/);assert.throws(()=>S.mark(flex,0,true,start+3600000),/closed/);S.save(flexStore,flex);
const fr=S.load(flexStore)[0],nextDay=new Date(2026,11,29,12),next=+nextDay;
S.resume(fr,next);assert.equal(S.attemptWindow(fr,next+1000).elapsedMs,121000);assert.equal(S.attemptWindow(fr,next-1000).elapsedMs,121000);
S.choose(fr,99,0,next+5000);S.recordMockActivity(flexStore,fr,99,next+5000);S.choose(fr,0,0,next+5500);S.recordMockActivity(flexStore,fr,0,next+5500);S.save(flexStore,fr);
assert.equal(S.activitySummary(flexStore,m,day0).daily.unknown,1);assert.equal(S.activitySummary(flexStore,m,nextDay).daily.unknown,2);
const flexResult=S.finish(fr,next+6000);S.save(flexStore,fr);assert.equal(flexResult.elapsedMs,126000);assert.equal(flexResult.score,1.5);
assert.equal(S.activitySummary(flexStore,m,day0).daily.unknown,1);assert.equal(S.activitySummary(flexStore,m,nextDay).daily.graded,2);
const sameDay=S.makeAttempt(m,id,next+10000,'flexible');S.choose(sameDay,0,1,next+11000);S.recordMockActivity(flexStore,sameDay,0,next+11000);S.save(flexStore,sameDay);assert.equal(S.activitySummary(flexStore,m,nextDay).daily.solved,2);assert.equal(S.activitySummary(flexStore,m,nextDay).daily.graded,2);S.finish(sameDay,next+12000);S.save(flexStore,sameDay);assert.equal(S.activitySummary(flexStore,m,nextDay).daily.incorrect,2);
const timeout=S.makeAttempt(m,id,start,'flexible');S.pause(timeout,start+1000);S.resume(timeout,start+10000000);assert.equal(S.attemptWindow(timeout,start+10000000+3599000).expired,true);assert.throws(()=>S.resume(timeout,start+10000001),/resume/);
// Old schema-1 attempts with no new metadata still use stored questions and original profile.
const legacy=S.makeAttempt(m,id,start);for(const k of ['mode','profileSnapshot','elapsedMs','activeSince','activeBaseMs','pausedAt','answerDays','lastAnswerDay','result'])delete legacy[k];
assert.equal(S.canUse(legacy,0,start+1),true);S.choose(legacy,0,0,start+1);legacy.completedAt=start+5000;delete legacy.elapsedMs;
assert.equal(S.finish(legacy).score,2);assert.equal(legacy.result.elapsedMs,5000);assert.equal(legacy.mockId,id);
{
 // Exact prior440 data and three mock histories survive additional chapter practice.
 const prior=structuredClone(reviewed),storage=store(),day=new Date(2026,11,28,12),start=+day;
 prior.questions=prior.questions.slice(0,440);prior.questionCount=440;prior.practiceQuestionCount=140;prior.mockQuestionCount=300;prior.mocks=prior.mocks.slice(0,3);S.validate(prior);
 const q=prior.questions.find(x=>x.id===p01Ids[0]);S.recordPractice(storage,q,q.answer,day);
 const saved=prior.mocks.map((m,i)=>{const a=S.makeAttempt(prior,m.id,start+i*1000,'strict');S.choose(a,0,a.questionOrder[0].answer,start+i*1000+1);S.finish(a,start+i*1000+2);S.save(storage,a);return a});
 const oldBytes=storage.getItem(S.storageKey),oldSummary=S.activitySummary(storage,prior,day);
 assert.deepEqual(S.activitySummary(storage,reviewed,day),oldSummary);for(const a of saved)assert.deepEqual(S.load(storage).find(x=>x.id===a.id),a);
 for(const id of [gaNewIds[0],gaNewIds[10],geoTrigIds[0],geoTrigIds[10]]){const item=reviewed.questions.find(x=>x.id===id);S.recordPractice(storage,item,item.answer,day)}
 assert.equal(storage.getItem(S.storageKey),oldBytes);assert.equal(S.practiceSummary(storage,reviewed,day).daily.solved,5);assert.equal(S.activitySummary(storage,reviewed,day).daily.solved,8);
}
{
 // Exact prior480 data and all three completed mock histories survive adding M04.
 const prior=structuredClone(reviewed),storage=store(),day=new Date(2026,11,28,12),start=+day;
 prior.questions=prior.questions.slice(0,480);prior.questionCount=480;prior.practiceQuestionCount=180;prior.mockQuestionCount=300;prior.mocks=prior.mocks.slice(0,3);S.validate(prior);
 for(const id of [gaNewIds[0],geoTrigIds[0]]){const q=prior.questions.find(x=>x.id===id);S.recordPractice(storage,q,q.answer,day)}
 const saved=prior.mocks.map((m,i)=>{const a=S.makeAttempt(prior,m.id,start+i*1000,'strict');S.choose(a,0,a.questionOrder[0].answer,start+i*1000+1);S.finish(a,start+i*1000+2);S.save(storage,a);return a});
 const oldBytes=storage.getItem(S.storageKey),oldSummary=S.activitySummary(storage,prior,day);
 assert.deepEqual(S.activitySummary(storage,reviewed,day),oldSummary);assert.equal(storage.getItem(S.storageKey),oldBytes);
 for(const [mode,indices,t] of [['strict',[0,1],start+3000],['flexible',[98,99],start+4000]]){
  const a=S.makeAttempt(reviewed,mock04.id,t,mode);assert.deepEqual(a.questionOrder.map(q=>q.id),mock04Ids);
  assert.equal(S.canUse(a,98,t),mode==='flexible');
  S.choose(a,indices[0],a.questionOrder[indices[0]].answer,t+1);S.choose(a,indices[1],(a.questionOrder[indices[1]].answer+1)%4,t+2);
  const r=S.finish(a,t+3);assert.deepEqual([r.score,r.right,r.wrong,r.blank],[1.5,1,1,98]);S.save(storage,a);
  assert.deepEqual(S.load(storage).find(x=>x.id===a.id).result,r);
 }
 assert.equal(S.load(storage).length,5);for(const a of saved)assert.deepEqual(S.load(storage).find(x=>x.id===a.id),a);
 const summary=S.activitySummary(storage,reviewed,day);assert.equal(summary.daily.solved,9);assert.equal(summary.daily.graded,9);
}
// All four historical mock attempts survive the append-only practice release.
{
 const prior=structuredClone(reviewed),storage=store(),day=new Date(2026,11,28,12),start=+day;
 prior.questions=prior.questions.slice(0,580);prior.questionCount=580;prior.practiceQuestionCount=180;S.validate(prior);
 const prev=prior.questions.find(q=>q.id===gaNewIds[0]);S.recordPractice(storage,prev,prev.answer,day);
 const saved=prior.mocks.map((m,i)=>{const a=S.makeAttempt(prior,m.id,start+i*1000,'strict');S.choose(a,0,a.questionOrder[0].answer,start+i*1000+1);S.finish(a,start+i*1000+2);S.save(storage,a);return a});
 const history=storage.getItem(S.storageKey),summary=S.activitySummary(storage,prior,day);
 assert.deepEqual(S.activitySummary(storage,reviewed,day),summary);assert.equal(storage.getItem(S.storageKey),history);
 for(const q of [p620Rows[0],p620Rows[20]])S.recordPractice(storage,q,q.answer,day);
 assert.equal(storage.getItem(S.storageKey),history);assert.deepEqual(S.load(storage).map(x=>x.id).sort(),saved.map(x=>x.id).sort());
 assert.equal(S.activitySummary(storage,reviewed,day).daily.solved,7);
}
// No attempt or synthetic fixture is added to the real catalog.
assert.equal(require('./ssc-catalog.json').questionCount,620);assert.equal(require('./ssc-catalog.json').mocks.length,4);assert.equal(require('./ssc-catalog.json').mocks[0].id,'cgl-2026-tier1-mock-01');assert.equal(require('./ssc-catalog.json').questions.some(q=>q.id.startsWith('ssc:synthetic-')),false);
console.log('SSC mixed catalog, exclusive membership, per-section mix, strict/flexible clocks, immutable results, legacy history and deduplicated activity passed');

// Two-tab revision conflicts, malformed history retention, legacy compatibility.
const concurrent=store(),first=S.makeAttempt(m,id,start,'flexible');S.save(concurrent,first);
assert.equal(first.revision,1);const tab1=S.load(concurrent)[0],tab2=S.load(concurrent)[0];
S.choose(tab1,0,0,start+1000);S.recordMockActivity(concurrent,tab1,0,start+1000);S.save(concurrent,tab1);assert.equal(tab1.revision,2);
S.choose(tab2,1,0,start+2000);S.recordMockActivity(concurrent,tab2,1,start+2000);
assert.throws(()=>S.save(concurrent,tab2),/another tab/);assert.deepEqual(S.load(concurrent)[0].answers,{'ssc:synthetic-0':0});
const newest=S.load(concurrent)[0];S.choose(newest,1,1,start+3000);S.recordMockActivity(concurrent,newest,1,start+3000);S.save(concurrent,newest);
assert.deepEqual(S.load(concurrent)[0].answers,{'ssc:synthetic-0':0,'ssc:synthetic-1':1});assert.equal(S.activitySummary(concurrent,m,day0).daily.unknown,2);
const badSnapshot=S.load(concurrent)[0];badSnapshot.questionOrder[0].answer=1;assert.throws(()=>S.save(concurrent,badSnapshot),/snapshot cannot be changed/);
const badFloor=S.load(concurrent)[0];badFloor.elapsedMs=0;assert.throws(()=>S.save(concurrent,badFloor),/another tab/);
const badDayHistory=S.load(concurrent)[0];delete badDayHistory.answerDays['ssc:synthetic-0'];delete badDayHistory.lastAnswerDay['ssc:synthetic-0'];assert.throws(()=>S.save(concurrent,badDayHistory),/history cannot be removed/);
const malformedStore=store(),malformed={schema:1,family:'ssc',id:'malformed-stored-attempt',answers:{broken:4}},foreign={family:'nursing',schema:1,id:'foreign-record'};
malformedStore.setItem(S.storageKey,JSON.stringify([malformed,foreign]));assert.deepEqual(S.load(malformedStore),[]);
const valid=S.makeAttempt(m,id,start);S.save(malformedStore,valid);assert.deepEqual(JSON.parse(malformedStore.getItem(S.storageKey)).slice(0,2),[malformed,foreign]);assert.equal(S.load(malformedStore).length,1);
const collision={...valid,id:malformed.id};assert.throws(()=>S.save(malformedStore,collision),/unavailable/);
const corruptStore=store();corruptStore.setItem(S.storageKey,'corrupted json');assert.deepEqual(S.load(corruptStore),[]);assert.throws(()=>S.save(corruptStore,valid),/Existing data was kept/);assert.equal(corruptStore.getItem(S.storageKey),'corrupted json');
const resultStore=store(),done=S.makeAttempt(m,id,start);S.choose(done,0,0,start+1000);S.finish(done,start+2000);S.save(resultStore,done);
const brokenResult=JSON.parse(resultStore.getItem(S.storageKey));brokenResult[0].result.score=200;resultStore.setItem(S.storageKey,JSON.stringify(brokenResult));assert.deepEqual(S.load(resultStore),[]);
const legacyStore=store(),oldAttempt=S.makeAttempt(m,id,start);for(const k of ['mode','profileSnapshot','elapsedMs','activeSince','activeBaseMs','pausedAt','answerDays','lastAnswerDay','result','revision','updatedAt'])delete oldAttempt[k];oldAttempt.answers={'ssc:synthetic-0':0};oldAttempt.completedAt=start+2000;
legacyStore.setItem(S.storageKey,JSON.stringify([oldAttempt]));const legacyRead=S.load(legacyStore)[0];assert.equal(legacyRead.id,oldAttempt.id);assert.equal(S.finish(legacyRead).score,2);S.save(legacyStore,legacyRead);assert.equal(S.load(legacyStore)[0].result.score,2);assert.equal(S.load(legacyStore)[0].revision,1);assert.equal(S.activitySummary(legacyStore,m,day0).daily.solved,0);
const dayMarker=store(),markerAttempt=S.makeAttempt(m,id,start);S.choose(markerAttempt,0,0,start+10);assert.equal(S.recordMockActivity(dayMarker,markerAttempt,0,start+10),true);assert.equal(dayMarker.getItem('sarkaripe-exam:ssc:study-day-v1:2026-12-28'),null);S.save(dayMarker,markerAttempt);assert.equal(dayMarker.getItem('sarkaripe-exam:ssc:study-day-v1:2026-12-28'),'1');
console.log('SSC stale tab rejection, immutable inputs, malformed history retention, legacy result derivation and committed activity marker passed');

// Read-only history status: partial invalid rows are retained and whole malformed history blocks new saves.
assert.deepEqual(S.historyStatus(store()),{valid:0,unreadable:0,parseError:false,blockedNewSaves:false});
assert.deepEqual(S.historyStatus(malformedStore),{valid:1,unreadable:2,parseError:false,blockedNewSaves:false});
assert.deepEqual(S.historyStatus(corruptStore),{valid:0,unreadable:null,parseError:true,blockedNewSaves:true});
assert.deepEqual(S.historyStatus(legacyStore),{valid:1,unreadable:0,parseError:false,blockedNewSaves:false});
assert.deepEqual(S.historyStatus(resultStore),{valid:0,unreadable:1,parseError:false,blockedNewSaves:false});
const notArray=store();notArray.setItem(S.storageKey,'{"attempts":[]}');assert.deepEqual(S.historyStatus(notArray),{valid:0,unreadable:null,parseError:true,blockedNewSaves:true});
const inaccessible={getItem:()=>{throw Error('read denied')},setItem:()=>{throw Error('must not write')}};assert.deepEqual(S.historyStatus(inaccessible),{valid:0,unreadable:null,parseError:true,blockedNewSaves:true});assert.deepEqual(S.load(inaccessible),[]);
const rawBefore=malformedStore.getItem(S.storageKey);S.historyStatus(malformedStore);assert.equal(malformedStore.getItem(S.storageKey),rawBefore);assert.equal(corruptStore.getItem(S.storageKey),'corrupted json');
console.log('SSC read-only history status distinguishes retained unavailable rows and malformed storage');

// New attempt snapshots avoid duplicate explanation arrays but keep every combined explanation and provenance.
const compact=S.makeAttempt(m,id,start);assert.equal(compact.questionOrder.length,100);
for(const q of compact.questionOrder){const original=m.questions.find(x=>x.id===q.id);assert.equal(q.rationale,original.rationale);assert.deepEqual(q.source,original.source);assert.deepEqual(q.options,original.options);assert.equal(q.optionRationales,undefined);}
const archivedStore=store(),archived=S.makeAttempt(m,id,start);
for(const q of archived.questionOrder){const original=m.questions.find(x=>x.id===q.id);q.optionRationales=[...original.optionRationales];}
archivedStore.setItem(S.storageKey,JSON.stringify([archived]));const archivedRead=S.load(archivedStore)[0];
assert.equal(archivedRead.questionOrder[0].optionRationales.length,4);S.choose(archivedRead,0,0,start+20);S.finish(archivedRead,start+30);S.save(archivedStore,archivedRead);
assert.deepEqual(S.load(archivedStore)[0].questionOrder,archived.questionOrder);
console.log('SSC compact new snapshots retain exact combined rationales and source; historical option arrays untouched');
