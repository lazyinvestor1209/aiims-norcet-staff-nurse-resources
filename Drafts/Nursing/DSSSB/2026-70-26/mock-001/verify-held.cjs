'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const read=n=>JSON.parse(fs.readFileSync(path.join(__dirname,n),'utf8'));
const m=read('manifest.json'),ids=new Set(),stems=new Set(),localeStems={en:new Set(),hi:new Set()},mix={easy:0,medium:0,difficult:0};
const ordering=read('answer-order-review.json'),nursingRows=read('nursing.json');
const review=read('review-2027-01-01.json');assert.equal(review.state,'held');assert.equal(m.reviewEvidence,'review-2027-01-01.json');
const pinned=['manifest.json','general-awareness.json','reasoning.json','quant.json','hindi-language.json','english-language.json','nursing.json','verify-held.cjs','answer-order-review.json'];
assert.deepEqual(Object.keys(review.sha256Pins).sort(),[...pinned].sort());for(const name of pinned)assert.equal(crypto.createHash('sha256').update(fs.readFileSync(path.join(__dirname,name))).digest('hex'),review.sha256Pins[name],name+' evidence pin mismatch');
assert.equal(ordering.state,'held');assert.equal(ordering.count,100);assert.equal(ordering.records.length,100);assert.deepEqual(ordering.keyCounts,[25,25,25,25]);
const cmp=(a,b)=>{const x=[...a].map(c=>c.codePointAt(0)),y=[...b].map(c=>c.codePointAt(0));for(let i=0;i<Math.min(x.length,y.length);i++){if(x[i]!==y[i])return x[i]-y[i]}return x.length-y.length};
const semanticSha=q=>{const d={};for(const l of Object.keys(q.locales).sort()){const v=q.locales[l];d[l]={answer:v.options[q.answer],pairs:v.options.map((o,j)=>[o,v.optionRationales[j]]).sort((a,b)=>cmp(a[0],b[0])||cmp(a[1],b[1])),text:v.text};}return crypto.createHash('sha256').update(JSON.stringify(d),'utf8').digest('hex')};
const keySequence=nursingRows.map(q=>q.answer);
assert.ok(!keySequence.some((v,i)=>i+2<keySequence.length&&v===keySequence[i+1]&&v===keySequence[i+2]),'Predictable nursing answer run');
for(let i=0;i+11<keySequence.length;i++){const a=keySequence.slice(i,i+4).join('');assert.ok(!(a===keySequence.slice(i+4,i+8).join('')&&a===keySequence.slice(i+8,i+12).join('')),'Predictable nursing four-position answer cycle')}
for(let i=0;i<nursingRows.length;i++){const q=nursingRows[i],r=ordering.records[i];assert.equal(r.id,q.id);assert.equal(r.newKey,q.answer);assert.deepEqual([...r.newToOld].sort(),[0,1,2,3]);assert.equal(r.newToOld[q.answer],r.oldKey);assert.equal(semanticSha(q),r.semanticSha256);}
assert.equal(ordering.changedKeyCount,ordering.records.filter(r=>r.newKey!==r.oldKey).length);
const numericTokens=s=>(s.match(/\d+(?:[.,]\d+)*/g)||[]).sort();
assert.equal(m.releaseState,'held');assert.equal(m.complete,false);assert.equal(m.questionsRequired,200);assert.equal(m.questionsAuthored,200);
assert.equal(m.sections.reduce((a,s)=>a+s.required,0),200);
assert.equal(m.sections.reduce((a,s)=>a+s.authored,0),200);
for(const s of m.sections){
 if(!s.file){assert.equal(s.authored,0);continue}
 const questions=read(s.file);assert.equal(questions.length,s.authored);if(s.id==='nursing'){assert.equal(s.required,100);assert.equal(s.authored,100)}else assert.equal(s.authored,s.required);
 const keys=[0,0,0,0];for(const q of questions){
  assert.equal(q.section,s.id);assert.equal(q.source.examPattern,m.patternReference);assert.equal(q.origin,'original');assert.equal(q.languagePolicy,s.languagePolicy);assert.equal(q.reviewStatus,'held-independent-review-pending');assert.match(q.id,/^dsssb:70-26:m001:(?:[grqhe]\d{2}|n\d{3})$/);
  assert.ok(!ids.has(q.id));ids.add(q.id);assert.ok(Object.hasOwn(mix,q.difficulty));mix[q.difficulty]++;
  assert.ok(Number.isInteger(q.answer)&&q.answer>=0&&q.answer<4);keys[q.answer]++;
  const stem=(q.locales.en||q.locales.hi).text.toLowerCase().normalize('NFKC').replace(/[^\p{L}\p{N}]/gu,'');assert.ok(stem&&!stems.has(stem));stems.add(stem);
  assert.deepEqual(Object.keys(q.locales).sort(),s.languagePolicy==='en_hi'?['en','hi']:s.languagePolicy==='hi_only'?['hi']:['en']);for(const [l,v] of Object.entries(q.locales)){
   assert.ok(v.text.trim());const localeStem=v.text.toLowerCase().normalize('NFKC').replace(/[^\p{L}\p{N}]/gu,'');assert.ok(localeStem&&!localeStems[l].has(localeStem));localeStems[l].add(localeStem);if(l==='hi')assert.match(v.text,/[\u0900-\u097f]/u);
   assert.equal(v.options.length,4);assert.equal(new Set(v.options).size,4);assert.ok(v.options.every(x=>x.trim()));
   assert.equal(v.optionRationales.length,4);assert.ok(v.optionRationales.every(x=>x.trim()));if(l==='hi')assert.ok(v.optionRationales.every(x=>/[\u0900-\u097f]/u.test(x)));
   assert.equal(v.rationale,v.optionRationales.map((x,j)=>'ABCD'[j]+'. '+(l==='en'?(j===q.answer?'Correct':'Incorrect'):(j===q.answer?'सही':'गलत'))+(l==='en'?': ':'। ')+x).join('\n\n'));
  }
  if(s.languagePolicy==='en_hi'){const en=q.locales.en,hi=q.locales.hi;assert.deepEqual(numericTokens(en.text),numericTokens(hi.text),q.id+' bilingual stem numerals');for(let j=0;j<4;j++)assert.deepEqual(numericTokens(en.options[j]),numericTokens(hi.options[j]),q.id+' bilingual option numerals '+j);}
 }assert.deepEqual(keys,s.id==='nursing'?[25,25,25,25]:[5,5,5,5]);
}assert.equal(localeStems.en.size,180);assert.equal(localeStems.hi.size,180);assert.deepEqual([...ids],m.questionIds);assert.deepEqual(mix,{easy:52,medium:130,difficult:18});console.log('Held 200/200 authored items (independent review pending), 360 locale rows, 1440 option explanations, exact IDs/key parity. Exact nursing semantic permutation and bilingual stem/option numeric parity verified. Held; final admission still pending. No publication.');
