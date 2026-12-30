const assert=require('node:assert/strict');
const S=require('./ssc-catalog.js');
const empty={schema:1,exam:'ssc',chapters:[],questions:[],mocks:[],questionCount:0};
assert.equal(S.validate(empty).questionCount,0);
const reviewed=S.validate(require('./ssc-catalog.json'));
assert.deepEqual(S.catalogCounts(reviewed),{total:2610,practice:240,mock:2370,chapters:19,practiceChapters:19,mocks:24});
assert.equal(reviewed.questionCount,2610);assert.equal(reviewed.practiceQuestionCount,240);assert.equal(reviewed.mockQuestionCount,2370);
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
const gaEconGeoIds=Array.from({length:20},(_,i)=>'ssc:ga-econ-geo-p01-'+String(i+1).padStart(3,'0'));
assert.deepEqual(S.practiceQuestions(reviewed).map(x=>x.id),[...p01Ids,...p02Ids,...r02Ids,...e01Ids,...ga01Ids,...qf01Ids,...r03Ids,...gaNewIds,...geoTrigIds,...p620EnglishIds,...p620GAIds,...gaEconGeoIds]);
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
assert.equal(new Set(reviewed.questions.map(q=>q.objective.normalize('NFKC').toLowerCase().replace(/[^\p{L}\p{N}]/gu,''))).size,2610);
assert.equal(new Set(reviewed.questions.map(q=>q.text.normalize('NFKC').toLowerCase().replace(/[^\p{L}\p{N}]/gu,''))).size,2610);
assert.deepEqual(S.practiceQuestions(reviewed).filter(q=>q.chapterId==='quant-arithmetic'&&q.topicId==='time-distance').length,11);
assert.equal(S.practiceQuestions(reviewed).filter(q=>q.chapterId==='quant-arithmetic').length,40);
assert.equal(S.practiceQuestions(reviewed).filter(q=>q.chapterId==='reasoning-logical').length,40);
for(const [id,count] of Object.entries({'quant-number-system':6,'quant-algebra':4,'quant-geometry':12,'quant-mensuration':4,'quant-trigonometry':11,'quant-data-interpretation':3}))assert.equal(S.practiceQuestions(reviewed).filter(q=>q.chapterId===id).length,count);
assert.deepEqual(S.practiceQuestions(reviewed).filter(q=>q.chapterId==='reasoning-logical'&&q.topicId==='date-city-matching').map(q=>q.id),[r03Ids[4]]);
for(const [id,count] of Object.entries({'english-grammar':10,'english-vocabulary':16,'english-comprehension':14,'ga-history':4,'ga-polity':13,'ga-economy':14,'ga-science':4,'ga-geography':13,'ga-culture':12,'ga-neighbours':10,'ga-static':10}))assert.equal(S.practiceQuestions(reviewed).filter(q=>q.chapterId===id).length,count);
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
assert.equal(require('node:crypto').createHash('sha256').update(manifestText.slice(originalStart,nextPracticeStart-1)).digest('hex'),'8c8a50cf4be9730b2a16aa2d6945efd45306115c55acfe845fbf76f6cf7d6e3f');
const secondMockStart=manifestText.indexOf('\n    {\n      "id": "ssc:cgl-t1-m02-r01"');
assert.ok(secondMockStart>nextPracticeStart&&manifestText[secondMockStart-1]===',');
assert.equal(require('node:crypto').createHash('sha256').update(manifestText.slice(originalStart,secondMockStart-1)).digest('hex'),'9d00cdb5f6add0befd4b82b2e1d0c791cad9848cc3ad956d84d0418bebc05650');
const mocksStart=manifestText.indexOf('  "mocks": [')+'  "mocks": ['.length;
const newManifestStart=manifestText.indexOf('\n    {\n      "id": "cgl-2026-tier1-mock-02"');
assert.ok(mocksStart>secondMockStart&&newManifestStart>mocksStart&&manifestText[newManifestStart-1]===',');
assert.equal(require('node:crypto').createHash('sha256').update(manifestText.slice(mocksStart,newManifestStart-1)).digest('hex'),'3622235bc0679cfac722366ac64e3965d3360204e71e3f9eb380918aef48bfc4');
const newestPracticeStart=manifestText.indexOf('\n    {\n      "id": "ssc:quant-foundation-p01-001"');
assert.ok(newestPracticeStart>secondMockStart&&manifestText[newestPracticeStart-1]===',');
assert.equal(require('node:crypto').createHash('sha256').update(manifestText.slice(originalStart,newestPracticeStart-1)).digest('hex'),'ada52042bcbb1c66ccc4b54d9c9692437bf3dabee6405af06d5b447ba700cfec');
const thirdMockStart=manifestText.indexOf('\n    {\n      "id": "ssc:cgl-t1-m03-r01"');
assert.ok(thirdMockStart>newestPracticeStart&&manifestText[thirdMockStart-1]===',');
assert.equal(require('node:crypto').createHash('sha256').update(manifestText.slice(originalStart,thirdMockStart-1)).digest('hex'),'c7f05eeb38c81e98f257426f340441c8079c808085e1ec1d48cb009b5049a319');
const thirdManifestStart=manifestText.indexOf('\n    {\n      "id": "cgl-2026-tier1-mock-03"');
assert.ok(thirdManifestStart>newManifestStart&&manifestText[thirdManifestStart-1]===',');
assert.equal(require('node:crypto').createHash('sha256').update(manifestText.slice(mocksStart,thirdManifestStart-1)).digest('hex'),'176e363138a2dd21b0939d81d58d0da65559005b5132367ea06aafdfdbdcba8b');
const newPracticeStart=manifestText.indexOf('\n    {\n      "id": "ssc:ga-neighbours-p01-001"');
assert.ok(newPracticeStart>thirdMockStart&&manifestText[newPracticeStart-1]===',');
assert.equal(require('node:crypto').createHash('sha256').update(manifestText.slice(originalStart,newPracticeStart-1)).digest('hex'),'3d019bf7b867bbbf3a0c43f08f1cd1ecdcd7740cdc7f8650ec9406f72092e0dd');
const fourthMockStart=manifestText.indexOf('\n    {\n      "id": "ssc:cgl-t1-m04-r01"');
assert.ok(fourthMockStart>newPracticeStart&&manifestText[fourthMockStart-1]===',');
assert.equal(require('node:crypto').createHash('sha256').update(manifestText.slice(originalStart,fourthMockStart-1)).digest('hex'),'31d96f8e3e000b846912dfbf934e6396ce049ff22a81abc48928869985d15242');
const fourthManifestStart=manifestText.indexOf('\n    {\n      "id": "cgl-2026-tier1-mock-04"');
assert.ok(fourthManifestStart>thirdManifestStart&&manifestText[fourthManifestStart-1]===',');
assert.equal(require('node:crypto').createHash('sha256').update(manifestText.slice(mocksStart,fourthManifestStart-1)).digest('hex'),'6877cf779f516538f1bcbde5a73c79bfd80beac7bf32c5b7a45955f02aa57c86');
const p620Start=manifestText.indexOf('\n    {\n      "id": "ssc:english-comprehension-vocabulary-p01-001"');
assert.ok(p620Start>fourthMockStart&&manifestText[p620Start-1]===',');
assert.equal(require('node:crypto').createHash('sha256').update(manifestText.slice(originalStart,p620Start-1)).digest('hex'),'7845baa670fdeece60197ec9e7176ea09e1b33c88789e7ce77796fdffecaad49');
const fifthManifestStart=manifestText.indexOf('\n    {\n      "id": "cgl-2026-tier1-mock-05"');
assert.ok(fifthManifestStart>fourthManifestStart&&manifestText[fifthManifestStart-1]===',');
const p620MockEnd=fifthManifestStart-1;
const fifthMockStart=manifestText.indexOf('\n    {\n      "id": "ssc:cgl-t1-m05-r01"');
assert.ok(fifthMockStart>p620Start&&manifestText[fifthMockStart-1]===',');
assert.equal(require('node:crypto').createHash('sha256').update(manifestText.slice(originalStart,fifthMockStart-1)).digest('hex'),'f34964d77bcd22dc82e371742a45dce2e4bf2d5b656e7f69db4bfb5a91f5f8c6');
assert.ok(p620MockEnd>fourthManifestStart);
assert.equal(require('node:crypto').createHash('sha256').update(manifestText.slice(mocksStart,p620MockEnd)).digest('hex'),'6f77d1a5334ae34dfb8883976823fd2de1500b01d508a98163cef41880b33a70');
const releaseBoundary0=manifestText.indexOf('\n    {\n      "id": "ssc:cgl-t1-m06-r01"');
assert.ok(releaseBoundary0>fifthMockStart&&manifestText[releaseBoundary0-1]===',');
assert.equal(require('node:crypto').createHash('sha256').update(manifestText.slice(originalStart,releaseBoundary0-1)).digest('hex'),'2b1dcdf471abd2b242dfb49b2ab8e44d14b97238ecf3563be6b35d982bae6e92');
const releaseBoundary1=manifestText.indexOf('\n    {\n      "id": "ssc:chsl-t1-m01-e01"');
assert.ok(releaseBoundary1>fifthMockStart&&manifestText[releaseBoundary1-1]===',');
assert.equal(require('node:crypto').createHash('sha256').update(manifestText.slice(originalStart,releaseBoundary1-1)).digest('hex'),'c919e0c3bb061728e7b2f3062f92dcb552a277697ca09e234ba76af67e65b8a8');
const releaseBoundary2=manifestText.indexOf('\n    {\n      "id": "ssc:ga-econ-geo-p01-001"');
assert.ok(releaseBoundary2>fifthMockStart&&manifestText[releaseBoundary2-1]===',');
assert.equal(require('node:crypto').createHash('sha256').update(manifestText.slice(originalStart,releaseBoundary2-1)).digest('hex'),'f018a3c450624b8021583a404fb8fe3463919eb0753f1580f533fe5e30df5db2');
const releaseBoundary3=manifestText.indexOf('\n    {\n      "id": "cgl-2026-tier1-mock-06"');
assert.ok(releaseBoundary3>fifthManifestStart&&manifestText[releaseBoundary3-1]===',');
assert.equal(require('node:crypto').createHash('sha256').update(manifestText.slice(mocksStart,releaseBoundary3-1)).digest('hex'),'30666f12ccd45ffcedb851d3e2db9701ec98971f1d359c12722582bf788cba02');
const releaseBoundary4=manifestText.indexOf('\n    {\n      "id": "chsl-2026-tier1-mock-01"');
assert.ok(releaseBoundary4>fifthManifestStart&&manifestText[releaseBoundary4-1]===',');
assert.equal(require('node:crypto').createHash('sha256').update(manifestText.slice(mocksStart,releaseBoundary4-1)).digest('hex'),'3183d5edc52a455278949e61a91cf3860a792c98d9890b978e25f9f8423d58f1');
const nextReleaseBoundary0=manifestText.indexOf('\n    {\n      "id": "ssc:cgl-t1-m07-r01"');
assert.ok(nextReleaseBoundary0>releaseBoundary2&&manifestText[nextReleaseBoundary0-1]===',');
assert.equal(require('node:crypto').createHash('sha256').update(manifestText.slice(originalStart,nextReleaseBoundary0-1)).digest('hex'),'191ad28c7b3cd4bda516d5ce22b84922b2d3b6af3bfd79f619f1ed5dde51364d');
const nextReleaseBoundary1=manifestText.indexOf('\n    {\n      "id": "ssc:chsl-t1-m02-e01"');
assert.ok(nextReleaseBoundary1>releaseBoundary2&&manifestText[nextReleaseBoundary1-1]===',');
assert.equal(require('node:crypto').createHash('sha256').update(manifestText.slice(originalStart,nextReleaseBoundary1-1)).digest('hex'),'40f72252c30a6cc6eb6bc5468aebd31881a8667a4ff824813cbe533cc6a0aa6e');
const nextReleaseBoundary2=manifestText.indexOf('\n    {\n      "id": "cgl-2026-tier1-mock-07"');
assert.ok(nextReleaseBoundary2>releaseBoundary4&&manifestText[nextReleaseBoundary2-1]===',');
assert.equal(require('node:crypto').createHash('sha256').update(manifestText.slice(mocksStart,nextReleaseBoundary2-1)).digest('hex'),'c46630934c806f71d4c1f053fd6b2ee5cbcc14d4c87a4da9f4c5ebce2b5a301e');
const nextReleaseBoundary3=manifestText.indexOf('\n    {\n      "id": "chsl-2026-tier1-mock-02"');
assert.ok(nextReleaseBoundary3>releaseBoundary4&&manifestText[nextReleaseBoundary3-1]===',');
assert.equal(require('node:crypto').createHash('sha256').update(manifestText.slice(mocksStart,nextReleaseBoundary3-1)).digest('hex'),'0ec8b927129f45c3c74129f7d4af1386e26fbe538e4f8364b8005092c06b7664');
// Preserve the complete pre-MTS 1,140 question bytes and all nine existing manifests.
const mtsQuestionBoundary=manifestText.indexOf('\n    {\n      "id": "ssc:mts-2025-m01-q01"');
assert.ok(mtsQuestionBoundary>nextReleaseBoundary1&&manifestText[mtsQuestionBoundary-1]===',');
assert.equal(require('node:crypto').createHash('sha256').update(manifestText.slice(originalStart,mtsQuestionBoundary-1)).digest('hex'),'b48680e56c13f4b3f5069595d1de6597aa3de0e668534ec58945b5e285a04e69');
const mtsManifestBoundary=manifestText.indexOf('\n    {\n      "id": "mts-2025-cbe-mock-01"');
assert.ok(mtsManifestBoundary>nextReleaseBoundary3&&manifestText[mtsManifestBoundary-1]===',');
assert.equal(require('node:crypto').createHash('sha256').update(manifestText.slice(mocksStart,mtsManifestBoundary-1)).digest('hex'),'9229595441fb60da283e881c5861592bef845a023fdf5784bac052bc592e0f01');
// Preserve the preceding 1,230 learner questions and all ten prior manifests; pin each new append boundary.
const chsl03QuestionBoundary=manifestText.indexOf('\n    {\n      "id": "ssc:chsl-t1-m03-e01"');
assert.ok(chsl03QuestionBoundary>mtsQuestionBoundary&&manifestText[chsl03QuestionBoundary-1]===',');
assert.equal(require('node:crypto').createHash('sha256').update(manifestText.slice(originalStart,chsl03QuestionBoundary-1)).digest('hex'),'d11d7b670e1b49af1f4ab196354a9adf738760bd58ea06b9f96ac9c7e77fb133');
const mts02QuestionBoundary=manifestText.indexOf('\n    {\n      "id": "ssc:mts-2025-m02-q01"');
assert.ok(mts02QuestionBoundary>chsl03QuestionBoundary&&manifestText[mts02QuestionBoundary-1]===',');
assert.equal(require('node:crypto').createHash('sha256').update(manifestText.slice(originalStart,mts02QuestionBoundary-1)).digest('hex'),'beabab5ad9505650903ffed6499c0583ae37def8469bb8e04b8adbe50950b906');
const chsl03ManifestBoundary=manifestText.indexOf('\n    {\n      "id": "chsl-2026-tier1-mock-03"');
assert.ok(chsl03ManifestBoundary>mtsManifestBoundary&&manifestText[chsl03ManifestBoundary-1]===',');
assert.equal(require('node:crypto').createHash('sha256').update(manifestText.slice(mocksStart,chsl03ManifestBoundary-1)).digest('hex'),'c4e61a555e9261b9a88afc8deddf624a3c5232ccc5421d02fd637d46a6086fc4');
const mts02ManifestBoundary=manifestText.indexOf('\n    {\n      "id": "mts-2025-cbe-mock-02"');
assert.ok(mts02ManifestBoundary>chsl03ManifestBoundary&&manifestText[mts02ManifestBoundary-1]===',');
assert.equal(require('node:crypto').createHash('sha256').update(manifestText.slice(mocksStart,mts02ManifestBoundary-1)).digest('hex'),'fbbb8735a697e96584a8e60910a965ca54e4b48290977ab4614e3a4ad803d33d');
// Preserve the exact pre-CPO 1,420-question payload and 12 manifests.
const cpo01QuestionBoundary=manifestText.indexOf('\n    {\n      "id": "ssc:cpo-2026-p1-m01-r01"');
assert.ok(cpo01QuestionBoundary>mts02QuestionBoundary&&manifestText[cpo01QuestionBoundary-1]===',');
assert.equal(require('node:crypto').createHash('sha256').update(manifestText.slice(originalStart,cpo01QuestionBoundary-1)).digest('hex'),'225642562e3256a164d1dbe2a2036ccdf21729e2b54489c2ad45725a0c43db82');
const cpo01ManifestBoundary=manifestText.indexOf('\n    {\n      "id": "cpo-2026-paper1-mock-01"');
assert.ok(cpo01ManifestBoundary>mts02ManifestBoundary&&manifestText[cpo01ManifestBoundary-1]===',');
assert.equal(require('node:crypto').createHash('sha256').update(manifestText.slice(mocksStart,cpo01ManifestBoundary-1)).digest('hex'),'fedc44d8364d45f990f48c2db25f3d796de462a4e01e772c3c31dd47d5f36e7a');
// Preserve the full 1,520-question baseline and 13 prior mock manifests.
const cgl08QuestionBoundary=manifestText.indexOf('\n    {\n      "id": "ssc:cgl-t1-m08-r01"');
assert.ok(cgl08QuestionBoundary>cpo01QuestionBoundary&&manifestText[cgl08QuestionBoundary-1]===',');
assert.equal(require('node:crypto').createHash('sha256').update(manifestText.slice(originalStart,cgl08QuestionBoundary-1)).digest('hex'),'73e47da9b47f306c8ca30cac43c38022927df4a366633a13bb8787a4799fbc1d');
const cgl08ManifestBoundary=manifestText.indexOf('\n    {\n      "id": "cgl-2026-tier1-mock-08"');
assert.ok(cgl08ManifestBoundary>cpo01ManifestBoundary&&manifestText[cgl08ManifestBoundary-1]===',');
assert.equal(require('node:crypto').createHash('sha256').update(manifestText.slice(mocksStart,cgl08ManifestBoundary-1)).digest('hex'),'32d3d46d2c7b9323ae4b1f9962881dcaff9afc7e0fb5e7fce50f28b822037f6a');
// Preserve all 1,620 prior question bytes and 14 prior manifests before CHSL M04.
const chsl04QuestionBoundary=manifestText.indexOf('\n    {\n      "id": "ssc:chsl-t1-m04-e01"');
assert.ok(chsl04QuestionBoundary>cgl08QuestionBoundary&&manifestText[chsl04QuestionBoundary-1]===',');
assert.equal(require('node:crypto').createHash('sha256').update(manifestText.slice(originalStart,chsl04QuestionBoundary-1)).digest('hex'),'b62ce6e41199a1bf1d59e20ba409dac0cd7e6b8e2d30681c9d1d4a69e5af90e2');
const chsl04ManifestBoundary=manifestText.indexOf('\n    {\n      "id": "chsl-2026-tier1-mock-04"');
assert.ok(chsl04ManifestBoundary>cgl08ManifestBoundary&&manifestText[chsl04ManifestBoundary-1]===',');
assert.equal(require('node:crypto').createHash('sha256').update(manifestText.slice(mocksStart,chsl04ManifestBoundary-1)).digest('hex'),'2bd42ab2fffcde4d31cbfc5bb745d8d8a4cae02037305bf66ad362afe933223d');
// Preserve all previous 1,720 questions/15 manifests and every newly reviewed append in exact dependency order.
for(const [qid,mid,qhash,mhash] of [
 [
  "ssc:mts-2025-m03-q01",
  "mts-2025-cbe-mock-03",
  "fa0df5cbb3a5424edc1eb98b8879efcf31d613b6cb8a42c4c427814fc7e7e88a",
  "102c4417e050bb1fe0b8d52d8e4a27bc82c963108a23c0c5a766698d278ee415"
 ],
 [
  "ssc:cgl-t1-m09-r01",
  "cgl-2026-tier1-mock-09",
  "2d5984af3f7227a9c56698f9652108a61f0eca2d8daee686dd7a0798212967d9",
  "1406a946fbd206442c080dbd0a8081bddbbb43f3f40494d91e4da36b96486393"
 ],
 [
  "ssc:chsl-t1-m05-e01",
  "chsl-2026-tier1-mock-05",
  "1275e5a0371f253425b2de440af978033b18cd186f0cdc5b9382509f6f696c4a",
  "ed5953bba8598d64de86198ecd417182e6d9bb4f88982cd04579d389d5ed091c"
 ]
,["ssc:chsl-t1-m08-e01","chsl-2026-tier1-mock-08","55220649364390ca2a37ad1d1fb83eeedd6ecdc428efed3ae35b77b761b6a45d","2c6e3f9c00c624c6464bf4a1120a1badf84f944c85c411666b748d0cecb956e7"]]){
 const q=manifestText.indexOf('\n    {\n      "id": "'+qid+'"');
 const m=manifestText.indexOf('\n    {\n      "id": "'+mid+'"');
 assert.ok(q>chsl04QuestionBoundary&&manifestText[q-1]===',');
 assert.ok(m>chsl04ManifestBoundary&&manifestText[m-1]===',');
 assert.equal(require('node:crypto').createHash('sha256').update(manifestText.slice(originalStart,q-1)).digest('hex'),qhash);
 assert.equal(require('node:crypto').createHash('sha256').update(manifestText.slice(mocksStart,m-1)).digest('hex'),mhash);
}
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
assert.equal(new Set(reviewed.questions.map(q=>q.id)).size,2610);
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
assert.equal(new Set(reviewed.mocks.flatMap(m=>m.questionIds)).size,2370);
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
const mock05=reviewed.mocks[4],mock05Qs=reviewed.questions.slice(620,720);
const mock05Ids=['r','g','q','e'].flatMap(prefix=>Array.from({length:25},(_,i)=>'ssc:cgl-t1-m05-'+prefix+String(i+1).padStart(2,'0')));
const mock05Keys=['BCADDBACDBACBDCBADCBADACB','CADBCBADCABDACDBCADBACDBC','BDACABDCBACDBACDBADCABCDA','CADBDACBDCABDCBADBCDBDACA'];
assert.equal(mock05.id,'cgl-2026-tier1-mock-05');assert.equal(mock05.version,1);
for(const k of ['profileId','seriesId','seriesTitle','stage','questions','minutes','correctMarks','penalty','seriesHref'])assert.equal(mock05[k],reviewed.mocks[0][k]);
assert.deepEqual(mock05.questionIds,mock05Ids);assert.deepEqual(mock05Qs.map(q=>q.id),mock05Ids);
assert.ok(mock05Qs.every(q=>q.reviewed===true&&q.purpose==='mock'&&q.mockId===mock05.id&&q.source.kind==='original'&&!/pending|synthetic|test only/i.test(q.source.reference)&&JSON.stringify(q.examProfiles)==='["cgl-2026-tier1"]'));
assert.equal(S.practiceQuestions(reviewed).some(q=>mock05.questionIds.includes(q.id)),false);
for(let i=0;i<4;i++){const rows=mock05Qs.slice(i*25,i*25+25);assert.equal(rows.map(q=>'ABCD'[q.answer]).join(''),mock05Keys[i]);assert.deepEqual(['easy','medium','difficult'].map(level=>rows.filter(q=>q.difficulty===level).length),[10,10,5]);}
assert.deepEqual([0,1,2,3].map(a=>mock05Qs.filter(q=>q.answer===a).length),[25,25,25,25]);
// Independently reviewed CGL M06 and distinct CHSL M01 profile, ordered by their official sections.
const mock06=reviewed.mocks[5],mock06Qs=reviewed.questions.slice(720,820),chsl01=reviewed.mocks[6],chsl01Qs=reviewed.questions.slice(820,920);
const mock06Ids=['r','g','q','e'].flatMap(prefix=>Array.from({length:25},(_,i)=>'ssc:cgl-t1-m06-'+prefix+String(i+1).padStart(2,'0')));
const chsl01Ids=['e','r','q','g'].flatMap(prefix=>Array.from({length:25},(_,i)=>'ssc:chsl-t1-m01-'+prefix+String(i+1).padStart(2,'0')));
const mock06Keys=["ADBCADCBACBADCBDACBDCADBA","DACBDBACADBCDACADBCDBADCB","CADBCBADCADBCABDCBDCADBAC","CADBBACDCBDABCAADBCDBADCB"];
const chsl01Keys=["BBDACDACAABCCDBDBBADCABCD","ACDBABDACCBADCADBBCADCABD","CADCBABDCCADBCABDACDBBADC","BDACDABDCABDACDBACDCBADCB"];
assert.equal(mock06.id,'cgl-2026-tier1-mock-06');assert.equal(mock06.version,1);
for(const k of ['profileId','seriesId','seriesTitle','stage','questions','minutes','correctMarks','penalty','seriesHref'])assert.equal(mock06[k],reviewed.mocks[0][k]);
assert.equal(chsl01.id,'chsl-2026-tier1-mock-01');assert.equal(chsl01.version,1);
assert.deepEqual([chsl01.profileId,chsl01.seriesId,chsl01.seriesTitle,chsl01.stage,chsl01.questions,chsl01.minutes,chsl01.correctMarks,chsl01.penalty,chsl01.seriesHref],['chsl-2026-tier1','chsl-2026-tier1','SSC CHSL Tier I','Tier I',100,60,2,.5,'./exams.html?exam=ssc&mocks=1&series=chsl-2026-tier1']);
assert.deepEqual(S.profiles.find(p=>p.id===chsl01.profileId).subjects,['english','reasoning','quant','general-awareness']);
for(const [mock,rows,ids,keys] of [[mock06,mock06Qs,mock06Ids,mock06Keys],[chsl01,chsl01Qs,chsl01Ids,chsl01Keys]]){
 assert.deepEqual(mock.questionIds,ids);assert.deepEqual(rows.map(q=>q.id),ids);
 assert.ok(rows.every(q=>q.reviewed===true&&q.purpose==='mock'&&q.mockId===mock.id&&q.source.kind==='original'&&!/pending|synthetic|test only/i.test(q.source.reference)&&JSON.stringify(q.examProfiles)===JSON.stringify([mock.profileId])));
 assert.equal(S.practiceQuestions(reviewed).some(q=>ids.includes(q.id)),false);
 for(let i=0;i<4;i++){const section=rows.slice(i*25,i*25+25);assert.equal(section.map(q=>'ABCD'[q.answer]).join(''),keys[i]);assert.deepEqual(['easy','medium','difficult'].map(level=>section.filter(q=>q.difficulty===level).length),[10,10,5]);}
 assert.deepEqual([0,1,2,3].map(a=>rows.filter(q=>q.answer===a).length),[25,25,25,25]);
}
const gaEconGeoRows=reviewed.questions.slice(920,940);
assert.deepEqual(gaEconGeoRows.map(q=>q.id),gaEconGeoIds);
assert.equal(gaEconGeoRows.map(q=>'ABCD'[q.answer]).join(''),'BDACDBCABDCABDACDBCA');
assert.deepEqual(['easy','medium','difficult'].map(level=>gaEconGeoRows.filter(q=>q.difficulty===level).length),[8,8,4]);
assert.deepEqual([0,1,2,3].map(a=>gaEconGeoRows.filter(q=>q.answer===a).length),[5,5,5,5]);
assert.ok(gaEconGeoRows.every(q=>q.reviewed===true&&q.purpose==='practice'&&q.mockId===undefined&&q.source.kind==='original'&&!/pending|synthetic|test only/i.test(q.source.reference)&&JSON.stringify(q.examProfiles)==='["cgl-2026-tier1"]'&&q.optionRationales.length===4&&q.rationale===q.optionRationales.map((r,i)=>'ABCD'[i]+'. '+(i===q.answer?'Correct.':'Incorrect.')+' '+r).join('\n\n')));
// Exact independently reviewed CGL M07 and CHSL M02, appended after the preserved940 history.
const mock07=reviewed.mocks[7],mock07Qs=reviewed.questions.slice(940,1040),chsl02=reviewed.mocks[8],chsl02Qs=reviewed.questions.slice(1040,1140);
const mock07Ids=['r','g','q','e'].flatMap(prefix=>Array.from({length:25},(_,i)=>'ssc:cgl-t1-m07-'+prefix+String(i+1).padStart(2,'0')));
const chsl02Ids=['e','r','q','g'].flatMap(prefix=>Array.from({length:25},(_,i)=>'ssc:chsl-t1-m02-'+prefix+String(i+1).padStart(2,'0')));
const mock07Keys=["CADACCDDBDDBCCBBADBAACAAB","BDACDBCDABDCBADACBDCADBAC","BAADBADACCDBDDBCBCACACCDB","BDACBBDACDACBDCABDACDBCAB"];
const chsl02Keys=["CABBDDCAACBBCCADCADBADDBB","DABBCACADDAADBADCBDCCBABC","CCBCBACBBABDDACDDBDACDACA","DCABBDACDCABDADBBCACDDBAC"];
assert.equal(mock07.id,'cgl-2026-tier1-mock-07');assert.equal(mock07.version,1);assert.equal(chsl02.id,'chsl-2026-tier1-mock-02');assert.equal(chsl02.version,1);
for(const [actual,previous] of [[mock07,reviewed.mocks[0]],[chsl02,chsl01]])for(const k of ['profileId','seriesId','seriesTitle','stage','questions','minutes','correctMarks','penalty','seriesHref'])assert.equal(actual[k],previous[k]);
for(const [mock,rows,ids,keys] of [[mock07,mock07Qs,mock07Ids,mock07Keys],[chsl02,chsl02Qs,chsl02Ids,chsl02Keys]]){
 assert.deepEqual(mock.questionIds,ids);assert.deepEqual(rows.map(q=>q.id),ids);
 assert.ok(rows.every(q=>q.reviewed===true&&q.purpose==='mock'&&q.mockId===mock.id&&q.source.kind==='original'&&!/pending|synthetic|test only/i.test(q.source.reference)&&JSON.stringify(q.examProfiles)===JSON.stringify([mock.profileId])));
 assert.equal(S.practiceQuestions(reviewed).some(q=>ids.includes(q.id)),false);
 for(let i=0;i<4;i++){const section=rows.slice(i*25,i*25+25);assert.equal(section.map(q=>'ABCD'[q.answer]).join(''),keys[i]);assert.deepEqual(['easy','medium','difficult'].map(level=>section.filter(q=>q.difficulty===level).length),[10,10,5]);}
 assert.deepEqual([0,1,2,3].map(a=>rows.filter(q=>q.answer===a).length),[25,25,25,25]);
}
// Exact independently peer-reviewed MTS 2025 notice profile; not a 2026-labelled test.
const mts01=reviewed.mocks[9],mtsRows=reviewed.questions.slice(1140,1230),mtsProfile=S.profiles.find(p=>p.id==='mts-2025-cbe');
assert.equal(mts01.id,'mts-2025-cbe-mock-01');assert.equal(mts01.version,1);assert.equal(mts01.profileId,'mts-2025-cbe');assert.equal(mts01.questions,90);assert.equal(mts01.minutes,90);assert.equal(mts01.correctMarks,3);assert.equal(mts01.penalty,null);
assert.deepEqual(mtsProfile.subjects,['quant','reasoning','general-awareness','english']);assert.deepEqual(mtsProfile.counts,[20,20,25,25]);assert.deepEqual(mtsProfile.mins,[]);assert.deepEqual(mtsProfile.subjectPenalties,[0,0,1,1]);
assert.deepEqual(mts01.timedWindows,mtsProfile.timedWindows);assert.deepEqual(mts01.subjectPenalties,mtsProfile.subjectPenalties);
assert.deepEqual(S.windows(mtsProfile).map(w=>[w.id,w.minutes,S.windowCount(mtsProfile,w)]),[['session-i',45,40],['session-ii',45,50]]);
const mtsIDs=['q','r','g','e'].flatMap((prefix,i)=>Array.from({length:mtsProfile.counts[i]},(_,j)=>'ssc:mts-2025-m01-'+prefix+String(j+1).padStart(2,'0')));
assert.deepEqual(mtsRows.map(q=>q.id),mtsIDs);assert.deepEqual(mts01.questionIds,mtsIDs);
const mtsKeys=["ADDCBBDABDABDCABCCAC","CABABDBDBCAACDCCBDAD","DACBADBCADBCADBACBDCCADBA","CBADDABCBACDBADCBCADBDCAB"];let mtsOffset=0;
for(let i=0;i<4;i++){const rows=mtsRows.slice(mtsOffset,mtsOffset+mtsProfile.counts[i]);mtsOffset+=rows.length;assert.equal(rows.map(q=>'ABCD'[q.answer]).join(''),mtsKeys[i]);assert.deepEqual(['easy','medium','difficult'].map(x=>rows.filter(q=>q.difficulty===x).length),i<2?[8,8,4]:[10,10,5]);assert.ok(rows.every(q=>q.reviewed===true&&q.purpose==='mock'&&q.mockId===mts01.id&&q.source.kind==='original'&&!/pending|synthetic|test only/i.test(q.source.reference)&&JSON.stringify(q.examProfiles)==='["mts-2025-cbe"]'));}
assert.deepEqual([0,1,2,3].map(k=>mtsRows.filter(q=>q.answer===k).length),[23,23,22,22]);
assert.deepEqual(['easy','medium','difficult'].map(k=>mtsRows.filter(q=>q.difficulty===k).length),[36,36,18]);assert.equal(S.practiceQuestions(reviewed).some(q=>mtsIDs.includes(q.id)),false);
// Exact independently reviewed CHSL M03 and MTS M02 after the preserved 1,230-question baseline.
const chsl03=reviewed.mocks[10],chsl03Rows=reviewed.questions.slice(1230,1330),mts02=reviewed.mocks[11],mts02Rows=reviewed.questions.slice(1330,1420);
assert.equal(chsl03.id,'chsl-2026-tier1-mock-03');assert.equal(mts02.id,'mts-2025-cbe-mock-02');assert.equal(chsl03.version,1);assert.equal(mts02.version,1);
for(const [actual,prior] of [[chsl03,chsl02],[mts02,mts01]])for(const k of ['profileId','seriesId','seriesTitle','stage','questions','minutes','correctMarks','penalty','seriesHref','timedWindows','subjectPenalties'])assert.deepEqual(actual[k],prior[k]);
const chsl03Ids=['e','r','q','g'].flatMap(prefix=>Array.from({length:25},(_,j)=>'ssc:chsl-t1-m03-'+prefix+String(j+1).padStart(2,'0')));
const mts02Ids=['q','r','g','e'].flatMap((prefix,i)=>Array.from({length:mtsProfile.counts[i]},(_,j)=>'ssc:mts-2025-m02-'+prefix+String(j+1).padStart(2,'0')));
for(const [mock,rows,ids,keys,sizes,keyCounts] of [[chsl03,chsl03Rows,chsl03Ids,["CBDCCBCACDABABADDBABDDBAC","AADBCACBDDCBCAADBCAACDDBB","ABCDBDDCDBACDDACCBBACAABC","DABCDBADCBADCBDACDBACDABC"],[25,25,25,25],[25,25,25,25]],[mts02,mts02Rows,mts02Ids,["BDBCADAABABCCDCBCDAD","DACACCBDABBDBADBCDAC","BDACBADCABDCACBDABCDACBDA","BCADBDACBADCBACBDCADBCDAB"],[20,20,25,25],[23,23,22,22]]]){
 assert.deepEqual(mock.questionIds,ids);assert.deepEqual(rows.map(q=>q.id),ids);
 assert.ok(rows.every(q=>q.reviewed===true&&q.purpose==='mock'&&q.mockId===mock.id&&q.source.kind==='original'&&!/pending|synthetic|test only/i.test(q.source.reference)&&JSON.stringify(q.examProfiles)===JSON.stringify([mock.profileId])));
 assert.equal(S.practiceQuestions(reviewed).some(q=>ids.includes(q.id)),false);
 let offset=0;for(let i=0;i<4;i++){const section=rows.slice(offset,offset+sizes[i]);offset+=section.length;assert.equal(section.map(q=>'ABCD'[q.answer]).join(''),keys[i]);assert.deepEqual(['easy','medium','difficult'].map(level=>section.filter(q=>q.difficulty===level).length),sizes[i]===20?[8,8,4]:[10,10,5]);}
 assert.deepEqual([0,1,2,3].map(k=>rows.filter(q=>q.answer===k).length),keyCounts);
 const strict=S.makeAttempt(reviewed,mock.id,1000,'strict'),flex=S.makeAttempt(reviewed,mock.id,1000,'flexible');
 assert.deepEqual(strict.questionOrder.map(q=>q.id),ids);assert.deepEqual(flex.questionOrder.map(q=>q.id),ids);
 S.choose(strict,0,strict.questionOrder[0].answer,1001);S.choose(strict,1,(strict.questionOrder[1].answer+1)%4,1002);
 S.choose(flex,0,flex.questionOrder[0].answer,1001);S.choose(flex,flex.questionOrder.length-1,flex.questionOrder.at(-1).answer,1002);
 if(mock===mts02){assert.equal(S.canUse(strict,20,1002),true);assert.equal(S.canUse(strict,40,1002),false);S.choose(strict,40,strict.questionOrder[40].answer,1000+45*60000);S.choose(strict,41,(strict.questionOrder[41].answer+1)%4,1001+45*60000);assert.equal(S.finish(strict,1002+45*60000).score,2);assert.equal(S.finish(flex,1003).score,6);}
 else{assert.equal(S.canUse(strict,25,1002),false);assert.equal(S.finish(strict,1003).score,1.5);assert.equal(S.finish(flex,1003).score,4);}
}
// Independently peer-reviewed CPO 2026 Paper I scalar profile and exact authored 100.
const cpo01=reviewed.mocks[12],cpoRows=reviewed.questions.slice(1420,1520),cpoProfile=S.profiles.find(p=>p.id==='cpo-2026-paper1');
assert.deepEqual(cpoProfile,{id:'cpo-2026-paper1',notice:'https://ssc.gov.in/api/attachment/uploads/masterData/NoticeBoards/Notice_of_adv_CAPF_2026.pdf#page=16',subjects:['reasoning','general-awareness','quant','english'],counts:[25,25,25,25],mins:[15,15,15,15],mark:1,penalty:.25,qualifying:[],questions:100,minutes:60});
assert.deepEqual([cpo01.id,cpo01.version,cpo01.profileId,cpo01.seriesId,cpo01.questions,cpo01.minutes,cpo01.correctMarks,cpo01.penalty],['cpo-2026-paper1-mock-01',1,'cpo-2026-paper1','cpo-2026-paper1',100,60,1,.25]);
assert.equal(cpo01.timedWindows,undefined);assert.equal(cpo01.subjectPenalties,undefined);
assert.equal(cpo01.seriesHref,'./exams.html?exam=ssc&mocks=1&series=cpo-2026-paper1');
const cpoIds=['r','g','q','e'].flatMap(prefix=>Array.from({length:25},(_,i)=>'ssc:cpo-2026-p1-m01-'+prefix+String(i+1).padStart(2,'0')));
assert.deepEqual(cpo01.questionIds,cpoIds);assert.deepEqual(cpoRows.map(q=>q.id),cpoIds);
const cpoKeys=["AABADDCCADBBADDCCABDCCBAB","CBDAADCBDBACDACBDACDBADCB","CADBCDABCABDCADBCDACBADBC","DAADBBDACCABBCDBBDAACCDCB"];
for(let i=0;i<4;i++){const rows=cpoRows.slice(i*25,(i+1)*25);assert.equal(rows.map(q=>'ABCD'[q.answer]).join(''),cpoKeys[i]);assert.deepEqual(['easy','medium','difficult'].map(k=>rows.filter(q=>q.difficulty===k).length),[10,10,5]);assert.ok(rows.every(q=>q.reviewed===true&&q.purpose==='mock'&&q.mockId===cpo01.id&&q.source.kind==='original'&&!/pending|synthetic|test only/i.test(q.source.reference)&&JSON.stringify(q.examProfiles)==='["cpo-2026-paper1"]'));}
assert.deepEqual([0,1,2,3].map(k=>cpoRows.filter(q=>q.answer===k).length),[25,25,25,25]);
assert.equal(S.practiceQuestions(reviewed).some(q=>cpoIds.includes(q.id)),false);
{
 const t=1000,strict=S.makeAttempt(reviewed,cpo01.id,t,'strict');assert.deepEqual(strict.profileSnapshot,cpoProfile);
 assert.throws(()=>S.pause(strict,t),/only in flexible/);
 for(let section=0;section<4;section++){
  const start=t+section*15*60000,w=S.attemptWindow(strict,start),first=section*25,last=first+25;
  assert.deepEqual([w.section,w.first,w.last,w.sectionRemainingMs],[section,first,last,15*60000]);
  assert.equal(S.canUse(strict,first,start),true);assert.equal(S.canUse(strict,last-1,start),true);assert.equal(S.canUse(strict,first-1,start),false);assert.equal(S.canUse(strict,last,start),false);
  S.choose(strict,first,strict.questionOrder[first].answer,start+1);S.choose(strict,first+1,(strict.questionOrder[first+1].answer+1)%4,start+2);
 }
 const expiry=S.attemptWindow(strict,t+60*60000);assert.equal(expiry.expired,true);assert.equal(S.canUse(strict,99,t+60*60000),false);
 const sr=S.finish(strict,t+60*60000);assert.deepEqual([sr.score,sr.right,sr.wrong,sr.blank,sr.elapsedMs],[3,4,4,92,3600000]);assert.deepEqual(sr.sections.map(r=>r.score),[.75,.75,.75,.75]);assert.deepEqual(sr.qualifying,[]);
 const blank=S.makeAttempt(reviewed,cpo01.id,t);assert.deepEqual([S.finish(blank,t+60*60000).score,blank.result.blank],[0,100]);
 const flexible=S.makeAttempt(reviewed,cpo01.id,t,'flexible');S.choose(flexible,99,flexible.questionOrder[99].answer,t+1);S.choose(flexible,0,(flexible.questionOrder[0].answer+1)%4,t+2);S.pause(flexible,t+1000);
 assert.equal(S.attemptWindow(flexible,t+200000).elapsedMs,1000);assert.equal(S.canUse(flexible,99,t+200000),false);S.resume(flexible,t+200000);assert.equal(S.canUse(flexible,99,t+200001),true);
 assert.deepEqual([S.finish(flexible,t+200002).score,flexible.result.right,flexible.result.wrong,flexible.result.blank],[.75,1,1,98]);
 const invalid=structuredClone(reviewed);invalid.mocks[12].penalty=.5;assert.throws(()=>S.validate(invalid),/pattern/);invalid.mocks[12].penalty=.25;invalid.mocks[12].timedWindows=[];assert.throws(()=>S.validate(invalid),/pattern/);
}
// Independently reviewed CGL M08 exact learner content; preserves existing CGL scalar profile.
const mock08=reviewed.mocks[13],mock08Rows=reviewed.questions.slice(1520,1620),mock08IDs=['r','g','q','e'].flatMap(prefix=>Array.from({length:25},(_,i)=>'ssc:cgl-t1-m08-'+prefix+String(i+1).padStart(2,'0')));
assert.equal(mock08.id,'cgl-2026-tier1-mock-08');assert.equal(mock08.version,1);for(const k of ['profileId','seriesId','seriesTitle','stage','questions','minutes','correctMarks','penalty','seriesHref'])assert.equal(mock08[k],mock07[k]);
assert.deepEqual(mock08.questionIds,mock08IDs);assert.deepEqual(mock08Rows.map(q=>q.id),mock08IDs);
const mock08Keys=["ACDDBBDCADACCDDABAABCABBC","BDACBADCBDABCDABDCBACDBAC","ADDCBACACDBCCBDCADBDBACBA","AACDCBCDBDCCADDBDDCAABABB"];for(let i=0;i<4;i++){const rows=mock08Rows.slice(25*i,25*(i+1));assert.equal(rows.map(q=>'ABCD'[q.answer]).join(''),mock08Keys[i]);assert.deepEqual(['easy','medium','difficult'].map(k=>rows.filter(q=>q.difficulty===k).length),[10,10,5]);assert.ok(rows.every(q=>q.reviewed===true&&q.purpose==='mock'&&q.mockId===mock08.id&&q.source.kind==='original'&&!/pending|synthetic|test only/i.test(q.source.reference)&&JSON.stringify(q.examProfiles)==='["cgl-2026-tier1"]'));}
assert.deepEqual([0,1,2,3].map(k=>mock08Rows.filter(q=>q.answer===k).length),[25,25,25,25]);assert.equal(S.practiceQuestions(reviewed).some(q=>mock08IDs.includes(q.id)),false);
for(const mode of ['strict','flexible']){const a=S.makeAttempt(reviewed,mock08.id,1000,mode);assert.deepEqual(a.questionOrder.map(q=>q.id),mock08IDs);const selected=mode==='strict'?[0,1]:[98,99];assert.equal(S.canUse(a,99,1000),mode==='flexible');S.choose(a,selected[0],a.questionOrder[selected[0]].answer,1001);S.choose(a,selected[1],(a.questionOrder[selected[1]].answer+1)%4,1002);const r=S.finish(a,1003);assert.deepEqual([r.score,r.right,r.wrong,r.blank],[1.5,1,1,98]);}
// Exact reviewed CHSL M04 appended after CGL M08; existing CHSL profile untouched.
const chsl04=reviewed.mocks[14],chsl04Rows=reviewed.questions.slice(1620,1720),chsl04IDs=['e','r','q','g'].flatMap(prefix=>Array.from({length:25},(_,i)=>'ssc:chsl-t1-m04-'+prefix+String(i+1).padStart(2,'0')));
assert.equal(chsl04.id,'chsl-2026-tier1-mock-04');assert.equal(chsl04.version,1);for(const k of ['profileId','seriesId','seriesTitle','stage','questions','minutes','correctMarks','penalty','seriesHref'])assert.equal(chsl04[k],chsl03[k]);
assert.deepEqual(chsl04.questionIds,chsl04IDs);assert.deepEqual(chsl04Rows.map(q=>q.id),chsl04IDs);
const chsl04Keys=["BDDABCDBADDAABCBDCCADBCAC","AACBBACBDADDACBACDCCDDABB","BACDDABDDBDABCDCBCAACBACC","CADBBDACBDCBADABCDABDBACC"];for(let i=0;i<4;i++){const rows=chsl04Rows.slice(25*i,25*(i+1));assert.equal(rows.map(q=>'ABCD'[q.answer]).join(''),chsl04Keys[i]);assert.deepEqual(['easy','medium','difficult'].map(k=>rows.filter(q=>q.difficulty===k).length),[10,10,5]);assert.ok(rows.every(q=>q.reviewed===true&&q.purpose==='mock'&&q.mockId===chsl04.id&&q.source.kind==='original'&&!/pending|synthetic|test only/i.test(q.source.reference)&&JSON.stringify(q.examProfiles)==='["chsl-2026-tier1"]'));}
assert.deepEqual([0,1,2,3].map(k=>chsl04Rows.filter(q=>q.answer===k).length),[25,25,25,25]);assert.equal(S.practiceQuestions(reviewed).some(q=>chsl04IDs.includes(q.id)),false);
for(const mode of ['strict','flexible']){const a=S.makeAttempt(reviewed,chsl04.id,1000,mode);assert.deepEqual(a.questionOrder.map(q=>q.id),chsl04IDs);assert.deepEqual(a.profileSnapshot.subjects,['english','reasoning','quant','general-awareness']);const selected=mode==='strict'?[0,1]:[98,99];assert.equal(S.canUse(a,99,1000),mode==='flexible');S.choose(a,selected[0],a.questionOrder[selected[0]].answer,1001);S.choose(a,selected[1],(a.questionOrder[selected[1]].answer+1)%4,1002);const r=S.finish(a,1003);assert.deepEqual([r.score,r.right,r.wrong,r.blank],[1.5,1,1,98]);}

 // Three independently reviewed held mocks. Exact IDs/key/order/profile, no practice source reuse.
 const appendSpecs=[
  {index:15,from:1720,to:1810,id:'mts-2025-cbe-mock-03',prefix:'mts-2025-m03-',base:mts01,profile:'mts-2025-cbe',subjects:['quant','reasoning','general-awareness','english'],keys:["CBDCDDBCDBAACBACDAAB","CCBCABDDBDBCCDDAABAA","ACBDABDCABCDCABDCABDACBAD","BCADACBDABCBDABDDCACBDBCA"],letters:[23,23,22,22],prefixes:['q','r','g','e'],counts:[20,20,25,25]},
  {index:16,from:1810,to:1910,id:'cgl-2026-tier1-mock-09',prefix:'cgl-t1-m09-',base:mock08,profile:'cgl-2026-tier1',subjects:['reasoning','general-awareness','quant','english'],keys:["DACAADABDCCABBCCDADBCADBB","BCADBACDBACDBDBACDABCDBAC","DCCABCADBBACABCBCCDDADABD","BCBDABBDACCDADBCBAADCDDAC"],letters:[25,25,25,25],prefixes:['r','g','q','e'],counts:[25,25,25,25]},
  {index:17,from:1910,to:2010,id:'chsl-2026-tier1-mock-05',prefix:'chsl-t1-m05-',base:chsl04,profile:'chsl-2026-tier1',subjects:['english','reasoning','quant','general-awareness'],keys:["DBABADACDCDCBDCBCABADBACD","ACDBADBCAADBCBDCABDACDBCA","CDCAABCBADDCDCBBDBBCACAAD","ABDCBBADCBACDBCADBCDABACD"],letters:[25,25,25,25],prefixes:['e','r','q','g'],counts:[25,25,25,25]}
 ];
 for(const spec of appendSpecs){
  const mock=reviewed.mocks[spec.index],rows=reviewed.questions.slice(spec.from,spec.to);
  const ids=spec.prefixes.flatMap((p,i)=>Array.from({length:spec.counts[i]},(_,j)=>'ssc:'+spec.prefix+p+String(j+1).padStart(2,'0')));
  assert.equal(mock.id,spec.id);assert.equal(mock.version,1);
  for(const k of ['profileId','seriesId','seriesTitle','stage','questions','minutes','correctMarks','penalty','seriesHref','timedWindows','subjectPenalties'])assert.deepEqual(mock[k],spec.base[k]);
  assert.deepEqual(mock.questionIds,ids);assert.deepEqual(rows.map(q=>q.id),ids);
  assert.deepEqual([0,1,2,3].map(a=>rows.filter(q=>q.answer===a).length),spec.letters);
  assert.ok(rows.every(q=>q.reviewed===true&&q.purpose==='mock'&&q.mockId===mock.id&&q.source.kind==='original'&&!/pending|synthetic|test only/i.test(q.source.reference)&&JSON.stringify(q.examProfiles)===JSON.stringify([spec.profile])&&q.optionRationales.length===4&&q.optionRationales.every(x=>typeof x==='string'&&x.trim().length>0)&&q.rationale===q.optionRationales.map((r,j)=>'ABCD'[j]+'. '+(j===q.answer?'Correct.':'Incorrect.')+' '+r).join('\n\n')));
  let offset=0;for(let i=0;i<4;i++){const section=rows.slice(offset,offset+spec.counts[i]);offset+=spec.counts[i];
   assert.equal(section.map(q=>'ABCD'[q.answer]).join(''),spec.keys[i]);
   assert.deepEqual(['easy','medium','difficult'].map(k=>section.filter(q=>q.difficulty===k).length),spec.counts[i]===20?[8,8,4]:[10,10,5]);}
  assert.equal(S.practiceQuestions(reviewed).some(q=>ids.includes(q.id)),false);
  for(const mode of ['strict','flexible']){
   const t=1000,a=S.makeAttempt(reviewed,mock.id,t,mode);assert.deepEqual(a.questionOrder.map(q=>q.id),ids);assert.deepEqual(a.profileSnapshot.subjects,spec.subjects);
   S.choose(a,0,a.questionOrder[0].answer,t+1);S.choose(a,1,(a.questionOrder[1].answer+1)%4,t+2);
   if(spec.profile==='mts-2025-cbe'){const transition=t+45*60000;const now=mode==='strict'?transition:t+3;
    assert.equal(S.canUse(a,0,now),mode==='flexible');assert.equal(S.canUse(a,40,now),true);
    S.choose(a,40,a.questionOrder[40].answer,now);S.choose(a,41,(a.questionOrder[41].answer+1)%4,now+1);
    const r=S.finish(a,now+2);assert.deepEqual([r.score,r.right,r.wrong,r.blank],[mode==='strict'?2:5,2,2,86]);assert.deepEqual(r.sections.map(x=>x.score),[3,0,2,0]);
   }else{const r=S.finish(a,t+3);assert.deepEqual([r.score,r.right,r.wrong,r.blank],[1.5,1,1,98]);}
  }
 }

