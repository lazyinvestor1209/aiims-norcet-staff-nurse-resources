'use strict';
// Admission of transparent, review-pinned chapter-practice reuse. Existing
// papers are unchanged. Source snapshots are editorial evidence, not another bank.
const {createHash}=require('node:crypto');
const {practiceKey}=require('./routine.js');
const {questionDifficulty}=require('./quiz.js');
const sha=s=>createHash('sha256').update(s,'utf8').digest('hex');
const hash=(s)=>typeof s==='string'&&/^[a-f0-9]{64}$/.test(s);
const git=(s)=>typeof s==='string'&&/^[a-f0-9]{40}$/.test(s);
const norm=s=>String(s).normalize('NFKC').toLowerCase().replace(/[^\p{L}\p{N}]+/gu,' ').trim();
const exactCore=q=>JSON.stringify([q.stem,q.options,q.key]);
const questionDigest=q=>sha(JSON.stringify([q.id,q.stem,q.extra,q.options,q.key,q.explanation]));
const sourcePathOK=p=>typeof p==='string'&&/^Chapters\/[A-Za-z0-9-]+\/MCQs\/[A-Za-z0-9][A-Za-z0-9._-]*\.md$/.test(p)&&!/(?:draft|hold|candidate|checkpoint|mock|imported|index|starter|pyq|previous[-_]?year|past[-_]?paper|memory[-_]?based|reported[-_]?exam)/i.test(p.split('/').at(-1));
function validateComposite(entry,path,approvedDigest,bank,sourceLookup,chapterMockStems){
 const fail=why=>{throw Error(path+': composite provenance: '+why)};
 if(!entry||entry.schema!==1||!git(entry.sourceCommit)||entry.paperDigest!==approvedDigest||
    !Array.isArray(entry.reused)||entry.reused.length!==128||
    !Array.isArray(entry.fresh)||entry.fresh.length!==32||
    !hash(entry.reviewDigest)||entry.reviewDigest!==sha(JSON.stringify([entry.reused,entry.fresh]))||!Array.isArray(bank.items)||bank.items.length!==160)fail('Expected exact reviewed 128 reused and 32 fresh entries');
 const fullKeys=Array.from({length:4},()=>({A:0,B:0,C:0,D:0}));
 for(const [i,q] of bank.items.entries()){
  if(!Object.hasOwn(fullKeys[0],q.key))fail('Invalid full-section answer key');
  fullKeys[Math.floor(i/40)][q.key]++;
 }
 if(fullKeys.some(k=>Object.values(k).some(n=>n!==10)))fail('Full sectional answer-key distribution must be A-D10 each');
 const positions=new Map(),sourceKeys=new Set(),keys=Array.from({length:4},()=>({A:0,B:0,C:0,D:0})),counts={easy:0,medium:0,difficult:0},sections=Array.from({length:4},()=>({easy:0,medium:0,difficult:0}));
 for(const row of entry.reused){
  if(!row||!Number.isSafeInteger(row.position)||row.position<1||row.position>160||positions.has(row.position)||!sourcePathOK(row.sourcePath)||
     !git(row.sourceBlob)||!git(row.reviewEvidenceBlob)||!hash(row.sourceFileDigest)||!hash(row.sourceQuestionDigest)||!hash(row.mockRationaleDigest)||typeof row.sourceId!=='string'||
     !['easy','medium','difficult'].includes(row.difficulty)||typeof row.sourcePracticeKey!=='string'||sourceKeys.has(row.sourcePracticeKey)||
     typeof row.reviewer!=='string'||!row.reviewer.trim()||!Array.isArray(row.primaryReferences)||!row.primaryReferences.length||row.primaryReferences.some(u=>typeof u!=='string'||!/^https:\/\/[^\s]+$/.test(u)))fail('Malformed or repeated reused source record');
  const item=bank.items[row.position-1],source=sourceLookup(row);
  if(!source||!source.q||source.category!=='mcq'||!source.reviewable||source.active!==true||source.blob!==row.sourceBlob||source.digest!==row.sourceFileDigest||
     questionDigest(source.q)!==row.sourceQuestionDigest||source.q.id!==row.sourceId||
     practiceKey(source.q)!==row.sourcePracticeKey||practiceKey(item)!==row.sourcePracticeKey||
     exactCore(source.q)!==exactCore(item)||questionDifficulty(source.q)!==row.difficulty||
     questionDifficulty(item)!==row.difficulty||sha(item.explanation)!==row.mockRationaleDigest)fail('Source bytes, item identity, key, rationale or difficulty mismatch');
  const chapter=row.sourcePath.split('/')[1],match=[...item.extra.matchAll(/^\s*(?:\*\*)?Chapter(?:\*\*)?\s*:\s*(?:\*\*)?\s*([A-Za-z0-9-]+)\s*$/gm)];
  if(chapter==='General-Knowledge-and-Aptitude'||match.length!==1||match[0][1]!==chapter||chapterMockStems.has(norm(item.stem)))fail('Wrong chapter or repeated existing chapter-mock objective');
  positions.set(row.position,{reused:true,active:true,key:row.sourcePracticeKey});sourceKeys.add(row.sourcePracticeKey);
  counts[row.difficulty]++;sections[Math.floor((row.position-1)/40)][row.difficulty]++;keys[Math.floor((row.position-1)/40)][item.key]++;
 }
 for(const row of entry.fresh){
  if(!row||!Number.isSafeInteger(row.position)||row.position<1||row.position>160||positions.has(row.position)||
     !hash(row.questionDigest)||!git(row.reviewEvidenceBlob)||!git(row.sourceEvidenceBlob)||!hash(row.sourceQuestionDigest)||typeof row.reviewer!=='string'||!row.reviewer.trim()||row.questionDigest!==questionDigest(bank.items[row.position-1]))fail('Malformed or unreviewed fresh item');
  positions.set(row.position,{reused:false});
 }
 if(positions.size!==160||counts.easy!==52||counts.medium!==52||counts.difficult!==24||
    sections.some(s=>s.easy!==13||s.medium!==13||s.difficult!==6)||keys.some(k=>Object.values(k).some(n=>n!==8)))fail('Reused difficulty and key allocation must be 13/13/6 and A–D8 each per section');
 return {positions,reused:128,newQuestions:32,activeReuse:[...positions.values()].filter(v=>v.reused&&v.active).length};
}
module.exports={validateComposite,sourcePathOK,questionDigest,exactCore,sha};
