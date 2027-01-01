'use strict';
const assert=require('node:assert/strict');
const {completionRecords,completionState,completionSummary,clearScope}=require('./progress.js');
const p='Chapters/X/MCQs/A.md',m='Chapters/X/Mock-Tests/M.md',t='Chapters/X/Concepts/T.md',draft='Chapters/X/Mock-Tests/Draft.md';
const data={chapters:[{id:'X',records:[{path:p,category:'mcq',slots:20,scoreable:20},{path:m,category:'mock',slots:120,scoreable:120},{path:draft,category:'mock',slots:10,scoreable:10}]}],resources:{[p]:{type:'Topic MCQs',title:'A'},[m]:{type:'Mock test',title:'M'},[t]:{type:'Theory',title:'T'},[draft]:{type:'Draft question set',draft:true,title:'Draft'}}};
const records=completionRecords(data);assert.equal(records.length,3);
const marks={[p]:{slots:20}},routine={days:{today:{[p]:['a']}},banks:{[p]:{questions:{a:{},b:{}}},[m]:{questions:{x:{}}}}};
assert.deepEqual(completionSummary(records,marks,routine),{done:1,total:3,slots:140,covered:21,checked:3,percent:33.3,questionPercent:15});
assert.equal(completionState({...records.find(x=>x.path===p),slots:21},marks,routine).changed,true);
assert.equal(completionState({...records.find(x=>x.path===p),slots:21},marks,routine).done,false);
clearScope(marks,routine,[p]);assert.equal(marks[p],undefined);assert.equal(routine.banks[p],undefined);assert(routine.banks[m]);assert.deepEqual(routine.days,{today:{[p]:['a']}});
assert.equal(completionSummary(records,marks,routine).covered,1);
console.log('Completion tracking, resource percentages, question coverage, changed bank detection and scoped reset tests passed.');

const keyRecord={path:p,slots:2,scoreable:2,questionKeys:['a','b'],signature:'v1'};
let checked={banks:{[p]:{questions:{a:{},b:{},obsolete:{}}}}};
assert.equal(completionState(keyRecord,{},checked).automatic,true);
assert.equal(completionState(keyRecord,{},checked).checked,2);
assert.equal(completionState({...keyRecord,questionKeys:['a','c'],signature:'v2'}, {},checked).done,false);
assert.equal(completionState({...keyRecord,slots:3}, {},checked).done,false);
assert.equal(completionState(keyRecord,{[p]:{mode:'pending',slots:2}},checked).done,false);
assert.equal(completionState({...keyRecord,signature:'v2'},{[p]:{slots:2,signature:'v1'}},{banks:{}}).changed,true);
assert.equal(completionState({...keyRecord,questionKeys:['a','a']},{},checked).done,false);
console.log('Automatic completion, exact current-question matching, manual override and changed-source tests passed.');

const {mockSummary,mockCountText,inventoryLabelParts,progressTagInfo}=require('./progress.js');
assert.deepEqual(mockSummary(data,data.chapters[0].records),{tests:1,questions:120,drafts:1,draftQuestions:10,otherQuestions:0});
assert.equal(mockCountText(mockSummary(data,data.chapters[0].records)),'1 mock test · 120 questions');
assert.deepEqual(inventoryLabelParts('Chapters/X/Mock-Tests/',data).map(x=>x.text),['1 mock test · 120 questions']);
const miniPath='Chapters/X/MCQs/Mini-Mock.md',miniData={...data,resources:{...data.resources,[miniPath]:{type:'Mock test'}},chapters:[{...data.chapters[0],records:[...data.chapters[0].records,{path:miniPath,category:'mock',slots:20}]}]};
assert.deepEqual(inventoryLabelParts('Chapters/X/MCQs/',miniData).filter(x=>x.text.includes('mock')).map(x=>x.text),['1 mini mock · 20 questions']);
assert.deepEqual(inventoryLabelParts('Chapters/X/Mock-Tests/',miniData).map(x=>x.text),['1 mock test · 120 questions']);
assert.equal(mockCountText(mockSummary(data,[])),'0 mock tests · 0 questions');
assert.deepEqual(progressTagInfo({done:false,checked:1}),['In progress','active']);
assert.deepEqual(progressTagInfo({done:true}),['Completed','done']);
console.log('Published mock test counts, separate draft counts, zero state and personal study labels passed.');

const {theoryRecords,theoryCountText}=require('./progress.js');
const theoryData={...data,resources:{...data.resources,'Chapters/X/Concepts/README.md':{type:'Resource index'},'Chapters/X/Concepts/Research-Audit.md':{type:'Research and evidence notes'},'Chapters/X/Concepts/Draft.md':{type:'Theory',draft:true},'Chapters/Y/Concepts/Topic.md':{type:'Theory',title:'Y'}}};
assert.equal(theoryRecords(theoryData).length,2);assert.equal(theoryRecords(theoryData,'Chapters/X/README.md').length,1);assert.equal(theoryRecords(theoryData,'Chapters/X/Concepts/').length,1);assert.equal(theoryRecords(theoryData,t).length,1);assert.equal(theoryRecords(theoryData,'Chapters/X/MCQs/').length,0);
assert.equal(theoryCountText(1),'1 theory topic');assert.equal(theoryCountText(0),'0 theory topics');assert.equal(inventoryLabelParts('Chapters/X/Concepts/',theoryData)[0].text,'1 theory topic');
console.log('Theory topic totals exclude drafts, indexes and research notes, and match chapter/folder scope.');