// Preserve exact historical question and mock bytes through the 2,010-question release and first new mock.
for(const [qid,mid,qhash,mhash] of [["ssc:cgl-t1-m10-r01","cgl-2026-tier1-mock-10","cdf68518898ca6ba6d24ae97abb7cfc18ef523894aa790fe5ad80560441e11ed","fa7a5a15a643f38013a96685475f417cbe2987858f0c16698fcd6e9e81529f50"],["ssc:chsl-t1-m06-e01","chsl-2026-tier1-mock-06","d7909c6837098be80d46e5b23fdb1b2391ab8aa0b7b2736e32d3c11ea1906c53","fa6804afeb5605e603cb0ad9d1fd982d7137e05987033871533dea12a72bf4b4"],["ssc:cgl-t1-m11-r01","cgl-2026-tier1-mock-11","7ceed7e3483e87c33774fa836321aee280d24527ae8a14644fab06e56d5a9b25","3afe7ba924490db70837ad2bd454c92ba9f6148ab3da6065e6b930e2e8aea1cf"],["ssc:chsl-t1-m07-e01","chsl-2026-tier1-mock-07","e2079b29bc10ee15b18b83968f634e4dd3744266ff05c4ae40aad30c9e480171","1316f45d38b5e9785211322f002c3503b8afffda4d906c178976ca2ce5957014"],["ssc:cgl-t1-m12-r01","cgl-2026-tier1-mock-12","66f0fb08f4e0f9f2f07af368f1a225692aaeb5d60b54621ccca9882aaf8ff0d9","fc7bd8857b5b745ea076b18a5061ae7e40df19c479c2e9eb1faa2d5188ffb79e"]]){
 const q=manifestText.indexOf('\n    {\n      "id": "'+qid+'"'),m=manifestText.indexOf('\n    {\n      "id": "'+mid+'"');
 assert.ok(q>originalStart&&manifestText[q-1]===',');assert.ok(m>mocksStart&&manifestText[m-1]===',');
 assert.equal(require('node:crypto').createHash('sha256').update(manifestText.slice(originalStart,q-1)).digest('hex'),qhash);
 assert.equal(require('node:crypto').createHash('sha256').update(manifestText.slice(mocksStart,m-1)).digest('hex'),mhash);
}

