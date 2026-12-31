'use strict';
// Build-time only: attach an editorial whole-paper level to exact released
// source versions. The source review/evidence is never copied into UI assets.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),{createHash}=require('node:crypto');
const LEVELS=['L1','L2','L3','L4','L5','L6'],DIMENSIONS=['conceptualComplexity','itemDifficulty','timeDemand','multiStepReasoning','distractorComplexity'],WEIGHTS=[30,25,20,15,10],ITEMS=['easy','medium','difficult'];
const exact=(obj,keys)=>obj&&typeof obj==='object'&&!Array.isArray(obj)&&Object.keys(obj).sort().join('|')===[...keys].sort().join('|');
const hex=(s,n=64)=>typeof s==='string'&&new RegExp('^[0-9a-f]{'+n+'}$').test(s);
const text=(s,max=4000)=>typeof s==='string'&&s.trim().length>0&&s.length<=max;
const safePath=s=>typeof s==='string'&&s.length<=400&&!/[\\%?#\u0000-\u001f]/.test(s)&&s.split('/').every(x=>x&&x!=='.'&&x!=='..');
const digest=bytes=>createHash('sha256').update(bytes).digest('hex');
function read(root,rel,max=2*1024*1024){
 assert(safePath(rel),'Unsafe mock difficulty source path');
 let target=root;for(const part of rel.split('/')){target=path.join(target,part);assert(!fs.lstatSync(target).isSymbolicLink(),'Mock difficulty file symlink')}
 const stat=fs.statSync(target);assert(stat.isFile()&&stat.size>0&&stat.size<=max,'Mock difficulty source size/type');
 return fs.readFileSync(target);
}
function validateReviews(data){
 assert(exact(data,['schema','rubric','sourceCommit','reviews'])&&data.schema===1&&data.rubric==='weighted-five-factor-v1'&&hex(data.sourceCommit,40)&&Array.isArray(data.reviews)&&data.reviews.length<=4096,'Invalid whole-mock review registry');
 const ids=new Set;
 for(const r of data.reviews){
  assert(exact(r,['family','sourceId','sourcePath','sourceDigest','sourceFiles','level','confidence','dimensions','weightedScore','evidence']),'Invalid whole-mock review fields');
  assert(['nursing','ssc'].includes(r.family)&&text(r.sourceId,400)&&safePath(r.sourcePath)&&hex(r.sourceDigest)&&LEVELS.includes(r.level)&&['medium','high'].includes(r.confidence),'Invalid whole-mock review identity');
  assert(!ids.has(r.family+'|'+r.sourceId),'Duplicate whole-mock review');ids.add(r.family+'|'+r.sourceId);
  assert(Array.isArray(r.sourceFiles)&&r.sourceFiles.length>0&&r.sourceFiles.length<=16&&r.sourceFiles.every(f=>exact(f,['path','sha256'])&&safePath(f.path)&&hex(f.sha256))&&new Set(r.sourceFiles.map(f=>f.path)).size===r.sourceFiles.length,'Invalid reviewed file pins');
  assert.equal(r.sourceFiles[0].path,r.sourcePath);assert.equal(r.sourceFiles[0].sha256,r.sourceDigest);
  assert(exact(r.dimensions,DIMENSIONS)&&DIMENSIONS.every(k=>Number.isInteger(r.dimensions[k])&&r.dimensions[k]>=1&&r.dimensions[k]<=6),'Invalid reviewed difficulty dimensions');
  const weighted=DIMENSIONS.reduce((n,k,i)=>n+r.dimensions[k]*WEIGHTS[i],0)/100;
  assert.equal(r.weightedScore,weighted,'Difficulty weighted score mismatch');assert.equal(r.level,'L'+Math.round(weighted),'Difficulty level mismatch');
  const e=r.evidence;assert(exact(e,['items','itemMix','pattern','reviewNotes'])&&Number.isInteger(e.items)&&e.items>0&&e.items<=500&&exact(e.itemMix,ITEMS)&&ITEMS.every(k=>Number.isInteger(e.itemMix[k])&&e.itemMix[k]>=0)&&ITEMS.reduce((n,k)=>n+e.itemMix[k],0)===e.items&&text(e.pattern)&&Array.isArray(e.reviewNotes)&&e.reviewNotes.length>=5&&e.reviewNotes.length<=64&&e.reviewNotes.every(n=>text(n)),'Invalid mock review evidence');
 }
 return data.reviews;
}
function loadReviews(root){
 // A separate reviewed release pointer authorizes exact evidence cohort
 // bytes. Unlisted evidence-only drafts never enable labels.
 const rel='content/mock-difficulty/reviewed-index.json';
 if(!fs.existsSync(path.join(root,rel)))return [];
 const index=JSON.parse(read(root,rel).toString('utf8'));
 assert(exact(index,['schema','kind','cohorts'])&&index.schema===1&&index.kind==='reviewed-whole-mock-difficulty-cohorts'&&Array.isArray(index.cohorts)&&index.cohorts.length>0&&index.cohorts.length<=999,'Invalid mock difficulty release pointer');
 const reviews=[],ids=new Set;
 for(const [i,ref] of index.cohorts.entries()){
  const expected=i===0?'content/mock-difficulty/reviewed-v1.json':'content/mock-difficulty/evidence/cohort'+String(i+1).padStart(2,'0')+'.json';
  assert(exact(ref,['path','sha256'])&&ref.path===expected&&hex(ref.sha256),'Invalid mock difficulty cohort pin/order');
  // A missing or stale referenced file remains pending; malformed or
  // conflicting review registries fail closed, never fall back to a label.
  if(!fs.existsSync(path.join(root,ref.path))){console.warn('Mock difficulty evidence missing: '+ref.path);continue;}
  const bytes=read(root,ref.path,16*1024*1024);
  if(digest(bytes)!==ref.sha256){console.warn('Mock difficulty evidence digest changed: '+ref.path);continue;}
  for(const review of validateReviews(JSON.parse(bytes.toString('utf8')))){
   const id=review.family+'|'+review.sourceId;assert(!ids.has(id),'Conflicting or duplicate reviewed mock identity across cohorts');ids.add(id);reviews.push(review);
  }
 }
 return reviews;
}
function verifiedSource(root,ref){const raw=read(root,ref.path);assert.equal(digest(raw),ref.sha256,'Whole-mock review source digest mismatch: '+ref.path);return raw;}
function checkMix(review,rows,difficulty){
 assert.equal(rows.length,review.evidence.items,'Whole-mock review item count mismatch');
 const mix={easy:0,medium:0,difficult:0};for(const q of rows){const level=difficulty(q);assert(ITEMS.includes(level),'Unlabelled item in reviewed mock evidence');mix[level]++}
 assert.deepEqual(mix,review.evidence.itemMix,'Whole-mock review item mix mismatch');
}
const publicLevel=r=>Object.freeze({reviewed:true,level:r.level,confidence:r.confidence});
function applyNursingReviews(root,records,{parseBank,bankSignature,questionDifficulty,countSlots},{activeDigests={},archiveManifest={}}={}){
 const byPath=new Map(records.filter(x=>x?.category==='mock').map(x=>[x.path,x]));
 for(const r of loadReviews(root).filter(x=>x.family==='nursing')){try{
  const record=byPath.get(r.sourceId);
  assert(record&&r.sourceId===r.sourcePath&&/^(?:Mock-Tests\/[^/]+|Chapters\/[^/]+\/(?:Mock-Tests|MCQs)\/[^/]+)\.md$/.test(r.sourcePath)&&r.sourceFiles.length===1,'Review does not bind an exact released Nursing mock');
  if(r.sourcePath.startsWith('Mock-Tests/'))assert.equal(r.sourceDigest,record.archived===true?archiveManifest[record.path]?.digest:activeDigests[record.path],'Reviewed Nursing release/archive digest mismatch');
  const raw=verifiedSource(root,r.sourceFiles[0]).toString('utf8'),bank=parseBank(raw);
  assert.equal(record.scoreable,r.evidence.items);assert.equal(record.slots,record.scoreable);
  assert.equal(bank.total,record.scoreable);assert.equal(bank.rejected.length,0);
  assert.equal(countSlots(raw),record.slots);assert.equal(bankSignature(bank.items),record.signature);
  checkMix(r,bank.items,questionDifficulty);record.mockDifficulty=publicLevel(r);
 }catch(error){console.warn('Mock difficulty review pending (Nursing): '+r.sourceId+' · '+error.message);}}
 return records.filter(r=>r.mockDifficulty?.reviewed===true).length;
}
function sscReviewLevels(root,data,profiles){
 const output=new Map,mocks=new Map(data.mocks.map(m=>[m.id,m])),questions=new Map(data.questions.map(q=>[q.id,q]));
 const reviews=loadReviews(root).filter(x=>x.family==='ssc');if(!reviews.length)return output;
 // build-catalog has already validated the source index and composed exact
 // schema-1 bank; independently bind each review to manifest and every batch.
 const index=JSON.parse(read(root,'content/ssc/source-index.json').toString('utf8'));
 for(const r of reviews){try{
  const mock=mocks.get(r.sourceId),profile=mock&&profiles.find(p=>p.id===mock.profileId);
  assert(mock&&profile&&/^[a-z0-9][a-z0-9-]{0,95}$/.test(r.sourceId),'Review does not bind an exact released SSC mock');
  const prefix='content/ssc/mocks/'+r.sourceId+'/',expected=[prefix+'manifest.json',...profile.subjects.map(s=>prefix+s+'.json')];
  assert.deepEqual(r.sourceFiles.map(f=>f.path),expected,'Reviewed SSC manifest/ordered section pins mismatch');
  const rows=[];
  for(const [i,ref] of r.sourceFiles.entries()){
   const rel=ref.path.slice('content/ssc/'.length),matches=(i===0?index.mockManifests:index.questionBatches).filter(x=>x.path===rel);
   assert.equal(matches.length,1);assert.equal(matches[0].sha256,ref.sha256,'SSC source index pin mismatch');
   const value=JSON.parse(verifiedSource(root,ref).toString('utf8'));
   if(i===0){assert.equal(matches[0].count,1);assert.deepEqual(value,mock,'Reviewed SSC manifest changed');}
   else{assert(Array.isArray(value)&&value.length===profile.counts[i-1]&&matches[0].count===value.length,'Reviewed SSC section count mismatch');for(const q of value){assert(q.mockId===mock.id&&q.purpose==='mock');assert.deepEqual(q,questions.get(q.id),'Reviewed SSC question changed');rows.push(q)}}
  }
  assert.deepEqual(rows.map(q=>q.id),mock.questionIds,'Reviewed SSC ordered membership mismatch');
  checkMix(r,rows,q=>q.difficulty);output.set(mock.id,publicLevel(r));
 }catch(error){console.warn('Mock difficulty review pending (SSC): '+r.sourceId+' · '+error.message);}}
 return output;
}
module.exports={validateReviews,loadReviews,applyNursingReviews,sscReviewLevels};
