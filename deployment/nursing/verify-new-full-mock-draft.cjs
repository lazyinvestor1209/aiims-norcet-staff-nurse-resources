'use strict';
// Draft-only corpus screening; not a clinical/semantic review or release admission.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),cp=require('node:child_process');
const root=path.resolve(__dirname,'../..');
const dir=path.join(root,'content/nursing/full-mocks/drafts/norcet-mains-014');
const {parseBank}=require(path.join(root,'website/quiz.js'));
const get=name=>JSON.parse(fs.readFileSync(path.join(dir,name),'utf8'));
const p=get('manifest.json');
assert.equal(p.state,'draft-review-required');
assert.equal(p.paperId,'norcet-mains-014');
assert.deepEqual([p.examProfile.questions,p.examProfile.minutes,p.examProfile.sections,p.examProfile.sectionQuestions,p.examProfile.sectionMinutes],[160,180,4,40,45]);
assert.deepEqual(p.examProfile.marks,{correct:{numerator:1,denominator:1},incorrect:{numerator:-1,denominator:3},unanswered:{numerator:0,denominator:1}});
assert.equal(p.gates.allSectionsComplete,p.sections.length===4,'Authoring completion must match all four declared sections');
assert(!Object.entries(p.gates).some(([key,value])=>key!=='allSectionsComplete'&&value),'Draft candidate cannot claim clinical, semantic, CI, admission or release gates passed');
const norm=s=>s.normalize('NFKC').toLowerCase().replace(/[^a-z0-9]+/g,' ').trim();
// Preserve signed and decimal numeric choices; stem normalisation is not an option equivalence test.
const optionNorm=s=>s.normalize('NFKC').toLowerCase().replace(/[−–]/g,'-').replace(/[^a-z0-9+\-\.]+/g,' ').replace(/(?<!\d)\.|\.(?!\d)/g,' ').replace(/[-+](?!\d)/g,' ').replace(/\s+/g,' ').trim();
assert.notEqual(optionNorm('+180 mL'),optionNorm('-180 mL'));
assert.notEqual(optionNorm('1.5 mg'),optionNorm('15 mg'));
assert.equal(optionNorm('Normal saline.'),optionNorm('normal saline'));
const labels=['A','B','C','D'],levels=['Easy','Medium','Difficult'];
const candidate=[],ids=new Set(),stems=new Set();
assert(p.sections.length>=1&&p.sections.length<=4);
for(const [index,entry] of p.sections.entries()){
 const sec=get(entry.file);assert.equal(sec.state,'draft-review-required');assert.equal(sec.paperId,p.paperId);
 assert.equal(sec.section,index+1);assert.equal(sec.section,entry.number);assert.equal(entry.file,'section-'+String(index+1).padStart(2,'0')+'.json');
 assert.equal(sec.declaredQuestions,40);assert.equal(sec.questions.length,40);assert.equal(sec.minutes,45);
 const counts={Easy:0,Medium:0,Difficult:0},keys={A:0,B:0,C:0,D:0};
 for(const [j,q] of sec.questions.entries()){
  assert.equal(q.id,p.paperId+'-q'+String(index*40+j+1).padStart(3,'0'));
  assert(!ids.has(q.id));ids.add(q.id);
  assert(typeof q.topic==='string'&&q.topic.trim());
  assert(typeof q.stem==='string'&&q.stem.length>=30);
  assert(!stems.has(norm(q.stem)),'Duplicate candidate normalized stem '+q.id);stems.add(norm(q.stem));
  assert(levels.includes(q.difficulty));counts[q.difficulty]++;
  assert.equal(q.origin,'original-practice');assert(fs.statSync(path.join(root,'Chapters',q.chapter)).isDirectory());assert.notEqual(q.chapter,'General-Knowledge-and-Aptitude');
  assert.deepEqual(Object.keys(q.options),labels);assert.deepEqual(Object.keys(q.rationales),labels);
  assert(labels.includes(q.answer));keys[q.answer]++;
  assert.equal(new Set(Object.values(q.options).map(optionNorm)).size,4);
  for(const label of labels){assert(typeof q.options[label]==='string'&&q.options[label].trim());assert(typeof q.rationales[label]==='string'&&q.rationales[label].length>=20);}
  assert(q.references.length>=1&&q.references.every(ref=>/^https:\/\//.test(ref.url)&&ref.title&&ref.date&&ref.scope&&/^\d{4}-\d{2}-\d{2}$/.test(ref.checked)));
  candidate.push(q);
 }
 assert.deepEqual(counts,p.editorialDifficultyTarget.section);assert.deepEqual(keys,{A:10,B:10,C:10,D:10});
}
const stop=new Set('a an and are as at be been by can could for from has have is it its may of on or should that the their them this to was were what when which who will with would patient nurse adult appropriate most'.split(' '));
const tokens=s=>new Set(norm(s).split(' ').filter(x=>x&&!stop.has(x)));
const similarity=(a,b)=>{let n=0;for(const x of a)if(b.has(x))n++;return a.size+b.size-n?n/(a.size+b.size-n):0};
const ranked=candidate.map(q=>({q,tokens:tokens(q.stem+' '+q.options[q.answer]),hits:[]}));
let files=0,scoreable=0,headingOnly=0,jsonQuestions=0,rawHeads=0,exact=[];
function record(stem,answer,source,id,kind){
 if(typeof stem!=='string'||stem.length<12)return;
 const n=norm(stem),t=tokens(stem+' '+(answer||''));
 if(stems.has(n))exact.push({candidate:candidate.find(q=>norm(q.stem)===n).id,source,id,kind});
 for(const r of ranked){
  const score=similarity(r.tokens,t);
  if(score<0.10)continue;
  if(r.hits.length<5||score>r.hits.at(-1).score){r.hits.push({source,id,kind,score});r.hits.sort((a,b)=>b.score-a.score||a.source.localeCompare(b.source)||String(a.id).localeCompare(String(b.id)));if(r.hits.length>5)r.hits.pop();}
 }
}
const raw=cp.execFileSync('git',['ls-files','-z'],{cwd:root,maxBuffer:64*1024*1024,encoding:'utf8'}).split('\0').filter(Boolean);
for(const name of raw){
 if(name.startsWith('content/nursing/full-mocks/drafts/norcet-mains-014/')||/(?:^|\/)(?:node_modules|vendor)(?:\/|$)/.test(name))continue;
 if(name.endsWith('.md')){
  const content=fs.readFileSync(path.join(root,name),'utf8'),parsed=parseBank(content),heads=[...content.matchAll(/^#{2,6}\s+(?:Q(?:uestion)?\s*)?(\d+)[.):]\s+(.+)$/gim)];
  if(!heads.length)continue;files++;rawHeads+=heads.length;
  const accepted=new Set(parsed.items.map(q=>q.id.split('-').at(-1)));
  for(const q of parsed.items){scoreable++;record(q.stem,q.options[labels.indexOf(q.key)],name,q.id,'parsed')}
  for(const [index,h] of heads.entries()){if(accepted.has(String(index)))continue;headingOnly++;record(h[2],'',name,h[1]+'-'+index,'heading-only')}
 }else if(name.startsWith('content/nursing/')&&name.endsWith('.json')){
  const data=JSON.parse(fs.readFileSync(path.join(root,name),'utf8'));let count=0;
  function walk(o){
   if(!o||typeof o!=='object')return;
   if(typeof o.stem==='string'&&o.options){const answer=o.answer||o.key;const answerText=Array.isArray(o.options)?o.options[labels.indexOf(answer)]:o.options[answer];record(o.stem,answerText,name,o.id||'unknown','json');jsonQuestions++;count++;}
   for(const v of Object.values(o))if(v&&typeof v==='object')walk(v);
  }walk(data);if(count)files++;
 }
}
assert(scoreable>35000,'Unexpectedly incomplete existing Nursing corpus');
console.log(JSON.stringify({candidateItems:candidate.length,trackedFilesScreened:files,scoreable,headingOnly,rawHeads,jsonQuestions,exactMatches:exact,reviewShortlist:ranked.map(r=>({id:r.q.id,nearest:r.hits.map(h=>({...h,score:+h.score.toFixed(4)}))})),limitations:['Heading and canonical parser screening only; unmatched free-form recollection prose, inaccessible unmerged branches and additional historical commits require separate review.','Nearest-token comparisons are a review queue, not a proof of semantic originality.']},null,2));
assert.equal(exact.length,0,'Exact normalized stem collisions in tracked source corpus');