// Two independently reviewed complete papers: stable source IDs, mixed test order, exact keys and grades.
for(const spec of [
  {
    "index": 18,
    "from": 2010,
    "to": 2110,
    "id": "cgl-2026-tier1-mock-10",
    "profile": "cgl-2026-tier1",
    "subjects": [
      "reasoning",
      "general-awareness",
      "quant",
      "english"
    ],
    "questionIds": [
      "ssc:cgl-t1-m10-r06",
      "ssc:cgl-t1-m10-r05",
      "ssc:cgl-t1-m10-r16",
      "ssc:cgl-t1-m10-r21",
      "ssc:cgl-t1-m10-r02",
      "ssc:cgl-t1-m10-r19",
      "ssc:cgl-t1-m10-r11",
      "ssc:cgl-t1-m10-r15",
      "ssc:cgl-t1-m10-r10",
      "ssc:cgl-t1-m10-r24",
      "ssc:cgl-t1-m10-r23",
      "ssc:cgl-t1-m10-r25",
      "ssc:cgl-t1-m10-r17",
      "ssc:cgl-t1-m10-r14",
      "ssc:cgl-t1-m10-r18",
      "ssc:cgl-t1-m10-r01",
      "ssc:cgl-t1-m10-r22",
      "ssc:cgl-t1-m10-r09",
      "ssc:cgl-t1-m10-r07",
      "ssc:cgl-t1-m10-r08",
      "ssc:cgl-t1-m10-r13",
      "ssc:cgl-t1-m10-r03",
      "ssc:cgl-t1-m10-r04",
      "ssc:cgl-t1-m10-r20",
      "ssc:cgl-t1-m10-r12",
      "ssc:cgl-t1-m10-g01",
      "ssc:cgl-t1-m10-g06",
      "ssc:cgl-t1-m10-g14",
      "ssc:cgl-t1-m10-g16",
      "ssc:cgl-t1-m10-g02",
      "ssc:cgl-t1-m10-g09",
      "ssc:cgl-t1-m10-g21",
      "ssc:cgl-t1-m10-g11",
      "ssc:cgl-t1-m10-g13",
      "ssc:cgl-t1-m10-g12",
      "ssc:cgl-t1-m10-g24",
      "ssc:cgl-t1-m10-g15",
      "ssc:cgl-t1-m10-g04",
      "ssc:cgl-t1-m10-g25",
      "ssc:cgl-t1-m10-g23",
      "ssc:cgl-t1-m10-g05",
      "ssc:cgl-t1-m10-g03",
      "ssc:cgl-t1-m10-g17",
      "ssc:cgl-t1-m10-g10",
      "ssc:cgl-t1-m10-g19",
      "ssc:cgl-t1-m10-g22",
      "ssc:cgl-t1-m10-g20",
      "ssc:cgl-t1-m10-g18",
      "ssc:cgl-t1-m10-g07",
      "ssc:cgl-t1-m10-g08",
      "ssc:cgl-t1-m10-q21",
      "ssc:cgl-t1-m10-q04",
      "ssc:cgl-t1-m10-q10",
      "ssc:cgl-t1-m10-q07",
      "ssc:cgl-t1-m10-q14",
      "ssc:cgl-t1-m10-q02",
      "ssc:cgl-t1-m10-q15",
      "ssc:cgl-t1-m10-q05",
      "ssc:cgl-t1-m10-q08",
      "ssc:cgl-t1-m10-q16",
      "ssc:cgl-t1-m10-q09",
      "ssc:cgl-t1-m10-q01",
      "ssc:cgl-t1-m10-q13",
      "ssc:cgl-t1-m10-q22",
      "ssc:cgl-t1-m10-q12",
      "ssc:cgl-t1-m10-q11",
      "ssc:cgl-t1-m10-q20",
      "ssc:cgl-t1-m10-q23",
      "ssc:cgl-t1-m10-q19",
      "ssc:cgl-t1-m10-q17",
      "ssc:cgl-t1-m10-q24",
      "ssc:cgl-t1-m10-q06",
      "ssc:cgl-t1-m10-q03",
      "ssc:cgl-t1-m10-q25",
      "ssc:cgl-t1-m10-q18",
      "ssc:cgl-t1-m10-e06",
      "ssc:cgl-t1-m10-e04",
      "ssc:cgl-t1-m10-e22",
      "ssc:cgl-t1-m10-e19",
      "ssc:cgl-t1-m10-e24",
      "ssc:cgl-t1-m10-e15",
      "ssc:cgl-t1-m10-e09",
      "ssc:cgl-t1-m10-e02",
      "ssc:cgl-t1-m10-e01",
      "ssc:cgl-t1-m10-e11",
      "ssc:cgl-t1-m10-e25",
      "ssc:cgl-t1-m10-e07",
      "ssc:cgl-t1-m10-e14",
      "ssc:cgl-t1-m10-e20",
      "ssc:cgl-t1-m10-e18",
      "ssc:cgl-t1-m10-e08",
      "ssc:cgl-t1-m10-e23",
      "ssc:cgl-t1-m10-e21",
      "ssc:cgl-t1-m10-e03",
      "ssc:cgl-t1-m10-e12",
      "ssc:cgl-t1-m10-e10",
      "ssc:cgl-t1-m10-e17",
      "ssc:cgl-t1-m10-e05",
      "ssc:cgl-t1-m10-e16",
      "ssc:cgl-t1-m10-e13"
    ],
    "keys": [
      "AABCADBADDBCCDABACDBCDCBA",
      "BBDADBCACBABCCBAADDADBCDC",
      "BBCDCCACBDCADDBACAACBADDB",
      "BCAABADDBBDCDBCACDAACDDBC"
    ],
    "difficulty": [
      "eemdemmmedddmmmedeeemeemm",
      "eemmeedmmmdmeddeememdmmee",
      "deeememeemeemdmmmdmmdeedm",
      "eedmdmeeemdemmmeddemememm"
    ]
  },
  {
    "index": 19,
    "from": 2110,
    "to": 2210,
    "id": "chsl-2026-tier1-mock-06",
    "profile": "chsl-2026-tier1",
    "subjects": [
      "english",
      "reasoning",
      "quant",
      "general-awareness"
    ],
    "questionIds": [
      "ssc:chsl-t1-m06-e20",
      "ssc:chsl-t1-m06-e04",
      "ssc:chsl-t1-m06-e13",
      "ssc:chsl-t1-m06-e01",
      "ssc:chsl-t1-m06-e07",
      "ssc:chsl-t1-m06-e22",
      "ssc:chsl-t1-m06-e19",
      "ssc:chsl-t1-m06-e25",
      "ssc:chsl-t1-m06-e12",
      "ssc:chsl-t1-m06-e03",
      "ssc:chsl-t1-m06-e15",
      "ssc:chsl-t1-m06-e16",
      "ssc:chsl-t1-m06-e09",
      "ssc:chsl-t1-m06-e21",
      "ssc:chsl-t1-m06-e05",
      "ssc:chsl-t1-m06-e08",
      "ssc:chsl-t1-m06-e17",
      "ssc:chsl-t1-m06-e18",
      "ssc:chsl-t1-m06-e06",
      "ssc:chsl-t1-m06-e24",
      "ssc:chsl-t1-m06-e02",
      "ssc:chsl-t1-m06-e11",
      "ssc:chsl-t1-m06-e10",
      "ssc:chsl-t1-m06-e14",
      "ssc:chsl-t1-m06-e23",
      "ssc:chsl-t1-m06-r21",
      "ssc:chsl-t1-m06-r14",
      "ssc:chsl-t1-m06-r19",
      "ssc:chsl-t1-m06-r15",
      "ssc:chsl-t1-m06-r09",
      "ssc:chsl-t1-m06-r11",
      "ssc:chsl-t1-m06-r13",
      "ssc:chsl-t1-m06-r17",
      "ssc:chsl-t1-m06-r24",
      "ssc:chsl-t1-m06-r02",
      "ssc:chsl-t1-m06-r06",
      "ssc:chsl-t1-m06-r25",
      "ssc:chsl-t1-m06-r16",
      "ssc:chsl-t1-m06-r04",
      "ssc:chsl-t1-m06-r23",
      "ssc:chsl-t1-m06-r12",
      "ssc:chsl-t1-m06-r07",
      "ssc:chsl-t1-m06-r08",
      "ssc:chsl-t1-m06-r20",
      "ssc:chsl-t1-m06-r22",
      "ssc:chsl-t1-m06-r10",
      "ssc:chsl-t1-m06-r05",
      "ssc:chsl-t1-m06-r18",
      "ssc:chsl-t1-m06-r03",
      "ssc:chsl-t1-m06-r01",
      "ssc:chsl-t1-m06-q11",
      "ssc:chsl-t1-m06-q23",
      "ssc:chsl-t1-m06-q14",
      "ssc:chsl-t1-m06-q18",
      "ssc:chsl-t1-m06-q21",
      "ssc:chsl-t1-m06-q24",
      "ssc:chsl-t1-m06-q08",
      "ssc:chsl-t1-m06-q17",
      "ssc:chsl-t1-m06-q01",
      "ssc:chsl-t1-m06-q13",
      "ssc:chsl-t1-m06-q04",
      "ssc:chsl-t1-m06-q15",
      "ssc:chsl-t1-m06-q22",
      "ssc:chsl-t1-m06-q25",
      "ssc:chsl-t1-m06-q06",
      "ssc:chsl-t1-m06-q05",
      "ssc:chsl-t1-m06-q07",
      "ssc:chsl-t1-m06-q16",
      "ssc:chsl-t1-m06-q20",
      "ssc:chsl-t1-m06-q10",
      "ssc:chsl-t1-m06-q19",
      "ssc:chsl-t1-m06-q12",
      "ssc:chsl-t1-m06-q09",
      "ssc:chsl-t1-m06-q02",
      "ssc:chsl-t1-m06-q03",
      "ssc:chsl-t1-m06-g17",
      "ssc:chsl-t1-m06-g16",
      "ssc:chsl-t1-m06-g21",
      "ssc:chsl-t1-m06-g09",
      "ssc:chsl-t1-m06-g20",
      "ssc:chsl-t1-m06-g22",
      "ssc:chsl-t1-m06-g18",
      "ssc:chsl-t1-m06-g13",
      "ssc:chsl-t1-m06-g10",
      "ssc:chsl-t1-m06-g02",
      "ssc:chsl-t1-m06-g23",
      "ssc:chsl-t1-m06-g11",
      "ssc:chsl-t1-m06-g05",
      "ssc:chsl-t1-m06-g01",
      "ssc:chsl-t1-m06-g19",
      "ssc:chsl-t1-m06-g12",
      "ssc:chsl-t1-m06-g08",
      "ssc:chsl-t1-m06-g03",
      "ssc:chsl-t1-m06-g24",
      "ssc:chsl-t1-m06-g14",
      "ssc:chsl-t1-m06-g04",
      "ssc:chsl-t1-m06-g07",
      "ssc:chsl-t1-m06-g25",
      "ssc:chsl-t1-m06-g15",
      "ssc:chsl-t1-m06-g06"
    ],
    "keys": [
      "BDBACADADDBDDCBBACADCACCB",
      "DACCDBDADADBDACABCABCABBC",
      "ABDBCDBDBCACABCADADCABCDC",
      "AACBADDBCDBCBBDDCACBBADAC"
    ],
    "difficulty": [
      "memeedmdmemmedeemmedememd",
      "dmmmemmmdeedmedmeemdeemee",
      "mdmmddemememddeeemmemmeee",
      "mmdemdmmeedmeemmeedmeedme"
    ]
  }
,
  {
    "index": 20,
    "from": 2210,
    "to": 2310,
    "id": "cgl-2026-tier1-mock-11",
    "profile": "cgl-2026-tier1",
    "subjects": [
      "reasoning",
      "general-awareness",
      "quant",
      "english"
    ],
    "questionIds": [
      "ssc:cgl-t1-m11-r11",
      "ssc:cgl-t1-m11-r16",
      "ssc:cgl-t1-m11-r23",
      "ssc:cgl-t1-m11-r07",
      "ssc:cgl-t1-m11-r05",
      "ssc:cgl-t1-m11-r19",
      "ssc:cgl-t1-m11-r09",
      "ssc:cgl-t1-m11-r18",
      "ssc:cgl-t1-m11-r12",
      "ssc:cgl-t1-m11-r13",
      "ssc:cgl-t1-m11-r25",
      "ssc:cgl-t1-m11-r15",
      "ssc:cgl-t1-m11-r17",
      "ssc:cgl-t1-m11-r08",
      "ssc:cgl-t1-m11-r02",
      "ssc:cgl-t1-m11-r24",
      "ssc:cgl-t1-m11-r06",
      "ssc:cgl-t1-m11-r20",
      "ssc:cgl-t1-m11-r21",
      "ssc:cgl-t1-m11-r10",
      "ssc:cgl-t1-m11-r22",
      "ssc:cgl-t1-m11-r04",
      "ssc:cgl-t1-m11-r01",
      "ssc:cgl-t1-m11-r14",
      "ssc:cgl-t1-m11-r03",
      "ssc:cgl-t1-m11-g02",
      "ssc:cgl-t1-m11-g25",
      "ssc:cgl-t1-m11-g10",
      "ssc:cgl-t1-m11-g12",
      "ssc:cgl-t1-m11-g18",
      "ssc:cgl-t1-m11-g08",
      "ssc:cgl-t1-m11-g19",
      "ssc:cgl-t1-m11-g15",
      "ssc:cgl-t1-m11-g24",
      "ssc:cgl-t1-m11-g23",
      "ssc:cgl-t1-m11-g06",
      "ssc:cgl-t1-m11-g09",
      "ssc:cgl-t1-m11-g05",
      "ssc:cgl-t1-m11-g16",
      "ssc:cgl-t1-m11-g17",
      "ssc:cgl-t1-m11-g13",
      "ssc:cgl-t1-m11-g14",
      "ssc:cgl-t1-m11-g22",
      "ssc:cgl-t1-m11-g04",
      "ssc:cgl-t1-m11-g01",
      "ssc:cgl-t1-m11-g20",
      "ssc:cgl-t1-m11-g11",
      "ssc:cgl-t1-m11-g03",
      "ssc:cgl-t1-m11-g21",
      "ssc:cgl-t1-m11-g07",
      "ssc:cgl-t1-m11-q01",
      "ssc:cgl-t1-m11-q21",
      "ssc:cgl-t1-m11-q03",
      "ssc:cgl-t1-m11-q05",
      "ssc:cgl-t1-m11-q13",
      "ssc:cgl-t1-m11-q12",
      "ssc:cgl-t1-m11-q15",
      "ssc:cgl-t1-m11-q11",
      "ssc:cgl-t1-m11-q08",
      "ssc:cgl-t1-m11-q14",
      "ssc:cgl-t1-m11-q16",
      "ssc:cgl-t1-m11-q20",
      "ssc:cgl-t1-m11-q09",
      "ssc:cgl-t1-m11-q18",
      "ssc:cgl-t1-m11-q25",
      "ssc:cgl-t1-m11-q06",
      "ssc:cgl-t1-m11-q17",
      "ssc:cgl-t1-m11-q23",
      "ssc:cgl-t1-m11-q19",
      "ssc:cgl-t1-m11-q10",
      "ssc:cgl-t1-m11-q24",
      "ssc:cgl-t1-m11-q04",
      "ssc:cgl-t1-m11-q02",
      "ssc:cgl-t1-m11-q22",
      "ssc:cgl-t1-m11-q07",
      "ssc:cgl-t1-m11-e09",
      "ssc:cgl-t1-m11-e02",
      "ssc:cgl-t1-m11-e19",
      "ssc:cgl-t1-m11-e10",
      "ssc:cgl-t1-m11-e11",
      "ssc:cgl-t1-m11-e22",
      "ssc:cgl-t1-m11-e13",
      "ssc:cgl-t1-m11-e15",
      "ssc:cgl-t1-m11-e01",
      "ssc:cgl-t1-m11-e06",
      "ssc:cgl-t1-m11-e03",
      "ssc:cgl-t1-m11-e20",
      "ssc:cgl-t1-m11-e05",
      "ssc:cgl-t1-m11-e08",
      "ssc:cgl-t1-m11-e17",
      "ssc:cgl-t1-m11-e16",
      "ssc:cgl-t1-m11-e21",
      "ssc:cgl-t1-m11-e18",
      "ssc:cgl-t1-m11-e07",
      "ssc:cgl-t1-m11-e12",
      "ssc:cgl-t1-m11-e14",
      "ssc:cgl-t1-m11-e04",
      "ssc:cgl-t1-m11-e23",
      "ssc:cgl-t1-m11-e24",
      "ssc:cgl-t1-m11-e25"
    ],
    "keys": [
      "ACBDADBCBCABBCDABCDDAACAD",
      "DADACCDCCDBABBABDACBBCABD",
      "BDACDCDCCBDAACBCACBDADABB",
      "DACABACADDBBCADBDABCDCBCD"
    ],
    "difficulty": [
      "mmdeememmmdmmeedemdedeeme",
      "edemmemmddeeemmmmdeemmede",
      "edeemmmmemmmemdemdmedeede",
      "dmdmedemedeeeememmmmdmeem"
    ]
  },
  {
    "index": 21,
    "from": 2310,
    "to": 2410,
    "id": "chsl-2026-tier1-mock-07",
    "profile": "chsl-2026-tier1",
    "subjects": [
      "english",
      "reasoning",
      "quant",
      "general-awareness"
    ],
    "questionIds": [
      "ssc:chsl-t1-m07-e03",
      "ssc:chsl-t1-m07-e11",
      "ssc:chsl-t1-m07-e02",
      "ssc:chsl-t1-m07-e07",
      "ssc:chsl-t1-m07-e17",
      "ssc:chsl-t1-m07-e19",
      "ssc:chsl-t1-m07-e06",
      "ssc:chsl-t1-m07-e05",
      "ssc:chsl-t1-m07-e10",
      "ssc:chsl-t1-m07-e14",
      "ssc:chsl-t1-m07-e15",
      "ssc:chsl-t1-m07-e20",
      "ssc:chsl-t1-m07-e08",
      "ssc:chsl-t1-m07-e18",
      "ssc:chsl-t1-m07-e16",
      "ssc:chsl-t1-m07-e13",
      "ssc:chsl-t1-m07-e04",
      "ssc:chsl-t1-m07-e01",
      "ssc:chsl-t1-m07-e12",
      "ssc:chsl-t1-m07-e09",
      "ssc:chsl-t1-m07-e21",
      "ssc:chsl-t1-m07-e22",
      "ssc:chsl-t1-m07-e23",
      "ssc:chsl-t1-m07-e24",
      "ssc:chsl-t1-m07-e25",
      "ssc:chsl-t1-m07-r05",
      "ssc:chsl-t1-m07-r03",
      "ssc:chsl-t1-m07-r04",
      "ssc:chsl-t1-m07-r23",
      "ssc:chsl-t1-m07-r11",
      "ssc:chsl-t1-m07-r09",
      "ssc:chsl-t1-m07-r01",
      "ssc:chsl-t1-m07-r21",
      "ssc:chsl-t1-m07-r12",
      "ssc:chsl-t1-m07-r13",
      "ssc:chsl-t1-m07-r07",
      "ssc:chsl-t1-m07-r16",
      "ssc:chsl-t1-m07-r22",
      "ssc:chsl-t1-m07-r10",
      "ssc:chsl-t1-m07-r20",
      "ssc:chsl-t1-m07-r24",
      "ssc:chsl-t1-m07-r17",
      "ssc:chsl-t1-m07-r08",
      "ssc:chsl-t1-m07-r15",
      "ssc:chsl-t1-m07-r06",
      "ssc:chsl-t1-m07-r25",
      "ssc:chsl-t1-m07-r02",
      "ssc:chsl-t1-m07-r18",
      "ssc:chsl-t1-m07-r14",
      "ssc:chsl-t1-m07-r19",
      "ssc:chsl-t1-m07-q07",
      "ssc:chsl-t1-m07-q03",
      "ssc:chsl-t1-m07-q08",
      "ssc:chsl-t1-m07-q17",
      "ssc:chsl-t1-m07-q13",
      "ssc:chsl-t1-m07-q11",
      "ssc:chsl-t1-m07-q05",
      "ssc:chsl-t1-m07-q24",
      "ssc:chsl-t1-m07-q15",
      "ssc:chsl-t1-m07-q16",
      "ssc:chsl-t1-m07-q20",
      "ssc:chsl-t1-m07-q10",
      "ssc:chsl-t1-m07-q21",
      "ssc:chsl-t1-m07-q14",
      "ssc:chsl-t1-m07-q09",
      "ssc:chsl-t1-m07-q06",
      "ssc:chsl-t1-m07-q23",
      "ssc:chsl-t1-m07-q04",
      "ssc:chsl-t1-m07-q02",
      "ssc:chsl-t1-m07-q18",
      "ssc:chsl-t1-m07-q01",
      "ssc:chsl-t1-m07-q12",
      "ssc:chsl-t1-m07-q25",
      "ssc:chsl-t1-m07-q22",
      "ssc:chsl-t1-m07-q19",
      "ssc:chsl-t1-m07-g21",
      "ssc:chsl-t1-m07-g13",
      "ssc:chsl-t1-m07-g09",
      "ssc:chsl-t1-m07-g05",
      "ssc:chsl-t1-m07-g23",
      "ssc:chsl-t1-m07-g08",
      "ssc:chsl-t1-m07-g15",
      "ssc:chsl-t1-m07-g12",
      "ssc:chsl-t1-m07-g25",
      "ssc:chsl-t1-m07-g17",
      "ssc:chsl-t1-m07-g11",
      "ssc:chsl-t1-m07-g20",
      "ssc:chsl-t1-m07-g07",
      "ssc:chsl-t1-m07-g06",
      "ssc:chsl-t1-m07-g04",
      "ssc:chsl-t1-m07-g22",
      "ssc:chsl-t1-m07-g16",
      "ssc:chsl-t1-m07-g24",
      "ssc:chsl-t1-m07-g03",
      "ssc:chsl-t1-m07-g18",
      "ssc:chsl-t1-m07-g01",
      "ssc:chsl-t1-m07-g10",
      "ssc:chsl-t1-m07-g14",
      "ssc:chsl-t1-m07-g02",
      "ssc:chsl-t1-m07-g19"
    ],
    "keys": [
      "DCDCDBADBBCCBAADCBACAABDD",
      "BDBADBAADBABCCAADACDCCBCD",
      "BCACBCAACADDCADBDBDACDBCB",
      "BBCBCAADCBADBCDADBDCDBCAA"
    ],
    "difficulty": [
      "emmmdddeememeemdmeemeemmd",
      "eeedmeedmmemdemdmemedemmm",
      "eeemmmedmmmedmeedeememddm",
      "mmdemeedmdmdeeemmdmmemeee"
    ]
  }
,
{
  "index": 22,
  "from": 2410,
  "to": 2510,
  "id": "cgl-2026-tier1-mock-12",
  "profile": "cgl-2026-tier1",
  "subjects": [
    "reasoning",
    "general-awareness",
    "quant",
    "english"
  ],
  "questionIds": [
    "ssc:cgl-t1-m12-r08",
    "ssc:cgl-t1-m12-r23",
    "ssc:cgl-t1-m12-r14",
    "ssc:cgl-t1-m12-r12",
    "ssc:cgl-t1-m12-r11",
    "ssc:cgl-t1-m12-r22",
    "ssc:cgl-t1-m12-r02",
    "ssc:cgl-t1-m12-r10",
    "ssc:cgl-t1-m12-r05",
    "ssc:cgl-t1-m12-r18",
    "ssc:cgl-t1-m12-r19",
    "ssc:cgl-t1-m12-r03",
    "ssc:cgl-t1-m12-r06",
    "ssc:cgl-t1-m12-r01",
    "ssc:cgl-t1-m12-r16",
    "ssc:cgl-t1-m12-r20",
    "ssc:cgl-t1-m12-r09",
    "ssc:cgl-t1-m12-r24",
    "ssc:cgl-t1-m12-r13",
    "ssc:cgl-t1-m12-r15",
    "ssc:cgl-t1-m12-r17",
    "ssc:cgl-t1-m12-r25",
    "ssc:cgl-t1-m12-r04",
    "ssc:cgl-t1-m12-r07",
    "ssc:cgl-t1-m12-r21",
    "ssc:cgl-t1-m12-g11",
    "ssc:cgl-t1-m12-g18",
    "ssc:cgl-t1-m12-g04",
    "ssc:cgl-t1-m12-g19",
    "ssc:cgl-t1-m12-g08",
    "ssc:cgl-t1-m12-g10",
    "ssc:cgl-t1-m12-g23",
    "ssc:cgl-t1-m12-g12",
    "ssc:cgl-t1-m12-g06",
    "ssc:cgl-t1-m12-g03",
    "ssc:cgl-t1-m12-g02",
    "ssc:cgl-t1-m12-g13",
    "ssc:cgl-t1-m12-g16",
    "ssc:cgl-t1-m12-g09",
    "ssc:cgl-t1-m12-g01",
    "ssc:cgl-t1-m12-g21",
    "ssc:cgl-t1-m12-g17",
    "ssc:cgl-t1-m12-g20",
    "ssc:cgl-t1-m12-g25",
    "ssc:cgl-t1-m12-g24",
    "ssc:cgl-t1-m12-g22",
    "ssc:cgl-t1-m12-g07",
    "ssc:cgl-t1-m12-g05",
    "ssc:cgl-t1-m12-g15",
    "ssc:cgl-t1-m12-g14",
    "ssc:cgl-t1-m12-q02",
    "ssc:cgl-t1-m12-q04",
    "ssc:cgl-t1-m12-q06",
    "ssc:cgl-t1-m12-q12",
    "ssc:cgl-t1-m12-q09",
    "ssc:cgl-t1-m12-q25",
    "ssc:cgl-t1-m12-q03",
    "ssc:cgl-t1-m12-q17",
    "ssc:cgl-t1-m12-q08",
    "ssc:cgl-t1-m12-q14",
    "ssc:cgl-t1-m12-q21",
    "ssc:cgl-t1-m12-q22",
    "ssc:cgl-t1-m12-q20",
    "ssc:cgl-t1-m12-q16",
    "ssc:cgl-t1-m12-q18",
    "ssc:cgl-t1-m12-q07",
    "ssc:cgl-t1-m12-q10",
    "ssc:cgl-t1-m12-q24",
    "ssc:cgl-t1-m12-q01",
    "ssc:cgl-t1-m12-q11",
    "ssc:cgl-t1-m12-q05",
    "ssc:cgl-t1-m12-q13",
    "ssc:cgl-t1-m12-q19",
    "ssc:cgl-t1-m12-q15",
    "ssc:cgl-t1-m12-q23",
    "ssc:cgl-t1-m12-e15",
    "ssc:cgl-t1-m12-e11",
    "ssc:cgl-t1-m12-e05",
    "ssc:cgl-t1-m12-e07",
    "ssc:cgl-t1-m12-e17",
    "ssc:cgl-t1-m12-e09",
    "ssc:cgl-t1-m12-e08",
    "ssc:cgl-t1-m12-e18",
    "ssc:cgl-t1-m12-e20",
    "ssc:cgl-t1-m12-e19",
    "ssc:cgl-t1-m12-e21",
    "ssc:cgl-t1-m12-e10",
    "ssc:cgl-t1-m12-e03",
    "ssc:cgl-t1-m12-e06",
    "ssc:cgl-t1-m12-e01",
    "ssc:cgl-t1-m12-e02",
    "ssc:cgl-t1-m12-e04",
    "ssc:cgl-t1-m12-e16",
    "ssc:cgl-t1-m12-e12",
    "ssc:cgl-t1-m12-e14",
    "ssc:cgl-t1-m12-e13",
    "ssc:cgl-t1-m12-e22",
    "ssc:cgl-t1-m12-e23",
    "ssc:cgl-t1-m12-e24",
    "ssc:cgl-t1-m12-e25"
  ],
  "keys": [
    "CBBDACABACDCDBDBAABDCADAC",
    "BCCBCDCABDAACABBDACADDBDB",
    "ACCDADDCDBABDCDBABBCACABC",
    "BBDADDCCABDABBADCACDCBDCA"
  ],
  "difficulty": [
    "edmmmdeeemmeeemmedmmmdeed",
    "meemeddmmeeemmedddmemeemm",
    "eeemedememddmmmeedememmmd",
    "meeememddmmmedemmemdedeem"
  ]
},
{
  "index": 23,
  "from": 2510,
  "to": 2610,
  "id": "chsl-2026-tier1-mock-08",
  "profile": "chsl-2026-tier1",
  "subjects": [
    "english",
    "reasoning",
    "quant",
    "general-awareness"
  ],
  "questionIds": [
    "ssc:chsl-t1-m08-e18",
    "ssc:chsl-t1-m08-e07",
    "ssc:chsl-t1-m08-e04",
    "ssc:chsl-t1-m08-e02",
    "ssc:chsl-t1-m08-e13",
    "ssc:chsl-t1-m08-e17",
    "ssc:chsl-t1-m08-e10",
    "ssc:chsl-t1-m08-e11",
    "ssc:chsl-t1-m08-e12",
    "ssc:chsl-t1-m08-e01",
    "ssc:chsl-t1-m08-e09",
    "ssc:chsl-t1-m08-e05",
    "ssc:chsl-t1-m08-e15",
    "ssc:chsl-t1-m08-e08",
    "ssc:chsl-t1-m08-e20",
    "ssc:chsl-t1-m08-e19",
    "ssc:chsl-t1-m08-e06",
    "ssc:chsl-t1-m08-e16",
    "ssc:chsl-t1-m08-e14",
    "ssc:chsl-t1-m08-e03",
    "ssc:chsl-t1-m08-e21",
    "ssc:chsl-t1-m08-e22",
    "ssc:chsl-t1-m08-e23",
    "ssc:chsl-t1-m08-e24",
    "ssc:chsl-t1-m08-e25",
    "ssc:chsl-t1-m08-r12",
    "ssc:chsl-t1-m08-r13",
    "ssc:chsl-t1-m08-r06",
    "ssc:chsl-t1-m08-r18",
    "ssc:chsl-t1-m08-r22",
    "ssc:chsl-t1-m08-r16",
    "ssc:chsl-t1-m08-r21",
    "ssc:chsl-t1-m08-r08",
    "ssc:chsl-t1-m08-r23",
    "ssc:chsl-t1-m08-r25",
    "ssc:chsl-t1-m08-r14",
    "ssc:chsl-t1-m08-r09",
    "ssc:chsl-t1-m08-r07",
    "ssc:chsl-t1-m08-r20",
    "ssc:chsl-t1-m08-r17",
    "ssc:chsl-t1-m08-r24",
    "ssc:chsl-t1-m08-r03",
    "ssc:chsl-t1-m08-r05",
    "ssc:chsl-t1-m08-r11",
    "ssc:chsl-t1-m08-r04",
    "ssc:chsl-t1-m08-r02",
    "ssc:chsl-t1-m08-r19",
    "ssc:chsl-t1-m08-r01",
    "ssc:chsl-t1-m08-r15",
    "ssc:chsl-t1-m08-r10",
    "ssc:chsl-t1-m08-q18",
    "ssc:chsl-t1-m08-q09",
    "ssc:chsl-t1-m08-q16",
    "ssc:chsl-t1-m08-q25",
    "ssc:chsl-t1-m08-q17",
    "ssc:chsl-t1-m08-q11",
    "ssc:chsl-t1-m08-q22",
    "ssc:chsl-t1-m08-q07",
    "ssc:chsl-t1-m08-q21",
    "ssc:chsl-t1-m08-q08",
    "ssc:chsl-t1-m08-q14",
    "ssc:chsl-t1-m08-q10",
    "ssc:chsl-t1-m08-q23",
    "ssc:chsl-t1-m08-q03",
    "ssc:chsl-t1-m08-q12",
    "ssc:chsl-t1-m08-q02",
    "ssc:chsl-t1-m08-q19",
    "ssc:chsl-t1-m08-q13",
    "ssc:chsl-t1-m08-q20",
    "ssc:chsl-t1-m08-q06",
    "ssc:chsl-t1-m08-q04",
    "ssc:chsl-t1-m08-q24",
    "ssc:chsl-t1-m08-q05",
    "ssc:chsl-t1-m08-q01",
    "ssc:chsl-t1-m08-q15",
    "ssc:chsl-t1-m08-g11",
    "ssc:chsl-t1-m08-g04",
    "ssc:chsl-t1-m08-g12",
    "ssc:chsl-t1-m08-g01",
    "ssc:chsl-t1-m08-g07",
    "ssc:chsl-t1-m08-g03",
    "ssc:chsl-t1-m08-g24",
    "ssc:chsl-t1-m08-g17",
    "ssc:chsl-t1-m08-g10",
    "ssc:chsl-t1-m08-g02",
    "ssc:chsl-t1-m08-g05",
    "ssc:chsl-t1-m08-g23",
    "ssc:chsl-t1-m08-g08",
    "ssc:chsl-t1-m08-g15",
    "ssc:chsl-t1-m08-g06",
    "ssc:chsl-t1-m08-g19",
    "ssc:chsl-t1-m08-g13",
    "ssc:chsl-t1-m08-g22",
    "ssc:chsl-t1-m08-g14",
    "ssc:chsl-t1-m08-g20",
    "ssc:chsl-t1-m08-g16",
    "ssc:chsl-t1-m08-g21",
    "ssc:chsl-t1-m08-g25",
    "ssc:chsl-t1-m08-g18",
    "ssc:chsl-t1-m08-g09"
  ],
  "keys": [
    "ABCDDBDBABCDCCDCABAACDABD",
    "DACCADCDBCBADDBDABACBABAC",
    "ADDBABBCDDCCBACDBADCCAACB",
    "DBACADBBCABDCADCBCCADBADB"
  ],
  "difficulty": [
    "deeemdmmmememeddemmeeemmd",
    "mmemdmdeddmeemmdeemeememe",
    "memdmmdedemedememmmeedeem",
    "memeeedmeeedememmdmmmddme"
  ]
}
]){
 const mock=reviewed.mocks[spec.index],rows=reviewed.questions.slice(spec.from,spec.to),byId=new Map(rows.map(q=>[q.id,q]));
 assert.equal(mock.id,spec.id);assert.equal(mock.version,1);assert.equal(mock.profileId,spec.profile);assert.equal(mock.questions,100);assert.equal(mock.minutes,60);assert.equal(mock.correctMarks,2);assert.equal(mock.penalty,.5);
 assert.deepEqual(mock.questionIds,spec.questionIds);assert.deepEqual(new Set(rows.map(q=>q.id)),new Set(spec.questionIds));
 assert.deepEqual([0,1,2,3].map(k=>rows.filter(q=>q.answer===k).length),[25,25,25,25]);
 assert.ok(rows.every(q=>q.reviewed===true&&q.purpose==='mock'&&q.mockId===mock.id&&q.source.kind==='original'&&q.optionRationales.length===4&&q.rationale===q.optionRationales.map((r,i)=>'ABCD'[i]+'. '+(i===q.answer?'Correct.':'Incorrect.')+' '+r).join('\n\n')));
 for(let i=0;i<4;i++){
 const section=mock.questionIds.slice(i*25,i*25+25).map(id=>byId.get(id));assert.ok(section.every(Boolean));
 assert.equal(section.map(q=>'ABCD'[q.answer]).join(''),spec.keys[i]);assert.equal(section.map(q=>q.difficulty[0]).join(''),spec.difficulty[i]);
 assert.deepEqual(['easy','medium','difficult'].map(d=>section.filter(q=>q.difficulty===d).length),[10,10,5]);}
 assert.equal(S.practiceQuestions(reviewed).some(q=>byId.has(q.id)),false);
 for(const mode of ['strict','flexible']){const t=1000,a=S.makeAttempt(reviewed,mock.id,t,mode);assert.deepEqual(a.questionOrder.map(q=>q.id),spec.questionIds);assert.deepEqual(a.profileSnapshot.subjects,spec.subjects);S.choose(a,0,a.questionOrder[0].answer,t+1);S.choose(a,1,(a.questionOrder[1].answer+1)%4,t+2);const r=S.finish(a,t+3);assert.deepEqual([r.score,r.right,r.wrong,r.blank],[1.5,1,1,98]);}
}
for(const q of reviewed.questions){assert.equal(q.optionRationales.length,4);assert.equal(q.optionRationales.every(x=>typeof x==='string'&&x.trim().length>0),true);assert.equal(q.rationale.includes(String.fromCharCode(65+q.answer)+'. Correct.'),true)}
for(const p of S.profiles){
 const chapters=p.subjects.map(id=>({id,name:id,subject:id,topics:[{id:'fixture',name:'Test fixture'}]}));
 let pos=0;const questions=p.counts.flatMap((n,i)=>Array.from({length:n},(_,k)=>{const j=pos++,optionRationales=['synthetic correct','synthetic wrong B','synthetic wrong C','synthetic wrong D'];return {id:'ssc:q-'+j,chapterId:p.subjects[i],topicId:'fixture',text:'Synthetic fixture only '+j,objective:'Synthetic objective '+j,difficulty:k<Math.round(n*.4)?'easy':k<2*Math.round(n*.4)?'medium':'difficult',options:['a','b','c','d'],answer:0,rationale:optionRationales.map((r,l)=>'ABCD'[l]+'. '+(l===0?'Correct.':'Incorrect.')+' '+r).join('\n\n'),optionRationales,reviewed:true,source:{kind:'original',reference:'synthetic fixture'},examProfiles:[p.id],purpose:'mock',mockId:'fixture'}}));
 const mock={id:'fixture',title:'Fixture',profileId:p.id,version:1,questionIds:questions.map(q=>q.id),seriesId:p.id,seriesTitle:'Fixture series',stage:'Fixture stage',questions:p.questions,minutes:p.minutes,correctMarks:p.mark,penalty:p.penalty,...(p.timedWindows?{timedWindows:p.timedWindows,subjectPenalties:p.subjectPenalties}:{}),seriesHref:'./exams.html?exam=ssc&mocks=1&series='+p.id};
 const d={...empty,chapters,questions,mocks:[mock],questionCount:questions.length,practiceQuestionCount:0,mockQuestionCount:questions.length};S.validate(d);
 const a=S.makeAttempt(d,mock.id,1000);S.choose(a,0,0,1001);S.choose(a,1,1,1002);
 const firstWindow=S.windows(p)[0],boundary=S.windowCount(p,firstWindow),transition=1000+firstWindow.minutes*60000;
 assert.throws(()=>S.choose(a,boundary,0,1002),/closed/);
 assert.equal(S.canUse(a,0,transition),false);assert.equal(S.canUse(a,boundary,transition),true);
 if(p.timedWindows){
  assert.equal(boundary,40);assert.equal(S.canUse(a,20,transition-1),false); // elapsed clock cannot roll backward after transition
  const strict=S.makeAttempt(d,mock.id,1000);assert.equal(S.canUse(strict,20,1000),true);assert.equal(S.canUse(strict,39,1000+45*60000-1),true);
  S.choose(strict,0,0,1001);S.choose(strict,1,1,1002);S.choose(strict,20,0,1003);S.choose(strict,21,1,1004);
  assert.equal(S.canUse(strict,39,transition),false);assert.equal(S.canUse(strict,40,transition),true);assert.equal(S.canUse(strict,89,transition),true);
  S.choose(strict,40,0,transition);S.choose(strict,41,1,transition+1);S.choose(strict,65,0,transition+2);S.choose(strict,66,1,transition+3);
  const sr=S.finish(strict,transition+4);assert.equal(sr.score,4);assert.deepEqual(sr.sections.map(r=>r.score),[3,3,2,2]);assert.equal(sr.qualifying.reduce((n,r)=>n+r.score,0),6);assert.equal(sr.blank,82);
  const flex=S.makeAttempt(d,mock.id,1000,'flexible');S.choose(flex,0,0,1001);S.choose(flex,1,1,1001);S.choose(flex,40,0,1001);S.choose(flex,41,1,1001);S.pause(flex,2000);assert.equal(S.attemptWindow(flex,100000).elapsedMs,1000);S.resume(flex,100000);assert.equal(S.finish(flex,100001).score,5);
  const invalid=structuredClone(d);invalid.mocks[0].penalty=1;assert.throws(()=>S.validate(invalid),/pattern/);
  invalid.mocks[0].penalty=null;invalid.mocks[0].timedWindows[0].subjects.reverse();assert.throws(()=>S.validate(invalid),/pattern/);
  const corrupt=structuredClone(strict);corrupt.profileSnapshot.subjectPenalties[0]=1;assert.throws(()=>S.attemptWindow(corrupt),/grouped/);
  for(const mutate of [
   p=>p.timedWindows[0].minutes=44,
   p=>p.timedWindows[1].subjects[0]='quant',
   p=>p.timedWindows.reverse(),
   p=>p.timedWindows[0].extra='unsupported',
   p=>p.subjectPenalties.pop(),
   p=>p.penalty=1,
   p=>p.mins=[20,25,22,23]
  ]){const c=structuredClone(strict);mutate(c.profileSnapshot);assert.throws(()=>S.attemptWindow(c),/grouped/);}
  const absent=structuredClone(strict);delete absent.profileSnapshot;assert.throws(()=>S.attemptWindow(absent),/grouped/);
  const blank=S.makeAttempt(d,mock.id,1000);assert.equal(S.canUse(blank,89,1000+90*60000-1),true);
  const expired=S.attemptWindow(blank,1000+90*60000);assert.deepEqual(expired,{section:2,first:90,last:90,remainingMs:0,expired:true,paused:false,elapsedMs:5400000,sectionRemainingMs:0});assert.equal(S.canUse(blank,89,1000+90*60000),false);
  const blankResult=S.finish(blank,1000+90*60000);assert.deepEqual([blankResult.score,blankResult.right,blankResult.wrong,blankResult.blank],[0,0,0,90]);assert.equal(blankResult.qualifying.reduce((n,r)=>n+r.blank,0),40);
  assert.equal(S.finish(a,transition).score,0);
 }else assert.equal(S.finish(a).score,p.mark-p.penalty);questions[0].options[0]='changed';assert.equal(a.questionOrder[0].options[0],'a');
 let value='';const storage={getItem:k=>{assert.equal(k,S.storageKey);return value},setItem:(k,v)=>{assert.equal(k,S.storageKey);value=v}};S.save(storage,a);assert.equal(S.load(storage)[0].mockId,mock.id);
 const bad=structuredClone(d);bad.questions[1].text=bad.questions[0].text;assert.throws(()=>S.validate(bad),/duplicate/);bad.questions[1].text='Unique';bad.questions[1].reviewed=false;assert.throws(()=>S.validate(bad),/Unreviewed/);
}
const q={id:'ssc:actual-fixture',chapterId:'a',topicId:'b',reviewed:true,answer:0};let kv=new Map,storage={getItem:k=>kv.get(k)||null,setItem:(k,v)=>kv.set(k,v)};const date=new Date(2026,11,28,12);S.recordPractice(storage,q,1,date);S.recordPractice(storage,q,0,date);assert.equal(S.practiceSummary(storage,{questions:[q]},date).unique,1);assert.equal(S.practiceSummary(storage,{questions:[q]},date).daily.correct,1);assert.equal(kv.get('sarkaripe-exam:ssc:study-day-v1:2026-12-28'),'1');assert.equal([...kv.keys()].every(k=>k.startsWith('sarkaripe-exam:ssc:')),true);
console.log('SSC first real catalog, six official profiles, unique reviewed questions, difficulty/section gates, scoring, snapshot and namespace passed');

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
 prior.questions=prior.questions.slice(0,580);prior.questionCount=580;prior.practiceQuestionCount=180;prior.mockQuestionCount=400;prior.mocks=prior.mocks.slice(0,4);S.validate(prior);
 const prev=prior.questions.find(q=>q.id===gaNewIds[0]);S.recordPractice(storage,prev,prev.answer,day);
 const saved=prior.mocks.map((m,i)=>{const a=S.makeAttempt(prior,m.id,start+i*1000,'strict');S.choose(a,0,a.questionOrder[0].answer,start+i*1000+1);S.finish(a,start+i*1000+2);S.save(storage,a);return a});
 const history=storage.getItem(S.storageKey),summary=S.activitySummary(storage,prior,day);
 assert.deepEqual(S.activitySummary(storage,reviewed,day),summary);assert.equal(storage.getItem(S.storageKey),history);
 for(const q of [p620Rows[0],p620Rows[20]])S.recordPractice(storage,q,q.answer,day);
 assert.equal(storage.getItem(S.storageKey),history);assert.deepEqual(S.load(storage).map(x=>x.id).sort(),saved.map(x=>x.id).sort());
 assert.equal(S.activitySummary(storage,reviewed,day).daily.solved,7);
}
{
 // Exact prior620 data and all four completed mock histories survive adding M05.
 const prior=structuredClone(reviewed),storage=store(),day=new Date(2026,11,28,12),start=+day;
 prior.questions=prior.questions.slice(0,620);prior.questionCount=620;prior.practiceQuestionCount=220;prior.mockQuestionCount=400;prior.mocks=prior.mocks.slice(0,4);S.validate(prior);
 for(const id of [p620EnglishIds[0],p620GAIds[0]]){const q=prior.questions.find(x=>x.id===id);S.recordPractice(storage,q,q.answer,day)}
 const saved=prior.mocks.map((m,i)=>{const a=S.makeAttempt(prior,m.id,start+i*1000,'strict');S.choose(a,0,a.questionOrder[0].answer,start+i*1000+1);S.finish(a,start+i*1000+2);S.save(storage,a);return a});
 const oldBytes=storage.getItem(S.storageKey),oldSummary=S.activitySummary(storage,prior,day);
 assert.deepEqual(S.activitySummary(storage,reviewed,day),oldSummary);assert.equal(storage.getItem(S.storageKey),oldBytes);
 for(const [mode,indices,t] of [['strict',[0,1],start+4000],['flexible',[98,99],start+5000]]){
  const a=S.makeAttempt(reviewed,mock05.id,t,mode);assert.deepEqual(a.questionOrder.map(q=>q.id),mock05Ids);
  assert.equal(S.canUse(a,98,t),mode==='flexible');
  S.choose(a,indices[0],a.questionOrder[indices[0]].answer,t+1);S.choose(a,indices[1],(a.questionOrder[indices[1]].answer+1)%4,t+2);
  const r=S.finish(a,t+3);assert.deepEqual([r.score,r.right,r.wrong,r.blank],[1.5,1,1,98]);S.save(storage,a);
  assert.deepEqual(S.load(storage).find(x=>x.id===a.id).result,r);
 }
 assert.equal(S.load(storage).length,6);for(const a of saved)assert.deepEqual(S.load(storage).find(x=>x.id===a.id),a);
 const summary=S.activitySummary(storage,reviewed,day);assert.equal(summary.daily.solved,10);assert.equal(summary.daily.graded,10);
}
{
 // Add CGL M06, distinct CHSL M01 and GA20 practice without rewriting prior six historical records.
 const prior=structuredClone(reviewed),storage=store(),day=new Date(2026,11,28,12),start=+day;
 prior.questions=prior.questions.slice(0,820);prior.questionCount=820;prior.practiceQuestionCount=220;prior.mockQuestionCount=600;prior.mocks=prior.mocks.slice(0,6);S.validate(prior);
 const saved=prior.mocks.map((m,i)=>{const a=S.makeAttempt(prior,m.id,start+i*1000,'strict');S.choose(a,0,a.questionOrder[0].answer,start+i*1000+1);S.finish(a,start+i*1000+2);S.save(storage,a);return a});
 const oldBytes=storage.getItem(S.storageKey),oldSummary=S.activitySummary(storage,prior,day);
 assert.deepEqual(S.activitySummary(storage,reviewed,day),oldSummary);assert.equal(storage.getItem(S.storageKey),oldBytes);
 for(const [mock,ids] of [[mock06,mock06Ids],[chsl01,chsl01Ids]])for(const [mode,indices] of [['strict',[0,1]],['flexible',[98,99]]]){
  const t=start+10000+1000*S.load(storage).length;const a=S.makeAttempt(reviewed,mock.id,t,mode);assert.deepEqual(a.questionOrder.map(q=>q.id),ids);assert.equal(S.canUse(a,98,t),mode==='flexible');
  S.choose(a,indices[0],a.questionOrder[indices[0]].answer,t+1);S.choose(a,indices[1],(a.questionOrder[indices[1]].answer+1)%4,t+2);const r=S.finish(a,t+3);assert.deepEqual([r.score,r.right,r.wrong,r.blank],[1.5,1,1,98]);S.save(storage,a);assert.deepEqual(S.load(storage).find(x=>x.id===a.id).result,r);
 }
 assert.equal(S.load(storage).length,10);for(const a of saved)assert.deepEqual(S.load(storage).find(x=>x.id===a.id),a);
 const practice=gaEconGeoRows[0];S.recordPractice(storage,practice,practice.answer,day);assert.equal(S.activitySummary(storage,reviewed,day).daily.solved,14);
}
{
 // All seven earlier mock attempts and identical practice records survive this +200 release.
 const prior=structuredClone(reviewed),storage=store(),day=new Date(2026,11,28,12),start=+day;
 prior.questions=prior.questions.slice(0,940);prior.questionCount=940;prior.practiceQuestionCount=240;prior.mockQuestionCount=700;prior.mocks=prior.mocks.slice(0,7);S.validate(prior);
 const priorPractice=prior.questions.find(q=>q.id===gaEconGeoIds[0]);S.recordPractice(storage,priorPractice,priorPractice.answer,day);
 const saved=prior.mocks.map((m,i)=>{const a=S.makeAttempt(prior,m.id,start+i*1000,'strict');S.choose(a,0,a.questionOrder[0].answer,start+i*1000+1);S.finish(a,start+i*1000+2);S.save(storage,a);return a});
 const oldBytes=storage.getItem(S.storageKey),practiceBytes=storage.getItem(S.practiceKey),oldSummary=S.activitySummary(storage,prior,day);
 assert.deepEqual(S.activitySummary(storage,reviewed,day),oldSummary);assert.equal(storage.getItem(S.storageKey),oldBytes);
 for(const [mock,ids] of [[mock07,mock07Ids],[chsl02,chsl02Ids]])for(const [mode,indices] of [['strict',[0,1]],['flexible',[98,99]]]){
  const t=start+10000+1000*S.load(storage).length;const a=S.makeAttempt(reviewed,mock.id,t,mode);assert.deepEqual(a.questionOrder.map(q=>q.id),ids);assert.equal(a.profileId,mock.profileId);assert.equal(S.canUse(a,98,t),mode==='flexible');
  S.choose(a,indices[0],a.questionOrder[indices[0]].answer,t+1);S.choose(a,indices[1],(a.questionOrder[indices[1]].answer+1)%4,t+2);const r=S.finish(a,t+3);assert.deepEqual([r.score,r.right,r.wrong,r.blank],[1.5,1,1,98]);S.save(storage,a);assert.deepEqual(S.load(storage).find(x=>x.id===a.id).result,r);
 }
 assert.equal(S.load(storage).length,11);for(const a of saved)assert.deepEqual(S.load(storage).find(x=>x.id===a.id),a);assert.equal(storage.getItem(S.practiceKey),practiceBytes);
 assert.equal(S.activitySummary(storage,reviewed,day).daily.solved,16);
}
// No attempt or synthetic fixture is added to the real catalog.
assert.equal(require('./ssc-catalog.json').questionCount,2610);assert.equal(require('./ssc-catalog.json').mocks.length,24);assert.equal(require('./ssc-catalog.json').mocks[0].id,'cgl-2026-tier1-mock-01');assert.equal(require('./ssc-catalog.json').questions.some(q=>q.id.startsWith('ssc:synthetic-')),false);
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