const {resourceProgressPercent,aggregateProgress}=require('./progress.js');
assert.deepEqual(progressTagInfo({done:false,checked:0,changed:true}),['Not started','neutral']);
assert.deepEqual(progressTagInfo({done:false,checked:1,changed:true}),['In progress','active']);
const four=['mcq','mock','pyq','theory'].map((kind,i)=>({kind,path:'p'+i,slots:kind==='theory'?0:4,scoreable:kind==='theory'?0:4,questionKeys:kind==='theory'?null:['a','b','c','d']}));
assert.deepEqual(aggregateProgress(four,{}, {banks:{}}),{percent:0,label:'Not started',kind:'neutral'});
for(const record of four){assert.equal(progressTagInfo(completionState(record,{}, {banks:{}}))[0],'Not started');assert.equal(progressTagInfo(completionState(record,{[record.path]:{slots:record.slots}}, {banks:{}}))[0],'Completed');if(record.slots){const x=completionState(record,{}, {banks:{[record.path]:{questions:{a:{}}}}});assert.equal(resourceProgressPercent(x),25);assert.equal(progressTagInfo(x)[0],'In progress')}}
assert.deepEqual(aggregateProgress(four,{}, {banks:{p0:{questions:{a:{}}}}}),{percent:6.3,label:'In progress',kind:'active'});
assert.equal(aggregateProgress(four,Object.fromEntries(four.map(r=>[r.path,{slots:r.slots}])),{banks:{}}).label,'Completed');
assert.equal(resourceProgressPercent({done:false,checked:1,slots:10000}),0.1);
assert.equal(resourceProgressPercent({done:false,checked:4,slots:4}),99.9);
console.log('Consistent Not started, In progress and Completed states across MCQ, mock, PYQ, theory and aggregate progress passed.');

const {videoProvider,chapterStudyPriority,priorityNames}=require('./progress.js');
assert.equal(videoProvider({title:'Nursing Wallah — Cardiac MCQ practice'}),'Nursing Wallah');
assert.equal(videoProvider({title:'Utkarsh Nursing Classes — NORCET'}),'Utkarsh Nursing');
assert.equal(videoProvider({title:'NNL ONE — concept lecture'}),'Nursing Next Live');
assert.equal(videoProvider({title:'Adda247 — clinical practice'}),'Adda247 Nursing');
assert.equal(videoProvider({title:'Mayo Clinic — epilepsy'}),'');
assert.equal(videoProvider({title:'NORCET exam practice'}),'');
assert.equal(chapterStudyPriority['Nursing-Foundations'],'most');
assert.equal(chapterStudyPriority['Anatomy-and-Physiology'],'foundation');
assert.equal(chapterStudyPriority['Not-reviewed'],undefined);
console.log('Coaching-title match and editorial priority are separate from question completion and PYQ provenance.');

// Every actual chapter must have an explicit editorial study priority.
const chapterDirs=require('node:fs').readdirSync(require('node:path').join(__dirname,'../Chapters'),{withFileTypes:true}).filter(x=>x.isDirectory()).map(x=>x.name).sort();
assert.deepEqual(Object.keys(chapterStudyPriority).sort(),chapterDirs);
assert.deepEqual(priorityNames,{most:'Most important',high:'Very important',important:'Important',foundation:'Basic'});
assert.ok(Object.values(chapterStudyPriority).every(x=>Object.hasOwn(priorityNames,x)));
assert.equal(chapterStudyPriority['Emergency-and-Critical-Care-Nursing'],'most');
console.log('All chapter directories have one plain-English study priority label.');

const {parseVideoDone,validVideoId}=require('./progress.js');
assert.equal(validVideoId('W3PHS7Akq4k'),true);
assert.equal(validVideoId('bad'),false);
assert.deepEqual([...parseVideoDone('["W3PHS7Akq4k","W3PHS7Akq4k","bad",null]')],['W3PHS7Akq4k']);
assert.equal(parseVideoDone('{broken').size,0);
assert.equal(parseVideoDone('{}').size,0);
console.log('Video completion IDs are deduplicated and malformed saved values are safe.');

const {parseVideoRecent}=require('./progress.js');
assert.deepEqual(parseVideoRecent('[{"id":"W3PHS7Akq4k","title":"Neurological practice","kind":"mcq","chapter":"Neurological-System"},{"id":"bad","kind":"theory"}]'),[{id:'W3PHS7Akq4k',title:'Neurological practice',kind:'mcq',chapter:'Neurological-System'}]);
assert.deepEqual(parseVideoRecent('invalid'),[]);

