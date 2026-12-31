'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),{webcrypto,createHash}=require('node:crypto'),{execFileSync}=require('node:child_process');
const {validateRegistry,decodeCanonicalBank}=require('./canonical-adapter.cjs'),{explicitRationales}=require('./verify.cjs');
const root=path.resolve(__dirname,'../../..'),dir=path.join(root,'content/nursing'),site=path.join(root,'website');
const quiz=require(path.join(site,'quiz.js')),routine=require(path.join(site,'routine.js')),progress=require(path.join(site,'progress.js'));
const identity={bankSignature:quiz.bankSignature,practiceKey:routine.practiceKey,questionDifficulty:quiz.questionDifficulty};
const json=p=>JSON.parse(fs.readFileSync(p,'utf8')),sha=bytes=>createHash('sha256').update(bytes).digest('hex');
const git=args=>execFileSync('git',args,{cwd:root,maxBuffer:1024*1024});
async function main(){
 const {registry,third}=require('./cohort-registry.cjs').loadCohort(),pilot=json(path.join(__dirname,'pilot-v1.json'));
 assert.equal(registry.banks.length,3);assert.equal(registry.activeBankIds.length,0);
 // Static source fallback trust pins must select exactly the same cohort.
 const app=fs.readFileSync(path.join(site,'app.js'),'utf8'),pins=JSON.parse(app.match(/const canonicalPracticePins=Object\.freeze\(([^\n]+)\);/)[1]);
 assert.deepEqual(Object.keys(pins),registry.banks.map(e=>e.legacyPath));
 const metrics=process.argv.includes('--verify-built')?json(path.join(site,'study-metrics.json')):null;
 if(metrics)assert.equal(metrics.sourceCommit,git(['rev-parse','HEAD']).toString().trim());
 let total=0;
 for(const e of registry.banks){
  const bytes=fs.readFileSync(path.join(dir,e.path));
  const decoded=await decodeCanonicalBank(registry,e.bankId,bytes,identity,webcrypto.subtle),v=decoded.candidate;
  const previous=pilot.banks.find(b=>b.bankId===e.bankId);
  // All retained fields for the first two banks remain exactly the reviewed
  // v1 proof. The appended bank is independently pinned to its exact source.
  const {sourceSha256,review,...originalSource}=v.source;
  if(previous){
   assert.deepEqual(v.questions,previous.questions);assert.deepEqual(v.legacy,previous.legacy);
   assert.deepEqual(originalSource,previous.source);
  }else{
   assert.equal(e.bankId,third.bankId);assert.equal(v.source.commit,third.commit);
   assert.equal(v.source.path,third.path);assert.equal(v.source.blob,third.blob);assert.equal(sourceSha256,third.sourceSha256);
   assert.equal(v.questions.filter(q=>q.optionRationales!==null).length,0);
  }
  assert.deepEqual(pins[e.legacyPath],{sourceSha256,signature:e.signature,slots:e.slots});
  assert.equal(git(['rev-parse',v.source.commit+':'+v.source.path]).toString().trim(),v.source.blob);
  const source=git(['show',v.source.commit+':'+v.source.path]);assert.equal(sha(source),sourceSha256);
  assert.deepEqual(fs.readFileSync(path.join(root,e.legacyPath)),source,'Legacy fallback must remain exact');
  const md=source.toString('utf8'),old=quiz.parseBank(md);
  assert.deepEqual(decoded.bank,old);assert.equal(progress.countSlots(md),e.slots);assert.equal(quiz.sourceFingerprint(md),v.legacy.sourceFingerprint);
  assert.deepEqual(v.questions.map(q=>q.optionRationales),old.items.map(explicitRationales));
  assert.equal(v.presentation.title,md.match(/^#\s+(.+)$/m)[1]);assert.equal(v.presentation.defaultTimerMinutes,Number(md.match(/(?:Suggested time|Time limit)\s*:\s*(\d+)\s*minutes/i)?.[1]||Math.min(old.items.length,135)));
  for(const penalty of [0,1/3])for(const finished of [false,true]){
   const selected=Object.fromEntries(old.items.filter((_,i)=>i%3!==2).map((q,i)=>[q.id,i%2?q.key:'ABCD'.split('').find(c=>c!==q.key)]));
   const attempt={signature:e.signature,selected,deadline:1800000000000,penalty,at:7,finished};
   const legacy=quiz.validateAttempt(attempt,old.items);assert(legacy);assert.deepEqual(quiz.validateAttempt(attempt,decoded.bank.items),legacy);
   assert.deepEqual(quiz.scoreBank(decoded.bank.items,selected,penalty),quiz.scoreBank(old.items,selected,penalty));
  }
  if(metrics){
   const record=metrics.chapters.flatMap(c=>c.records).find(r=>r.path===e.legacyPath);assert(record&&record.category==='mcq');
   assert.equal(record.signature,e.signature);assert.equal(record.scoreable,e.scoreable);assert.equal(record.slots,e.slots);assert.deepEqual(record.questionKeys,v.legacy.practiceKeys);
   assert.deepEqual(fs.readFileSync(path.join(site,'source-cache',e.legacyPath)),source);
   assert.deepEqual(json(path.join(site,'question-bank-cache',e.legacyPath+'.json')),quiz.compileQuestionBank(md,e.legacyPath,decoded.bank));
  }
  const changed=Buffer.from(bytes);changed[changed.length-3]^=1;
  await assert.rejects(decodeCanonicalBank(registry,e.bankId,changed,identity,webcrypto.subtle),/SHA-256 mismatch/);
  // Recomputed hash does not legitimize an invalid row identity, grading key,
  // locale, activation state or false practice-key correspondence.
  for(const mutate of [x=>x.questions[0].id+='x',x=>x.questions[0].key=x.questions[0].key==='A'?'B':'A',x=>x.locale='hi',x=>x.state='active',x=>x.legacy.practiceKeys[0]+='wrong']){
   const broken=structuredClone(v);mutate(broken);const fake=Buffer.from(JSON.stringify(broken));
   const proposed=structuredClone(registry),row=proposed.banks.find(x=>x.bankId===e.bankId);row.bytes=fake.length;row.sha256=sha(fake);
   await assert.rejects(decodeCanonicalBank(proposed,e.bankId,fake,identity,webcrypto.subtle));
  }
  total+=decoded.bank.items.length;
 }
 const activated=structuredClone(registry);activated.activeBankIds.push(registry.banks[0].bankId);assert.throws(()=>validateRegistry(activated),/inactive registry required/);
 assert.equal(total,60);
 console.log('CANONICAL COHORT: 3 inactive candidate banks / 60 exact source rows, SHA-256 bytes, immutable IDs, source labels/keys/rationales and historical attempt parity verified'+(metrics?', exact built metrics/cache parity':'')+'. No active source changes.');
}
if(require.main===module)main().catch(e=>{console.error(e);process.exitCode=1;});