{
 const Catalog=require('./test-series-catalog.js'),p=S.profiles.find(p=>p.id==='mts-2025-cbe'),m={id:'fixture-1',seriesId:p.id,title:'Fixture',seriesTitle:'MTS fixture',stage:'CBE',questions:p.questions,minutes:p.minutes,correctMarks:p.mark,penalty:null,timedWindows:p.timedWindows,subjectPenalties:p.subjectPenalties,seriesHref:'./exams.html?exam=ssc&mocks=1&series='+p.id};
 const model=mocks=>Catalog.model([{f:{id:'ssc',name:'SSC'},loaded:true,catalog:{mocks}}]);
 assert.equal(model([m])[0].groupedMarking,'Session I: no penalty · Session II: −1 wrong');
 assert.equal(model([m,{...m,id:'fixture-2'}])[0].groupedMarking,'Session I: no penalty · Session II: −1 wrong');
 assert.equal(model([m,{...m,id:'fixture-2',subjectPenalties:[0,0,2,2]}])[0].groupedMarking,undefined);
 assert.equal(model([{...m,id:'fixture-2',subjectPenalties:[0,0,2,2]},m])[0].groupedMarking,undefined);
 assert.equal(model([m,{...m,id:'fixture-2',timedWindows:undefined,subjectPenalties:undefined,penalty:.5}])[0].groupedMarking,undefined);
 assert.equal(model([m,{...m,id:'fixture-2',timedWindows:undefined,subjectPenalties:undefined,penalty:.5}])[0].penalty,null);
 assert.equal(model([{...m,subjectPenalties:[0,0,-1,-1]}])[0].groupedMarking,undefined);
}