const {uniqueVideoCount,scopedVideoCounts,sectionResourceText}=require('./progress.js');
const videoData={...data,resources:{},videoCatalog:{X:[{id:'W3PHS7Akq4k',kind:'theory',source:t},{id:'W3PHS7Akq4k',kind:'theory',source:p},{id:'A_Y7DtgZbyg',kind:'mcq',source:t},{id:'XRu9B06VJgY',kind:'pyq',source:t}]}};
assert.equal(uniqueVideoCount(videoData.videoCatalog.X,'theory'),1);
assert.deepEqual(scopedVideoCounts(videoData,'Chapters/X/MCQs/'),{theory:0,mcq:1,pyq:0});
assert.deepEqual(scopedVideoCounts(videoData,'Chapters/X/Concepts/'),{theory:1,mcq:0,pyq:0});
assert.deepEqual(inventoryLabelParts('Chapters/X/Concepts/',videoData).map(x=>x.text),['1 YouTube theory lecture']);
assert.equal(sectionResourceText('theory',0,1),'1 YouTube theory lecture');
assert.equal(sectionResourceText('mcq',604,2),'604 available questions · 2 YouTube MCQ practice videos');
assert.equal(sectionResourceText('pyq',0,1),'1 YouTube PYQ discussion video');

const mixedPath='Chapters/X/Concepts/Mixed.md',mixedRecord={path:mixedPath,category:'embedded',slots:40,scoreable:40,questionKeys:['a'],signature:'original'};
const mixedData={...data,chapters:[{id:'X',records:[...data.chapters[0].records,mixedRecord]}],resources:{...data.resources,[mixedPath]:{type:'Mixed theory and MCQ practice',title:'Mixed',slots:40}}};
const {resourceInScope,scopedInventoryRecords}=require('./progress.js');
assert.equal(theoryRecords(mixedData,'Chapters/X/Concepts/').length,1);
assert(!scopedInventoryRecords('Chapters/X/Concepts/',mixedData).some(r=>r.path===mixedPath));
assert(scopedInventoryRecords('Chapters/X/MCQs/',mixedData).some(r=>r.path===mixedPath));
assert(!resourceInScope(mixedPath,'Chapters/Y/MCQs/',mixedData));
const mixedProgress=completionRecords(mixedData).find(r=>r.path===mixedPath);
assert.equal(mixedProgress.kind,'embedded');assert.equal(mixedProgress.signature,'original');assert.equal(mixedProgress.path,mixedPath);
assert(completionState(mixedProgress,{[mixedPath]:{slots:40,signature:'original'}},{banks:{}}).done);
console.log('Mixed concept MCQs correctly scoped with original completion identity retained.');

// Video progress is deduplicated by valid YouTube ID, independent of question history.
const {videoCompletionMetrics}=require('./progress.js');
const videoProgressFixture=[{id:'abcdefghijk',kind:'theory'},{id:'abcdefghijk',kind:'theory'},{id:'abcdefghijk',kind:'mcq'},{id:'12345678901',kind:'mcq'},{id:'invalid',kind:'pyq'}];
assert.deepEqual(videoCompletionMetrics(videoProgressFixture,new Set(['abcdefghijk','ZZZZZZZZZZZ'])),{total:2,completed:1,pending:1,percent:50});
assert.deepEqual(videoCompletionMetrics(videoProgressFixture,new Set(['abcdefghijk']),'theory'),{total:1,completed:1,pending:0,percent:100});
assert.deepEqual(videoCompletionMetrics([],new Set(['abcdefghijk'])),{total:0,completed:0,pending:0,percent:0});

// Video filters keep valid placements and match manual video completion only.
const {filterStudyVideos}=require('./progress.js');
const doneVideos=new Set(['abcdefghijk']);
assert.deepEqual(filterStudyVideos(videoProgressFixture,doneVideos,'pending').map(v=>v.id),['12345678901']);
assert.equal(filterStudyVideos(videoProgressFixture,doneVideos,'done').length,3);
assert.equal(filterStudyVideos(videoProgressFixture,doneVideos,'','nursing','Nursing Foundations').length,4);
assert.equal(filterStudyVideos(videoProgressFixture,doneVideos,'done','unmatched').length,0);
assert.equal(videoCompletionMetrics(filterStudyVideos(videoProgressFixture,doneVideos,'done'),doneVideos).total,1);

// URL status is allowlisted and scoped pending links encode chapter IDs.
const {normalizeVideoStatus,pendingVideoHref}=require('./progress.js');
assert.equal(normalizeVideoStatus('pending'),'pending');assert.equal(normalizeVideoStatus('done'),'done');
for(const value of [null,'all','active','invalid',''])assert.equal(normalizeVideoStatus(value),'');
assert.equal(pendingVideoHref(),'./?progress=1&kind=videos&videoStatus=pending');
assert.equal(pendingVideoHref('A & B'),'./?progress=1&kind=videos&videoStatus=pending&chapter=A%20%26%20B');

