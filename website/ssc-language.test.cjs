// Synthetic fixtures only; no generated test content is published.
const test=require('node:test'),assert=require('node:assert/strict'),S=require('./ssc-catalog.js'),Backup=require('./study-backup.js');
function fixture(profileId='cgl-2026-tier1'){
 const p=S.profiles.find(x=>x.id===profileId),id='language-fixture',chapters=[],questions=[],questionIds=[];
 p.subjects.forEach((subject,i)=>{
  const chapterId='fixture-'+subject;chapters.push({id:chapterId,name:subject,subject,topics:[{id:'fixture',name:'Fixture'}]});
  for(let n=0;n<p.counts[i];n++){
   const qid='ssc:fixture-'+i+'-'+n,answer=n%4,optionRationales=['choice A','choice B','choice C','choice D'],q={id:qid,chapterId,topicId:'fixture',difficulty:n<Math.round(p.counts[i]*.4)?'easy':n<2*Math.round(p.counts[i]*.4)?'medium':'difficult',text:'Synthetic stem '+qid,options:['A','B','C','D'],answer,rationale:optionRationales.map((r,j)=>'ABCD'[j]+'. '+(j===answer?'Correct.':'Incorrect.')+' '+r).join('\n\n'),optionRationales,reviewed:true,source:{kind:'original',reference:'Synthetic unit fixture only'},objective:'Synthetic '+qid,examProfiles:[p.id],purpose:'mock',mockId:id};
   if(subject!=='english')q.localization={hi:{text:'प्रश्न '+qid,options:['एक','दो','तीन','चार'],answer,rationale:['एक की व्याख्या','दो की व्याख्या','तीन की व्याख्या','चार की व्याख्या'].map((r,j)=>'ABCD'[j]+'. '+(j===answer?'सही.':'गलत.')+' '+r).join('\n\n'),optionRationales:['एक की व्याख्या','दो की व्याख्या','तीन की व्याख्या','चार की व्याख्या'],reviewed:true,sourceSignature:S.localizationSignature(q)}};
   questions.push(q);questionIds.push(qid);
  }
 });
 return {schema:1,exam:'ssc',chapters,questions,questionCount:questions.length,practiceQuestionCount:0,mockQuestionCount:questions.length,mocks:[{id,version:1,title:'Fixture',profileId:p.id,seriesId:p.id,seriesTitle:'Fixture',stage:'Fixture',questions:p.questions,minutes:p.minutes,correctMarks:p.mark,penalty:p.penalty,seriesHref:'./exams.html?exam=ssc&mocks=1&series='+p.id,questionIds,...(p.timedWindows?{timedWindows:p.timedWindows,subjectPenalties:p.subjectPenalties}:{})}]};
}
function storage(){const m=new Map;return {get length(){return m.size},key:i=>Array.from(m.keys())[i]??null,getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,String(v)),removeItem:k=>m.delete(k)}}
test('language gate requires complete reviewed translations; unknown, missing or stale fails closed',()=>{
 const data=fixture();S.validate(data);assert.deepEqual(S.mockLanguages(data,'language-fixture'),['en','hi']);assert.deepEqual(S.mockLanguages(data,'unknown'),['en']);
 delete data.questions[0].localization;assert.deepEqual(S.mockLanguages(data,'language-fixture'),['en']);assert.throws(()=>S.makeAttempt(data,'language-fixture',1000,'strict','hi'),/unavailable/);
 const stale=fixture();stale.questions[0].localization.hi.sourceSignature='bad';assert.throws(()=>S.validate(stale),/localization/);
 const locked=fixture();const q=locked.questions.find(x=>x.chapterId==='fixture-english');q.localization={hi:{text:'हिन्दी',options:['एक','दो','तीन','चार'],answer:q.answer,rationale:'व्याख्या',reviewed:true,sourceSignature:S.localizationSignature(q)}};assert.throws(()=>S.validate(locked),/localization/);
});
test('Hindi mock keeps English section, IDs, answer positions, score and timer; preserves language on saved backup',()=>{
 for(const profileId of ['cgl-2026-tier1','chsl-2026-tier1','mts-2025-cbe','cpo-2026-paper1','cgl-2026-tier2-paper1-session1','chsl-2026-tier2-session1']){
  const data=fixture(profileId),p=S.profiles.find(x=>x.id===profileId),en=S.makeAttempt(data,'language-fixture',1000,'strict'),hi=S.makeAttempt(data,'language-fixture',1000,'strict','hi');
  assert.equal(en.displayLanguage,undefined);assert.equal(hi.displayLanguage,'hi');assert.deepEqual(hi.questionOrder.map(q=>[q.id,q.answer]),en.questionOrder.map(q=>[q.id,q.answer]));
  hi.questionOrder.forEach((q,i)=>assert.equal(q.text,data.questions[i].chapterId==='fixture-english'?en.questionOrder[i].text:data.questions[i].localization.hi.text));
  S.choose(en,0,en.questionOrder[0].answer,1001);S.choose(hi,0,hi.questionOrder[0].answer,1001);assert.deepEqual(S.finish(hi,2000),S.finish(en,2000));
  const store=storage();S.save(store,hi);assert.equal(S.load(store)[0].displayLanguage,'hi');const snap=Backup.snapshot(store,'https://www.justmockai.com',new Date('2026-12-30T00:00:00Z'));assert.equal(snap.omitted,0);assert.ok(snap.entries.some(x=>x.key===S.storageKey));assert.equal(p.questions,hi.questionOrder.length);
 }
});
