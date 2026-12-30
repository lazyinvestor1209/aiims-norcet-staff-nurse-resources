'use strict';
// Evidence-only pilot. No generation of deployable questions or storage writes.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {execFileSync}=require('node:child_process');
const {createHash}=require('node:crypto');
const root=path.resolve(__dirname,'../../..'),site=path.join(root,'website');
const {parseBank,bankSignature,questionDifficulty,sourceFingerprint,compileQuestionBank,isCompiledBank,validateAttempt,scoreBank}=require(path.join(site,'quiz.js'));
const {practiceKey}=require(path.join(site,'routine.js'));
const {countSlots}=require(path.join(site,'progress.js'));
const COMMIT='630e9772a0a57de37492f210240b7fb1eecb477e';
const SOURCES=[
 {path:'Chapters/Anatomy-and-Physiology/MCQs/01-Body-Organization-and-Homeostasis-20-MCQs.md',blob:'a95e476ecdf06fc1e3404bc12d7e3daa016cdc67',bankId:'nursing:anatomy-physiology:body-organization-homeostasis:v1',chapterId:'Anatomy-and-Physiology',signature:'f02b9f47-20',rationales:0},
 {path:'Chapters/Endocrine-System/MCQs/12D-Medullary-and-Anaplastic-Thyroid-Cancer-20-MCQs.md',blob:'276db04fbb1c02da928db9b53446f3b3994e54a9',bankId:'nursing:endocrine:medullary-anaplastic-thyroid:v1',chapterId:'Endocrine-System',signature:'5c142aee-20',rationales:20}
];
const git=args=>execFileSync('git',args,{cwd:root,encoding:'utf8',maxBuffer:1024*1024});
const json=p=>JSON.parse(fs.readFileSync(p,'utf8'));
function explicitRationales(q){
 // Only exact, single-line, explicitly labeled A-D source records. No
 // inference, splitting unlabelled prose, translations, or new facts.
 const rows=[...q.explanation.matchAll(/^-\s+\*\*([A-D])\s+—\s+(Correct|Incorrect):\*\*\s+(.+)$/gm)];
 return rows.length===4&&rows.map(x=>x[1]).join('')==='ABCD'&&rows.every(x=>(x[2]==='Correct')===(x[1]===q.key))?rows.map(x=>x[3]):null;
}
function fromSource(spec,md){
 const bank=parseBank(md);
 assert.equal(bank.total,20);assert.equal(bank.items.length,20);assert.deepEqual(bank.rejected,[]);
 assert.equal(countSlots(md),20);assert.equal(bankSignature(bank.items),spec.signature);
 const questions=bank.items.map(q=>({id:spec.bankId+':'+q.id,legacyId:q.id,stem:q.stem,extra:q.extra,options:q.options,key:q.key,explanation:q.explanation,optionRationales:explicitRationales(q),difficulty:questionDifficulty(q)}));
 assert.equal(questions.filter(q=>q.optionRationales!==null).length,spec.rationales);
 return {bankId:spec.bankId,exam:'nursing',chapterId:spec.chapterId,purpose:'practice',locale:'und',
  source:{kind:'legacy-markdown',commit:COMMIT,path:spec.path,blob:spec.blob},
  legacy:{path:spec.path,slots:countSlots(md),total:bank.total,rejected:bank.rejected,signature:bankSignature(bank.items),sourceFingerprint:sourceFingerprint(md),practiceKeys:bank.items.map(practiceKey)},questions};
}
function legacyBank(candidate){
 return {items:candidate.questions.map(q=>({id:q.legacyId,stem:q.stem,extra:q.extra,options:q.options,key:q.key,explanation:q.explanation})),rejected:candidate.legacy.rejected,total:candidate.legacy.total};
}
function validate(candidate,spec,md){
 // Deep equality to a reconstituted pinned source also rejects every
 // changed key, rationales, id, language claim, unknown field or omission.
 assert.deepEqual(candidate,fromSource(spec,md));
 const old=parseBank(md),adapted=legacyBank(candidate);
 assert.deepEqual(adapted,old);
 assert.equal(bankSignature(adapted.items),candidate.legacy.signature);
 assert.deepEqual(adapted.items.map(practiceKey),candidate.legacy.practiceKeys);
 assert.deepEqual(compileQuestionBank(md,spec.path,adapted),compileQuestionBank(md,spec.path,old));
 const selected=Object.fromEntries(old.items.filter((_,i)=>i%3!==2).map((q,i)=>[q.id,i%2?q.key:'ABCD'.split('').find(a=>a!==q.key)]));
 for(const penalty of [0,1/3]){
  const attempt={signature:candidate.legacy.signature,selected,deadline:1800000000000,penalty,at:7,finished:false};
  const saved=validateAttempt(attempt,old.items);assert.ok(saved);
  assert.deepEqual(validateAttempt(attempt,adapted.items),saved);
  assert.deepEqual(scoreBank(old.items,saved.selected,penalty),scoreBank(adapted.items,saved.selected,penalty));
 }
 return adapted;
}
function checkBuilt(candidate,spec,md,metrics){
 assert.equal(metrics.schema,1);assert.equal(metrics.sourceCommit,git(['rev-parse','HEAD']).trim());
 const rows=metrics.chapters.flatMap(c=>c.records.map(record=>({chapter:c.id,record}))).filter(x=>x.record.path===spec.path);
 assert.equal(rows.length,1);const {chapter,record}=rows[0];assert.equal(chapter,spec.chapterId);assert.equal(record.category,'mcq');
 assert.equal(record.slots,candidate.legacy.slots);assert.equal(record.scoreable,candidate.questions.length);
 assert.equal(record.signature,candidate.legacy.signature);assert.deepEqual(record.questionKeys,candidate.legacy.practiceKeys);
 assert.ok(metrics.resources[spec.path]&&!metrics.resources[spec.path].draft&&!metrics.resources[spec.path].historical);
 assert.ok(!metrics.historicalRecords.some(r=>r.path===spec.path));assert.ok(!metrics.draftRecords.some(r=>r.path===spec.path));
 assert.equal(fs.readFileSync(path.join(site,'source-cache',spec.path),'utf8'),md,'Published source projection must match this pilot exactly');
 const cache=json(path.join(site,'question-bank-cache',spec.path+'.json'));
 assert.ok(isCompiledBank(cache,spec.path,md));assert.equal(cache.cacheFingerprint,record.cacheFingerprint);
 assert.deepEqual(cache,compileQuestionBank(md,spec.path,legacyBank(candidate)));
}
function main(){
 // The existing full-history PR checkout is required. No remote reads.
 assert.equal(git(['rev-parse',COMMIT+'^{commit}']).trim(),COMMIT);
 execFileSync('git',['merge-base','--is-ancestor',COMMIT,'HEAD'],{cwd:root});
 const artifact=json(path.join(__dirname,'pilot-v1.json'));
 assert.deepEqual(Object.keys(artifact).sort(),['banks','kind','schema','status']);
 assert.equal(artifact.schema,1);assert.equal(artifact.kind,'structured-nursing-bank-pilot');assert.equal(artifact.status,'evidence-only-not-published');
 assert.equal(artifact.banks.length,SOURCES.length);
 const metrics=process.argv.includes('--verify-built')?json(path.join(site,'study-metrics.json')):null;
 const ids=new Set();
 for(const [i,spec] of SOURCES.entries()){
  assert.equal(git(['rev-parse',COMMIT+':'+spec.path]).trim(),spec.blob);
  const md=git(['show',COMMIT+':'+spec.path]);
  const digest=createHash('sha1').update('blob '+Buffer.byteLength(md)+'\0').update(md).digest('hex');
  assert.equal(digest,spec.blob,'Exact original Git bytes required');
  const candidate=artifact.banks[i];validate(candidate,spec,md);
  for(const q of candidate.questions){assert(!ids.has(q.id),'Duplicate pilot ID');ids.add(q.id)}
  for(const mutate of [
   x=>x.questions[0].key=x.questions[0].key==='A'?'B':'A',
   x=>x.questions[0].stem+=' changed',
   x=>x.questions[0].explanation+=' changed',
   x=>x.questions[0].optionRationales=['fabricated','fabricated','fabricated','fabricated'],
   x=>x.questions[0].id+=' changed',
   x=>x.questions[0].options.reverse(),
   x=>x.locale='hi',
   x=>x.legacy.rejected.push('new'),
   x=>x.source.path='../another-file',
   x=>x.questions.push(x.questions[0])
  ]){const changed=structuredClone(candidate);mutate(changed);assert.throws(()=>validate(changed,spec,md))}
  if(metrics)checkBuilt(candidate,spec,md,metrics);
 }
 assert.equal(ids.size,40);
 console.log('STRUCTURED NURSING PILOT: 2 banks, 40/40 exact source slots, 40 scoreable, 20 explicit A-D rationale arrays, 20 legacy-only explanations, 40 stable IDs, exact attempts/signatures/keys/compiled cache'+(metrics?', active published catalogue parity verified':' (build parity not requested)'));
}
if(require.main===module)main();
module.exports={fromSource,legacyBank,validate,explicitRationales};