const {verifiedVideoProvider,videoProviderBadge,videoRank,compareStudyVideos,recommendedStudyVideos}=require('./progress.js');
const pw={id:'q4pI8nzTclw',kind:'mcq',title:'Aarogyam Prime NORCET FON MCQ'};
const marathon={id:'12345678901',kind:'mcq',title:'NORCET MCQ 5 hour marathon'};
const named={id:'abcdefghijk',kind:'mcq',title:'NPrep — NORCET MCQ'};
assert.equal(verifiedVideoProvider(pw),'Nursing Wallah');
assert.equal(videoProviderBadge(pw),'Nursing Wallah');
assert.equal(videoProviderBadge(named),'');
assert.equal(verifiedVideoProvider(named),'');
assert.equal(videoProviderBadge({id:'abcdefghijk',title:'Random practice'}),'');
assert(videoRank(pw)>videoRank(marathon));
assert.deepEqual([marathon,pw,named].sort(compareStudyVideos).map(v=>v.id),[pw.id,named.id,marathon.id]);
assert.deepEqual(recommendedStudyVideos([pw,pw,named,marathon]).map(v=>v.id),[pw.id,named.id]);
assert.equal(recommendedStudyVideos([pw]).length,0);
assert.equal(recommendedStudyVideos([{...pw,kind:'theory'},marathon]).length,0);
assert.equal(filterStudyVideos([pw,named],new Set(),'','nursing wallah').length,1);
console.log('Verified creator badges, unverified title-only attribution omitted, exam priority, marathon deprioritization, recommendation dedup and creator search passed.');

// Exact channel-shelf IDs and runtime labels; title mentions never prove the creator.
const {videoCreatorLabel,videoDuration}=require('./progress.js');
const shortRecall={id:'kSAEfbEuA_8',kind:'pyq',title:'Fundamentals of nursing — NORCET Mains reported recall discussion',durationSeconds:538};
assert.equal(videoCreatorLabel(shortRecall),'NPrep');assert.equal(videoDuration(shortRecall),'8:58');
assert.equal(videoCreatorLabel(named),'');assert.equal(videoDuration(named),'');
assert.equal(videoCreatorLabel({id:'5y2t3NkcV88'}),'Nursing Wallah');
assert(compareStudyVideos(shortRecall,named)<0);
assert(compareStudyVideos({id:'q4pI8nzTclw',title:'Lecture',kind:'theory'},named)<0);

// Written note links route to the actual dedicated video row even with no theory video.
const {noteVideoId,noteVideoTarget}=require('./progress.js');
assert.equal(noteVideoId('https://youtu.be/kSAEfbEuA_8?t=23'),'kSAEfbEuA_8');
assert.equal(noteVideoId('https://www.youtube.com/shorts/kSAEfbEuA_8'),'kSAEfbEuA_8');
assert.equal(noteVideoId('https://youtube.com.evil.example/watch?v=kSAEfbEuA_8'),null);
assert.equal(noteVideoTarget(shortRecall,'Nursing-Foundations'),require('./study-routes.js').nativeHref('Chapters/Nursing-Foundations/Previous-Year-Questions/','#reader-video-kSAEfbEuA_8'));
assert.equal(noteVideoTarget({...shortRecall,kind:'mcq'},'Nursing-Foundations'),require('./study-routes.js').nativeHref('Chapters/Nursing-Foundations/MCQs/','#reader-video-kSAEfbEuA_8'));
assert.equal(noteVideoTarget({...shortRecall,kind:'theory'},'Nursing-Foundations'),'#reader-video-kSAEfbEuA_8');
assert.equal(noteVideoTarget({id:'invalid',kind:'mcq'},'Nursing-Foundations'),null);

// Actual current video creators are distinct from the coaching-priority badge.
assert.equal(videoCreatorLabel({id:'td6n7bkBW1I'}),'Adda247 Nursing');
assert.equal(videoProviderBadge({id:'NnU_veHD0sQ'}),'PW Nursing College Prep');
assert.equal(videoCreatorLabel({id:'sOhLGY0_j2I'}),'360 Degree Classes');
assert.equal(videoProviderBadge({id:'sOhLGY0_j2I'}),'');
assert.equal(videoCreatorLabel({id:'sOFqYK2Id9w'}),'ASHA Samvad MP');
assert.equal(videoCreatorLabel({id:'UVKl8uX6vUA'}),'Level Up RN');
assert.equal(videoProviderBadge({id:'UVKl8uX6vUA'}),'');
assert.equal(videoCreatorLabel({id:'unknown0000',title:'Adda247 Nursing'}),'');
assert(videoRank({id:'td6n7bkBW1I',title:'FON theory'})>videoRank({id:'UVKl8uX6vUA',title:'FON theory'}));

