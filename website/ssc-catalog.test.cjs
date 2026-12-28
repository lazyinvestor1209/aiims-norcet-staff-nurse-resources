const assert=require('node:assert/strict');
const S=require('./ssc-catalog.js');
const empty={schema:1,exam:'ssc',chapters:[],questions:[],mocks:[],questionCount:0};
assert.equal(S.validate(empty).questionCount,0);
for(const p of S.profiles){
 const chapters=p.subjects.map(id=>({id,name:id,subject:id,topics:[{id:'fixture',name:'Test fixture'}]}));
 let pos=0;const questions=p.counts.flatMap((n,i)=>Array.from({length:n},()=>{const j=pos++;return {id:'ssc:q-'+j,chapterId:p.subjects[i],topicId:'fixture',text:'Synthetic fixture only '+j,difficulty:j<Math.round(p.questions*.4)?'easy':j<2*Math.round(p.questions*.4)?'medium':'difficult',options:['a','b','c','d'],answer:0,rationale:'Test fixture only',reviewed:true,source:{kind:'original',reference:'synthetic fixture'},examProfiles:[p.id]}}));
 const mock={id:'fixture',title:'Fixture',profileId:p.id,version:1,questionIds:questions.map(q=>q.id)};
 const d={...empty,chapters,questions,mocks:[mock],questionCount:questions.length};S.validate(d);
 const a=S.makeAttempt(d,mock.id,1000);S.choose(a,0,0,1001);S.choose(a,1,1,1002);
 assert.throws(()=>S.choose(a,p.counts[0],0,1002),/closed/);
 assert.equal(S.canUse(a,0,1000+p.mins[0]*60000),false);assert.equal(S.canUse(a,p.counts[0],1000+p.mins[0]*60000),true);
 assert.equal(S.finish(a).score,p.mark-p.penalty);questions[0].options[0]='changed';assert.equal(a.questionOrder[0].options[0],'a');
 let value='';const storage={getItem:k=>{assert.equal(k,S.storageKey);return value},setItem:(k,v)=>{assert.equal(k,S.storageKey);value=v}};S.save(storage,a);assert.equal(S.load(storage)[0].mockId,mock.id);
 const bad=structuredClone(d);bad.questions[1].text=bad.questions[0].text;assert.throws(()=>S.validate(bad),/duplicate/);bad.questions[1].text='Unique';bad.questions[1].reviewed=false;assert.throws(()=>S.validate(bad),/Unreviewed/);
}
console.log('SSC inactive schema, four official profiles, unique reviewed questions, difficulty/section gates, scoring, snapshot and namespace passed');
