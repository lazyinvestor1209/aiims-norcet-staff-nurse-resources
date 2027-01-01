'use strict';
// Classification of the exact held DSSSB evidence pair, never source admission.
// Draft JS is hashed as bytes, never required or executed by the build.
const {createHash}=require('node:crypto');
const PREFIX='Drafts/Nursing/DSSSB/2026-70-26/mock-001/';
const REVIEW='review-2027-01-01.json',ORDER='answer-order-review.json',VERIFIER='verify-held.cjs';
const SECTIONS=[['general-awareness',20,'en_hi'],['reasoning',20,'en_hi'],['quant',20,'en_hi'],['hindi-language',20,'hi_only'],['english-language',20,'en_only'],['nursing',100,'en_hi']];
const PIN_NAMES=['manifest.json',...SECTIONS.map(([id])=>id+'.json'),ORDER,VERIFIER];
const REVIEW_KEYS=['schema','state','date','independentReview','reviewedAgainstMain','priorHeldSourceCommit','officialPattern','officialPreviousPapers','corpusScreen','questionRevisions','numericStyleOnly','answerOrder','reviewCoverage','releaseGates','sha256Pins'];
const ORDER_KEYS=['schema','state','seedLabel','count','keyCounts','changedKeyCount','records'];
const exact=(v,keys)=>v!==null&&typeof v==='object'&&!Array.isArray(v)&&Object.keys(v).length===keys.length&&keys.every(k=>Object.hasOwn(v,k));
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const sha256=b=>createHash('sha256').update(b).digest('hex');
const sha40=x=>typeof x==='string'&&/^[a-f0-9]{40}$/.test(x);
const sha64=x=>typeof x==='string'&&/^[a-f0-9]{64}$/.test(x);
const cmp=(a,b)=>{const x=[...a].map(c=>c.codePointAt(0)),y=[...b].map(c=>c.codePointAt(0));for(let i=0;i<Math.min(x.length,y.length);i++)if(x[i]!==y[i])return x[i]-y[i];return x.length-y.length};
function semanticSha(q){
 const out={};
 for(const l of Object.keys(q.locales).sort()){const v=q.locales[l];out[l]={answer:v.options[q.answer],pairs:v.options.map((o,j)=>[o,v.optionRationales[j]]).sort((a,b)=>cmp(a[0],b[0])||cmp(a[1],b[1])),text:v.text};}
 return sha256(Buffer.from(JSON.stringify(out),'utf8'));
}
const digits=s=>(s.match(/\d+(?:[.,]\d+)*/g)||[]).sort();
function fail(reason){throw Error('Invalid held DSSSB evidence: '+reason)}
function verifyHeldDsssbEvidence(prefix,d,tracked,get,read){
 // Older held content without either receipt remains subject to its original
 // manifest/section checks; unbound or new arbitrary JSON still fails closed.
 if(d.reviewEvidence===undefined){
  if(tracked.has(prefix+REVIEW)||tracked.has(prefix+ORDER))fail('unbound evidence');
  return false;
 }
 if(prefix!==PREFIX||d.reviewEvidence!==REVIEW||d.kind!=='held-original-exam-practice'||d.releaseState!=='held'||d.complete!==false||d.profileId!=='dsssb-2026-70-26'||d.id!=='dsssb-2026-70-26-mock-001'||d.questionsAuthored!==200||d.questionsRequired!==200||d.minutes!==120||d.correctMarks!==1||d.penalty!==0.25||d.blankMarks!==0||!same(d.languageModes,['en','hi','bilingual_en_hi']))fail('manifest identity or held state');
 if(!Array.isArray(d.sections)||d.sections.length!==6||!Array.isArray(d.questionIds)||d.questionIds.length!==200||new Set(d.questionIds).size!==200)fail('manifest count');
 for(let i=0;i<SECTIONS.length;i++){const [id,n,policy]=SECTIONS[i],s=d.sections[i];if(s.id!==id||s.authored!==n||s.required!==n||s.languagePolicy!==policy||s.file!==id+'.json')fail('manifest section');}
 if(!tracked.has(prefix+REVIEW)||!tracked.has(prefix+ORDER))fail('missing tracked receipt');
 const review=get(prefix+REVIEW),proof=get(prefix+ORDER);
 if(!exact(review,REVIEW_KEYS)||review.schema!==1||review.state!=='held'||review.date!=='2027-01-01'||!sha40(review.reviewedAgainstMain)||!sha40(review.priorHeldSourceCommit)||!exact(review.sha256Pins,PIN_NAMES)||!Array.isArray(review.releaseGates)||!review.releaseGates.length||typeof review.independentReview!=='string'||!review.independentReview.includes('not an external human'))fail('review receipt schema');
 for(const name of PIN_NAMES){if(!tracked.has(prefix+name)||!sha64(review.sha256Pins[name])||sha256(read(prefix+name))!==review.sha256Pins[name])fail('source pin '+name);}
 if(!exact(proof,ORDER_KEYS)||proof.schema!==1||proof.state!=='held'||proof.seedLabel!=='dsssb:70-26:m001:nursing:balanced-answer-order:v1'||proof.count!==100||!same(proof.keyCounts,[25,25,25,25])||!Array.isArray(proof.records)||proof.records.length!==100)fail('order receipt schema');
 const ids=[],keySequence=[],oldKeys=[0,0,0,0],counts={easy:0,medium:0,difficult:0};
 for(const [id,n,policy] of SECTIONS){
  const rows=get(prefix+id+'.json'),keys=[0,0,0,0],locales=policy==='en_hi'?['en','hi']:policy==='hi_only'?['hi']:['en'];
  if(!Array.isArray(rows)||rows.length!==n)fail('section count '+id);
  for(let i=0;i<rows.length;i++){
   const q=rows[i];ids.push(q.id);const code={'general-awareness':'g',reasoning:'r',quant:'q','hindi-language':'h','english-language':'e',nursing:'n'}[id];if(q.id!=='dsssb:70-26:m001:'+code+String(i+1).padStart(id==='nursing'?3:2,'0'))fail('stable question ID');
   if(q.section!==id||q.origin!=='original'||q.reviewStatus!=='held-independent-review-pending'||q.languagePolicy!==policy||!Number.isInteger(q.answer)||q.answer<0||q.answer>3||!Object.hasOwn(counts,q.difficulty)||!exact(q.locales,locales))fail('held row '+q.id);
   counts[q.difficulty]++;keys[q.answer]++;
   for(const l of locales){const v=q.locales[l];if(typeof v.text!=='string'||!v.text.trim()||!Array.isArray(v.options)||v.options.length!==4||new Set(v.options).size!==4||v.options.some(x=>typeof x!=='string'||!x.trim())||!Array.isArray(v.optionRationales)||v.optionRationales.length!==4||v.optionRationales.some(x=>typeof x!=='string'||!x.trim()))fail('locale content '+q.id);const expected=v.optionRationales.map((x,j)=>'ABCD'[j]+'. '+(l==='en'?(j===q.answer?'Correct':'Incorrect'):(j===q.answer?'सही':'गलत'))+(l==='en'?': ':'। ')+x).join('\n\n');if(v.rationale!==expected)fail('rationale map '+q.id);}
   if(policy==='en_hi'){const en=q.locales.en,hi=q.locales.hi;if(!same(digits(en.text),digits(hi.text))||en.options.some((o,j)=>!same(digits(o),digits(hi.options[j]))))fail('numeric parity '+q.id);}
   if(id==='nursing'){
    keySequence.push(q.answer);const r=proof.records[i],style=q.id==='dsssb:70-26:m001:n056'||q.id==='dsssb:70-26:m001:n058';
    const rk=['id','oldKey','newKey','newToOld','semanticSha256',...(style?['numericStyleOnly']:[])];
    if(!exact(r,rk)||r.id!==q.id||r.newKey!==q.answer||!Number.isInteger(r.oldKey)||r.oldKey<0||r.oldKey>3||!Array.isArray(r.newToOld)||!same([...r.newToOld].sort(),[0,1,2,3])||r.newToOld[q.answer]!==r.oldKey||!sha64(r.semanticSha256)||semanticSha(q)!==r.semanticSha256||style&&r.numericStyleOnly!==(q.id.endsWith('056')?'सात → 7 (same age)':'दस → 10 (same age)'))fail('order semantic mapping '+q.id);oldKeys[r.oldKey]++;
   }
  }
  if(!same(keys,id==='nursing'?[25,25,25,25]:[5,5,5,5]))fail('key balance '+id);
 }
 if(!same(oldKeys,[25,25,25,25])||!same(ids,d.questionIds)||!same(counts,{easy:52,medium:130,difficult:18})||proof.changedKeyCount!==72||proof.records.filter(r=>r.oldKey!==r.newKey).length!==proof.changedKeyCount)fail('identity/difficulty or changed-key evidence');
 if(keySequence.some((v,i)=>i+2<keySequence.length&&v===keySequence[i+1]&&v===keySequence[i+2]))fail('predictable answer run');
 for(let i=0;i+11<keySequence.length;i++){const a=keySequence.slice(i,i+4).join('');if(a===keySequence.slice(i+4,i+8).join('')&&a===keySequence.slice(i+8,i+12).join(''))fail('predictable answer cycle');}
 return true;
}
module.exports={PREFIX,REVIEW,ORDER,VERIFIER,SECTIONS,PIN_NAMES,semanticSha,verifyHeldDsssbEvidence};