// Batch03: actual creator names only; neutral channels do not gain coaching priority.
assert.equal(videoCreatorLabel({id:"N6UCB3JUvvY"}),"Mission High Nursing Classes");assert.equal(videoProviderBadge({id:"N6UCB3JUvvY"}),"");
assert.equal(videoCreatorLabel({id:"9q-XjOLD9sM"}),"Hospital Quality Insights");assert.equal(videoProviderBadge({id:"9q-XjOLD9sM"}),"");
assert.equal(videoCreatorLabel({id:"Vv1Qsjkmytg"}),"ReLearn Setu");assert.equal(videoProviderBadge({id:"Vv1Qsjkmytg"}),"");
assert.equal(videoCreatorLabel({id:"NMTljsRxr5Q"}),"Level Up RN");assert.equal(videoProviderBadge({id:"NMTljsRxr5Q"}),"");
assert.equal(videoCreatorLabel({id:"KzUL1thZM6g"}),"Level Up RN");assert.equal(videoProviderBadge({id:"KzUL1thZM6g"}),"");
assert.equal(videoCreatorLabel({id:"B54Y3q3DIrg"}),"Level Up RN");assert.equal(videoProviderBadge({id:"B54Y3q3DIrg"}),"");
assert.equal(videoCreatorLabel({id:"W8-WlfOtSo0"}),"Nurse Marci");assert.equal(videoProviderBadge({id:"W8-WlfOtSo0"}),"");
assert.equal(videoCreatorLabel({id:"uHc64TxyQ8s"}),"Nursing Wallah");assert.equal(videoProviderBadge({id:"uHc64TxyQ8s"}),"Nursing Wallah");
assert.equal(videoCreatorLabel({id:"2avAZyfN1d0"}),"VITAL SUPPORT SAS");assert.equal(videoProviderBadge({id:"2avAZyfN1d0"}),"");
assert.equal(videoCreatorLabel({id:"4JLzNVARbO0"}),"MediQuality Partners");assert.equal(videoProviderBadge({id:"4JLzNVARbO0"}),"");
assert.equal(videoCreatorLabel({id:"WPvnLkdU5MU"}),"Nurse Educator Collective");assert.equal(videoProviderBadge({id:"WPvnLkdU5MU"}),"");
assert.equal(videoCreatorLabel({id:"U83QqnRFuq8"}),"Adda247 Nursing");assert.equal(videoProviderBadge({id:"U83QqnRFuq8"}),"Adda247 Nursing");
assert.equal(videoCreatorLabel({id:"9u34GUxB5cc"}),"Adda247 Nursing");assert.equal(videoProviderBadge({id:"9u34GUxB5cc"}),"Adda247 Nursing");
assert.equal(videoCreatorLabel({id:"4ngvErUP9a0"}),"Iram fatima");assert.equal(videoProviderBadge({id:"4ngvErUP9a0"}),"");
assert.equal(videoCreatorLabel({id:"hTBOsskvCSc"}),"Nursing Wallah");assert.equal(videoProviderBadge({id:"hTBOsskvCSc"}),"Nursing Wallah");

// Returning-user refreshes share exactly one synchronous snapshot; detached and ordinary callbacks do not read it.
{
 const {refreshProgressEntries}=require('./progress.js');
 const entries=new Map();let reads=0,ordinary=0,source={marks:{},routine:{banks:{[p]:{questions:{a:{}}}}}},seen=[];
 const read=()=>{reads++;return JSON.parse(JSON.stringify(source))};
 for(let i=0;i<240;i++)entries.set({isConnected:true},{usesSnapshot:true,fn:snap=>seen.push([snap,completionState({path:p,slots:2,scoreable:2,questionKeys:['a','b']},snap.marks,snap.routine).checked])});
 entries.set({isConnected:true},{usesSnapshot:false,fn:(...args)=>{assert.equal(args.length,0);ordinary++}});
 const removed={isConnected:false};entries.set(removed,{usesSnapshot:true,fn:()=>assert.fail('Detached callback invoked')});
 refreshProgressEntries(entries,read);assert.equal(reads,1);assert.equal(ordinary,1);assert.equal(entries.has(removed),false);assert.equal(seen.length,240);assert(seen.every(([snap,checked])=>snap===seen[0][0]&&checked===1));
 const first=seen[0][0];source.routine.banks[p].questions.b={};source.marks[p]={slots:2};seen=[];refreshProgressEntries(entries,read);
 assert.equal(reads,2);assert.equal(ordinary,2);assert(seen.every(([snap,checked])=>snap!==first&&snap===seen[0][0]&&checked===2));assert.equal(Object.keys(first.routine.banks[p].questions).length,1);
 refreshProgressEntries(new Map([[{isConnected:true},{usesSnapshot:false,fn:()=>{}}]]),read);assert.equal(reads,2);
}

// Enumerate the public resource index once, retaining exact chapter-prefix and ordering semantics.
{
 let enumerations=0;const extra='Chapters/XY/Concepts/Other.md',nested='Chapters/X/Nested/Concepts/Deep.md';
 const indexed=new Proxy({...data.resources,[extra]:{type:'Theory',title:'Other'},[nested]:{type:'Theory',title:'Deep'},'Other/X/Concepts/Ignore.md':{type:'Theory',title:'Ignore'}},{ownKeys(target){enumerations++;return Reflect.ownKeys(target)}});
 const input={chapters:[...data.chapters,{id:'XY',records:[]},{id:'X/Nested',records:[]}],resources:indexed};
 const result=completionRecords(input);assert.equal(enumerations,1);
 assert.deepEqual(result.filter(r=>r.chapter==='X').map(r=>r.path),[t,nested,p,m]);
 assert.deepEqual(result.filter(r=>r.chapter==='XY').map(r=>r.path),[extra]);
 assert.deepEqual(result.filter(r=>r.chapter==='X/Nested').map(r=>r.path),[nested]);
 assert.equal(result.some(r=>r.path===draft||r.path.startsWith('Other/')),false);
}

