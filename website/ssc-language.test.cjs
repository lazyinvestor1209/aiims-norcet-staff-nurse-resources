'use strict';
const assert=require('node:assert/strict'),{test}=require('node:test'),crypto=require('node:crypto');
const S=require('./ssc-catalog.js'),V=require('./ssc-source-v2.js'),B=require('./study-backup.js'),{compose}=require('../deployment/ssc/build-catalog.cjs'),{composePublic}=require('../deployment/ssc/build-public-catalog.cjs');
const hash=s=>crypto.createHash('sha256').update(s).digest('hex'),json=x=>JSON.stringify(x)+'\n',now=1798502400000;
const clone=x=>JSON.parse(JSON.stringify(x)),store=()=>{const m=new Map;return {get length(){return m.size},key:i=>[...m.keys()][i]??null,getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,String(v)),removeItem:k=>m.delete(k)}};
function fixture(profile,localized=true){
 const files={},id=profile.id+'-mock-99',index={schema:1,exam:'ssc',chapters:[],questionBatches:[],mockManifests:[],expectedCounts:{questionCount:profile.questions,practiceQuestionCount:0,mockQuestionCount:profile.questions,mockCount:1}},questionIds=[];
 if(localized)index.localizationBatches=[];
 const put=(path,rows)=>{files[path]=json(rows);return {path,count:Array.isArray(rows)?rows.length:1,sha256:hash(files[path])}};
 for(const [s,subject] of profile.subjects.entries()){
  const count=profile.counts[s],chapter='chapter-'+subject,options=['One','Two','Three','Four'],hiOptions=['एक','दो','तीन','चार'],rationales=['Reason 1','Reason 2','Reason 3','Reason 4'],hiRationales=['कारण 1','कारण 2','कारण 3','कारण 4'],rows=[],hi=[];
  index.chapters.push({id:chapter,name:chapter,subject,topics:[{id:'topic',name:'Topic'}]});
  for(let i=0;i<count;i++){const qid='ssc:test-'+subject+'-'+i,answer=i%4;questionIds.push(qid);rows.push({id:qid,chapterId:chapter,topicId:'topic',objective:'Objective '+subject+' '+i,difficulty:i<Math.round(count*.4)?'easy':i<2*Math.round(count*.4)?'medium':'difficult',text:'Question '+subject+' '+i,options,answer,rationale:rationales.map((r,j)=>'ABCD'[j]+'. '+(j===answer?'Correct.':'Incorrect.')+' '+r).join('\n\n'),optionRationales:rationales,reviewed:true,source:{kind:'original',reference:'Synthetic non-public fixture'},examProfiles:[profile.id],purpose:'mock',mockId:id});
   hi.push({id:qid,language:'hi',text:'प्रश्न '+subject+' '+i,options:hiOptions,answer,rationale:hiRationales.map((r,j)=>'ABCD'[j]+'. '+(j===answer?'सही।':'गलत।')+' '+r).join('\n\n'),optionRationales:hiRationales,reviewed:true});
  }
  const source=put('mocks/'+id+'/'+subject+'.json',rows);index.questionBatches.push(source);
  if(localized&&S.hindiSubject(profile.id,subject))index.localizationBatches.push({...put('mocks/'+id+'/locales/hi/'+subject+'.json',hi),sourcePath:source.path,sourceSha256:source.sha256});
 }
 const manifest={id,version:1,title:'Synthetic fixture',profileId:profile.id,seriesId:profile.id,seriesTitle:'Synthetic',stage:'Fixture',questions:profile.questions,minutes:profile.minutes,correctMarks:profile.mark,penalty:profile.penalty,seriesHref:'./exams.html?exam=ssc&mocks=1&series='+profile.id,questionIds,...(profile.timedWindows?{timedWindows:profile.timedWindows,subjectPenalties:profile.subjectPenalties}:{}),...(localized?{languages:['en','hi','bilingual_en_hi']}:{})};
 index.mockManifests.push(put('mocks/'+id+'/manifest.json',manifest));files['source-index.json']=json(index);return {files,index,id};
}
const compile=files=>compose({read:p=>files[p],list:()=>Object.keys(files),bytes:s=>Buffer.byteLength(s,'utf8'),sha256:hash,validate:S.validate,catalogCounts:S.catalogCounts});
const build=files=>JSON.parse(compile(files));
if(process.argv.includes('--browser-fixture')){
 const f=fixture(S.profiles[0]),raw=compile(f.files),bundle=composePublic(raw,{validate:S.validate,profiles:S.profiles,catalogCounts:S.catalogCounts,bytes:s=>Buffer.byteLength(s,'utf8'),sha256:hash});
 require('node:fs').writeFileSync(process.argv[process.argv.indexOf('--browser-fixture')+1],JSON.stringify({id:f.id,manifest:bundle.manifest,files:[...bundle.files]}));process.exit(0);
}
test('all held profile families support three languages; legacy English and strict/flexible scoring unchanged',()=>{
 for(const p of S.profiles){
  const f=fixture(p),data=build(f.files),old=fixture(p,false),oldData=build(old.files);
  assert.deepEqual(S.mockLanguages(data,f.id),S.presentationLanguages);assert.deepEqual(S.mockLanguages(oldData,old.id),['en']);assert.throws(()=>S.makeAttempt(data,f.id,now));assert.throws(()=>S.makeAttempt(oldData,old.id,now,'strict','hi'));
  const legacy=S.makeAttempt(oldData,old.id,now);assert.equal(legacy.displayLanguage,undefined);assert.ok(!legacy.questionOrder.some(q=>q.localization));
  for(const mode of ['strict','flexible'])for(const lang of S.presentationLanguages){
   const state=store(),attempt=S.makeAttempt(data,f.id,now,mode,lang),snapshot=JSON.stringify(attempt.questionOrder);
   assert.equal(attempt.displayLanguage,lang);const index=attempt.questionOrder.findIndex(S.reviewedHindi),q=attempt.questionOrder[index],english=attempt.questionOrder.find(q=>!q.localization);
   assert.equal(S.questionLocale(q,'hi').text,q.localization.hi.text);assert.equal(S.questionLocale(q,'bilingual_en_hi').text,q.text+'\n'+q.localization.hi.text);assert.equal(S.questionLocale(english,'hi').text,english.text);assert.equal(JSON.stringify(attempt.questionOrder),snapshot);
   const start=mode==='strict'?0:index,selected=attempt.questionOrder[start];S.choose(attempt,start,selected.answer,now+1000);S.save(state,attempt);const result=S.finish(attempt,now+2000);S.save(state,attempt);assert.equal(result.right,1);assert.equal(result.blank,p.questions-1);assert.equal(S.load(state)[0].result.right,1);assert.equal(JSON.stringify(S.load(state)[0].questionOrder),snapshot);
   const forged=clone(attempt);forged.displayLanguage=lang==='hi'?'en':'hi';assert.throws(()=>S.save(state,forged),/snapshot/);
   S.rememberLanguage(state,lang);assert.equal(S.preferredLanguage(state),lang);
   const transferred=store(),backup=B.decode(JSON.stringify(B.snapshot(state,'https://example.test',new Date(now))));assert.equal(backup.omitted??0,0);B.apply(B.plan(backup,transferred),transferred);assert.equal(S.preferredLanguage(transferred),lang);assert.deepEqual(S.load(transferred),S.load(state));
  }
 }
});
test('source sidecars fail closed on stale digest, malformed order, incorrect answer/review, partial locale, and forbidden English',()=>{
 const f=fixture(S.profiles[0]),ref=f.index.localizationBatches[0],change=fn=>{const files=clone(f.files),index=JSON.parse(files['source-index.json']),r=index.localizationBatches[0],rows=JSON.parse(files[r.path]);fn({files,index,r,rows});files['source-index.json']=json(index);return files};
 assert.throws(()=>build(change(({r})=>{r.sourceSha256='0'.repeat(64)})),/binding/);
 assert.throws(()=>build(change(({files,r,rows})=>{rows[0].answer=(rows[0].answer+1)%4;files[r.path]=json(rows);r.sha256=hash(files[r.path])})),/identity/);
 assert.throws(()=>build(change(({files,r,rows})=>{rows[0].reviewed=false;files[r.path]=json(rows);r.sha256=hash(files[r.path])})),/identity/);
 assert.throws(()=>build(change(({files,r,rows})=>{[rows[0],rows[1]]=[rows[1],rows[0]];files[r.path]=json(rows);r.sha256=hash(files[r.path])})),/identity/);
 assert.throws(()=>build(change(({files,r,rows})=>{rows[0].text='प्रश्न 999';files[r.path]=json(rows);r.sha256=hash(files[r.path])})),/numeric/);
 assert.throws(()=>build(change(({files,r,rows})=>{rows[0].rationale='Incorrect explanation';files[r.path]=json(rows);r.sha256=hash(files[r.path])})),/rationale/);
 assert.throws(()=>build(change(({files,index,r})=>{delete files[r.path];index.localizationBatches.shift()})),/Incomplete/);
 assert.throws(()=>build(change(({files,r})=>{files[r.path]+=' '})),/digest/);
 assert.throws(()=>build(change(({files,index,r,rows})=>{const base=index.questionBatches.find(x=>x.path.endsWith('/english.json')),path=base.path.replace('/english.json','/locales/hi/english.json');files[path]=json(rows);index.localizationBatches.push({path,count:rows.length,sha256:hash(files[path]),sourcePath:base.path,sourceSha256:base.sha256})})),/not authorized/);
 const numericChange=(en,hi,note,options)=>change(({files,index,r,rows})=>{const source=index.questionBatches.find(x=>x.path===r.sourcePath),original=JSON.parse(files[source.path]);original[0].text=en;rows[0].text=hi;if(note)rows[0].numericAlignment=note;if(options){original[0].options[0]=options[0];rows[0].options[0]=options[1]}files[source.path]=json(original);source.sha256=hash(files[source.path]);r.sourceSha256=source.sha256;files[r.path]=json(rows);r.sha256=hash(files[r.path])});
 assert.throws(()=>build(numericChange('Compare −5 and +7','प्रश्न +5 और −7',{sourceStem:['-5','+7'],translatedStem:['+5','-7'],reason:'Invalid sign swap despite review note'})),/numeric/);
 assert.throws(()=>build(numericChange('At 10 AM, 20 visitors arrived','20 लोग 10 बजे आए')),/numeric/);
 assert.doesNotThrow(()=>build(numericChange('At 10 AM, 20 visitors arrived','20 लोग 10 बजे आए',{sourceStem:['10','20'],translatedStem:['20','10'],reason:'Hindi word order puts visitor count before time'})));
 assert.throws(()=>build(numericChange('Add 10 and 10','10 जोड़ें')),/numeric/);
 assert.throws(()=>build(numericChange('Question 0','प्रश्न 0',null,['−5:+7','+5:−7'])),/numeric/);
 assert.throws(()=>build(numericChange('Question 0','प्रश्न 0',null,['10:20','20:10'])),/numeric/);
 assert.throws(()=>build(numericChange('Question 0','प्रश्न 0',null,['10 10','10'])),/numeric/);
 const data=build(f.files);data.questions[0].localization.hi.sourceSignature='wrong';assert.throws(()=>S.validate(data),/stale/);
});
test('public digest-addressed lazy loader retains locale content and rejects tampered shards',async()=>{
 const f=fixture(S.profiles[0]),raw=compile(f.files),bundle=composePublic(raw,{validate:S.validate,profiles:S.profiles,catalogCounts:S.catalogCounts,bytes:s=>Buffer.byteLength(s,'utf8'),sha256:hash});const fileMap=new Map(bundle.files);fileMap.set('manifest.json',bundle.manifest);
 const loader=V.createLoader({dataAPI:S,baseURL:'https://example.test/exams.html',fetchImpl:async url=>{const content=fileMap.get(new URL(url).pathname.split('/').at(-1));return {ok:typeof content==='string',url,headers:{get:()=>null},arrayBuffer:async()=>Uint8Array.from(Buffer.from(content)).buffer}},sha256:async b=>hash(b),decode:b=>new TextDecoder('utf-8',{fatal:true}).decode(b)});
 const manifest=await loader.manifest(),data=await loader.mock(manifest,f.id);assert.deepEqual(S.mockLanguages(data,f.id),S.presentationLanguages);assert.ok(S.reviewedHindi(data.questions[0]));
 const old=build(fixture(S.profiles[0],false).files);assert.equal(old.mocks[0].languages,undefined);
 const first=manifest.mocks[0].sections[0];fileMap.set(first.path.split('/').at(-1),'x'.repeat(first.byteCount));const fresh=V.createLoader({dataAPI:S,baseURL:'https://example.test/exams.html',fetchImpl:async url=>({ok:true,url,headers:{get:()=>null},arrayBuffer:async()=>Uint8Array.from(Buffer.from(fileMap.get(new URL(url).pathname.split('/').at(-1)))).buffer}),sha256:async b=>hash(b),decode:b=>new TextDecoder('utf-8',{fatal:true}).decode(b)});await assert.rejects(fresh.mock(manifest,f.id),/digest/);
});

