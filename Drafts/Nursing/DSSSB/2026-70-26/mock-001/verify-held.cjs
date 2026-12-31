'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const read=n=>JSON.parse(fs.readFileSync(path.join(__dirname,n),'utf8'));
const m=read('manifest.json'),ids=new Set(),stems=new Set(),localeStems={en:new Set(),hi:new Set()},mix={easy:0,medium:0,difficult:0};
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
 }assert.deepEqual(keys,s.id==='nursing'?[25,25,25,25]:[5,5,5,5]);
}assert.equal(localeStems.en.size,180);assert.equal(localeStems.hi.size,180);assert.deepEqual([...ids],m.questionIds);assert.deepEqual(mix,{easy:52,medium:130,difficult:18});console.log('Held 200/200 authored items (independent review pending), 360 locale rows, 1440 option explanations, exact IDs/key parity. Independent review and repository-wide dedup pending. No publication.');