{
 const {progressCategoryScope}=require('./progress.js');
 const records=[{path:'A-mock',chapter:'A',kind:'mock'},{path:'A-mcq',chapter:'A',kind:'mcq'},{path:'A-import',chapter:'A',kind:'imported'},{path:'A-embedded',chapter:'A',kind:'embedded'},{path:'B-mock',chapter:'B',kind:'mock'},{path:'A-pyq',chapter:'A',kind:'pyq'},{path:'A-revision',chapter:'A',kind:'revision'}];
 const assert=require('node:assert/strict');
 assert.deepEqual(progressCategoryScope(records,'mock','A').map(r=>r.path),['A-mock']);
 assert.deepEqual(progressCategoryScope(records,'mcq','A').map(r=>r.path),['A-mcq','A-import','A-embedded']);
 assert.deepEqual(progressCategoryScope(records,'pyq','A').map(r=>r.path),['A-pyq']);
 assert.deepEqual(progressCategoryScope(records,'other','A').map(r=>r.path),['A-revision']);
 assert.deepEqual(progressCategoryScope(records,'videos','A'),[]);
 assert.equal(progressCategoryScope(records,'all','A').length,6);
}

// Library first render repeats hundreds of scoped inventory lookups. The index
// must enumerate a stable resource map once, then preserve exact scope order and
// content on each call. Replacing the inventory during hydration must reindex.
const {scopedProgressRecordsFor,invalidateTheoryScopeEntries,invalidateProgressScopeEntries}=require('./progress.js');
const realTheoryEntries=Object.entries(theoryData.resources);
const legacyTheory=(d,scope='')=>{const chapter=scope.split('/')[1],overview=scope==='Chapters/'+chapter+'/README.md';return Object.entries(d.resources||{}).filter(([path,m])=>m.type==='Theory'&&!m.draft&&path.startsWith('Chapters/')&&(!scope||(overview?path.startsWith('Chapters/'+chapter+'/'):scope.endsWith('/')?path.startsWith(scope):path===scope))).map(([path,m])=>({path,title:m.title,category:'theory',slots:0,chapter:path.split('/')[1]}))};
let enumerations=0;
const indexedData={...theoryData,resources:new Proxy(Object.fromEntries(realTheoryEntries),{ownKeys(o){enumerations++;return Reflect.ownKeys(o)}})};
const scopedChecks=['Chapters/X/Concepts/','Chapters/Y/Concepts/','Chapters/X/MCQs/','Chapters/X/README.md',t,'Chapters/Z/Concepts/'];
for(let round=0;round<3;round++)for(const scope of scopedChecks)assert.deepEqual(theoryRecords(indexedData,scope),legacyTheory(theoryData,scope));
assert.equal(enumerations,1,'Repeated chapter inventory scopes must not rescan all resource metadata');
assert.deepEqual(theoryRecords(indexedData,''),legacyTheory(theoryData,''));
assert.deepEqual(theoryRecords(indexedData,'not-a-native-scope'),legacyTheory(theoryData,'not-a-native-scope'));
const replacement={...indexedData,resources:{...theoryData.resources,'Chapters/X/Concepts/New.md':{type:'Theory',title:'New'}}};
assert.deepEqual(theoryRecords(replacement,'Chapters/X/Concepts/'),legacyTheory(replacement,'Chapters/X/Concepts/'));
assert.equal(theoryRecords(indexedData,'Chapters/X/Concepts/').length,1,'Hydration must not leak a different inventory into an older reference');
// Reader metadata reconciliation replaces the value in place, independent of
// aggregate inventory identity. Values are not retained by the index.
indexedData.resources[t]={type:'Theory',title:'Corrected title'};
assert.equal(theoryRecords(indexedData,'Chapters/X/Concepts/')[0].title,'Corrected title');
indexedData.resources[t]={type:'Mixed theory and MCQ practice',title:'Corrected classification'};
assert.deepEqual(theoryRecords(indexedData,'Chapters/X/Concepts/'),[]);
indexedData.resources[t]={type:'Theory',title:'Restored title'};
const added='Chapters/X/Concepts/Added.md';
indexedData.resources[added]={type:'Theory',title:'Added'};
invalidateTheoryScopeEntries();
assert.deepEqual(theoryRecords(indexedData,'Chapters/X/Concepts/'),legacyTheory(indexedData,'Chapters/X/Concepts/'));
delete indexedData.resources[t];
assert.deepEqual(theoryRecords(indexedData,'Chapters/X/Concepts/'),legacyTheory(indexedData,'Chapters/X/Concepts/'));
invalidateTheoryScopeEntries();
indexedData.resources[t]={type:'Theory',title:'Reinserted'};
invalidateTheoryScopeEntries();
assert.deepEqual(theoryRecords(indexedData,'Chapters/X/Concepts/'),legacyTheory(indexedData,'Chapters/X/Concepts/'));

