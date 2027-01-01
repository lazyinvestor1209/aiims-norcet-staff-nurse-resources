'use strict';
// Private, build-time migration shadow. Never changes a canonical source or
// writes to website/. All generated shards are destroyed after verification.
const fs=require('node:fs'),path=require('node:path'),os=require('node:os'),assert=require('node:assert/strict');
const {execFileSync}=require('node:child_process'),{createHash}=require('node:crypto');
const root=path.resolve(__dirname,'../../..'),site=path.join(root,'website');
const {parseBank,bankSignature,questionDifficulty,sourceFingerprint,compileQuestionBank,isCompiledBank,validateAttempt,scoreBank}=require(path.join(site,'quiz.js'));
const {practiceKey}=require(path.join(site,'routine.js')), {countSlots}=require(path.join(site,'progress.js'));
const {explicitRationales,legacyBank}=require('./verify.cjs');
const json=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const sha=(s,alg='sha256')=>createHash(alg).update(s).digest('hex');
const git=(args)=>execFileSync('git',args,{cwd:root,encoding:'utf8',maxBuffer:16*1024*1024,env:{...process.env,GIT_NO_LAZY_FETCH:'1',GIT_NO_REPLACE_OBJECTS:'1'}});
const commit=git(['rev-parse','HEAD']).trim();
const inventory=json(path.join(site,'study-metrics.json'));
assert.equal(inventory.schema,1);assert.equal(inventory.sourceCommit,commit);
const tree=new Map(git(['ls-tree','-r','-z','HEAD']).split('\0').filter(Boolean).map(row=>{
 const tab=row.indexOf('\t'), name=row.slice(tab+1), [mode,type,blob]=row.slice(0,tab).split(' ');
 assert.equal(type,'blob');return [name,{mode,blob}];
}));
const pilot=json(path.join(__dirname,'pilot-v1.json'));
const pilotIds=new Map(pilot.banks.map(b=>[b.legacy.path,b.bankId]));
const held=new Set(inventory.publicationHolds.paths);
const drafts=new Set(inventory.draftRecords.map(r=>r.path));
const legacy=new Set(inventory.historicalRecords.map(r=>r.path));
const masters=new Set(inventory.masterSeries.archives.map(r=>r.path));
const active=[
 ...inventory.chapters.flatMap(c=>c.records.map(record=>({record,chapterId:c.id,scope:'chapter',state:'active'}))),
 ...inventory.masterSeries.records.filter(record=>record.format!=='nursing-json-v1').map(record=>({record,chapterId:null,scope:'master',state:'active'}))
];
const archives=[
 ...inventory.historicalRecords.map(record=>({record,chapterId:record.path.split('/')[1],scope:'chapter',state:'historical'})),
 ...inventory.masterSeries.archives.map(record=>({record,chapterId:null,scope:'master',state:'historical'}))
];
const publishedPaths=new Set(), stableIds=new Set(), questionIds=new Set();
const normalizedStems=new Set(), parserKeys=new Set();
const counters={active:{banks:0,slots:0,scoreable:0,parserRejected:0,slotGap:0,explicitOptionRationaleArrays:0,legacyProse:0,projectionChanged:0,purePracticeCandidates:0},historical:{banks:0,slots:0,scoreable:0,parserRejected:0,slotGap:0,explicitOptionRationaleArrays:0,legacyProse:0,projectionChanged:0,purePracticeCandidates:0}};
const categoryCounts={};
const validPath=p=>typeof p==='string'&&/^(?:Chapters\/[^/]+\/.+|Mock-Tests\/[^/]+)\.md$/i.test(p)&&!/[?#%\\\x00-\x1f]/.test(p)&&!p.split('/').some(x=>x==='.'||x==='..'||x==='');
function readSource(p){
 assert(validPath(p),'Unsafe legacy path');const entry=tree.get(p);
 assert(entry&&['100644','100755'].includes(entry.mode),'Expected ordinary tracked source: '+p);
 const f=path.join(root,p), projected=path.join(site,'source-cache',p);
 assert(fs.lstatSync(f).isFile()&&fs.lstatSync(projected).isFile(),'Missing source projection: '+p);
 const raw=fs.readFileSync(f), rawBlob=createHash('sha1').update('blob '+raw.length+'\0').update(raw).digest('hex');
 assert.equal(rawBlob,entry.blob,'Source checkout changed: '+p);
 const bytes=fs.readFileSync(projected),md=bytes.toString('utf8');
 assert.equal(Buffer.compare(Buffer.from(md,'utf8'),bytes),0,'Invalid projected UTF-8: '+p);
 return {md,rawBlob,sourceSha256:sha(raw),projectionSha256:sha(bytes),projected:!raw.equals(bytes)};
}
function make(row){
 const {record:r,chapterId,scope,state}=row,p=r.path;
 assert(!publishedPaths.has(p)&&!held.has(p)&&!drafts.has(p),'Inactive or duplicate source: '+p);publishedPaths.add(p);
 assert.equal(state==='historical',legacy.has(p)||masters.has(p),'Incorrect historical state: '+p);
 assert(scope==='master'?p.startsWith('Mock-Tests/'):p.startsWith('Chapters/'+chapterId+'/'));
 const src=readSource(p),md=src.md,parsed=parseBank(md),keys=parsed.items.map(practiceKey);
 assert.equal(countSlots(md),r.slots,'Slot count drift: '+p);
 assert.equal(parsed.items.length,r.scoreable,'Scoreable count drift: '+p);
 assert(parsed.total===parsed.items.length+parsed.rejected.length,'Parser heading count drift: '+p);
 assert.deepEqual(keys,r.questionKeys,'Practice identity drift: '+p);
 assert.equal(bankSignature(parsed.items),r.signature,'Signature drift: '+p);
 const bankId=pilotIds.get(p)||'nursing:bank:'+sha(p);
 assert(!stableIds.has(bankId));stableIds.add(bankId);
 const questions=parsed.items.map(q=>({id:bankId+':'+q.id,legacyId:q.id,stem:q.stem,extra:q.extra,options:q.options,key:q.key,explanation:q.explanation,optionRationales:explicitRationales(q),difficulty:questionDifficulty(q)}));
 for(const q of questions){assert(!questionIds.has(q.id),'Duplicate occurrence ID');questionIds.add(q.id);}
 const candidate={schema:1,kind:'nursing-structured-bank',state,scope,bankId,exam:'nursing',chapterId,purpose:r.category,locale:'und',
  source:{kind:'legacy-markdown-projection',commit,path:p,blob:src.rawBlob,sourceSha256:src.sourceSha256,projectionSha256:src.projectionSha256,review:'inherit-existing-publication-only'},
  legacy:{path:p,slots:r.slots,total:parsed.total,rejected:parsed.rejected,signature:r.signature,sourceFingerprint:sourceFingerprint(md),practiceKeys:keys},
  publishedRecord:r,questions};
 const adapted=legacyBank(candidate);
 assert.deepEqual(adapted,parsed,'JSON loss of source parser rows: '+p);
 const compiled=compileQuestionBank(md,p,adapted);
 if(scope==='chapter'&&parsed.total){
  const cache=json(path.join(site,'question-bank-cache',p+'.json'));
  assert(isCompiledBank(cache,p,md),'Invalid existing compiled cache: '+p);
  assert.equal(cache.cacheFingerprint,r.cacheFingerprint);assert.deepEqual(compiled,cache,'Compiled cache differs: '+p);
 }else if(scope==='chapter'){assert.equal(r.cacheFingerprint,null);assert.equal(parsed.items.length,0);}
 if(scope==='master'){
  const release=json(path.join(site,state==='active'?'master-mock-releases.json':'master-mock-archives.json'))[p];
  assert.equal(src.sourceSha256,state==='active'?release:release?.digest,'Master source digest mismatch: '+p);
  assert.equal(src.projected,false,'Master source must remain exact');
  if(state==='historical')assert.equal(release.signature,r.signature);
 }
 if(parsed.items.length){
  const selected=Object.fromEntries(parsed.items.filter((_,i)=>i%3!==2).map((q,i)=>[q.id,i%2?q.key:'ABCD'.split('').find(a=>a!==q.key)]));
  for(const penalty of [0,1/3]){
   const attempt={signature:r.signature,selected,deadline:1800000000000,penalty,at:Math.min(7,parsed.items.length-1),finished:false};
   const old=validateAttempt(attempt,parsed.items),next=validateAttempt(attempt,adapted.items);
   assert(old);assert.deepEqual(next,old);assert.deepEqual(scoreBank(adapted.items,next.selected,penalty),scoreBank(parsed.items,old.selected,penalty));
  }
 }
 const count=counters[state];count.banks++;count.slots+=r.slots;count.scoreable+=questions.length;count.parserRejected+=parsed.rejected.length;count.slotGap+=r.slots-questions.length;
 const labelled=questions.filter(q=>q.optionRationales!==null).length;count.explicitOptionRationaleArrays+=labelled;count.legacyProse+=questions.length-labelled;count.projectionChanged+=Number(src.projected);
 const pure=state==='active'&&scope==='chapter'&&r.category==='mcq'&&p.split('/')[2]==='MCQs'&&questions.length===r.slots&&parsed.rejected.length===0&&parsed.total===r.slots;
 count.purePracticeCandidates+=Number(pure);
 const cat=state+':'+scope+':'+r.category;
 const c=categoryCounts[cat]||={banks:0,slots:0,scoreable:0};c.banks++;c.slots+=r.slots;c.scoreable+=questions.length;
 if(state==='active'){
  for(const q of questions){const stem=String(q.stem).normalize('NFKC').toLowerCase().replace(/[^\p{L}\p{N}]+/gu,' ').trim();if(stem)normalizedStems.add(stem);}
  for(const x of keys)parserKeys.add(x);
 }
 return {candidate,eligibleForLaterReview:pure};
}
// JSON-first full mocks are already native typed releases, not legacy
// Markdown migration candidates. Independently reconstruct their admitted
// payload/record from the complete reviewed source corpus and compare every
// emitted byte. Include their exact counts and identities in the full mission
// parity below; never fabricate a Markdown projection or skip their inventory.
const typedAdapter=require('../verify-json-master-reviews.cjs'),typedReader=require(path.join(site,'master-json-paper.js'));
const typedIndex=json(path.join(root,'deployment/nursing/json-master-releases.json'));
const typed=typedAdapter.buildReviewedJsonMasters(root,typedIndex,typedAdapter.reviewedCorpus(root,typedIndex,inventory.chapters.map(c=>c.id)));
const typedRecords=inventory.masterSeries.records.filter(record=>record.format==='nursing-json-v1');
assert.deepEqual(typed.records,typedRecords,'Typed full-paper catalogue parity');
const typedNativeReferences=[];
for(const payload of typed.payloads){
 const r=payload.record,p=r.path;assert(!publishedPaths.has(p)&&!held.has(p)&&!drafts.has(p),'Inactive or duplicate typed paper');publishedPaths.add(p);
 const bytes=fs.readFileSync(path.join(site,payload.path));assert.deepEqual(bytes,payload.bytes,'Typed full-paper payload byte drift');
 assert.equal(sha(bytes),r.payloadDigest);assert.equal(bytes.length,r.payloadBytes);
 const identity=typedReader.recordIdentity(r);assert(identity,'Invalid typed paper record');
 const items=typedReader.validatePayload(JSON.parse(bytes.toString('utf8')));assert.equal(items.length,r.scoreable);
 const keys=items.map(practiceKey);assert.deepEqual(keys,r.questionKeys,'Typed full-paper question identity drift');
 for(const q of items){assert(!questionIds.has(q.id),'Duplicate typed occurrence ID');questionIds.add(q.id);const stem=String(q.stem).normalize('NFKC').toLowerCase().replace(/[^\p{L}\p{N}]+/gu,' ').trim();if(stem)normalizedStems.add(stem)}
 for(const k of keys)parserKeys.add(k);
 const count=counters.active;count.banks++;count.slots+=r.slots;count.scoreable+=items.length;count.explicitOptionRationaleArrays+=items.length;
 const cat=categoryCounts['active:master:mock']||={banks:0,slots:0,scoreable:0};cat.banks++;cat.slots+=r.slots;cat.scoreable+=items.length;
 typedNativeReferences.push({paperId:identity.paperId,version:identity.version,path:p,payload:payload.path,sha256:r.payloadDigest,bytes:r.payloadBytes,scoreable:r.scoreable,signature:r.signature});
}
const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'nursing-structured-shadow-'));
try{
 const entries=[];
 for(const row of [...active,...archives]){
  const {candidate,eligibleForLaterReview}=make(row);
  const name=sha(candidate.bankId)+'.json',payload=JSON.stringify(candidate)+'\n',digest=sha(payload);
  const dest=path.join(tmp,name);fs.writeFileSync(dest,payload,{flag:'wx',mode:0o600});
  const actual=fs.readFileSync(dest);assert.equal(sha(actual),digest);assert.deepEqual(JSON.parse(actual),candidate);
  entries.push({bankId:candidate.bankId,legacyPath:candidate.legacy.path,state:candidate.state,scope:candidate.scope,purpose:candidate.purpose,eligibleForLaterReview,signature:candidate.legacy.signature,file:name,bytes:actual.length,sha256:digest});
 }
 assert.equal(counters.active.banks,active.length+typed.records.length);assert.equal(counters.historical.banks,archives.length);
 assert.equal(counters.active.slots,inventory.missionGoal.activeSlots);
 assert.equal(counters.active.scoreable,inventory.missionGoal.scoreableOccurrences);
 assert.equal(normalizedStems.size,inventory.missionGoal.distinctStems);
 assert.equal(parserKeys.size,inventory.missionGoal.distinctParserKeys);
 assert.equal(questionIds.size,counters.active.scoreable+counters.historical.scoreable);
 assert.equal(entries.length+typedNativeReferences.length,publishedPaths.size);
 for(const p of [...held,...drafts])assert(!publishedPaths.has(p));
 const manifest={schema:1,kind:'nursing-structured-shadow',status:'private-not-published',sourceCommit:commit,entries,typedNativeReferences,counters,categoryCounts,distinctActiveStems:normalizedStems.size,distinctActivePracticeKeys:parserKeys.size};
 const manifestPath=path.join(tmp,'manifest.json'),payload=JSON.stringify(manifest)+'\n';
 fs.writeFileSync(manifestPath,payload,{flag:'wx',mode:0o600});
 assert.deepEqual(json(manifestPath),manifest);
 for(const e of manifest.entries){const bytes=fs.readFileSync(path.join(tmp,e.file));assert.equal(bytes.length,e.bytes);assert.equal(sha(bytes),e.sha256);}
 console.log('STRUCTURED NURSING SHADOW PARITY:',JSON.stringify({sourceCommit:commit,counters,categoryCounts,distinctActiveStems:normalizedStems.size,distinctActivePracticeKeys:parserKeys.size,manifestSha256:sha(payload),shards:entries.length,typedNativeReferences:typedNativeReferences.length,bytes:entries.reduce((n,e)=>n+e.bytes,0)}));
}finally{fs.rmSync(tmp,{recursive:true,force:true});}
