'use strict';
// Offline deterministic assembly of an editor-approved evidence packet.
// Reads caller-supplied JSON; emits a candidate paper + manifest to stdout.
// It never modifies an active release, a source bank, a learner record, or Git.
const fs=require('node:fs');
const assert=require('node:assert/strict');
const {parseBank,questionDifficulty}=require('../../website/quiz.js');
const {practiceKey}=require('../../website/routine.js');
const {sha,questionDigest,exactCore}=require('../../website/master-composite.cjs');
const letters=['A','B','C','D'];
const norm=s=>String(s).normalize('NFKC').toLowerCase().replace(/[^\p{L}\p{N}]+/gu,' ').trim();
const hex=(s,n)=>typeof s==='string'&&s.length===n&&/^[0-9a-f]+$/.test(s);
const clean=s=>typeof s==='string'&&s.trim()===s&&s.length>0&&!/[\r\n\x00-\x1f]/.test(s);
const reference=u=>{try{const x=new URL(u);return typeof u==='string'&&x.protocol==='https:'&&!x.username&&!x.password&&!/[\s<>"']/.test(u)}catch{return false}};
function assemble(packet){
 assert(packet?.schema===1&&hex(packet.sourceCommit,40)&&Number.isSafeInteger(packet.paperNumber)&&packet.paperNumber>=12&&packet.paperNumber<=100,'Invalid assembly packet');
 assert(Array.isArray(packet.sections)&&packet.sections.length===4,'Exactly four 40-question sections required');
 const seen=new Set(),coverage=new Set(),reused=[],fresh=[],expected=[],blocks=[];
 for(const section of packet.sections){
  assert(Array.isArray(section)&&section.length===40,'Invalid section length');
  const balance={easy:0,medium:0,difficult:0},reuseBalance={easy:0,medium:0,difficult:0},keys={A:0,B:0,C:0,D:0},reuseKeys={A:0,B:0,C:0,D:0};
  for(const row of section){
   assert(row&&['reuse','fresh'].includes(row.kind)&&clean(row.reviewer)&&hex(row.reviewEvidenceBlob,40),'Independent review evidence required');
   const q=row.question,d=row.difficulty;
   assert(clean(q.stem)&&Array.isArray(q.options)&&q.options.length===4&&q.options.every(clean)&&letters.includes(q.key),'Invalid reviewed item');
   assert(/^[A-Za-z0-9-]+$/.test(row.chapter)&&row.chapter!=='General-Knowledge-and-Aptitude'&&Object.hasOwn(balance,d),'Invalid chapter or difficulty');
   assert(Array.isArray(row.primaryReferences)&&row.primaryReferences.length&&row.primaryReferences.every(reference),'Verified clinical reference required');
   assert(row.optionRationales&&letters.every(k=>clean(row.optionRationales[k])),'Four single-paragraph reviewed English rationales required');
   const stem=norm(q.stem);assert(stem&&!seen.has(stem),'Repeated stem in composite candidate');seen.add(stem);coverage.add(row.chapter);balance[d]++;keys[q.key]++;
   const position=expected.length+1,explanation=['Correct answer: '+q.key,'',...letters.map(k=>'- '+k+'. '+row.optionRationales[k]),'',...row.primaryReferences.map((u,i)=>'Clinical reference '+(i+1)+': [Source](<'+u+'>)')].join('\n');
   blocks.push(['## Q'+position+'. '+q.stem,'Chapter: '+row.chapter,'Difficulty: '+d[0].toUpperCase()+d.slice(1),'','- A. '+q.options[0],'- B. '+q.options[1],'- C. '+q.options[2],'- D. '+q.options[3],'','<details><summary>Answer</summary>','',explanation,'','</details>',''].join('\n'));
   if(row.kind==='reuse'){
    assert(hex(row.sourceBlob,40)&&hex(row.sourceFileDigest,64)&&hex(row.sourceQuestionDigest,64)&&questionDigest(q)===row.sourceQuestionDigest&&questionDifficulty(q)===d,'Source question bytes or difficulty changed');
    assert(typeof row.sourcePath==='string'&&row.sourceId===q.id,'Exact original source identity required');
    reuseBalance[d]++;reuseKeys[q.key]++;
    reused.push({position,sourcePath:row.sourcePath,sourceId:row.sourceId,sourceBlob:row.sourceBlob,sourceFileDigest:row.sourceFileDigest,sourceQuestionDigest:row.sourceQuestionDigest,sourcePracticeKey:practiceKey(q),mockRationaleDigest:sha(explanation),difficulty:d,reviewer:row.reviewer,reviewEvidenceBlob:row.reviewEvidenceBlob,primaryReferences:row.primaryReferences});
   }else {
    assert(hex(row.sourceEvidenceBlob,40)&&hex(row.sourceQuestionDigest,64)&&questionDigest(q)===row.sourceQuestionDigest&&questionDifficulty(q)===d,'Fresh exact reviewed source evidence required');
    fresh.push({position,reviewer:row.reviewer,reviewEvidenceBlob:row.reviewEvidenceBlob,sourceEvidenceBlob:row.sourceEvidenceBlob,sourceQuestionDigest:row.sourceQuestionDigest});
   }
   expected.push({q,explanation});
  }
  assert.deepEqual(balance,{easy:16,medium:16,difficult:8});assert.deepEqual(reuseBalance,{easy:13,medium:13,difficult:6});assert.deepEqual(keys,{A:10,B:10,C:10,D:10});assert.deepEqual(reuseKeys,{A:8,B:8,C:8,D:8});
 }
 assert.equal(coverage.size,35,'Expected all nursing chapter scopes; exact curriculum IDs rechecked by publisher');
 assert.equal(reused.length,128);assert.equal(fresh.length,32);
 const n=String(packet.paperNumber).padStart(3,'0'),paperPath='Mock-Tests/NORCET-Mains-Test-Series-'+n+'-160.md';
 const markdown='# NORCET Mains — Full Mock '+n+'\n\nOriginal independent nursing practice simulation. 160 questions, 180 minutes, four sections of 40 questions with 45 minutes each. Scoring: +1 correct, −1/3 incorrect, 0 unattempted. 128 existing reviewed chapter-practice questions and 32 newly authored reviewed questions. Reused questions are not counted as new unique inventory. This is not an official past paper.\n\n'+blocks.join('\n');
 const bank=parseBank(markdown);assert.equal(bank.total,160);assert.equal(bank.rejected.length,0);assert.equal(bank.items.length,160);
 for(const [i,item] of bank.items.entries()){assert.equal(exactCore(item),exactCore(expected[i].q));assert.equal(item.explanation,expected[i].explanation)}
 for(const row of fresh)row.questionDigest=questionDigest(bank.items[row.position-1]);
 const manifest={schema:1,sourceCommit:packet.sourceCommit,paperDigest:sha(markdown),reused,fresh,reviewDigest:sha(JSON.stringify([reused,fresh]))};
 return {paperPath,markdown,manifest,signature:require('../../website/quiz.js').bankSignature(bank.items)};
}
if(require.main===module){const data=JSON.parse(fs.readFileSync(0,'utf8'));process.stdout.write(JSON.stringify(assemble(data),null,2)+'\n')}
module.exports={assemble};