const scopeFixture=completionRecords(mixedData).concat([{...mixedProgress,path:'Chapters/Y/Concepts/Mixed.md',chapter:'Y'}]);
const referenceScope=(rows,scope,d)=>rows.filter(r=>scope.endsWith('/')?resourceInScope(r.path,scope,d):scope.endsWith('/README.md')&&scope.split('/').length===3?r.chapter===scope.split('/')[1]:r.path===scope);
for(const scope of scopedChecks.concat(['Chapters/X/','Chapters/','Chapters/X/Mock-Tests/','Chapters/X/Concepts/Mixed.md','Chapters/Y/README.md','']))assert.deepEqual(scopedProgressRecordsFor(scopeFixture,scope,mixedData),referenceScope(scopeFixture,scope,mixedData));
const replacementRows=scopeFixture.concat([{...mixedProgress,path:'Chapters/X/Concepts/New.md',chapter:'X'}]);
assert.deepEqual(scopedProgressRecordsFor(replacementRows,'Chapters/X/',mixedData),referenceScope(replacementRows,'Chapters/X/',mixedData));
// registerLiveBank pushes into the same progress array; length changes and
// explicit membership invalidation both preserve the reference order.
const mutableRows=scopeFixture.slice(),addedRecord={...mixedProgress,path:'Chapters/X/Concepts/Added.md'};
scopedProgressRecordsFor(mutableRows,'Chapters/X/',mixedData);
mutableRows.push(addedRecord);invalidateProgressScopeEntries();
assert.deepEqual(scopedProgressRecordsFor(mutableRows,'Chapters/X/',mixedData),referenceScope(mutableRows,'Chapters/X/',mixedData));
mutableRows.push({...addedRecord,path:'Chapters/Y/Concepts/Other.md',chapter:'Y'});
assert.deepEqual(scopedProgressRecordsFor(mutableRows,'Chapters/Y/',mixedData),referenceScope(mutableRows,'Chapters/Y/',mixedData));
mutableRows.pop();
assert.deepEqual(scopedProgressRecordsFor(mutableRows,'Chapters/Y/',mixedData),referenceScope(mutableRows,'Chapters/Y/',mixedData));
mutableRows[0]={...mutableRows[0],path:'Chapters/Y/MCQs/Changed.md',chapter:'Y'};
invalidateProgressScopeEntries();
assert.deepEqual(scopedProgressRecordsFor(mutableRows,'Chapters/X/',mixedData),referenceScope(mutableRows,'Chapters/X/',mixedData));
assert.deepEqual(scopedProgressRecordsFor(mutableRows,'Chapters/Y/',mixedData),referenceScope(mutableRows,'Chapters/Y/',mixedData));

