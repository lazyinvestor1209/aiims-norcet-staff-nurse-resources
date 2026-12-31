'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const S=require('./ssc-catalog.js'),V=require('./ssc-source-v2.js');
const dir=path.join(__dirname,'ssc-data','v2'),v1=JSON.parse(fs.readFileSync(path.join(__dirname,'ssc-catalog.json'),'utf8')),manifest=JSON.parse(fs.readFileSync(path.join(dir,'manifest.json'),'utf8'));
const SHA=b=>crypto.createHash('sha256').update(b).digest('hex'),decode=b=>new TextDecoder('utf-8',{fatal:true}).decode(b),clone=x=>JSON.parse(JSON.stringify(x));
function fixture(){const requests=[],overrides=new Map;const fetchImpl=async url=>{requests.push(url);const name=new URL(url).pathname.split('/').at(-1);if(overrides.get(name)===null)return {ok:false,url};const body=overrides.get(name)??fs.readFileSync(path.join(dir,name));return {ok:true,url,headers:{get:()=>null},arrayBuffer:async()=>Uint8Array.from(body).buffer}};const loader=V.createLoader({dataAPI:S,baseURL:'https://example.test/exams.html?exam=ssc',fetchImpl,sha256:async b=>SHA(b),decode});return {requests,overrides,loader}}
// Public v2 adds reviewed whole-mock display metadata only. Strip exactly
// that field before legacy identity parity, and assert the field itself is
// carried through the verified loader unchanged (never into question snapshot).
function mockParity(actual,target,expected){
 assert.equal(actual.length,1);
 const {mockDifficulty,...legacy}=actual[0];assert.deepEqual(legacy,expected);
 if(Object.hasOwn(target,'mockDifficulty'))assert.deepEqual(mockDifficulty,target.mockDifficulty);
 else assert(!Object.hasOwn(actual[0],'mockDifficulty'));
}
(async()=>{
 const f=fixture(),m=await f.loader.manifest();assert.deepEqual(S.catalogCounts(m),S.catalogCounts(v1));assert.equal(f.requests.length,1);assert.equal(SHA(fs.readFileSync(path.join(__dirname,'ssc-catalog.json'))),m.catalogSha256);
 const selected=m.chapters.find(c=>c.practiceCount>0),practice=await f.loader.practice(m,selected.id);assert.deepEqual(practice.questions,v1.questions.filter(q=>q.chapterId===selected.id&&(q.purpose===undefined||q.purpose==='practice')));assert.equal(f.requests.length,1+selected.practiceShards.length);
 await f.loader.practice(m,selected.id);assert.equal(f.requests.length,1+selected.practiceShards.length);
 const target=m.mocks[0],mock=await f.loader.mock(m,target.id);assert.equal(f.requests.length,1+selected.practiceShards.length+target.sections.length);mockParity(mock.mocks,target,v1.mocks[0]);const ratedAttempt=S.makeAttempt(mock,target.id,1000,'strict');assert(!Object.hasOwn(ratedAttempt,'mockDifficulty'));assert.deepEqual(ratedAttempt.questionOrder,S.makeAttempt(v1,target.id,1000,'strict').questionOrder);
 const storage={rows:new Map,getItem(k){return this.rows.get(k)??null},setItem(k,v){this.rows.set(k,v)}};const date=new Date(2030,1,1);S.recordPractice(storage,practice.questions[0],practice.questions[0].answer,date);const before=JSON.stringify([...storage.rows]);assert.deepEqual(S.practiceSummary(storage,m,date),S.practiceSummary(storage,v1,date));assert.deepEqual(S.activitySummary(storage,m,date),S.activitySummary(storage,v1,date));assert.equal(JSON.stringify([...storage.rows]),before);
 const invalid=(fn,re)=>{const x=clone(m);fn(x);assert.throws(()=>V.validateManifest(x,S.profiles),re)};
 invalid(x=>{x.schema=1},/manifest/);invalid(x=>{x.chapters.find(c=>c.practiceCount).practiceShards[0].path='https://wrong.example/data.json'},/descriptor/);
 invalid(x=>{x.chapters.find(c=>c.practiceCount).practiceShards[0].byteCount=V.MAX_SHARD_BYTES+1},/descriptor/);
 invalid(x=>{x.chapters.find(c=>c.practiceCount).practiceShards[0].count=51},/descriptor/);
 invalid(x=>{x.practiceQuestionCount++},/totals/);invalid(x=>{x.chapters.find(c=>c.practiceCount).topics[0].practiceCount++},/counts/);
 invalid(x=>{const a=x.chapters.filter(c=>c.practiceCount>0);a[1].practiceIds[0]=a[0].practiceIds[0]},/Duplicate/);
 invalid(x=>{x.mocks[0].sections.reverse()},/section/);invalid(x=>{x.mocks[0].questionIds[0]=selected.practiceIds[0]},/Duplicate/);
 const grouped=m.mocks.find(x=>x.id==='mts-2025-cbe-mock-01');assert.ok(grouped,'Reviewed MTS profile is required');
 {
  assert.deepEqual(grouped.sections.map(x=>[x.subject,x.count]),[['quant',20],['reasoning',20],['general-awareness',25],['english',25]]);
  const f2=fixture(),md=await f2.loader.manifest(),d2=await f2.loader.mock(md,grouped.id);
  assert.equal(f2.requests.length,5);mockParity(d2.mocks,grouped,v1.mocks.find(x=>x.id===grouped.id));
  assert.deepEqual(S.makeAttempt(d2,grouped.id,1000,'strict').questionOrder,S.makeAttempt(v1,grouped.id,1000,'strict').questionOrder);
  invalid(x=>{x.mocks.find(z=>z.id===grouped.id).penalty=1},/profile/);
  invalid(x=>{x.mocks.find(z=>z.id===grouped.id).subjectPenalties[0]=1},/profile/);
  invalid(x=>{x.mocks.find(z=>z.id===grouped.id).timedWindows[0].minutes=30},/profile/);
  invalid(x=>{x.mocks.find(z=>z.id===grouped.id).timedWindows[0].subjects.reverse()},/profile/);
 }
 const secondMTS=m.mocks.find(x=>x.id==='mts-2025-cbe-mock-02'),thirdCHSL=m.mocks.find(x=>x.id==='chsl-2026-tier1-mock-03');assert.ok(secondMTS&&thirdCHSL,'Both newly reviewed profiles must be published in candidate');
 for(const target of [secondMTS,thirdCHSL]){
  const next=fixture(),meta=await next.loader.manifest(),data=await next.loader.mock(meta,target.id);
  assert.equal(next.requests.length,1+target.sections.length);mockParity(data.mocks,target,v1.mocks.find(x=>x.id===target.id));
  assert.deepEqual(S.makeAttempt(data,target.id,1000,'strict').questionOrder,S.makeAttempt(v1,target.id,1000,'strict').questionOrder);
 }
 invalid(x=>{x.mocks[0].subjectPenalties=[.5,.5,.5,.5]},/profile/);
 const cpo=m.mocks.find(x=>x.id==='cpo-2026-paper1-mock-01');assert.ok(cpo,'Reviewed CPO Paper I is required');
 assert.deepEqual(cpo.sections.map(x=>[x.subject,x.count]),[['reasoning',25],['general-awareness',25],['quant',25],['english',25]]);
 const cp=fixture(),cpMeta=await cp.loader.manifest(),cpData=await cp.loader.mock(cpMeta,cpo.id);
 assert.equal(cp.requests.length,5);mockParity(cpData.mocks,cpo,v1.mocks.find(x=>x.id===cpo.id));
 assert.deepEqual(S.makeAttempt(cpData,cpo.id,1000,'strict').questionOrder,S.makeAttempt(v1,cpo.id,1000,'strict').questionOrder);
 invalid(x=>{x.mocks.find(y=>y.id===cpo.id).penalty=.5},/profile/);
 invalid(x=>{x.mocks.find(y=>y.id===cpo.id).timedWindows=[]},/profile/);
 invalid(x=>{x.mocks.find(y=>y.id===cpo.id).sections.reverse()},/section/);
 const m08=m.mocks.find(x=>x.id==='cgl-2026-tier1-mock-08');assert.ok(m08,'Reviewed CGL Mock 08 is required');
 const mf=fixture(),mm=await mf.loader.manifest(),md=await mf.loader.mock(mm,m08.id);
 assert.equal(mf.requests.length,5);mockParity(md.mocks,m08,v1.mocks.find(x=>x.id===m08.id));
 assert.deepEqual(S.makeAttempt(md,m08.id,1000,'strict').questionOrder,S.makeAttempt(v1,m08.id,1000,'strict').questionOrder);
 const ch04=m.mocks.find(x=>x.id==='chsl-2026-tier1-mock-04');assert.ok(ch04,'Reviewed CHSL Mock 04 is required');
 const cf=fixture(),cm=await cf.loader.manifest(),cd=await cf.loader.mock(cm,ch04.id);
 assert.equal(cf.requests.length,5);mockParity(cd.mocks,ch04,v1.mocks.find(x=>x.id===ch04.id));
 assert.deepEqual(S.makeAttempt(cd,ch04.id,1000,'strict').questionOrder,S.makeAttempt(v1,ch04.id,1000,'strict').questionOrder);
 for(const id of ['mts-2025-cbe-mock-03','cgl-2026-tier1-mock-09','chsl-2026-tier1-mock-05','cgl-2026-tier1-mock-10','chsl-2026-tier1-mock-06','cgl-2026-tier1-mock-11','chsl-2026-tier1-mock-07','cgl-2026-tier1-mock-12']){
  const mockMeta=m.mocks.find(x=>x.id===id);assert.ok(mockMeta,'Held reviewed mock required: '+id);
  const ff=fixture(),mm=await ff.loader.manifest(),dd=await ff.loader.mock(mm,id);
  assert.equal(ff.requests.length,5);mockParity(dd.mocks,mockMeta,v1.mocks.find(x=>x.id===id));
  for(const mode of ['strict','flexible'])assert.deepEqual(S.makeAttempt(dd,id,1000,mode).questionOrder,S.makeAttempt(v1,id,1000,mode).questionOrder);
 }
 const last=target.sections.at(-1).path.split('/').at(-1),bytes=fs.readFileSync(path.join(dir,last));
 const bad=fixture();const badMeta=await bad.loader.manifest();const corrupt=Buffer.from(bytes);corrupt[0]^=1;bad.overrides.set(last,corrupt);await assert.rejects(()=>bad.loader.mock(badMeta,target.id),/digest mismatch/);bad.overrides.set(last,null);await assert.rejects(()=>bad.loader.mock(badMeta,target.id),/unavailable/);bad.overrides.delete(last);assert.equal((await bad.loader.mock(badMeta,target.id)).questions.length,target.questions);
 const modified=fixture(),modifiedMeta=clone(m),first=modifiedMeta.mocks[0].sections[0],old=first.path.split('/').at(-1),rows=JSON.parse(fs.readFileSync(path.join(dir,old),'utf8'));rows[0].mockId='wrong-owner';const changed=Buffer.from(JSON.stringify(rows)+'\n'),digest=SHA(changed),name=digest+'.json';first.path='./ssc-data/v2/'+name;first.sha256=digest;first.byteCount=changed.length;modified.overrides.set(name,changed);await assert.rejects(()=>modified.loader.mock(modifiedMeta,target.id),/membership mismatch/);
 assert.ok([...f.requests,...bad.requests,...modified.requests].every(url=>!url.endsWith('ssc-catalog.json')));
 console.log('SSC v2 metadata, selected verified shards, snapshot parity, no-write summary, invalid descriptors, corruption/missing/retry and wrong ownership passed');
})().catch(error=>{console.error(error);process.exitCode=1});
