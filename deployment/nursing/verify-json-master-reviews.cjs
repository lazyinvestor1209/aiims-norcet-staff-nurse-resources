'use strict';
// Repository-controlled, immutable review documents. This verifier binds exact
// source bytes to recorded decisions; it does not authenticate an external
// reviewer or replace owner/independent PR review and exact CI.
const {createHash}=require('node:crypto'),fs=require('node:fs'),path=require('node:path');
const {buildJsonMasterCatalog}=require('../../website/master-json-mocks.cjs');
const J=require('../../website/master-json-paper.js'),{parseBank}=require('../../website/quiz.js'),{practiceKey}=require('../../website/routine.js'),{seriesNumber,masterPaperProfile}=require('../../website/master-mocks.cjs'),{execFileSync}=require('node:child_process');
const D=require('./dsssb-held-evidence.cjs');
const gitBlob=b=>createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex');
const exact=(o,k)=>o!==null&&typeof o==='object'&&!Array.isArray(o)&&Object.keys(o).length===k.length&&k.every(s=>Object.hasOwn(o,s));
const sha=s=>typeof s==='string'&&/^[a-f0-9]{40}$/.test(s);
function repoRead(root,relative){
 if(typeof relative!=='string'||!/^[A-Za-z0-9/_-]+\.json$/.test(relative)||relative.split('/').some(p=>!p||p==='.'||p==='..'))throw Error('Unsafe JSON source path');
 const parts=relative.split('/');let p=root;
 for(const part of parts){p=path.join(p,part);if(fs.lstatSync(p).isSymbolicLink())throw Error('Symlink JSON source path')}
 if(!fs.statSync(p).isFile()||fs.statSync(p).size>2_000_000)throw Error('Invalid JSON source file size');
 return fs.readFileSync(p);
}
function verifyReview(row,read){
 const expected=['clinical','semantic','coaching','workflow','difficulty'];
 if(!row?.review||!sha(row.review.sourceCommit))return false;
 const prefix='content/nursing/full-mocks/released/'+row.paperId+'/v'+row.version+'/reviews/';
 for(const gate of expected){
  const pin=gate==='difficulty'?row.review.difficulty.evidenceBlob:row.review[gate];
  if(!sha(pin))return false;
  let raw,e;try{raw=read(prefix+gate+'.json');if(!Buffer.isBuffer(raw)||gitBlob(raw)!==pin)return false;e=JSON.parse(raw.toString('utf8'))}catch{return false}
  const keys=['schema','kind','paperId','version','sourceCommit','manifestSha256','sectionSha256','gate','decision','reviewer','reference','notes',...(gate==='difficulty'?['level','confidence','method']:[])];
  if(!exact(e,keys)||e.schema!==1||e.kind!=='nursing-json-master-review'||e.paperId!==row.paperId||e.version!==row.version||e.sourceCommit!==row.review.sourceCommit||e.manifestSha256!==row.manifest.sha256||!Array.isArray(e.sectionSha256)||e.sectionSha256.length!==4||e.sectionSha256.some((d,i)=>d!==row.sections[i].sha256)||e.gate!==gate||e.decision!=='pass'||typeof e.reviewer!=='string'||!e.reviewer.trim()||e.reviewer.length>150||typeof e.notes!=='string'||e.notes.trim().length<40||e.notes.length>3000||typeof e.reference!=='string'||!/^https:\/\/github\.com\/lazyinvestor1209\/aiims-norcet-staff-nurse-resources\/pull\/\d+#(?:issuecomment-|pullrequestreview-|discussion_r)\d+$/.test(e.reference))return false;
  if(gate==='difficulty'&&['level','confidence','method'].some(k=>e[k]!==row.review.difficulty[k]))return false;
 }
 return true;
}
function trackedJson(root){
 return execFileSync('git',['ls-files','-z'],{cwd:root,encoding:'utf8',maxBuffer:64*1024*1024}).split('\0').filter(Boolean)
}
function sourceTreeMatch(root,row,tracked,read,git=execFileSync){
 try{
  const commit=row.review.sourceCommit;
  if(!sha(commit)||git('git',['cat-file','-t',commit],{cwd:root,encoding:'utf8',env:{...process.env,GIT_NO_LAZY_FETCH:'1',GIT_NO_REPLACE_OBJECTS:'1'}}).trim()!=='commit')return false;
  git('git',['merge-base','--is-ancestor',commit,'HEAD'],{cwd:root,stdio:'ignore',env:{...process.env,GIT_NO_LAZY_FETCH:'1',GIT_NO_REPLACE_OBJECTS:'1'}});
  const draft='content/nursing/full-mocks/drafts/'+row.paperId+'/',prefix='content/nursing/full-mocks/released/'+row.paperId+'/v'+row.version+'/';
  const pinned=[row.manifest.path,...row.sections.map(s=>s.path),...['clinical','semantic','coaching','workflow','difficulty'].map(k=>prefix+'reviews/'+k+'.json')];
  if(pinned.some(p=>!tracked.has(p)))return false;
  // Source commit is the reviewed, reachable authoring snapshot, not the later
  // release wrapper. Compare every exact ordered question including rationales.
  const fromSource=p=>JSON.parse(git('git',['show',commit+':'+p],{cwd:root,encoding:'utf8',maxBuffer:2_000_000,env:{...process.env,GIT_NO_LAZY_FETCH:'1',GIT_NO_REPLACE_OBJECTS:'1'}}));
  const manifest=fromSource(draft+'manifest.json');
  if(manifest.paperId!==row.paperId||manifest.state!=='draft-review-required'||manifest.gates?.allSectionsComplete!==true||manifest.sections?.length!==4)return false;
  const runtime=JSON.parse(read(row.manifest.path));
  const p=manifest.examProfile;
  if(!p||p.id!==runtime.profile?.id||p.questions!==160||p.nursing!==160||p.general!==0||p.minutes!==180||p.sections!==4||p.sectionQuestions!==40||p.sectionMinutes!==45||p.lockedSections!==true||p.automaticSubmission!==true||p.marks?.correct?.numerator!==1||p.marks.correct.denominator!==1||p.marks?.incorrect?.numerator!==-1||p.marks.incorrect.denominator!==3||p.marks?.unanswered?.numerator!==0||p.marks.unanswered.denominator!==1)return false;
  for(let i=0;i<4;i++){
   const name='section-'+String(i+1).padStart(2,'0')+'.json';
   const reviewed=fromSource(draft+name),release=JSON.parse(read(row.sections[i].path));
   if(reviewed.paperId!==row.paperId||reviewed.section!==i+1||reviewed.questions?.length!==40||manifest.sections[i]?.file!==name||JSON.stringify(reviewed.questions)!==JSON.stringify(release.questions))return false;
  }
  return true
 }catch{return false}
}
function buildReviewedJsonMasters(root,index,context){
 if(index.releases.some(row=>row?.paperId===J.SPECIAL)){let proof;try{proof=require('../holiday-special/release-proof.cjs').validateInventory(root)}catch(cause){throw Error('New Year special admission intentionally held: '+cause.message,{cause})}if(!proof.active)throw Error('New Year special admission intentionally held');context={...context,reservedNumbers:new Set([...context.reservedNumbers,...proof.reservedNumbers])};}
 const read=p=>repoRead(root,p),tracked=index.releases.length?new Set(trackedJson(root)):new Set();
 return buildJsonMasterCatalog(index,{...context,read,verifyReview:row=>sourceTreeMatch(root,row,tracked,read)&&verifyReview(row,read)})
}
function reviewedCorpus(root,index,chapterIds){
 if(!index.releases.length)return {chapterIds,reservedNumbers:new Set(),existingStems:new Set(),existingKeys:new Set()};
 const files=trackedJson(root),tracked=new Set(files);
 const reservedNumbers=new Set(),existingStems=new Set(),existingKeys=new Set(),draftPins=new Set(),excluded=new Set(),handled=new Set();
 const sha256=b=>createHash('sha256').update(b).digest('hex');
 const get=p=>{if(!tracked.has(p))throw Error('Missing tracked nursing corpus file: '+p);handled.add(p);return JSON.parse(repoRead(root,p))};
 const record=q=>{
  if(typeof q.stem!=='string'||!J.norm(q.stem))throw Error('Incomplete corpus question stem');
  const options=Array.isArray(q.options)?q.options:['A','B','C','D'].map(k=>q.options?.[k]),key=q.answer||q.key;
  if(options.length!==4||options.some(o=>typeof o!=='string')||!['A','B','C','D'].includes(key))throw Error('Incomplete corpus question choices');
  existingStems.add(J.norm(q.stem));existingKeys.add(practiceKey({stem:q.stem,options,key}));
 };
 for(const row of index.releases){
  if(!row||!J.identity(row.paperId,row.version)||row.version!==1||!Array.isArray(row.sections)||row.sections.length!==4)throw Error('Invalid JSON release source selection');
  const prefix='content/nursing/full-mocks/released/'+row.paperId+'/v1/';
  for(let i=0;i<4;i++){
   const name='section-'+String(i+1).padStart(2,'0')+'.json',pin=row.sections[i];
   if(pin?.path!==prefix+name||!tracked.has(pin.path))throw Error('Untracked reviewed source');
   excluded.add(pin.path);
   const draft='content/nursing/full-mocks/drafts/'+row.paperId+'/'+name;
   if(tracked.has(draft)){
    const d=get(draft),r=get(pin.path);
    if(d.paperId!==row.paperId||d.section!==i+1||JSON.stringify(d.questions)!==JSON.stringify(r.questions))throw Error('Draft/release question bytes differ');
    draftPins.add(draft);
   }
  }
  for(const file of [row.manifest.path,...['clinical','semantic','coaching','workflow','difficulty'].map(k=>prefix+'reviews/'+k+'.json')]){if(!tracked.has(file))throw Error('Untracked review source');handled.add(file)}
 }
 // The complete tracked curriculum and all root master papers are included,
 // including retained archive/held Markdown, never just a numeric floor.
 for(const chapter of chapterIds){const prefix='Chapters/'+chapter+'/';if(!tracked.has(prefix+'README.md')||!files.some(p=>p.startsWith(prefix+'MCQs/')&&p.endsWith('.md')))throw Error('Missing tracked chapter question scope: '+chapter)}
 const legacyMasters=new Map();
 for(const name of files){
  if(/(?:^|\/)(?:node_modules|vendor)(?:\/|$)/.test(name)||!name.endsWith('.md'))continue;
  if(masterPaperProfile(name)?.id===J.PROFILE)reservedNumbers.add(seriesNumber(name));
  const raw=fs.readFileSync(path.join(root,name),'utf8'),bank=parseBank(raw);
  if(masterPaperProfile(name))legacyMasters.set(name,{digest:sha256(Buffer.from(raw)),bank});
  for(const q of bank.items)if(q.stem)record(q);
  for(const h of raw.matchAll(/^#{2,6}\s+(?:Q(?:uestion)?\s*)?\d+[.):]\s+(.+)$/gim))existingStems.add(J.norm(h[1]));
 }
 // Exact current structured practice registry; its bank and legacy source pins
 // must bind all tracked practice JSON files.
 const manifestPath='content/nursing/manifest.json',registry=get(manifestPath),regRelease=get('content/nursing/release-v1.json');
 if(registry.kind!=='nursing-canonical-practice-registry'||registry.schema!==1||!Array.isArray(registry.banks)||regRelease.manifestSha256!==sha256(repoRead(root,manifestPath)))throw Error('Invalid canonical Nursing source registry');
 const canonicalPaths=new Set();
 for(const pin of registry.banks){
  const name='content/nursing/'+pin.path,raw=repoRead(root,name),data=get(name);
  if(canonicalPaths.has(name)||raw.length!==pin.bytes||sha256(raw)!==pin.sha256||data.bankId!==pin.bankId||data.kind!=='nursing-canonical-practice-bank'||!Array.isArray(data.questions)||data.questions.length!==pin.scoreable||data.source?.path!==pin.legacyPath||!tracked.has(pin.legacyPath)||sha256(fs.readFileSync(path.join(root,pin.legacyPath)))!==data.source.sourceSha256)throw Error('Canonical practice source pin mismatch');
  canonicalPaths.add(name);for(const q of data.questions)record(q);
 }
 if(files.some(p=>p.startsWith('content/nursing/banks/')&&p.endsWith('.json')&&!canonicalPaths.has(p)))throw Error('Unlisted canonical practice corpus bank');
 // All held original JSON full-mock candidates are bound by their manifest.
 for(const p of files.filter(p=>/^content\/nursing\/full-mocks\/drafts\/norcet-mains-(?:\d{3}|new-year-2027-special)\/manifest\.json$/.test(p))){
  const d=get(p),prefix=p.slice(0,-'manifest.json'.length),number=J.num(d.paperId);
  if(!J.validPaperId(d.paperId)||d.kind!=='nursing-original-full-mock-candidate'||d.state!=='draft-review-required'||!Array.isArray(d.sections)||d.sections.length>4)throw Error('Invalid held NORCET manifest');
  if(number!==null&&!index.releases.some(r=>r.paperId===d.paperId))reservedNumbers.add(number);
  if(d.paperId===J.SPECIAL&&tracked.has(prefix+'review-status.json')){const receipt=get(prefix+'review-status.json');if(receipt.schema!==1||receipt.paperId!==J.SPECIAL)throw Error('Invalid special held review status')}
  for(let i=0;i<d.sections.length;i++){
   const name=prefix+'section-'+String(i+1).padStart(2,'0')+'.json',s=get(name);
   if(d.sections[i].file!==name.slice(prefix.length)||s.paperId!==d.paperId||s.section!==i+1||s.questions?.length!==40)throw Error('Invalid held NORCET section');
   if(!draftPins.has(name))for(const q of s.questions)record(q)
   const evidence=name.replace('.json','-evidence.json');if(tracked.has(evidence))get(evidence);
  }
 }
 // A composite evidence file has no standalone stems; bind its positions and
 // digest to the tracked held Markdown that supplies all questions.
 for(const p of files.filter(p=>/^Evidence\/nursing\/.+\.json$/.test(p))){
  const e=get(p),legacy=legacyMasters.get(e.paperPath);
  if(e.schema!==1||!legacy||legacy.digest!==e.paperDigest||legacy.bank.items.length!==e.counts?.total||!Array.isArray(e.fresh)||!Array.isArray(e.reused)||e.fresh.length!==e.counts.fresh||e.reused.length!==e.counts.reused||new Set([...e.fresh,...e.reused].map(q=>q.position)).size!==e.counts.total||[...e.fresh,...e.reused].some(q=>!Number.isInteger(q.position)||q.position<1||q.position>e.counts.total))throw Error('Unbound Nursing composite evidence');
 }
 // Held DSSSB localized banks use locale text plus zero-based answer index.
 for(const p of files.filter(p=>/^Drafts\/Nursing\/DSSSB\/[^/]+\/[^/]+\/manifest\.json$/.test(p))){
  const d=get(p),prefix=p.slice(0,-'manifest.json'.length);
  if(d.kind!=='held-original-exam-practice'||d.releaseState!=='held'||!Array.isArray(d.sections)||!Array.isArray(d.questionIds))throw Error('Invalid held DSSSB manifest');
  const ids=[];
  for(const section of d.sections){
   if(typeof section.file!=='string'||!/^[a-z0-9-]+\.json$/.test(section.file)||!Number.isSafeInteger(section.authored)||section.authored<0||section.authored>section.required)throw Error('Invalid held DSSSB section descriptor');
   const name=prefix+section.file;if(section.authored===0&&!tracked.has(name))continue;
   const rows=get(name);if(!Array.isArray(rows)||rows.length!==section.authored)throw Error('Held DSSSB section count mismatch');
   for(const q of rows){
    if(typeof q.id!=='string'||q.section!==section.id||!Number.isInteger(q.answer)||q.answer<0||q.answer>3||!q.locales||typeof q.locales!=='object'||!Object.keys(q.locales).length)throw Error('Invalid localized held question');
    ids.push(q.id);for(const [locale,v] of Object.entries(q.locales)){if(!['en','hi'].includes(locale))throw Error('Unknown held locale');record({stem:v.text,options:v.options,key:'ABCD'[q.answer]})}
   }
  }
  if(ids.length!==d.questionsAuthored||new Set(ids).size!==ids.length||JSON.stringify(ids)!==JSON.stringify(d.questionIds))throw Error('Held DSSSB identity order mismatch');
  // Only exact held DSSSB evidence names are classified. The verifier is
  // inspected as bytes and never executed; arbitrary new JSON still fails.
  D.verifyHeldDsssbEvidence(prefix,d,tracked,get,name=>{
   if(name!==D.PREFIX+D.VERIFIER)return repoRead(root,name);
   let file=root;for(const part of name.split('/')){file=path.join(file,part);if(fs.lstatSync(file).isSymbolicLink())throw Error('Symlink held DSSSB verifier');}
   const st=fs.statSync(file);if(!st.isFile()||st.size>100_000)throw Error('Invalid held DSSSB verifier size');return fs.readFileSync(file);
  });
 }
 // Unknown tracked Nursing JSON schema is an explicit hold, not a silent skip.
 for(const p of files.filter(p=>/^(?:content\/nursing|Drafts\/Nursing|Evidence\/nursing)\/.+\.json$/.test(p))){
  if(!handled.has(p)&&!excluded.has(p))throw Error('Unclassified tracked Nursing JSON corpus: '+p)
 }
 return {chapterIds,reservedNumbers,existingStems,existingKeys}
}
module.exports={gitBlob,verifyReview,sourceTreeMatch,buildReviewedJsonMasters,repoRead,reviewedCorpus};