let coldKeyReads=0;
const coldRecord={...keyRecord,get questionKeys(){coldKeyReads++;return ['a','b']}};
assert.deepEqual(completionState(coldRecord,{}, {banks:{}}),{done:false,changed:false,checked:0,slots:2,covered:0,automatic:false});
assert.equal(coldKeyReads,0,'A fresh learner must not copy untouched question keys');
assert.equal(completionState(coldRecord,{}, {banks:{[p]:{questions:{a:{},b:{}}}}}).automatic,true);
assert.equal(coldKeyReads,2,'Returning learners still use exact current keys');
assert.equal(completionState(coldRecord,{[p]:{mode:'pending',slots:2}},checked).done,false);
assert.equal(completionState(coldRecord,{[p]:{slots:2,signature:'old'}},{banks:{}}).changed,true);
console.log('Library scope index parity, source replacement, mixed-folder semantics and fresh/returning completion fast path passed.');


 // Library's actual draw and card helpers share one fresh snapshot, including filter redraws.
{
 const fs=require('node:fs'),vm=require('node:vm');
 const app=fs.readFileSync(require.resolve('./app.js'),'utf8'),source=fs.readFileSync(require.resolve('./progress.js'),'utf8');
 const draw=app.slice(app.indexOf(" function draw(){const q=$('search')"),app.indexOf("\n $('search').oninput=draw;"));
 const link=app.match(/^function chapterStudyLink\(.*$/m)[0];
 assert(draw.startsWith(' function draw()'));
 const node=(tag,textContent='',className='')=>({tag,textContent,className,dataset:{},children:[],isConnected:true,value:'',append(...items){for(const item of items){const i=this.children.indexOf(item);if(i>=0)this.children.splice(i,1);this.children.push(item)}},replaceChildren(){this.children=[]},closest(){return null},setAttribute(){},addEventListener(){}});
 const controls=Object.fromEntries(['search','group-filter','chapters','count','clear-library'].map(id=>[id,node('div')]));
 const chapters=Array.from({length:36},(_,i)=>({id:'X'+i,name:'Chapter '+i,group:'General'}));
 const groups=['General'],records=chapters.map(c=>({path:'Chapters/'+c.id+'/MCQs/A.md',chapter:c.id,kind:'mcq',slots:2,scoreable:2,questionKeys:['a','b']}));
 let reads=0,completionReads=0,answered=false;
 const context=vm.createContext({document:{addEventListener(){}},window:{addEventListener(){},SarkariPeStudyRoutes:require('./study-routes.js')},learnerLinkCatalog:{directories:{}},metrics:{videoCatalog:{}},node,$:id=>controls[id],chapters,groups,groupStates:new Map(),cardStates:new Map(),groupIcons:['+'],catalog:{},primaryStudyFolders:['MCQs/'],availableSections:()=>[['Overview','README.md'],['MCQs','MCQs/']],route:p=>p,countPhrase:(n,s)=>n+' '+s,queueMicrotask(){},localStorage:{getItem(){completionReads++;return '{}'}},loadRoutine(){reads++;return {banks:Object.fromEntries(records.map(r=>[r.path,{questions:answered?{a:{},b:{}}:{a:{}}}]))}},records});
 vm.runInContext(source+'\nprogressCatalog=records; inventoryLabelParts=()=>[{kind:"mcq",text:"2 MCQs"}];\n'+link+'\n'+draw+'\n',context);
 const descendants=(n,cls)=>[...(n.className===cls?[n]:[]),...n.children.flatMap(x=>descendants(x,cls))];
 vm.runInContext('draw()',context);
 assert.equal(reads,1);assert.equal(completionReads,1);
 const statuses=descendants(controls.chapters,'folder-progress-status');assert.equal(statuses.length,36);assert(statuses.every(s=>s.textContent==='In progress · 50%'));
 const cards=descendants(controls.chapters,'chapter-card-progress');assert.equal(cards.length,36);assert(cards.every(c=>c.children[1].value===50));
 answered=true;controls.search.value='Chapter 12';vm.runInContext('draw()',context);
 assert.equal(reads,2);assert.equal(completionReads,2);assert.equal(descendants(controls.chapters,'folder-progress-status')[0].textContent,'Completed · 100%');assert.equal(descendants(controls.chapters,'chapter-card-progress')[0].children[1].value,100);
 controls.search.value='no-match';vm.runInContext('draw()',context);assert.equal(reads,2);assert.equal(completionReads,2);
 // A group filter is also a new synchronous draw; all matching cards reuse one snapshot.
 controls.search.value='';controls['group-filter'].value='General';vm.runInContext('draw()',context);
 assert.equal(reads,3);assert.equal(completionReads,3);
 assert.equal(descendants(controls.chapters,'chapter-card-progress').length,36);
 // Existing standalone callers still perform a fresh initial snapshot when not passed one.
 vm.runInContext("chapterCardProgress('X0'); addInventoryCount(node('a'),'Chapters/X0/MCQs/',{compact:true})",context);
 assert.equal(reads,5);assert.equal(completionReads,5);
 console.log('Library initial and filtered draws share one fresh progress read each; direct callers preserve default reads.');
}

 // Chapter directory rendering is shared; exact counts and native routes stay caller-owned.
 {
 const {createStudyProgressChapterCard}=require('./progress.js');
 const make=(tag,text='',classes='')=>({tag,textContent:text,className:classes,dataset:{},attrs:{},children:[],append(...nodes){this.children.push(...nodes)},setAttribute(key,value){this.attrs[key]=value}});
 const nursing=createStudyProgressChapterCard(make,{id:'Anatomy-and-Physiology',name:'Anatomy and Physiology',href:'/nursing-progress/chapters/anatomy-and-physiology/',counts:{mcq:'1,234',pyq:'0',mock:'5'},countDescription:'Question counts are answerable slots.',statusText:'2 / 5 study resources complete',percent:40});
 const ssc=createStudyProgressChapterCard(make,{id:'ga-geography',name:'Geography',href:'/ssc-progress/chapters/ga-geography/',counts:{mcq:'13',pyq:null,mock:null},statusText:'0 / 13 checked'});
 for(const result of [nursing,ssc]){assert.equal(result.card.tag,'a');assert.equal(result.card.className,'progress-chapter-card progress-chapter-entry');assert.deepEqual(result.detail.children.map(c=>c.dataset.progressCount),['mcq','pyq','mock']);assert.deepEqual(result.detail.children.map(c=>c.children[1].textContent),['Practice MCQs','PYQ practice','Chapter mocks']);assert.equal(result.meter.max,100);assert.equal(result.card.children[2],result.status);assert.equal(result.card.children[3],result.meter);assert.equal(result.card.children[4].textContent,'View chapter →')}
 assert.equal(nursing.card.href,'/nursing-progress/chapters/anatomy-and-physiology/');assert.equal(nursing.card.dataset.progressChapter,'Anatomy-and-Physiology');assert.equal(nursing.meter.attrs['aria-label'],'Anatomy and Physiology completion');assert.deepEqual(nursing.detail.children.map(c=>c.children[0].textContent),['1,234','0','5']);assert.equal(nursing.detail.title,'Question counts are answerable slots.');assert.equal(nursing.meter.value,40);
 nursing.status.textContent='Updated';nursing.meter.value=60;assert.equal(nursing.card.children[2].textContent,'Updated');assert.equal(nursing.card.children[3].value,60);
 assert.equal(ssc.card.href,'/ssc-progress/chapters/ga-geography/');assert.equal(ssc.card.dataset.progressChapter,'ga-geography');assert.equal(ssc.meter.attrs['aria-label'],'Geography completion');assert.deepEqual(ssc.detail.children.map(c=>c.children[0].textContent),['13','—','—']);assert.equal(ssc.status.textContent,'0 / 13 checked');assert.equal(ssc.meter.value,0);
 console.log('Shared chapter directory preserves native routes, unavailable counts, semantic progress and refresh references.');
 }
