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
  assert(['nursing','ssc','railway'].includes(r.family)&&text(r.sourceId,400)&&safePath(r.sourcePath)&&hex(r.sourceDigest)&&LEVELS.includes(r.level)&&['medium','high'].includes(r.confidence),'Invalid whole-mock review identity');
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
// Existing master review cohorts (v1+) explicitly cover NORCET Mains at
// this exact official-profile simulation. Changed timing or marking voids
// the editorial level, even when the raw question source is unchanged.
// A future different reviewed stage requires its own explicit profile pin.
const REVIEWED_NURSING_MASTER=Object.freeze({id:'norcet-mains-practice',questions:160,nursing:160,general:0,minutes:180,sections:4,sectionQuestions:40,sectionMinutes:45,correctMarks:1,penalty:1/3});
function verifyNursingMasterProfile(record,profiles){
 assert.equal(record.profile,REVIEWED_NURSING_MASTER.id,'Reviewed Nursing profile ID changed');
 const profile=profiles[record.profile];assert(profile,'Reviewed Nursing profile missing');
 const {id,questions,nursing,general,minutes,sections,sectionQuestions,sectionMinutes,penalty}=profile;
 assert.deepEqual({id,questions,nursing,general,minutes,sections,sectionQuestions,sectionMinutes,correctMarks:profile.correctMarks??1,penalty},REVIEWED_NURSING_MASTER,'Reviewed Nursing master profile changed');
}
function applyNursingReviews(root,records,{parseBank,bankSignature,questionDifficulty,countSlots},{activeDigests={},archiveManifest={},profiles={}}={}){
 // Fresh build records must not inherit a rating from an earlier invocation.
 for(const record of records)if(record&&Object.hasOwn(record,'mockDifficulty'))delete record.mockDifficulty;
 const byPath=new Map(records.filter(x=>x?.category==='mock').map(x=>[x.path,x]));
 for(const r of loadReviews(root).filter(x=>x.family==='nursing')){try{
  const record=byPath.get(r.sourceId);
  assert(record&&r.sourceId===r.sourcePath&&/^(?:Mock-Tests\/[^/]+|Chapters\/[^/]+\/(?:Mock-Tests|MCQs)\/[^/]+)\.md$/.test(r.sourcePath)&&r.sourceFiles.length===1,'Review does not bind an exact released Nursing mock');
  if(r.sourcePath.startsWith('Mock-Tests/')){assert.equal(r.sourceDigest,record.archived===true?archiveManifest[record.path]?.digest:activeDigests[record.path],'Reviewed Nursing release/archive digest mismatch');verifyNursingMasterProfile(record,profiles)}
  const raw=verifiedSource(root,r.sourceFiles[0]).toString('utf8'),bank=parseBank(raw);
  assert.equal(record.scoreable,r.evidence.items);assert.equal(record.slots,record.scoreable);
  assert.equal(bank.total,record.scoreable);assert.equal(bank.rejected.length,0);
  assert.equal(countSlots(raw),record.slots);assert.equal(bankSignature(bank.items),record.signature);
  checkMix(r,bank.items,questionDifficulty);record.mockDifficulty=publicLevel(r);
 }catch(error){console.warn('Mock difficulty review pending (Nursing): '+r.sourceId+' · '+String(error.message).split('\n')[0].slice(0,160));}}
 return records.filter(r=>r.mockDifficulty?.reviewed===true).length;
}
// Exact reviewed SSC time/marking profiles; the manifest pins overall
// timing, but sectional timing may otherwise change in the runtime registry.
// A new profile/stage requires explicit review before publishing its level.
const REVIEWED_SSC_PROFILES=Object.freeze({
  "cgl-2026-tier1": "9aea69d15ba60b15501b7885f1ece4ec9a4360e54ba656adb8df2f376060e620",
  "chsl-2026-tier1": "b7a6a634cd9b7dc080aa922043db089b3ba6290e199860c5b86de7c3637210b8",
  "mts-2025-cbe": "1834d70cef41f0049d57a9ebdc26bdd6be89da49ce2f701f369f0f30f8e58bad",
  "cpo-2026-paper1": "0afefd4e002f58e4e36128168aa66704517144f1aa786e1784f83f78633bfc13"
});
function sscReviewLevels(root,data,profiles){
 const output=new Map,mocks=new Map(data.mocks.map(m=>[m.id,m])),questions=new Map(data.questions.map(q=>[q.id,q]));
 const reviews=loadReviews(root).filter(x=>x.family==='ssc');if(!reviews.length)return output;
 // build-catalog has already validated the source index and composed exact
 // schema-1 bank; independently bind each review to manifest and every batch.
 const index=JSON.parse(read(root,'content/ssc/source-index.json').toString('utf8'));
 for(const r of reviews){try{
  const mock=mocks.get(r.sourceId),profile=mock&&profiles.find(p=>p.id===mock.profileId);
  assert(mock&&profile&&/^[a-z0-9][a-z0-9-]{0,95}$/.test(r.sourceId),'Review does not bind an exact released SSC mock');
  assert.equal(digest(Buffer.from(JSON.stringify(profile),'utf8')),REVIEWED_SSC_PROFILES[mock.profileId],'Reviewed SSC timed profile changed or not yet pinned');
  const S=require('../website/ssc-catalog.js'),prefix='content/ssc/mocks/'+r.sourceId+'/',localized=Object.hasOwn(mock,'languages');
  if(localized)assert.deepEqual(mock.languages,S.presentationLanguages,'Invalid reviewed SSC language policy');
  const eligible=localized?profile.subjects.filter(subject=>S.hindiSubject(profile.id,subject)):[];
  const basePaths=[prefix+'manifest.json',...profile.subjects.map(s=>prefix+s+'.json')],expected=[...basePaths,...eligible.map(s=>prefix+'locales/hi/'+s+'.json')];
  assert.deepEqual(r.sourceFiles.map(f=>f.path),expected,'Reviewed SSC manifest/ordered section/locale pins mismatch');
  const rows=[],sectionMembership=[],sections=new Map();
  for(const [i,ref] of r.sourceFiles.slice(0,basePaths.length).entries()){
   const rel=ref.path.slice('content/ssc/'.length),matches=(i===0?index.mockManifests:index.questionBatches).filter(x=>x.path===rel);
   assert.equal(matches.length,1);assert.equal(matches[0].sha256,ref.sha256,'SSC source index pin mismatch');
   const value=JSON.parse(verifiedSource(root,ref).toString('utf8'));
   if(i===0){assert.equal(matches[0].count,1);assert.deepEqual(value,mock,'Reviewed SSC manifest changed');}
   else{assert(Array.isArray(value)&&value.length===profile.counts[i-1]&&matches[0].count===value.length,'Reviewed SSC section count mismatch');const ids=new Set(value.map(q=>q.id));assert.equal(ids.size,value.length,'Reviewed SSC duplicate section IDs');sectionMembership.push(ids);const subject=profile.subjects[i-1];sections.set(subject,{rows:value,ref:matches[0]});for(const q of value){assert(q.mockId===mock.id&&q.purpose==='mock'&&!Object.hasOwn(q,'localization'));const joined=questions.get(q.id);assert(joined,'Reviewed SSC question missing');if(eligible.includes(subject)){const {localization,...original}=joined;assert.deepEqual(q,original,'Reviewed SSC authored English question changed');assert(S.reviewedHindi(joined),'Reviewed SSC locale missing or changed')}else assert.deepEqual(q,joined,'Reviewed SSC question changed');rows.push(q)}}
  }
  for(const [i,subject] of eligible.entries()){
   const pin=r.sourceFiles[basePaths.length+i],rel=pin.path.slice('content/ssc/'.length),refs=(index.localizationBatches??[]).filter(x=>x.path===rel),section=sections.get(subject);
   assert.equal(refs.length,1,'Reviewed SSC locale reference missing or duplicate');const ref=refs[0];
   assert.equal(ref.sha256,pin.sha256,'Reviewed SSC locale digest pin mismatch');
   assert.equal(ref.sourcePath,section.ref.path,'Reviewed SSC locale source identity mismatch');assert.equal(ref.sourceSha256,section.ref.sha256,'Reviewed SSC locale source digest mismatch');
   assert.equal(ref.count,section.rows.length,'Reviewed SSC locale count mismatch');
   const translated=JSON.parse(verifiedSource(root,pin).toString('utf8'));assert(Array.isArray(translated)&&translated.length===section.rows.length,'Reviewed SSC locale inventory mismatch');
   for(let j=0;j<translated.length;j++){const h=translated[j],q=section.rows[j],joined=questions.get(q.id);
    assert(h.id===q.id&&h.language==='hi'&&h.reviewed===true&&h.answer===q.answer,'Reviewed SSC locale identity/review/answer mismatch');
    assert.deepEqual(joined.localization,{hi:{reviewed:true,sourceSignature:S.localizationSignature(q),text:h.text,options:h.options,answer:h.answer,optionRationales:h.optionRationales,rationale:h.rationale}},'Reviewed SSC joined locale changed');
   }
  }
  const byId=new Map(rows.map(q=>[q.id,q]));
  assert.equal(byId.size,rows.length,'Reviewed SSC duplicate source IDs');
  assert.equal(mock.questionIds.length,rows.length,'Reviewed SSC manifest count mismatch');
  assert.equal(new Set(mock.questionIds).size,rows.length,'Reviewed SSC duplicate manifest IDs');
  // The exact pinned manifest is the authoritative presentation order. Some
  // authored batches are stored in ID order instead of within-section order.
  let offset=0;
  for(const [i,ids] of sectionMembership.entries()){
   const ordered=mock.questionIds.slice(offset,offset+profile.counts[i]);
   assert.equal(ordered.length,ids.size);assert(ordered.every(id=>ids.has(id)),'Reviewed SSC ordered section membership mismatch');
   offset+=ordered.length;
  }
  assert.equal(offset,rows.length);
  checkMix(r,mock.questionIds.map(id=>byId.get(id)),q=>q.difficulty);output.set(mock.id,publicLevel(r));
 }catch(error){console.warn('Mock difficulty review pending (SSC): '+r.sourceId+' · '+String(error.message).split('\n')[0].slice(0,160));}}
 return output;
}
module.exports={validateReviews,loadReviews,applyNursingReviews,sscReviewLevels};