test('whole-paper difficulty uses exact original and reviewed locale evidence pins',()=>{
 const fs=require('node:fs'),os=require('node:os'),path=require('node:path'),D=require('../deployment/mock-difficulty.cjs');
 const f=fixture(S.profiles[0]),data=build(f.files),root=fs.mkdtempSync(path.join(os.tmpdir(),'ssc-language-rating-'));
 const put=(p,s)=>{const x=path.join(root,p);fs.mkdirSync(path.dirname(x),{recursive:true});fs.writeFileSync(x,s)};
 const paths=[...f.index.mockManifests,...f.index.questionBatches,...f.index.localizationBatches].map(r=>({path:'content/ssc/'+r.path,sha256:r.sha256}));
 const review={family:'ssc',sourceId:f.id,sourcePath:paths[0].path,sourceDigest:paths[0].sha256,sourceFiles:paths,level:'L3',confidence:'high',dimensions:{conceptualComplexity:3,itemDifficulty:3,timeDemand:3,multiStepReasoning:3,distractorComplexity:3},weightedScore:3,evidence:{items:100,itemMix:{easy:40,medium:40,difficult:20},pattern:'Synthetic source-bound fixture',reviewNotes:['one','two','three','four','five']}};
 const reviewed=r=>{const p='content/mock-difficulty/reviewed-v1.json',raw=json({schema:1,rubric:'weighted-five-factor-v1',sourceCommit:'a'.repeat(40),reviews:[r]});put(p,raw);put('content/mock-difficulty/reviewed-index.json',json({schema:1,kind:'reviewed-whole-mock-difficulty-cohorts',cohorts:[{path:p,sha256:hash(raw)}]}))};
 try{
  for(const [p,s] of Object.entries(f.files))put('content/ssc/'+p,s);
  reviewed(review);
  assert.equal(D.sscReviewLevels(root,data,S.profiles).get(f.id).level,'L3');
  const en=clone(data);en.questions[0].text+=' changed';assert.equal(D.sscReviewLevels(root,en,S.profiles).size,0);
  const hi=clone(data);hi.questions[0].localization.hi.text+=' बदला';assert.equal(D.sscReviewLevels(root,hi,S.profiles).size,0);
  const ref=f.index.localizationBatches[0],locale='content/ssc/'+ref.path;put(locale,f.files[ref.path]+' ');assert.equal(D.sscReviewLevels(root,data,S.profiles).size,0);put(locale,f.files[ref.path]);
  const altered=clone(f.index);altered.localizationBatches[0].sourceSha256='0'.repeat(64);put('content/ssc/source-index.json',json(altered));assert.equal(D.sscReviewLevels(root,data,S.profiles).size,0);put('content/ssc/source-index.json',f.files['source-index.json']);
  const incomplete=clone(review);incomplete.sourceFiles.pop();reviewed(incomplete);assert.equal(D.sscReviewLevels(root,data,S.profiles).size,0);
 }finally{fs.rmSync(root,{recursive:true,force:true})}
});
