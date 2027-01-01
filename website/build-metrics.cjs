'use strict';
// Inventory of detected question occurrences, not a deduplicated or authenticated exam count.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {execFileSync}=require('node:child_process');
const {parseBank,bankSignature,questionDifficulty,compileQuestionBank}=require('./quiz.js');
const {createHash}=require('node:crypto');
const {buildMasterCatalog,masterPaperProfile}=require('./master-mocks.cjs');
const {resourceMeta,historicalBankVersions,historicalBankExpectedOverlap,successorBankPath}=require('./titles.js');
const root=path.resolve(__dirname,'..');
const {countSlots}=require('./progress.js');
const {practiceKey}=require('./routine.js');
function category(rel){
 const parts=rel.split('/'),folder=parts[2]||'',file=parts.at(-1);
 if(folder==='Previous-Year-Questions')return 'pyq';
 if(folder==='Mock-Tests'||folder==='MCQs'&&/(?:^|[-_ ])mock(?:[-_ .]|\d)/i.test(file))return 'mock';
 if(folder==='MCQs'&&/imported|uploaded/i.test(file))return 'imported';
 if(folder==='External-Practice-MCQs')return 'imported';
 if(folder==='MCQs')return 'mcq';
 return 'embedded';
}
assert.equal(countSlots('### Reported exam\nQuestion?\n- **A.** a\n- **B.** b\n- **C.** c\n- **D.** d\n<details><summary>Answer</summary>\n- A. rationale\n- B. rationale\n- C. rationale\n- D. rationale\n</details>'),1);
assert.equal(countSlots('A. a\nB. b\nD. d'),0);
assert.equal(countSlots('A. a\nB. b\nC. c\nD. d\nA. e\nB. f\nC. g\nD. h'),2);
assert.equal(category('Chapters/X/MCQs/Day-01-Final-Mock-15.md'),'mock');
assert.equal(category('Chapters/X/Previous-Year-Questions/Reported-Evidence.md'),'pyq');
assert.equal(category('Chapters/X/External-Practice-MCQs/Test-03.md'),'imported');
const cats=['mcq','mock','pyq','imported','embedded'];
function blank(){return Object.fromEntries(cats.map(k=>[k,0]))}
function walk(dir){return fs.readdirSync(dir,{withFileTypes:true}).flatMap(e=>e.isDirectory()?walk(path.join(dir,e.name)):e.isFile()&&e.name.endsWith('.md')?[path.join(dir,e.name)]:[])}
// Video references are a separate catalog, never question inventory or completion records.
const videoCatalog={};
function videoId(url){
 try{const u=new URL(url),host=u.hostname.toLowerCase();let id='';
  if(u.protocol!=='https:')return null;
  if(host==='youtu.be')id=u.pathname.split('/')[1];
  else if(['youtube.com','www.youtube.com','m.youtube.com','www.youtube-nocookie.com'].includes(host))id=u.pathname==='/watch'?u.searchParams.get('v'):u.pathname.match(/^\/(?:embed|shorts|live)\/([^/]+)/)?.[1];
  return /^[A-Za-z0-9_-]{11}$/.test(id||'')?id:null;
 }catch{return null}
}
function videoKind(label,prefix=''){
 const l=label.toLowerCase(),p=prefix.toLowerCase(),explicit=l+' '+p;
 if(/\b(?:pyqs?|previous[- ]year(?: questions?)?|past[- ]paper(?: questions?)?|memory[- ]based questions?)\b/i.test(l))return 'pyq';
 if(/\b(?:mcqs?|question[- ](?:solving|practice)|practice questions?|question(?:s)? and answers?|qotw|quiz|mock test|question discussion|scenario questions?|nclex prep)\b/i.test(l))return 'mcq';
 if(/\b(?:pyqs?|previous[- ]year(?: questions?)?)\s*[:—–-]\s*$/i.test(p))return 'pyq';
 if(/\b(?:mcqs?|question practice|practice|quiz)\s*(?:[:—–-]\s*)?$/i.test(p))return 'mcq';
 if(/\b(?:teaching|lecture|concepts?|explained|demonstration|procedure|tutorial|anatomy|physiology|quick revision)\b/i.test(l)||/\b(?:teaching|lecture|concepts?)\s*[:—–-]\s*$/i.test(p))return 'theory';
 return null;
}
assert.equal(videoId('https://youtu.be/A_Y7DtgZbyg?t=60'),'A_Y7DtgZbyg');
assert.equal(videoId('https://www.youtube.com/watch?v=A_Y7DtgZbyg&list=123'),'A_Y7DtgZbyg');
assert.equal(videoId('https://youtube.com/results?search_query=MCQ'),null);
assert.equal(videoId('https://youtube.com.evil.example/watch?v=A_Y7DtgZbyg'),null);
assert.equal(videoKind('YouTube MCQ practice — Nursing process'),'mcq');
assert.equal(videoKind('NORCET Fundamentals PYQs'),'pyq');
assert.equal(videoKind('Teaching — ADPIE Nursing Process'),'theory');
assert.equal(videoKind('Open source'),null);
function collectVideos(chapter,rel,md,meta){
 if(meta.draft||meta.historical)return;
 let heading=meta.title;const list=videoCatalog[chapter]||=([]);
 for(const line of md.split(/\r?\n/)){
  const h=line.match(/^#{2,6}\s+(.+)$/);if(h&&!/^Q(?:uestion)?\s*\d+[.):]/i.test(h[1]))heading=h[1].replace(/[*_\x60]/g,'').trim();
  const links=[...line.matchAll(/\[([^\]\n]+)\]\((https:\/\/(?:www\.|m\.)?(?:youtube\.com|youtu\.be|youtube-nocookie\.com)\/[^\s)]+)\)/gi)];
  for(const m of links){
   const id=videoId(m[2]);if(!id)continue;
   const label=m[1].replace(/[*_\x60]/g,'').trim(),prefix=line.slice(0,m.index).split(/[·;|]/).at(-1).replace(/[*_\x60]/g,'').trim(),kind=videoKind(label,prefix);
   if(!kind)continue;
   // A PYQ folder is not exam authentication. Only explicitly named PYQ videos qualify as discussion leads.
   const topic=/^(?:sources?|references?|video resources?|videos?|supporting references?|study resources?)$/i.test(heading)?meta.title:heading;
   const existing=list.find(v=>v.id===id&&v.kind===kind&&v.source===rel);
   if(existing)continue;
   list.push({id,kind,title:label,topic:topic.slice(0,180),source:rel,url:'https://www.youtube.com/watch?v='+id,evidence:kind==='pyq'?'Reported PYQ discussion; exact exam/question match unverified':'Existing topic-linked reference; playback not independently verified'});
  }
 }
}
// Read only an explicit document-level editorial priority in the front matter.
// Do not infer resource priority from individual question metadata or frequency.
function resourceEditorialPriority(md){
 const front=md.split(/^#{2,6}\s+/m)[0].split(/\r?\n/).slice(0,16).join('\n');
 const hit=front.match(/^\s*(?:[-*]\s+)?(?:\*\*)?(?:Editorial\s+)?(?:Priority|Importance)(?:\*\*)?\s*:(?:\*\*)?\s*(?:[🔴🟠🟡🟢🔵⚪]\s*)?(Most\s+important|Very\s+important|High\s+yield|High|Important|Medium|Foundation|Basic|Low)\b/imu);
 if(!hit)return null;const v=hit[1].toLowerCase();return /^most/.test(v)?'most':/^(?:high|very)/.test(v)?'high':/important|medium/.test(v)?'important':'foundation';
}
assert.equal(resourceEditorialPriority('# Topic\n\n**Priority:** 🔴 MOST IMPORTANT\n\n## Q1. Example'),'most');
assert.equal(resourceEditorialPriority('# Topic\n\n## Q1. Example\n**Priority:** High yield'),null);
assert.equal(resourceEditorialPriority('# Topic\n\nPriority: High yield'),'high');
assert.equal(resourceEditorialPriority('# Topic\n\nPriority: Very important'),'high');
assert.equal(resourceEditorialPriority('# Topic\n\nPriority: Basic'),'foundation');
const chapterRoot=path.join(root,'Chapters'),chapters=[],resources={},historicalRecords=[],draftRecords=[],conceptPracticeAudit=[];
// Build versioned, structured practice data without rewriting any editorial source.
const questionCache=path.join(__dirname,'question-bank-cache');
fs.rmSync(questionCache,{recursive:true,force:true});
function writeQuestionBankCache(rel,md,bank){
 if(!bank.total)return null;
 const target=path.join(questionCache,rel+'.json');
 fs.mkdirSync(path.dirname(target),{recursive:true});
 const payload=compileQuestionBank(md,rel,bank);
 fs.writeFileSync(target,JSON.stringify(payload)+'\n');
 return payload.cacheFingerprint;
}
// Count scoreable active stems only; option order, draft records and superseded banks do not earn mission credit.
const missionStems=new Set(),chapterMockStems=new Set();
const publicationHolds=JSON.parse(fs.readFileSync(path.join(root,'deployment/publication-holds.json'),'utf8'));
assert.equal(publicationHolds.schema,1);
const heldPaths=new Map(publicationHolds.entries.map(row=>[row.path,row]));
assert.equal(heldPaths.size,publicationHolds.entries.length);
const heldStems=new Set();
let heldDraftSlots=0,heldDraftScoreable=0;
function normalizeMissionStem(stem){return String(stem).normalize('NFKC').toLowerCase().replace(/[^\p{L}\p{N}]+/gu,' ').trim()}
assert.equal(normalizeMissionStem('  ABC—１２! '),'abc 12');
// Whole-replacement versions have a stronger exact-stem invariant: every stem must appear just once in active content.
const exclusiveVersionedStemCounts=new Map();
for(const [legacy,current] of Object.entries(historicalBankVersions)){
 const expected=historicalBankExpectedOverlap[legacy];
 assert(Number.isSafeInteger(expected)&&expected>=0,'Missing explicit successor overlap policy: '+legacy);
 if(expected!==0)continue;
 for(const item of parseBank(fs.readFileSync(path.join(root,current),'utf8')).items){
  const stem=normalizeMissionStem(item.stem);
  assert(stem&&!exclusiveVersionedStemCounts.has(stem),'Repeated stem within fully exclusive versioned successors: '+current);
  exclusiveVersionedStemCounts.set(stem,0);
 }
}
assert.deepEqual(Object.keys(historicalBankExpectedOverlap).sort(),Object.keys(historicalBankVersions).sort(),'Every version must have exactly one overlap policy');
for(const ent of fs.readdirSync(chapterRoot,{withFileTypes:true})){
 if(!ent.isDirectory()||!fs.existsSync(path.join(chapterRoot,ent.name,'README.md')))continue;
 const records=[],totals=blank(),banks=blank();let evidenceFiles=0;const evidencePaths=[];
 for(const f of walk(path.join(chapterRoot,ent.name))){
  const rel=path.relative(root,f).split(path.sep).join('/');
  if(heldPaths.has(rel)){
   assert(!successorBankPath(rel)&&!Object.values(historicalBankVersions).includes(rel),'Approved bank version cannot be held: '+rel);
   const hold=heldPaths.get(rel),raw=fs.readFileSync(f),md=raw.toString('utf8'),items=parseBank(md).items;
   assert.equal(createHash('sha1').update('blob '+raw.length+'\0').update(raw).digest('hex'),hold.blob,'Held source changed: '+rel);
   assert.equal(countSlots(md),hold.slots,'Held slots changed: '+rel);
   if(hold.draft){
    const meta=resourceMeta(rel,md.match(/^#\s+(.+)$/m)?.[1]||'',hold.slots);
    assert(meta.draft&&meta.type==='Draft question set','Hold must not remove an active bank: '+rel);
    assert(/\bstaged\b/i.test(md.slice(0,1500))&&/\bnot\b/i.test(md.slice(0,1500)),'Explicit unreleased status missing: '+rel);
    heldDraftSlots+=hold.slots;heldDraftScoreable+=items.length;
   }else{
    assert.equal(items.length,hold.scoreable,'Held scoreable count changed: '+rel);
    for(const item of items){const stem=normalizeMissionStem(item.stem);if(stem)heldStems.add(stem)}
   }
   continue;
  }
  const projected=path.join(__dirname,'source-cache',rel),md=fs.readFileSync(fs.existsSync(projected)?projected:f,'utf8'),kind=category(rel),slots=countSlots(md);
  const sourceHeading=md.match(/^#\s+(.+)$/m)?.[1]||'';const meta=resourceMeta(rel,sourceHeading,slots);const anchors={};const used=new Map();let named='';for(const line of md.split(/\r?\n/)){const explicit=line.match(/<a\s+[^>]*name=["']([^"']+)["']/i);if(explicit)named=explicit[1];const h=line.match(/^#{1,6}\s+(.+)$/);if(!h)continue;if(/^Q(?:uestion)?\s*\d+[.):]/i.test(h[1])){named='';continue}const label=h[1].trim().replace(/[*_\x60]/g,'');const slug=label.toLowerCase().replace(/[^\p{L}\p{N}_ -]/gu,'').replace(/ /g,'-');const n=used.get(slug)||0;used.set(slug,n+1);if(slug)anchors[slug+(n?'-'+n:'')]=label;if(named){anchors[named]=label;named=''}}meta.anchors=anchors;const priority=resourceEditorialPriority(md);if(priority)meta.priority=priority;resources[rel]=meta;assert(meta.title&&meta.type&&meta.subtitle,'Missing display metadata: '+rel);
  collectVideos(ent.name,rel,md,meta);
  if(rel.split('/')[2]==='Concepts'){
   const parsed=parseBank(md),clean=md.replace(/<!--[\s\S]*?-->/g,'').replace(/<details\b[^>]*>[\s\S]*?<\/details>/gi,'');
   const optionMarkers=[...clean.matchAll(/^\s*(?:[-*+]\s+)?(?:\*\*)?[A-D][.)](?:\*\*)?\s+\S/gim)].length;
   const practiceHeadings=clean.split(/\r?\n/).filter(line=>/^#{1,6}\s+/.test(line)&&/\b(?:MCQs?|question bank|practice questions|quiz|mock test)\b/i.test(line)).length;
   const row={path:rel,type:meta.type,slots,scoreable:parsed.items.length,questionHeadings:parsed.total,rejected:parsed.rejected.length,optionMarkers,practiceHeadings,draft:meta.draft};conceptPracticeAudit.push(row);
   assert(meta.type!=='Theory'||slots===0,'Question-bearing document cannot remain pure Theory: '+rel);
  }
  if(!slots){if(kind==='pyq'){evidenceFiles++;evidencePaths.push(rel)}continue}
  const parsedBank=parseBank(md),items=parsedBank.items,scoreable=items.length,questionKeys=items.map(practiceKey),signature=bankSignature(items);
  const cacheFingerprint=meta.draft||meta.type==='Draft question set'?null:writeQuestionBankCache(rel,md,parsedBank);
  const heading=md.match(/^#\s+(.+)$/m)?.[1]||path.basename(f,'.md').replace(/-/g,' ');
  const record={path:rel,title:meta.title,category:kind,slots,scoreable,questionKeys,signature,cacheFingerprint};
  if(successorBankPath(rel)){historicalRecords.push({...record,successor:successorBankPath(rel)});continue}
  if(meta.draft||meta.type==='Draft question set'){draftRecords.push(record);continue}
  for(const item of items){const stem=normalizeMissionStem(item.stem);if(stem){missionStems.add(stem);if(kind==='mock')chapterMockStems.add(stem);if(exclusiveVersionedStemCounts.has(stem))exclusiveVersionedStemCounts.set(stem,exclusiveVersionedStemCounts.get(stem)+1)}}
  records.push(record);totals[kind]+=slots;banks[kind]++;
 }
 records.sort((a,b)=>a.path.localeCompare(b.path,undefined,{numeric:true}));
 chapters.push({id:ent.name,name:ent.name.replace(/-/g,' '),totals,banks,evidenceFiles,evidencePaths,records});
}
for(const ent of fs.readdirSync(chapterRoot,{withFileTypes:true})){if(!ent.isFile()||!ent.name.endsWith('.md'))continue;const rel='Chapters/'+ent.name,md=fs.readFileSync(path.join(chapterRoot,ent.name),'utf8');resources[rel]=resourceMeta(rel,md.match(/^#\s+(.+)$/m)?.[1]||'',0)}
const totals=blank(),banks=blank();for(const c of chapters)for(const k of cats){totals[k]+=c.totals[k];banks[k]+=c.banks[k];assert.equal(c.totals[k],c.records.filter(x=>x.category===k).reduce((s,x)=>s+x.slots,0))}
assert(chapters.every(c=>c.records.every(r=>!resources[r.path].draft&&resources[r.path].type!=='Draft question set')),'Draft question records must not inflate published inventory');
assert.equal(draftRecords.reduce((n,r)=>n+r.slots,0),Object.values(resources).filter(m=>m.draft||m.type==='Draft question set').reduce((n,m)=>n+m.slots,0),'Draft slots remain separately recorded');
for(const hold of publicationHolds.entries){
 assert(!chapters.some(c=>c.records.some(f=>f.path===hold.path))&&!resources[hold.path],'Held resource escaped active inventory: '+hold.path);
 assert(!fs.existsSync(path.join(questionCache,hold.path+'.json')),'Held question bank escaped compiled cache: '+hold.path);
}
for(const [legacy,current] of Object.entries(historicalBankVersions)){
 const previous=historicalRecords.find(x=>x.path===legacy),active=chapters.flatMap(c=>c.records).find(x=>x.path===current);
 assert(previous&&active,'Both historical and active bank must exist');
 assert.equal(previous.slots,active.slots);
 // The legacy cardiovascular compilation has 32 pre-existing unscoreable slots. Preserve its exact history while requiring a fully scoreable successor.
 if(legacy==='Chapters/Cardiovascular-System/Mock-Tests/Cardiovascular-System-Mock-02-120.md'){assert.equal(previous.scoreable,88);assert.equal(active.scoreable,120)}
 // Cardiovascular Mock 01 has 60 pre-existing unscoreable slots; preserve the historical parser count and require a complete successor.
 else if(legacy==='Chapters/Cardiovascular-System/Mock-Tests/Cardiovascular-System-Mock-01-120.md'){assert.equal(previous.scoreable,60);assert.equal(active.scoreable,120)}
 // Respiratory Mock 01 has 18 pre-existing unscoreable legacy slots; keep the historical parser count and require 120 scoreable successor items.
 else if(legacy==='Chapters/Respiratory-System/Mock-Tests/Respiratory-System-Mock-01-120.md'){assert.equal(previous.scoreable,102);assert.equal(active.scoreable,120)}
 // Respiratory Mock 02: preserve 104 historical scoreable items, require all 120 active items.
 else if(legacy==='Chapters/Respiratory-System/Mock-Tests/Respiratory-System-Mock-02-120.md'){assert.equal(previous.scoreable,104);assert.equal(active.scoreable,120)}
 else assert.equal(previous.scoreable,active.scoreable);
 assert.notEqual(previous.signature,active.signature);
 assert.equal(previous.questionKeys.filter(k=>active.questionKeys.includes(k)).length,historicalBankExpectedOverlap[legacy],'Expected preserved objective count: '+legacy);
 assert(!chapters.some(c=>c.records.some(x=>x.path===legacy)),'Historical bank must not inflate current inventory');
}
for(const [stem,count] of exclusiveVersionedStemCounts)assert.equal(count,1,'Fully exclusive successor stem repeats in active inventory: '+stem);

// Endocrine Mock 01 uniquely retained 63 legacy questions; preserve every historic objective and exact retained option/key order.
const endocrineLegacy=parseBank(fs.readFileSync(path.join(root,'Chapters/Endocrine-System/Mock-Tests/Endocrine-System-Mock-01-120.md'),'utf8')).items;
const endocrineRetained=parseBank(fs.readFileSync(path.join(root,'Chapters/Endocrine-System/MCQs/Endocrine-Retained-63-MCQs.md'),'utf8')).items;
const endocrineExact=(q)=>JSON.stringify([normalizeMissionStem(q.stem),q.options,q.key]);
const endocrineLegacyKeys=new Set(endocrineLegacy.map(endocrineExact));
assert.equal(bankSignature(endocrineLegacy),'bbd03a0f-120','Historical Endocrine bank signature');
assert.equal(bankSignature(endocrineRetained),'591ab661-63','Retained Endocrine practice signature');
assert.equal(endocrineRetained.length,63);
assert.equal(new Set(endocrineRetained.map(endocrineExact)).size,63);
assert(endocrineRetained.every(q=>endocrineLegacyKeys.has(endocrineExact(q))),'Retained items must have matching historical stems/options/keys');
assert(endocrineLegacy.every(q=>missionStems.has(normalizeMissionStem(q.stem))),'Every historical Endocrine objective must remain active elsewhere');

const curatedVideos=[["Nursing-Foundations","td6n7bkBW1I","theory","Fundamentals of Nursing — complete lecture (Pari Ma'am)","Fundamentals of Nursing","Chapters/Nursing-Foundations/Concepts/Nursing-Foundations-Video-and-Research-Guide.md","Public title and description reviewed; full playback not reviewed"],["Anatomy-and-Physiology","XRu9B06VJgY","mcq","Important anatomy and physiology questions for NORCET — Sneha E Medical Classes","Anatomy and physiology revision","Chapters/Anatomy-and-Physiology/README.md","Public title and description reviewed; full playback not reviewed"],["Anatomy-and-Physiology","XRu9B06VJgY","pyq","Anatomy and physiology — reported NORCET previous-year questions","Anatomy and physiology revision","Chapters/Anatomy-and-Physiology/README.md","Publisher description advertises previous-year questions; exact original questions unverified"]];
for(const [chapter,id,kind,title,topic,source,evidence] of curatedVideos){assert(resources[source],'Video source chapter missing: '+source);const list=videoCatalog[chapter]||=[];if(!list.some(v=>v.id===id&&v.kind===kind&&v.source===source))list.push({id,kind,title,topic,source,url:'https://www.youtube.com/watch?v='+id,evidence});}

// Publicly listed short NORCET recall discussions verified on the publisher's channel.
// These are optional study videos, not official questions, and never counted as MCQs.
const shortRecallVideos=[["Obstetric-and-Midwifery-Nursing","zzOALvD1J9I","Obstetric nursing","Mains",1795],["Nursing-Foundations","kSAEfbEuA_8","Fundamentals of nursing","Mains",538],["Child-Health-Nursing","TNZiZauCP9o","Child health nursing","Mains",1557],["Child-Health-Nursing","JRHw8-KPSxw","Child health nursing","Prelims",662],["Nursing-Foundations","jGQQWC5TG00","Fundamentals of nursing","Prelims",1285],["Mental-Health-Nursing","4Qkky5mo6Z0","Mental health nursing","Prelims",1049],["Pharmacology","0QZkxtRpoKU","Pharmacology","Mains",752],["Pharmacology","G3akJ-34K34","Pharmacology","Prelims",378],["Community-Health-Nursing","KP2uczbZaUQ","Community health nursing","Prelims",702]];
for(const [chapter,id,topic,stage,durationSeconds] of shortRecallVideos){
 const source='Chapters/'+chapter+'/README.md';assert(resources[source],'Short video chapter missing: '+source);
 if(Object.values(videoCatalog).some(list=>list.some(v=>v.id===id)))continue;
 const list=videoCatalog[chapter]||=[];
 list.push({id,kind:'pyq',title:topic+' — NORCET '+stage+' reported recall discussion',topic,source,url:'https://www.youtube.com/watch?v='+id,channelId:'UCYCluhVcwwqlvfmkDdTmY3Q',durationSeconds,evidence:'Public NPrep channel shelf verified 28 December 2026; exact official exam items and full playback not verified'});
}
// Short supplemental teaching and practice resources, verified on exact public publisher shelves.
// Clinical content is not independently certified by title/metadata and these are never scored as MCQs.
const shortSupplementalVideos=[["Neonatal-Nursing","vdVMDPdoDzw","mcq","Neonatal ICU Nursing MCQs with Answers | NICU Quiz for Competitive Exams","NICU nursing",823,"UC69Jc_ccR3cSxJysGm0PVTQ"],["Neonatal-Nursing","7ZKqY6Cz1QQ","theory","Kangaroo Mother Care (KMC) Explained | Benefits, Procedure & Nursing Care | NORCET11","Kangaroo mother care",884,"UC5dmVR94CM6nWxHFYVwqgRg"],["Community-Health-Nursing","ReH_1h4mzeA","theory","National Health Programmes | CHN | NORCET, RRB Nursing Officer & All Nursing Exams 2026","National health programmes",1025,"UC5dmVR94CM6nWxHFYVwqgRg"],["Community-Health-Nursing","3_LqEW07juU","theory","Occupational Health Explained | Important Short Topic for NORCET 10 | RRB Nursing Exam","Occupational health",615,"UC5dmVR94CM6nWxHFYVwqgRg"],["Community-Health-Nursing","m4YCLIxizLo","mcq","15 Community Health Nursing MCQs You Need to Know in 2025","Community health nursing",1259,"UC69Jc_ccR3cSxJysGm0PVTQ"],["Nervous-System","ZEFUsCY7ufo","theory","Anatomy of the Brain Explained | Parts, Lobes, Functions & Structures | Nursing Students","Brain anatomy",638,"UC69Jc_ccR3cSxJysGm0PVTQ"],["Communicable-and-Tropical-Diseases","6Gx16oRiE1M","theory","Diseases and Causative Agents | NORCET | AIIMS","Causative agents",303,"UC69Jc_ccR3cSxJysGm0PVTQ"],["Nervous-System","YpbauE52NBs","mcq","RRB Nursing Superintendent 2026 | Nervous System MCQs For RRB Nursing Officer Exam","Nervous system anatomy and physiology",903,"UC_Ro1TpdmUkhgck7DbPDUrQ"],["Nervous-System","OBXrQOag1zs","mcq","Cranial Nerves One Shot | Most Important MCQs For RRB Nursing Superintendent Exam 2026","Cranial nerves",669,"UC_Ro1TpdmUkhgck7DbPDUrQ"],["Neurological-System","s2BCKMkwWrU","theory","Lumbar Puncture One Shot | RRB Nursing Superintendent, PGIMER, SGPGI, NORCET, CHO","Lumbar puncture",1867,"UC_Ro1TpdmUkhgck7DbPDUrQ"],["Pharmacology","VzB6ln9qd6M","theory","High-Alert Medications: Importance, Nursing Responsibilities & Patient Safety","Medication safety",667,"UC69Jc_ccR3cSxJysGm0PVTQ"]];
assert.equal(new Set(shortSupplementalVideos.map(v=>v[1])).size,shortSupplementalVideos.length,'Supplemental video watch IDs must be unique');
for(const [chapter,id,kind,title,topic,durationSeconds,channelId] of shortSupplementalVideos){
 const source='Chapters/'+chapter+'/README.md';assert(resources[source],'Supplemental video chapter missing: '+source);
 if(Object.values(videoCatalog).some(list=>list.some(v=>v.id===id)))continue;
 const list=videoCatalog[chapter]||=[];
 list.push({id,kind,title,topic,source,url:'https://www.youtube.com/watch?v='+id,channelId,durationSeconds,evidence:'Public publisher shelf verified 28 December 2026; supplementary teaching and practice; full playback not independently reviewed'});
}
// A video explicitly classified as question practice anywhere must not be filed as theory.
// Keep each source association and explicit MCQ/PYQ category, without duplicating a source entry.
function separatePracticeVideos(catalog){
 const practice=new Map();
 for(const list of Object.values(catalog))for(const v of list)if(v.kind==='mcq'||v.kind==='pyq'){
  const kinds=practice.get(v.id)||new Map();if(!kinds.has(v.kind))kinds.set(v.kind,v);practice.set(v.id,kinds);
 }
 for(const [chapter,list] of Object.entries(catalog)){
  const seen=new Set(),clean=[];
  for(const v of list){
   const kinds=practice.get(v.id),preferred=kinds?.get('mcq')||kinds?.get('pyq');
   const entry=v.kind==='theory'&&preferred?{...v,kind:preferred.kind,title:preferred.title,evidence:preferred.evidence}:v;
   const key=entry.id+'|'+entry.kind+'|'+entry.source;
   if(!seen.has(key)){seen.add(key);clean.push(entry)}
  }
  catalog[chapter]=clean;
 }
 return catalog;
}
const sampleCatalog={A:[{id:'example',kind:'theory',source:'a',title:'lecture'},{id:'example',kind:'mcq',source:'b',title:'MCQ'}],B:[{id:'example',kind:'theory',source:'c',title:'lecture'}]};
separatePracticeVideos(sampleCatalog);assert(sampleCatalog.A.every(v=>v.kind==='mcq'));assert.equal(sampleCatalog.B[0].kind,'mcq');
const originalVideoIds=new Set(Object.values(videoCatalog).flat().map(v=>v.id));
separatePracticeVideos(videoCatalog);
const categorizedVideos=Object.values(videoCatalog).flat(),practiceIds=new Set(categorizedVideos.filter(v=>v.kind!=='theory').map(v=>v.id));
assert(categorizedVideos.every(v=>v.kind!=='theory'||!practiceIds.has(v.id)),'Practice video must not appear in Theory');
assert.deepEqual(new Set(categorizedVideos.map(v=>v.id)),originalVideoIds,'All video IDs retained');
for(const list of Object.values(videoCatalog))list.sort((a,b)=>a.kind.localeCompare(b.kind)||a.source.localeCompare(b.source)||a.title.localeCompare(b.title));
console.log('VIDEO CATALOG:',JSON.stringify({chapters:Object.values(videoCatalog).filter(v=>v.length).length,links:Object.values(videoCatalog).reduce((n,v)=>n+v.length,0),uniqueVideos:new Set(Object.values(videoCatalog).flat().map(v=>v.id)).size,byKind:Object.fromEntries(['theory','mcq','pyq'].map(k=>[k,new Set(Object.values(videoCatalog).flat().filter(v=>v.kind===k).map(v=>v.id)).size]))}));
for(const c of chapters){const list=videoCatalog[c.id]||[];console.log('VIDEO CHAPTER:',JSON.stringify({chapter:c.id,unique:new Set(list.map(v=>v.id)).size,links:list.length,byKind:Object.fromEntries(['theory','mcq','pyq'].map(k=>[k,new Set(list.filter(v=>v.kind===k).map(v=>v.id)).size]))}));}
const missionTarget=48000;
// Root full-syllabus mocks are distinct from the 36 chapter inventories.
const masterDir=path.join(root,'Mock-Tests');
const masterFiles=walk(masterDir).map(f=>({path:path.relative(root,f).split(path.sep).join('/'),markdown:fs.readFileSync(f,'utf8')})).filter(f=>masterPaperProfile(f.path));
const reviewedDigests=JSON.parse(fs.readFileSync(path.join(__dirname,'master-mock-releases.json'),'utf8'));
const masterArchiveManifest=JSON.parse(fs.readFileSync(path.join(__dirname,'master-mock-archives.json'),'utf8'));
const masterComposites=JSON.parse(fs.readFileSync(path.join(root,'deployment/master-mock-composites.json'),'utf8'));
assert.equal(masterComposites.schema,1,'Composite provenance schema');
assert(masterComposites.papers&&typeof masterComposites.papers==='object'&&!Array.isArray(masterComposites.papers),'Composite provenance manifest map');
const sourceRecords=new Map(chapters.flatMap(c=>c.records).map(r=>[r.path,r]));
const sourceLookup=row=>{
 const record=sourceRecords.get(row.sourcePath);
 // First rollout is active original practice only. No arbitrary historical
 // snapshots and no retired/held/draft/PYQ/chapter-mock sources.
 if(heldPaths.has(row.sourcePath)||!record||record.category!=='mcq')return null;
 const raw=fs.readFileSync(path.join(root,row.sourcePath)),blob=createHash('sha1').update('blob '+raw.length+'\0').update(raw).digest('hex'),md=raw.toString('utf8');
 if(blob!==row.sourceBlob||!/\boriginal\b/i.test(md.slice(0,1600)))return null;
 const found=parseBank(md).items.filter(q=>q.id===row.sourceId);
 if(found.length!==1)return null;
 const q=found[0],active=missionStems.has(normalizeMissionStem(q.stem));
 if(!active||!record.questionKeys.includes(practiceKey(q)))return null;
 return {q,category:'mcq',reviewable:true,blob,digest:createHash('sha256').update(raw).digest('hex'),active:true};
};
const masterSeries=buildMasterCatalog(masterFiles,chapters.map(c=>c.id),reviewedDigests,{parseBank,countSlots,questionDifficulty,practiceKey,bankSignature,digest:s=>createHash('sha256').update(s,'utf8').digest('hex'),sourceLookup,chapterMockStems},[...missionStems],masterArchiveManifest,masterComposites.papers);
// Exact reviewed whole-mock difficulty is additive metadata only. Existing
// item difficulty histograms, grading identities and question counts stay intact.
const difficultyRecords=[...chapters.flatMap(c=>c.records),...historicalRecords,...masterSeries.records,...masterSeries.archives];
let reviewedMockCount=require('../deployment/mock-difficulty.cjs').applyNursingReviews(root,difficultyRecords,{parseBank,bankSignature,questionDifficulty,countSlots},{activeDigests:reviewedDigests,archiveManifest:masterArchiveManifest,profiles:masterSeries.profiles});
const jsonAdmission=require('../deployment/nursing/verify-json-master-reviews.cjs');
const jsonIndex=JSON.parse(fs.readFileSync(path.join(root,'deployment/nursing/json-master-releases.json'),'utf8'));
const typed=jsonAdmission.buildReviewedJsonMasters(root,jsonIndex,jsonAdmission.reviewedCorpus(root,jsonIndex,chapters.map(c=>c.id)));
const jsonPayloadDir=path.join(__dirname,'master-json-data');
if(fs.existsSync(jsonPayloadDir)&&fs.lstatSync(jsonPayloadDir).isSymbolicLink())throw Error('Unsafe JSON master generated path');
fs.rmSync(jsonPayloadDir,{recursive:true,force:true});
if(typed.payloads.length)fs.mkdirSync(jsonPayloadDir,{recursive:true});
for(const payload of typed.payloads)fs.writeFileSync(path.join(__dirname,payload.path),payload.bytes,{flag:'wx'});
masterSeries.records.push(...typed.records);masterSeries.slots+=typed.slots;masterSeries.banks+=typed.banks;
difficultyRecords.push(...typed.records);reviewedMockCount+=typed.banks;
console.log('NURSING WHOLE-MOCK DIFFICULTY:',reviewedMockCount,'reviewed;',difficultyRecords.filter(r=>r.category==='mock').length-reviewedMockCount,'pending');
const beforeMaster=missionStems.size;
for(const record of masterSeries.records){
 if(record.format==='nursing-json-v1'){
  const exact=typed.payloads.find(x=>x.record===record);
  if(!exact)throw Error('Missing admitted JSON master payload');
  const items=require('./master-json-paper.js').validatePayload(JSON.parse(exact.bytes.toString('utf8')));
  for(const item of items)missionStems.add(normalizeMissionStem(item.stem));
 }else{
  const file=masterFiles.find(f=>f.path===record.path);
  for(const item of parseBank(file.markdown).items)missionStems.add(normalizeMissionStem(item.stem));
 }
}
const reusedActive=masterSeries.records.reduce((n,r)=>n+(r.composition?.activeReusedQuestions??0),0);
assert.equal(missionStems.size-beforeMaster,masterSeries.slots-reusedActive,'Master series adds every fresh stem and only previously inactive reused stems');
const activeRecords=[...chapters.flatMap(c=>c.records),...masterSeries.records];
const activeSlots=cats.reduce((sum,k)=>sum+totals[k],0)+masterSeries.slots;
const scoreableOccurrences=activeRecords.reduce((sum,r)=>sum+r.scoreable,0);
const distinctParserKeys=new Set(activeRecords.flatMap(r=>r.questionKeys)).size;
function missionProgress(distinctStems){assert(Number.isSafeInteger(distinctStems)&&distinctStems>=0,'Invalid distinct stem count');return {targetQuestions:missionTarget,distinctStems,remainingQuestions:Math.max(0,missionTarget-distinctStems),completionPercent:Number((distinctStems*100/missionTarget).toFixed(2))}}
assert.deepEqual(missionProgress(0),{targetQuestions:48000,distinctStems:0,remainingQuestions:48000,completionPercent:0});
assert.equal(missionProgress(48001).remainingQuestions,0);
assert(missionStems.size<=scoreableOccurrences&&distinctParserKeys<=scoreableOccurrences&&scoreableOccurrences<=activeSlots,'Mission and slot inventory consistency');
const missionGoal={...missionProgress(missionStems.size),activeSlots,scoreableOccurrences,distinctParserKeys};
const heldActive=publicationHolds.entries.filter(x=>!x.draft);
const heldDraftPaths=publicationHolds.entries.filter(x=>x.draft).map(x=>x.path);
const heldSummary={paths:[...heldPaths.keys()],folderAliases:publicationHolds.folderAliases,slots:heldActive.reduce((n,r)=>n+r.slots,0),scoreable:heldActive.reduce((n,r)=>n+r.scoreable,0),uniqueStemsExcluded:[...heldStems].filter(s=>!missionStems.has(s)).length,draftPaths:heldDraftPaths,draftSlots:heldDraftSlots,draftScoreable:heldDraftScoreable};
assert.equal(heldDraftSlots,240,'Only explicitly reviewed draft fragments are held');
assert(chapters.some(c=>c.records.some(r=>r.path==='Chapters/Eye-and-ENT-Nursing/Mock-Tests/Eye-and-ENT-Nursing-Mock-Test-01-120-MCQs.md'&&r.slots===120)),'Assembled Mock 01 must remain active');
assert(heldSummary.uniqueStemsExcluded<=heldSummary.scoreable);
console.log('PUBLICATION HOLD:',JSON.stringify(heldSummary));
console.log('MISSION GOAL:',JSON.stringify(missionGoal));
const homeLibraryIndex=fs.readFileSync(path.join(root,'Chapters','NORCET-Full-Chapter-Index.md'),'utf8').split(/\r?\n/).map(line=>line.match(/^## Workstream\s+\d+\s+[—–-]\s+(.+)$/)?.[0]||line.match(/^\| \[([^\]]+)\]\(([A-Za-z0-9-]+)\/README\.md\)/)?.[0]||'').filter(Boolean).join('\n');
assert(homeLibraryIndex.includes('## Workstream')&&homeLibraryIndex.includes('/README.md)'),'Home library index projection is empty');
const output={schema:1,homeLibraryIndex,missionGoal,masterSeries,videoCatalog,historicalRecords,draftRecords,publicationHolds:heldSummary,generatedAt:new Date().toISOString(),sourceCommit:execFileSync('git',['rev-parse','HEAD'],{cwd:root,encoding:'utf8'}).trim(),method:'Counts include questions with four answer choices in published chapter study files and reviewed root full-syllabus mocks, excluding unfinished draft question sets. Chapter totals and banks below exclude the separate master series. Draft records remain separately available. Some questions appear in both topic practice and mock tests. Reported exam questions may not be official papers. Theory counts use published theory documents, one topic per document; indexes, research notes and drafts are excluded. Notes without questions do not add to question counts.',chapters,totals,banks,resources};
fs.writeFileSync(path.join(__dirname,'study-metrics.json'),JSON.stringify(output));
// Fresh Home views only need count, title and video-ID metadata. Keep the exact
// full inventory for readers, practice, personal progress and detailed insights.
const homeRecord=({questionKeys,cacheFingerprint,...record})=>record;
const homeMetrics={...output,homeSummary:true,
 chapters:output.chapters.map(c=>({...c,records:c.records.map(homeRecord)})),
 historicalRecords:output.historicalRecords.map(homeRecord),
 draftRecords:output.draftRecords.map(homeRecord),
 masterSeries:{...output.masterSeries,records:output.masterSeries.records.map(homeRecord),archives:output.masterSeries.archives.map(homeRecord)},
 // The Home surface uses the exact display title, classification, flags and
 // counts; detailed reader subtitle, chapter, source title and anchors belong
 // to the full inventory and are not needed for Home navigation.
 resources:Object.fromEntries(Object.entries(output.resources).map(([p,{anchors,chapter,sourceTitle,subtitle,...resource}])=>[p,resource])),
 videoCatalog:Object.fromEntries(Object.entries(output.videoCatalog).map(([chapter,videos])=>[chapter,videos.map(({id,kind})=>({id,kind}))]))};
assert.deepEqual(homeMetrics.totals,output.totals);
assert.deepEqual(homeMetrics.banks,output.banks);
assert.deepEqual(homeMetrics.missionGoal,output.missionGoal);
assert.deepEqual(homeMetrics.chapters.map(c=>[c.id,c.totals,c.banks]),output.chapters.map(c=>[c.id,c.totals,c.banks]));
assert(homeMetrics.chapters.every(c=>c.records.every(r=>!Object.hasOwn(r,'questionKeys'))));
assert.deepEqual(Object.keys(homeMetrics.resources),Object.keys(output.resources));
for(const [p,resource] of Object.entries(homeMetrics.resources)){
 const {anchors,chapter,sourceTitle,subtitle,...expected}=output.resources[p];
 assert.deepEqual(resource,expected);
}
const homeBytes=JSON.stringify(homeMetrics);
assert(Buffer.byteLength(homeBytes)<Buffer.byteLength(JSON.stringify(output)),'Home projection must be smaller than full inventory');
fs.writeFileSync(path.join(__dirname,'study-home-metrics.json'),homeBytes);
console.log('FRESH HOME INVENTORY:',JSON.stringify({bytes:Buffer.byteLength(homeBytes),fullBytes:Buffer.byteLength(JSON.stringify(output))}));
console.log('STUDY METRICS:',JSON.stringify({chapters:chapters.length,totals,banks}), 'all per-file sums verified.');
console.log('RESOURCE TITLES:',Object.keys(resources).length,'Markdown documents indexed with consistent display metadata.');
const mixedConcepts=conceptPracticeAudit.filter(x=>x.slots>0),reviewConcepts=conceptPracticeAudit.filter(x=>!x.slots&&(x.questionHeadings||x.optionMarkers>=4||x.practiceHeadings));
const conceptAudit={sourceCommit:output.sourceCommit,documents:conceptPracticeAudit.length,chapters:new Set(conceptPracticeAudit.map(x=>x.path.split('/')[1])).size,embeddedSlots:mixedConcepts.reduce((n,x)=>n+x.slots,0),scoreable:mixedConcepts.reduce((n,x)=>n+x.scoreable,0),mixed:mixedConcepts,review:reviewConcepts,documentsReviewed:conceptPracticeAudit};
fs.writeFileSync(path.join(__dirname,'concept-practice-audit.json'),JSON.stringify(conceptAudit));
console.log('CONCEPT PRACTICE AUDIT:',JSON.stringify({documents:conceptAudit.documents,chapters:conceptAudit.chapters,embeddedSlots:conceptAudit.embeddedSlots,scoreable:conceptAudit.scoreable,mixed:mixedConcepts.length,review:reviewConcepts.length}));
for(const row of mixedConcepts)console.log('CONCEPT MIXED:',JSON.stringify(row));
for(const row of reviewConcepts)console.log('CONCEPT REVIEW:',JSON.stringify(row));

const issues=[],typeCounts={},sameTitles=new Map();
for(const [file,m] of Object.entries(resources)){
 typeCounts[m.type]=(typeCounts[m.type]||0)+1;
 const flags=[];
 if(!m.title||!m.subtitle||!m.type)flags.push('missing-display-field');
 if(/^(?:README|MCQs?|Theory|Notes|Questions|Index|Practice|Mock test|Study resource|Day\s*\d+)$/i.test(m.title))flags.push('generic-title');
 if(!m.sourceTitle)flags.push('no-source-h1');
 if(/(?:\.md$|[*_\x60]|<[^>]+>)/i.test(m.title))flags.push('markup-or-filename-residue');
 if(m.title.length>145)flags.push('long-title');
 if(m.draft&&m.type!=='Draft question set')flags.push('draft-type-mismatch');
 const group=m.chapter+'\u0000'+m.type+'\u0000'+m.title.toLowerCase();
 if(!sameTitles.has(group))sameTitles.set(group,[]);sameTitles.get(group).push(file);
 if(flags.length)issues.push({file,title:m.title,sourceTitle:m.sourceTitle,type:m.type,flags});
 assert(m.title&&m.subtitle&&m.type,'Missing title metadata: '+file);
}
for(const files of sameTitles.values())if(files.length>1)issues.push({files,title:resources[files[0]].title,type:resources[files[0]].type,flags:['same-display-title-in-chapter']});
const titleAudit={sourceCommit:output.sourceCommit,documents:Object.keys(resources).length,typeCounts,issues,method:'Every display metadata entry checked for required fields, generic headings, missing source H1, residual markup, length, draft status and duplicate titles. Semantic accuracy requires review of flagged source documents.'};
fs.writeFileSync(path.join(__dirname,'title-audit.json'),JSON.stringify(titleAudit));
console.log('TITLE AUDIT:',JSON.stringify({documents:titleAudit.documents,typeCounts,issues:issues.length}));
for(const item of issues)console.log('TITLE REVIEW:',JSON.stringify(item));
