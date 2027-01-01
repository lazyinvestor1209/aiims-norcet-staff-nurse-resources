'use strict';
// Manual completion is independent of answer accuracy; the daily dashboard reads its saved dates.
const completionKey='nursing-completion-v1';
const progressTypes={theory:'Theory topics',mcq:'MCQ banks',mock:'Mock tests',pyq:'PYQ practice',revision:'Revision topics',imported:'Imported practice',embedded:'Embedded practice'};
const studyFolderKind=k=>['imported','embedded'].includes(k)?'mcq':(['theory','mcq','mock','pyq'].includes(k)?k:'other');
const progressFocusRoutes=Object.freeze({mock:'mocks',mcq:'practice',pyq:'previous-year',theory:'theory',videos:'videos',other:'other',all:'all-resources'});
const progressCategoryScope=(records,type='',chapter='')=>records.filter(r=>(!chapter||r.chapter===chapter)&&(!type||type==='all'||type!=='videos'&&studyFolderKind(r.kind)===type));
const studyFolderLabel=k=>({theory:'Theory',mcq:'MCQ practice',mock:'Mock tests',pyq:'Previous-year questions',other:'Other resources'}[k]||k);
let progressCatalog=null;
let progressPageLoad=0;
function countSlots(md){
 const clean=md.replace(/<!--[\s\S]*?-->/g,'').replace(/<details\b[^>]*>[\s\S]*?<\/details>/gi,'').replace(/^\s*\x60{3,}[^\n]*\n[\s\S]*?^\s*\x60{3,}[^\n]*$/gm,'');
 const lines=clean.split(/\r?\n/);let expect=0,count=0;
 for(const line of lines){
  const match=line.match(/^\s*(?:[-*+]\s+)?(?:\*\*)?([A-D])[.)](?:\*\*)?\s+\S/i);
  if(!match)continue;
  const i='ABCD'.indexOf(match[1].toUpperCase());
  if(i===0)expect=1;
  else if(i===expect&&expect>0){expect++;if(expect===4){count++;expect=0}}
  else expect=0;
 }
 return count;
}

function completionRecords(data){
 const out=[],chapters=data?.chapters||[];
 if(!chapters.length)return out;
 const entries=Object.entries(data.resources||{}),byChapter=new Map();
 for(const entry of entries){const match=/^Chapters\/([^/]+)\//.exec(entry[0]);if(match){if(!byChapter.has(match[1]))byChapter.set(match[1],[]);byChapter.get(match[1]).push(entry)}}
 for(const c of chapters){
  const banks=new Map(c.records.map(r=>[r.path,r]));
  const prefix='Chapters/'+c.id+'/';
  // Preserve exact prefix semantics for any legacy nonstandard chapter ID.
  const scoped=(!String(c.id)||String(c.id).includes('/'))?entries:byChapter.get(String(c.id))||[];
  for(const [p,m] of scoped){
   if(!p.startsWith(prefix)||m.draft||m.historical||m.type==='Draft question set'||typeof isLearnerHiddenDoc==='function'&&isLearnerHiddenDoc(p,m))continue;
   const b=banks.get(p);let kind=b?.category;
   if(m.type==='Theory')kind='theory';else if(m.type==='Revision')kind='revision';
   if(!kind||!progressTypes[kind])continue;
   if(['Study guide','Research and evidence notes','Resource index','Study index','Chapter overview'].includes(m.type))continue;
   out.push({path:p,chapter:c.id,title:m.title,kind,slots:b?.slots||0,scoreable:b?.scoreable||0,questionKeys:b?.questionKeys||null,signature:b?.signature||null,...(kind==='mock'&&b?.mockDifficulty?{mockDifficulty:b.mockDifficulty}:{})});
  }
 }
 return out.sort((a,b)=>a.chapter.localeCompare(b.chapter)||Object.keys(progressTypes).indexOf(a.kind)-Object.keys(progressTypes).indexOf(b.kind)||a.path.localeCompare(b.path,undefined,{numeric:true}));
}
function loadCompletion(){try{const d=JSON.parse(localStorage.getItem(completionKey)||'{}');return d&&typeof d==='object'&&!Array.isArray(d)?d:{}}catch{return {}}}
function readProgressSnapshot(){return {marks:loadCompletion(),routine:loadRoutine()}}
function snapshotState(record,snapshot){return completionState(record,snapshot.marks,snapshot.routine)}
function writeCompletion(d){try{localStorage.setItem(completionKey,JSON.stringify(d));return true}catch{return false}}
function completionState(record,marks,routine){
 const mark=marks[record.path],saved=routine.banks?.[record.path],known=saved?.questions||{};
 // No local mark or bank means no answered keys can match. Avoid copying and
 // deduplicating every untouched question key in a large library card draw.
 if(!mark&&!saved){const checked=Math.min(record.scoreable,record.slots,0);return {done:false,changed:false,checked,slots:record.slots,covered:checked,automatic:false}}
 const keys=Array.isArray(record.questionKeys)?[...new Set(record.questionKeys)]:null;
 const checked=Math.min(record.scoreable,record.slots,keys?keys.filter(k=>Object.hasOwn(known,k)).length:Object.keys(known).length);
 const manual=!!mark&&mark.mode!=='pending'&&mark.slots===record.slots&&(!mark.signature||!record.signature||mark.signature===record.signature);
 const auto=!!keys&&record.slots>0&&record.scoreable===record.slots&&keys.length===record.slots&&checked===record.slots;
 const pending=mark?.mode==='pending'&&(!mark.signature||mark.signature===record.signature);const done=manual||(auto&&!pending),changed=!!mark&&mark.mode!=='pending'&&!manual&&!auto;
 return {done,changed,checked,slots:record.slots,covered:done?record.slots:checked,automatic:done&&!manual&&auto};
}
function completionPercent(n,total){return total?(n>=total?100:Math.min(99.9,Math.round(1000*n/total)/10)):0}
function progressLearningSummary(records,marks,routine){
 const totals=completionSummary(records,marks,routine),mocks=records.filter(r=>r.kind==='mock');
 return {checked:totals.checked,scoreable:records.reduce((n,r)=>n+Math.max(0,Math.min(Number(r.slots)||0,Number(r.scoreable)||0)),0),mockComplete:mocks.filter(r=>completionState(r,marks,routine).done).length,mockTotal:mocks.length};
}
function progressCheckedText(s){return s.scoreable?s.checked.toLocaleString('en-IN')+' of '+s.scoreable.toLocaleString('en-IN')+' answerable questions checked':''}
function progressMockText(s){return s.mockTotal?s.mockComplete.toLocaleString('en-IN')+' of '+countPhrase(s.mockTotal,'mock bank')+' complete':''}
function completionSummary(records,marks,routine){
 const s={done:0,total:records.length,slots:0,covered:0,checked:0};
 for(const record of records){const x=completionState(record,marks,routine);s.done+=Number(x.done);s.slots+=x.slots;s.covered+=x.covered;s.checked+=x.checked}
 s.percent=completionPercent(s.done,s.total);s.questionPercent=completionPercent(s.covered,s.slots);return s;
}
function setCompletion(r,done){
 const now=new Date(),d=loadCompletion(),state=completionState(r,d,loadRoutine());if(done){const previous=d[r.path];d[r.path]={slots:r.slots,signature:r.signature||null,at:state.done&&previous?.mode!=='pending'&&previous?.at?previous.at:now.toISOString()}}else if(state.checked===r.slots&&r.slots>0)d[r.path]={mode:'pending',slots:r.slots,signature:r.signature||null};else delete d[r.path];
 if(!writeCompletion(d))return false;
 if(done&&!state.done&&typeof NursingStreak!=='undefined')NursingStreak.recordStudyDay('mark-done',{now});
 document.dispatchEvent(new CustomEvent('study-progress-change'));return true;
}
function clearScope(marks,routine,paths){
 for(const p of paths){delete marks[p];delete routine.banks[p]}return {marks,routine};
}
function resetCompletionScope(records,label){
 if(!confirm('Reset '+label+'?\n\nClears completion, checked questions and revision reminders. Keeps daily history, bookmarks and saved test results.'))return false;
 const old=loadCompletion(),d=loadCompletion(),routine=loadRoutine();clearScope(d,routine,records.map(r=>r.path));
 if(!writeCompletion(d)){alert('Your browser could not reset progress.');return false}
 if(!saveRoutine(routine)){writeCompletion(old);alert('Your browser could not reset question progress.');return false}
 document.dispatchEvent(new CustomEvent('study-progress-change'));return true;
}
function completionLabel(p){
 const r=progressCatalog?.find(x=>x.path===p);if(!r)return null;const state=completionState(r,loadCompletion(),loadRoutine());
 return progressTagInfo(state)[0];
}
function createStudyProgressCard(make,title,kind,href){const a=make(href?'a':'article',undefined,'progress-focus-card'),info=make('div',undefined,'progress-focus-copy'),count=make('strong'),meter=make('progress',undefined,'completion-meter'),detail=make('small'),cta=make('span','Open →','progress-focus-cta');if(href)a.href=href;else a.dataset.unavailable='true';a.dataset.progressFocus=kind;meter.max=100;meter.value=0;meter.setAttribute('aria-label',title+' completion');info.append(make('h2',title),count,meter,detail);a.append(info,cta);return {card:a,count,meter,detail,cta}}
if(typeof window!=='undefined')window.JustMockAIProgressCard=createStudyProgressCard;
 // Shared chapter-directory presentation only. Callers own inventory, filtering,
 // status wording, completion calculation, route selection and refresh timing.
 function createStudyProgressChapterCard(make,{id,name,href,counts,countDescription='',statusText='',percent=0}){
  const card=make('a',undefined,'progress-chapter-card progress-chapter-entry'),title=make('strong',name),detail=make('div',undefined,'progress-chapter-counts'),status=make('small',statusText),meter=make('progress',undefined,'completion-meter');
  card.href=href;card.dataset.progressChapter=id;
  for(const [key,label] of [['mcq','Practice MCQs'],['pyq','PYQ practice'],['mock','Chapter mocks']]){
   const cell=make('span',undefined,'progress-chapter-count');cell.dataset.progressCount=key;cell.append(make('strong',counts[key]==null?'—':String(counts[key])),make('small',label));detail.append(cell);
  }
  if(countDescription)detail.title=countDescription;
  meter.max=100;meter.value=percent;meter.setAttribute('aria-label',name+' completion');
  card.append(title,detail,status,meter,make('span','View chapter →','progress-focus-cta'));
  return {card,status,meter,detail};
 }
 if(typeof window!=='undefined')window.JustMockAIProgressChapterCard=createStudyProgressChapterCard;
function completionMeter(percent,label){const meter=node('progress',undefined,'completion-meter');meter.max=100;meter.value=percent;meter.setAttribute('aria-label',label);return meter}
function completionControl(r,initialSnapshot){
 const wrap=node('div',undefined,'completion-control'),label=node('label',undefined,'completion-check'),input=node('input');input.type='checkbox';input.setAttribute('aria-label','Mark '+r.title+' done');
 const status=node('span');
 const error=node('small','','completion-error');error.setAttribute('role','status');
 input.dataset.progressPath=r.path;label.append(input,status);wrap.append(label,error);
 function refresh(snapshot=readProgressSnapshot()){const x=snapshotState(r,snapshot);input.checked=x.done;status.textContent=x.automatic?'Done automatically':x.done?'Done':x.changed?'Mark done again':'Mark done';wrap.classList.toggle('is-completed',x.done)}
 input.onchange=()=>{if(!setCompletion(r,input.checked)){error.textContent='Progress could not be saved.';refresh()}else{error.textContent='';refresh()}};
 wrap.refreshCompletion=refresh;
 refresh(initialSnapshot);return wrap;
}
function readerCompletion(p){
 const panel=document.getElementById('reader-completion');if(!panel)return;
 const r=progressCatalog?.find(x=>x.path===p);if(!r)return;
 panel.hidden=false;
 const summary=node('div',undefined,'reader-progress-summary'),text=node('strong'),bar=completionMeter(0,'Topic progress'),control=completionControl(r);
 summary.append(text,bar);panel.replaceChildren(summary,control);
 function refresh(){const x=completionState(r,loadCompletion(),loadRoutine());text.textContent=progressTagInfo(x)[0]+' · '+resourceProgressPercent(x)+'%'+(x.slots?' · '+x.checked+' / '+x.slots+' checked':'')+(x.changed?' · Updated questions — review again':'');bar.hidden=false;bar.value=resourceProgressPercent(x);control.refreshCompletion();panel.classList.toggle('is-completed',x.done)}
 refresh();document.addEventListener('study-progress-change',refresh);
}

function registerLiveBank(p,md,items){
 let existing=progressCatalog?.find(x=>x.path===p);const meta=getResourceMeta(p),slots=countSlots(md);
 if(meta.historical||meta.draft||meta.type==='Draft question set'||!slots)return existing;
 if(!existing){const kind=({'Topic MCQs':'mcq','Mock test':'mock','Previous year questions':'pyq','Reported exam practice':'pyq','Theory':'theory','Revision':'revision','Imported practice':'imported'}[meta.type]);if(!kind)return null;existing={path:p,chapter:p.split('/')[1],title:meta.title,kind};(progressCatalog||=[]).push(existing);invalidateProgressScopeEntries()}
 existing.slots=slots;existing.scoreable=items.length;existing.questionKeys=items.map(practiceKey);existing.signature=bankSignature(items);
 return existing;
}
function attachBankProgress(root,p){
 const r=progressCatalog?.find(x=>x.path===p);if(!r||!r.slots)return;
 const panel=node('div',undefined,'quiz-bank-progress'),line=node('div',undefined,'quiz-bank-progress-line'),title=node('strong'),percent=node('strong'),bar=completionMeter(0,'Your total progress'),note=node('small'),link=node('a','My progress');
 link.href='./?progress=1&chapter='+encodeURIComponent(r.chapter);line.append(title,percent);panel.append(line,bar,note,link);
 const target=root.querySelector('.practice-start-actions');if(target)target.before(panel);else root.prepend(panel);
 let previous=false,initialized=false;
 function refresh(){const x=completionState(r,loadCompletion(),loadRoutine());title.textContent=progressTagInfo(x)[0];percent.textContent=resourceProgressPercent(x)+'%';bar.value=resourceProgressPercent(x);
 note.textContent=x.checked+' / '+r.slots+' checked'+(x.done&&!x.automatic&&x.checked<r.slots?' · Manually marked done':x.automatic?' · Completed automatically':x.changed?' · Questions updated — review again':'');
 panel.classList.toggle('is-completed',x.done);if(initialized&&!previous&&x.automatic){panel.classList.add('celebrate-once');note.textContent+=' — Great work!'}previous=x.done;initialized=true}
 refresh();document.addEventListener('study-progress-change',refresh);
}


// Shared card controls: one source of truth, no nested interactive elements.
let studyInventory=null;

// A published mock test is a question-containing document classified as a mock,
// not a draft fragment, plan or audit. Keep historic inventory fields unchanged.
function mockSummary(data,records){
 const s={tests:0,questions:0,drafts:0,draftQuestions:0,otherQuestions:0};
 for(const f of records||[]){if(f.category!=='mock'||!f.slots)continue;const m=data?.resources?.[f.path];if(m?.draft||m?.type==='Draft question set'){s.drafts++;s.draftQuestions+=f.slots}else if(m?.type==='Mock test'){s.tests++;s.questions+=f.slots}else s.otherQuestions+=f.slots}
 return s;
}
function countPhrase(n,one,many=one+'s'){return n.toLocaleString('en-IN')+' '+(n===1?one:many)}
function mockCountText(s){return countPhrase(s.tests,'mock test')+' · '+countPhrase(s.questions,'question')}
function resourceInScope(path,scope,data){
 const parts=scope.split('/').filter(Boolean);
 if(parts.length===3&&scope.endsWith('/')&&['Concepts','MCQs'].includes(parts[2])){
  const mixed=data?.resources?.[path]?.type==='Mixed theory and MCQ practice';
  if(mixed)return parts[2]==='MCQs'&&path.startsWith('Chapters/'+parts[1]+'/');
 }
 return path.startsWith(scope);
}
function scopedInventoryRecords(p,data=studyInventory){
 const parts=p.split('/').filter(Boolean),c=data?.chapters.find(x=>x.id===parts[1]);if(!c)return [];
 if(parts.length===3&&parts[2]==='README.md')return c.records;
 return p.endsWith('/')?c.records.filter(f=>resourceInScope(f.path,p,data)):c.records.filter(f=>f.path===p);
}

// Build ordered chapter path buckets once per inventory identity. Always read
// current metadata; reader title/classification reconciliation may replace an
// entry in place. Membership writers invalidate the path index explicitly.
let theoryEntrySource=null,theoryEntriesByChapter=null;
function invalidateTheoryScopeEntries(){theoryEntrySource=null;theoryEntriesByChapter=null}
function theoryScopeEntries(data,scope){
 const resources=data?.resources||{},match=/^Chapters\/([^/]+)\//.exec(scope);
 if(!match)return Object.entries(resources);
 if(theoryEntrySource!==resources){
  theoryEntrySource=resources;theoryEntriesByChapter=new Map();
  for(const path of Object.keys(resources)){
   const chapter=/^Chapters\/([^/]+)\//.exec(path)?.[1];if(!chapter)continue;
   if(!theoryEntriesByChapter.has(chapter))theoryEntriesByChapter.set(chapter,[]);
   theoryEntriesByChapter.get(chapter).push(path);
  }
 }
 return (theoryEntriesByChapter.get(match[1])||[]).filter(path=>Object.hasOwn(resources,path)).map(path=>[path,resources[path]]);
}
function theoryRecords(data,scope=''){
 const chapter=scope.split('/')[1],overview=scope==='Chapters/'+chapter+'/README.md';
 return theoryScopeEntries(data,scope).filter(([path,m])=>m.type==='Theory'&&!m.draft&&!(typeof isLearnerHiddenDoc==='function'&&isLearnerHiddenDoc(path,m))&&path.startsWith('Chapters/')&&(!scope||(overview?path.startsWith('Chapters/'+chapter+'/'):scope.endsWith('/')?path.startsWith(scope):path===scope))).map(([path,m])=>({path,title:m.title,category:'theory',slots:0,chapter:path.split('/')[1]}));
}
function theoryCountText(n){return countPhrase(n,'theory topic')}
function videoCountText(n,kind){return countPhrase(n,({theory:'YouTube theory lecture',mcq:'YouTube MCQ practice video',pyq:'YouTube PYQ discussion video'})[kind]||'YouTube video')}
function uniqueVideoCount(videos,kind){return new Set((videos||[]).filter(v=>v.kind===kind&&validVideoId(v.id)).map(v=>v.id)).size}
function scopedVideoCounts(data,scope){
 const parts=scope.split('/').filter(Boolean),videos=data?.videoCatalog?.[parts[1]]||[],overview=parts.length===3&&parts[2]==='README.md',folders={Concepts:'theory',MCQs:'mcq','Previous-Year-Questions':'pyq'};
 const kinds=['theory','mcq','pyq'],isFolder=parts.length===3&&scope.endsWith('/'),folderKind=folders[parts[2]];
 return Object.fromEntries(kinds.map(k=>[k,uniqueVideoCount(overview?videos:isFolder?(k===folderKind?videos:[]):videos.filter(v=>v.source===scope),k)]));
}
function sectionResourceText(type,written,videos){
 const labels=[];
 if(written||!videos)labels.push(type==='theory'?theoryCountText(written):countPhrase(written,'available question'));
 if(videos)labels.push(videoCountText(videos,type));
 return labels.join(' · ');
}
function theoryProgressTag(data,scope,snapshot){
 const records=theoryRecords(data,scope),paths=new Set(records.map(r=>r.path)),eligible=(progressCatalog||[]).filter(r=>r.kind==='theory'&&paths.has(r.path));
 const tag=studyTag(theoryCountText(records.length),'theory');tag.dataset.role='theory-count';
 liveProgressRefresh(({marks,routine})=>{const done=completionSummary(eligible,marks,routine).done;tag.textContent=theoryCountText(records.length)+' · '+done+' done'},tag,snapshot??readProgressSnapshot());
 return tag;
}

function inventoryLabelParts(p,data=studyInventory){
 if(!data?.chapters.some(c=>c.id===p.split('/')[1]))return [];
 const records=scopedInventoryRecords(p,data),totals={mcq:0,pyq:0,imported:0,embedded:0};for(const f of records)if(Object.hasOwn(totals,f.category))totals[f.category]+=f.slots;
 const labels=[],theory=theoryRecords(data,p).length,videoCounts=scopedVideoCounts(data,p);if(theory||!videoCounts.theory&&(p.endsWith('/Concepts/')||p.endsWith('/README.md')&&p.split('/').length===3))labels.push({kind:'theory',text:theoryCountText(theory)});if(totals.mcq)labels.push({kind:'mcq',text:countPhrase(totals.mcq,'MCQ','MCQs')});
 const mock=mockSummary(data,records);
 if(p.endsWith('/MCQs/')){if(mock.tests)labels.push({kind:'neutral',text:countPhrase(mock.tests,'mini mock')+' · '+countPhrase(mock.questions,'question')})}else if(mock.tests||p.endsWith('/Mock-Tests/')||p.endsWith('/README.md')&&p.split('/').length===3)labels.push({kind:'mock',text:mockCountText(mock)});
 if(mock.otherQuestions)labels.push({kind:'neutral',text:countPhrase(mock.otherQuestions,'other mock question')});
 if(totals.pyq)labels.push({kind:'pyq',text:countPhrase(totals.pyq,'PYQ question')});
 if(totals.imported)labels.push({kind:'neutral',text:countPhrase(totals.imported,'imported question')});
 if(totals.embedded)labels.push({kind:'neutral',text:countPhrase(totals.embedded,'question in notes','questions in notes')});
 for(const [kind,n] of Object.entries(videoCounts))if(n)labels.push({kind:'video-'+kind,text:videoCountText(n,kind)});
 return labels;
}
function studyTag(label,kind='neutral'){const tag=node('span',label,'study-tag');tag.dataset.kind=kind;return tag}
function typeTagInfo(p){const type=getResourceMeta(p).type;if(type==='Mock test'&&/^Chapters\/[^/]+\/Mock-Tests\//.test(p))return ['Chapter-wise mock test','mock'];return ({'Theory':['Theory','theory'],'Topic MCQs':['MCQ practice','mcq'],'Mixed theory and MCQ practice':['MCQ practice · includes theory notes','mcq'],'Mock test':['Mock test','mock'],'Previous year questions':['Previous exam questions','pyq'],'Reported exam practice':['Reported exam questions','pyq'],'Revision':['Revision','revision'],'Draft question set':['Draft · not a finished test','draft'],'Imported practice':['Imported practice','neutral'],'Research and evidence notes':['Exam notes and sources','neutral'],'Study guide':['Study guide','neutral'],'Resource collection':['Study collection','neutral']}[type]||[type,'neutral'])}
// Editorial study priority is independent of difficulty, completion and PYQ authenticity.
// Chapter selections reflect clinical/curriculum judgment, not measured exam frequency.
const chapterStudyPriority={"Nursing-Foundations":"most","Emergency-and-Critical-Care-Nursing":"most","Pharmacology":"most","Infection-Control-and-Microbiology":"high","Cardiovascular-System":"high","Respiratory-System":"high","Obstetric-and-Midwifery-Nursing":"high","Child-Health-Nursing":"high","Community-Health-Nursing":"high","Fluids-Electrolytes-and-Acid-Base":"high","Communicable-and-Tropical-Diseases":"high","Endocrine-System":"high","Gastrointestinal-System":"high","Hematology-and-Blood-Disorders":"high","Hepatobiliary-and-Pancreatic-System":"high","Mental-Health-Nursing":"high","Neonatal-Nursing":"high","Neurological-System":"high","Perioperative-Nursing":"high","Renal-and-Urinary-System":"high","Nursing-Research-and-Statistics":"important","Nursing-Management-and-Education":"important","Professional-Ethics-Law-and-Informatics":"important","Eye-and-ENT-Nursing":"important","General-Knowledge-and-Aptitude":"important","Geriatric-Nursing":"important","Gynecological-and-Reproductive-Nursing":"important","Immunology-Allergy-and-Rheumatology":"important","Integumentary-System-and-Burns":"important","Musculoskeletal-System":"important","Nervous-System":"important","Nutrition-and-Dietetics":"important","Oncology-and-Palliative-Care":"important","Anatomy-and-Physiology":"foundation","Biochemistry-and-Pathology":"foundation","Psychology-and-Sociology":"foundation"};
const priorityNames={most:'Most important',high:'Very important',important:'Important',foundation:'Basic'};
function priorityTag(level){if(!Object.hasOwn(priorityNames,level))return null;const tag=studyTag(priorityNames[level],'priority-'+level);tag.dataset.role='priority';return tag}
function chapterPriorityTag(id){const tag=priorityTag(chapterStudyPriority[id]);if(tag)tag.title='Suggested study priority for NORCET and Staff Nurse preparation; not official exam weightage';return tag}
function resourcePriorityTag(p){if(/^Chapters\/[^/]+\/README\.md$/.test(p))return chapterPriorityTag(p.split('/')[1]);return priorityTag(getResourceMeta(p).priority)}
function resourceTypeTag(p){const [label,kind]=typeTagInfo(p);return studyTag(label,kind)}
// A single vocabulary for all study-resource statuses. Review notices are separate.
function progressTagInfo(x){return x.done?['Completed','done']:x.checked>0?['In progress','active']:['Not started','neutral']}
function resourceProgressPercent(x){return x.done?100:x.slots&&x.checked>0?Math.max(0.1,Math.min(99.9,completionPercent(x.checked,x.slots))):0}
function aggregateProgress(records,marks,routine){const states=records.map(r=>completionState(r,marks,routine)),sum=states.reduce((n,x)=>n+resourceProgressPercent(x),0);const percent=states.length?(states.every(x=>x.done)?100:sum>0?Math.max(0.1,Math.min(99.9,completionPercent(sum,states.length*100))):0):0;return {percent,label:percent===100?'Completed':percent>0?'In progress':'Not started',kind:percent===100?'done':percent>0?'active':'neutral'}}
function scopeProgressText(records,marks=loadCompletion(),routine=loadRoutine()){const x=aggregateProgress(records,marks,routine);return x.label+' · '+x.percent+'%'}
// Scope a single chapter before applying the original mixed-folder rules.
let progressEntrySource=null,progressEntryLength=-1,progressEntriesByPathChapter=null;
function invalidateProgressScopeEntries(){progressEntrySource=null;progressEntryLength=-1;progressEntriesByPathChapter=null}
function scopedProgressRecordsFor(records,path,data){
 const match=/^Chapters\/([^/]+)\//.exec(path);let candidates=records;
 // The overview predicate uses the declared chapter rather than path, so keep
 // its original full filter; other noncanonical scopes retain the same fallback.
 if(match&&path.endsWith('/')){
  if(progressEntrySource!==records||progressEntryLength!==records.length){
   progressEntrySource=records;progressEntryLength=records.length;progressEntriesByPathChapter=new Map();
   for(const r of records){const chapter=/^Chapters\/([^/]+)\//.exec(r.path)?.[1];if(!chapter)continue;if(!progressEntriesByPathChapter.has(chapter))progressEntriesByPathChapter.set(chapter,[]);progressEntriesByPathChapter.get(chapter).push(r)}
  }
  candidates=progressEntriesByPathChapter.get(match[1])||[];
 }
 return candidates.filter(r=>path.endsWith('/')?resourceInScope(r.path,path,data):path.endsWith('/README.md')&&path.split('/').length===3?r.chapter===path.split('/')[1]:r.path===path)
}
function scopedProgressRecords(path){return scopedProgressRecordsFor(progressCatalog||[],path,studyInventory)}
function bindScopeStatus(element,records,prefix='',snapshot){liveProgressRefresh(({marks,routine})=>{const x=aggregateProgress(records,marks,routine);element.textContent=prefix+x.label+' · '+x.percent+'%';element.dataset.studyStatus=x.kind},element,snapshot??readProgressSnapshot());return element}

function inventoryText(p){return inventoryLabelParts(p).map(x=>x.text).join(' · ')}
function addInventoryCount(target,p,{compact=false,snapshot}={}){
 const labels=inventoryLabelParts(p);if(!labels.length)return target;
 // Folder enrichment can run after the tracked status has already been mounted.
 const tracked=target.closest('.tracked-resource-card[data-resource-kind=theory]');
 if(tracked?.querySelector('.tracked-resource-status')){const r=progressCatalog?.find(x=>x.path===p);if(r?.kind==='theory'&&!r.slots)compact=true}
 const wrap=node('span',undefined,'resource-question-count study-labels');for(const item of labels){const tag=item.kind==='theory'&&!compact?theoryProgressTag(studyInventory,p,snapshot??=readProgressSnapshot()):studyTag(item.text,item.kind);if(item.kind==='theory'&&compact)tag.dataset.role='theory-count';wrap.append(tag)}target.append(wrap);if(p.endsWith('/')){const records=scopedProgressRecords(p);if(records.length){const status=node('small',undefined,'folder-progress-status');if(compact)liveProgressRefresh(({marks,routine})=>{const x=aggregateProgress(records,marks,routine);status.hidden=x.percent===0;status.dataset.studyStatus=x.kind;status.textContent=x.percent===0?'':x.label+' · '+x.percent+'%'},status,snapshot??=readProgressSnapshot());else bindScopeStatus(status,records,'',snapshot??=readProgressSnapshot());target.append(status)}}return target;
}
const progressRefreshers=new Map();
// Snapshot arguments exist only for this synchronous render/refresh. Never retain them on a card or expose them to writers.
function liveProgressRefresh(fn,element,snapshot){const usesSnapshot=snapshot!==undefined;if(usesSnapshot)fn(snapshot);else fn();for(const el of progressRefreshers.keys())if(!el.isConnected&&el.dataset.mounted==='true')progressRefreshers.delete(el);progressRefreshers.set(element,{fn,usesSnapshot});queueMicrotask(()=>{if(element.isConnected)element.dataset.mounted='true';else progressRefreshers.delete(element)})}
function refreshProgressEntries(entries,readSnapshot=readProgressSnapshot){let snapshot;for(const [el,{fn,usesSnapshot}] of entries){if(!el.isConnected){entries.delete(el);continue}if(usesSnapshot)fn(snapshot??=readSnapshot());else fn()}}
if(typeof document!=='undefined')document.addEventListener('study-progress-change',()=>refreshProgressEntries(progressRefreshers));
function resourceCardWithProgress(anchor,p,options={}){
 if(!anchor.querySelector('.study-tag[data-role=type]')){const tag=resourceTypeTag(p);tag.dataset.role='type';anchor.append(tag)}
 const [,surfaceKind]=typeTagInfo(p);anchor.dataset.resourceKind=surfaceKind;
 // A concrete Concepts card already has its own theory inventory and completion row.
 // The folder/section identifies the category; do not repeat the same label on every card.
 if(surfaceKind==='theory'&&/^Chapters\/[^/]+\/Concepts\/[^/]+\.md$/i.test(p))anchor.querySelector('.study-tag[data-role=type]')?.remove();
 const priority=resourcePriorityTag(p);if(priority&&!anchor.querySelector('[data-role=priority]'))anchor.append(priority);
 const r=progressCatalog?.find(x=>x.path===p);
 if(r?.kind==='mock'&&!anchor.querySelector('.mock-difficulty-badge')){const badge=window.SarkariPeExamInstructions?.mockDifficultyBadge?.(r.mockDifficulty??null);if(badge)anchor.append(badge)}
 if(!r){if(options.count!==false)addInventoryCount(anchor,p);return anchor}
 const snapshot=readProgressSnapshot();
 const card=node('div',undefined,'tracked-resource-card'),status=node('div',undefined,'tracked-resource-status'),line=node('div',undefined,'tracked-resource-line'),text=node('span'),percent=node('strong'),meter=completionMeter(0,r.title+' progress'),control=completionControl(r,snapshot);
 card.dataset.resourceKind=surfaceKind;
 // A manual theory card already displays its done count in the dedicated status row.
 if(options.count!==false)addInventoryCount(anchor,p,{compact:r.kind==='theory'&&!r.slots,snapshot});
 const stateTag=studyTag('Not started');stateTag.dataset.role='status';line.append(text,percent);status.append(stateTag,line,meter,control);card.append(anchor,status);
 const refresh=snapshot=>{const x=snapshotState(r,snapshot),value=resourceProgressPercent(x);
  text.textContent=(r.slots?x.checked+' / '+r.slots+' checked':x.done?'1 / 1 topic done':'0 / 1 topic done')+(x.changed?' · Updated questions — review again':'');
  const [state,kind]=progressTagInfo(x);stateTag.textContent=state;stateTag.dataset.kind=kind;percent.textContent=value+'%';meter.value=value;card.classList.toggle('is-completed',x.done);control.refreshCompletion(snapshot)
 };
 liveProgressRefresh(refresh,card,snapshot);return card;
}
function chapterCardProgress(id,snapshot){
 const resources=(progressCatalog||[]).filter(r=>r.chapter===id);if(!resources.length)return null;
 const section=node('div',undefined,'chapter-card-progress'),line=node('div',undefined,'tracked-resource-line'),label=node('span'),percent=node('strong'),meter=completionMeter(0,id+' completion'),link=node('a','Track topics →');
 link.href='./?progress=1&chapter='+encodeURIComponent(id);line.append(label,percent);section.append(line,meter,link);
 liveProgressRefresh(({marks,routine})=>{const s=completionSummary(resources,marks,routine);const a=aggregateProgress(resources,marks,routine);label.textContent=a.label;label.title=s.done+' / '+s.total+' resources done';percent.textContent=a.percent+'%';meter.value=a.percent},section,snapshot??readProgressSnapshot());
 return section;
}

function chapterProgressLabel(id){
 if(!progressCatalog)return null;const records=progressCatalog.filter(x=>x.chapter===id);if(!records.length)return null;const label=node('span',undefined,'chapter-completion-label');liveProgressRefresh(({marks,routine})=>{label.textContent=scopeProgressText(records,marks,routine)},label,readProgressSnapshot());return label;
}
const videoSectionNames={theory:'YouTube video lectures',mcq:'MCQ practice videos',pyq:'PYQ discussion videos'};
const videoLabels={theory:'Theory video',mcq:'MCQ video',pyq:'Reported PYQ discussion'};
const nursingVideoProviders=[['Nursing Wallah',/\bnursing wallah\b/i],['Utkarsh Nursing',/\butkarsh nursing\b/i],['Nursing Next Live',/\b(?:nursing next live|NNL ONE)\b/i],['NPrep',/\bnprep\b/i],['Mission High Nursing',/\bmission high nursing\b/i],['Adda247 Nursing',/\badda\s*247\b/i],['Concept RNA',/\bconcept rna\b/i]];
// Exact watch IDs whose public YouTube metadata identifies the channel. A title match alone is not independent verification.
const verifiedVideoProviders=Object.freeze({q4pI8nzTclw:'Nursing Wallah',xZ3swc0zCeM:'Nursing Wallah',FEQ2SnUTFUw:'Concept RNA','6GR1zf147Ow':'Concept RNA',mdwz2JXbHtM:'Adda247 Nursing',P2pQTAGTo2s:'Utkarsh Nursing','zA2-dwg-Asw':'Vijay Education','TlYZorDiWrc':'NPrep','6W-NS9SVn0Y':'NPrep','oA6i1T-reQs':'NPrep','jPZamlPvg-I':'NPrep','WQ9oa9FOHuU':'NPrep','zPX2ytmeTWE':'NPrep','ej2ZsPmZ9IM':'Nursing Wallah',"zzOALvD1J9I":"NPrep","kSAEfbEuA_8":"NPrep","TNZiZauCP9o":"NPrep","JRHw8-KPSxw":"NPrep","jGQQWC5TG00":"NPrep","4Qkky5mo6Z0":"NPrep","0QZkxtRpoKU":"NPrep","G3akJ-34K34":"NPrep","KP2uczbZaUQ":"NPrep","v1t6-BMsL08":"Adda247 Nursing","ELnHRHgqIIQ":"Adda247 Nursing","5y2t3NkcV88":"Nursing Wallah","vdVMDPdoDzw":"The Nurse","7ZKqY6Cz1QQ":"Concept RNA","ReH_1h4mzeA":"Concept RNA","3_LqEW07juU":"Concept RNA","m4YCLIxizLo":"The Nurse","ZEFUsCY7ufo":"The Nurse","6Gx16oRiE1M":"The Nurse","YpbauE52NBs":"Adda247 Nursing","OBXrQOag1zs":"Adda247 Nursing","s2BCKMkwWrU":"Adda247 Nursing","VzB6ln9qd6M":"The Nurse","OpoWHRT2wmY":"Adda247 Nursing","OAqcR_fK9Uc":"The Nurse","td6n7bkBW1I":"Adda247 Nursing","yTebyL3FrGY":"Adda247 Nursing","NnU_veHD0sQ":"PW Nursing College Prep","OlRQpfldOIY":"VOOGLY","uHc64TxyQ8s":"Nursing Wallah","U83QqnRFuq8":"Adda247 Nursing","9u34GUxB5cc":"Adda247 Nursing","hTBOsskvCSc":"Nursing Wallah"});
// Exact public creator attribution without a coaching-priority inference.
const verifiedVideoCreators=Object.freeze({"sOhLGY0_j2I":"360 Degree Classes","sOFqYK2Id9w":"ASHA Samvad MP","F9FJ4IIL1OY":"Doordarshan UP","MFILV_Igcm8":"Nursing Hub","A_Y7DtgZbyg":"Bhushan Science Nursing","V_5xgAx-07Q":"Center for Medical Education","JAB2nyI-8Ds":"Your Mind Guru","7hGx3Gv2XUg":"Medical Knowledge Online","LSYTFJqvEug":"Lecturio Nursing","AtyTBnyu_U8":"Dr. Nasim’s Official","Bp0g3k1anV8":"Nursing and Patient Safety","ukitwhGJx8k":"NursingSOS","nzxQEVNw8Y8":"IFC IQ Healthcare","UVKl8uX6vUA":"Level Up RN","N6UCB3JUvvY":"Mission High Nursing Classes","9q-XjOLD9sM":"Hospital Quality Insights","Vv1Qsjkmytg":"ReLearn Setu","NMTljsRxr5Q":"Level Up RN","KzUL1thZM6g":"Level Up RN","B54Y3q3DIrg":"Level Up RN","W8-WlfOtSo0":"Nurse Marci","2avAZyfN1d0":"VITAL SUPPORT SAS","4JLzNVARbO0":"MediQuality Partners","WPvnLkdU5MU":"Nurse Educator Collective","4ngvErUP9a0":"Iram fatima"});
function verifiedVideoProvider(v){return Object.hasOwn(verifiedVideoProviders,v.id)?verifiedVideoProviders[v.id]:''}
function videoProvider(v){const title=v.title||'';return verifiedVideoProvider(v)||nursingVideoProviders.find(([name,pattern])=>pattern.test(title))?.[0]||''}
function videoProviderBadge(v){return verifiedVideoProvider(v)}
// Use verified video IDs for attribution and priority; title mentions only help search.
function videoCreatorLabel(v){return verifiedVideoProvider(v)||(Object.hasOwn(verifiedVideoCreators,v.id)?verifiedVideoCreators[v.id]:'')}
function videoDuration(v){const seconds=v.durationSeconds;return Number.isInteger(seconds)&&seconds>0?Math.floor(seconds/60)+':'+String(seconds%60).padStart(2,'0'):''}
function videoSearchText(v,chapterName=''){return [v.title,v.topic,v.source,chapterName,'YouTube',videoProvider(v),videoCreatorLabel(v)].filter(Boolean).join(' ').toLowerCase()}
function videoRank(v){
 const title=v.title||'',exam=/\b(?:NORCET|nursing officer|staff nurse|HPRCA|PGIMER|RRB|ESIC)\b/i.test(title);
 // An explicit marathon or multi-hour title is a signal, not a measured runtime.
 const marathon=/\b(?:marathon|[4-9]\s*(?:hours?|hrs?)|[1-9]\d+\s*(?:hours?|hrs?))\b/i.test(title);
 return (verifiedVideoProvider(v)?24:videoProvider(v)?2:0)+(videoDuration(v)&&v.durationSeconds<=1800?4:0)+(exam?6:0)+(v.kind==='mcq'||v.kind==='pyq'?2:0)-(marathon?5:0);
}
function compareStudyVideos(a,b){return videoRank(b)-videoRank(a)||(a.title||'').localeCompare(b.title||'')||(a.id||'').localeCompare(b.id||'')}
function recommendedStudyVideos(videos,limit=5){
 const seen=new Set(),distinct=[];
 for(const v of [...videos].sort(compareStudyVideos)){if(!validVideoId(v.id)||seen.has(v.id))continue;seen.add(v.id);distinct.push(v)}
 // Keep the existing topic navigation available. Do not duplicate recommended cards inside it.
 return distinct.slice(0,Math.min(limit,Math.max(0,distinct.length-1))).filter(v=>v.kind!=='theory'&&videoRank(v)>0);
}
function youtubeIcon(){const icon=node('span',undefined,'youtube-play-icon');icon.setAttribute('aria-hidden','true');return icon}
function videoChevron(){const icon=node('span',undefined,'video-chevron');icon.setAttribute('aria-hidden','true');return icon}
// Video completion is independent of question and topic completion, keyed by YouTube ID.
const videoDoneKey='nursing-video-done-v1';
function validVideoId(id){return typeof id==='string'&&/^[A-Za-z0-9_-]{11}$/.test(id)}
function parseVideoDone(raw){try{const ids=JSON.parse(raw||'[]');return new Set(Array.isArray(ids)?ids.filter(validVideoId):[])}catch{return new Set()}}
function loadVideoDone(){return parseVideoDone(storage(videoDoneKey))}
function videoCompletionMetrics(videos,done,kind){
 const ids=new Set((videos||[]).filter(v=>v&&validVideoId(v.id)&&(!kind||v.kind===kind)).map(v=>v.id));
 const completed=[...ids].filter(id=>done.has(id)).length,total=ids.size;
 return {total,completed,pending:total-completed,percent:total?Math.round(completed*100/total):0};
}
// Video view preferences are URL-backed and never write to learner history.
function normalizeVideoStatus(value){return value==='pending'||value==='done'?value:''}
function pendingVideoHref(chapter=''){const canonical=chapter&&typeof window!=='undefined'&&typeof learnerLinkCatalog!=='undefined'&&window.SarkariPeStudyRoutes?.chapterCategoryHref?.(chapter,'videos',learnerLinkCatalog,'?videoStatus=pending#chapter-videos');return canonical||'./?progress=1&kind=videos&videoStatus=pending'+(chapter?'&chapter='+encodeURIComponent(chapter):'')}
function updatePendingVideoLink(link,done=loadVideoDone()){
 // Before metrics hydrate, keep the destination available rather than assuming
 // the learner has no videos. Once loaded, use the exact deduplicated IDs.
 if(!studyInventory?.videoCatalog)return;
 const chapter=link.dataset.pendingVideoChapter,catalog=studyInventory.videoCatalog,videos=chapter?(catalog[chapter]||[]):Object.values(catalog).flat();
 const counts=videoCompletionMetrics(videos,done);link.hidden=counts.pending===0||(link.dataset.distinctPending==='true'&&counts.pending===counts.total);
}
function refreshPendingVideoLinks(done=loadVideoDone()){for(const link of document.querySelectorAll('[data-pending-videos]'))updatePendingVideoLink(link,done)}
function pendingVideoLink(chapter=''){const link=node('a','Unwatched videos →','panel-text-link');link.href=pendingVideoHref(chapter);link.dataset.pendingVideos='';link.dataset.pendingVideoChapter=chapter;updatePendingVideoLink(link);return link}
// A video's manual status is independent of written-resource completion.
function filterStudyVideos(videos,done,state='',search='',chapterName=''){
 return (videos||[]).filter(v=>v&&validVideoId(v.id)&&
  (state==='done'?done.has(v.id):state==='pending'||state==='not-started'?!done.has(v.id):true)&&
  (!search||videoSearchText(v,chapterName).includes(search)));
}
const videoProgressBindings=new WeakMap();
function bindVideoProgress(el,videos,kind,meter){
 const update=done=>{const m=videoCompletionMetrics(videos,done,kind);el.textContent=m.completed+' / '+m.total+' videos done · '+m.pending+' unwatched · '+m.percent+'%';el.dataset.videoCompleted=String(m.completed);el.dataset.videoTotal=String(m.total);if(meter)meter.value=m.percent};
 el.dataset.videoProgress='';videoProgressBindings.set(el,update);update(loadVideoDone());return el;
}
function setVideoDone(id,done){if(!validVideoId(id))return false;const now=new Date(),ids=loadVideoDone(),wasDone=ids.has(id);if(done)ids.add(id);else ids.delete(id);const saved=storage(videoDoneKey,JSON.stringify([...ids]));if(done&&!wasDone&&parseVideoDone(saved).has(id)&&typeof NursingStreak!=='undefined')NursingStreak.recordStudyDay('mark-done',{now});refreshVideoDone();drawVideoResume();document.dispatchEvent(new Event('video-progress-change'));return parseVideoDone(saved).has(id)===done}
function refreshVideoDone(){const ids=loadVideoDone();for(const el of document.querySelectorAll('[data-video-progress]'))videoProgressBindings.get(el)?.(ids);for(const el of document.querySelectorAll('[data-video-section][data-video-chapter]')){const videos=studyInventory?.videoCatalog?.[el.dataset.videoChapter]||[],unique=new Set(videos.filter(v=>v.kind===el.dataset.videoSection&&validVideoId(v.id)).map(v=>v.id));const complete=[...unique].filter(id=>ids.has(id)).length;el.hidden=complete===0;el.textContent=complete+' / '+unique.size+' videos done'}for(const button of document.querySelectorAll('button[data-video-done]')){const done=ids.has(button.dataset.videoDone);renderVideoDoneButton(button,done)}refreshPendingVideoLinks(ids)}
if(typeof window!=='undefined')window.addEventListener('storage',e=>{if(e.key===videoDoneKey||e.key===null){refreshVideoDone();document.dispatchEvent(new Event('video-progress-change'))}});
function renderVideoDoneButton(button,done){button.setAttribute('aria-pressed',String(done));button.replaceChildren(node('span',done?'✓ Done':'Mark done','video-done-face'));button.title=done?'Mark as not done':'Mark video as done';button.setAttribute('aria-label',(done?'Mark as not done: ':'Mark video as done: ')+button.dataset.videoTitle)}
function videoDoneButton(v){const button=node('button',undefined,'video-done-toggle');button.type='button';button.dataset.videoDone=v.id;button.dataset.videoTitle=v.title;const update=()=>renderVideoDoneButton(button,loadVideoDone().has(v.id));update();button.onclick=()=>{setVideoDone(v.id,!loadVideoDone().has(v.id));update()};return button}
// Remember the most recently opened unfinished video; external YouTube controls playback position.
const videoRecentKey='nursing-video-recent-v1';
function parseVideoRecent(raw){try{const rows=JSON.parse(raw||'[]');return Array.isArray(rows)?rows.filter(v=>v&&validVideoId(v.id)&&typeof v.title==='string'&&['theory','mcq','pyq'].includes(v.kind)&&typeof v.chapter==='string').slice(0,20):[]}catch{return []}}
function rememberVideo(v,chapter){if(!validVideoId(v.id))return;const recent=parseVideoRecent(storage(videoRecentKey));storage(videoRecentKey,JSON.stringify([{id:v.id,title:v.title,kind:v.kind,chapter},...recent.filter(x=>x.id!==v.id)].slice(0,20)));drawVideoResume()}
let recentVideoPage=0,recentVideoIncludeDone=false;
function drawVideoResume(){
 const host=document.getElementById('home-video-resume');if(!host)return;
 const done=loadVideoDone(),seen=new Set(),all=parseVideoRecent(storage(videoRecentKey)).filter(v=>!seen.has(v.id)&&seen.add(v.id)),rows=all.filter(v=>recentVideoIncludeDone||!done.has(v.id));
 host.replaceChildren();host.classList.add('home-video-resume-history');
 if(all.some(v=>done.has(v.id))){const toggle=node('button',recentVideoIncludeDone?'Hide completed videos':'Show completed videos','history-video-filter');toggle.type='button';toggle.setAttribute('aria-pressed',String(recentVideoIncludeDone));toggle.onclick=()=>{recentVideoIncludeDone=!recentVideoIncludeDone;recentVideoPage=0;drawVideoResume();host.querySelector('.history-video-filter')?.focus({preventScroll:true})};host.append(toggle)}
 if(!rows.length){const browse=node('a','Explore YouTube videos →','panel-text-link');browse.href='./?progress=1&kind=videos';host.append(browse,pendingVideoLink());return}
 const info=historyPageInfo(rows.length,recentVideoPage);recentVideoPage=info.page;
 for(const last of rows.slice(info.start,info.end)){
  const row=node('div',undefined,'home-video-resume-row'),watch=node('a',undefined,'video-watch-link');
  watch.href='https://www.youtube.com/watch?v='+last.id;watch.target='_blank';watch.rel='noopener noreferrer';watch.append(youtubeIcon(),node('span',last.title));watch.onclick=()=>{recentVideoPage=0;rememberVideo(last,last.chapter)};
  const copy=node('div',undefined,'home-video-resume-info');copy.append(watch,node('small',[last.chapter.replace(/-/g,' '),videoLabels[last.kind],videoCreatorLabel(last)].filter(Boolean).join(' · ')));
  row.append(copy,videoDoneButton(last));host.append(row);
 }
 const nav=historyPager(info,'recent videos',(next,control)=>{recentVideoPage=next;drawVideoResume();focusHistoryPage(host,control)});if(nav)host.append(nav);
 host.append(pendingVideoLink());
}
if(typeof window!=='undefined'){
 window.addEventListener('storage',e=>{if(e.key===videoRecentKey||e.key===videoDoneKey||e.key===null)drawVideoResume()});
 window.addEventListener('pageshow',()=>{refreshVideoDone();drawVideoResume()});
 document.addEventListener('visibilitychange',()=>{if(!document.hidden)drawVideoResume()});
}
// Shared watch row: one verified catalog video, independent completion and resume state.
function studyVideoItem(v,chapterId){
 const item=node('div',undefined,'progress-video-item'),watch=node('a',undefined,'video-watch-link');
 watch.href='https://www.youtube.com/watch?v='+v.id;watch.target='_blank';watch.rel='noopener noreferrer';watch.append(youtubeIcon(),node('span',v.title,'video-watch-title'));watch.onclick=()=>rememberVideo(v,chapterId);
 const labels=node('div',undefined,'video-item-labels');labels.append(studyTag(videoLabels[v.kind],'video-'+v.kind));const provider=videoProviderBadge(v),creator=videoCreatorLabel(v);if(creator)labels.append(studyTag(creator,provider?'video-coaching':'neutral'));const duration=videoDuration(v);if(duration)labels.append(studyTag(duration,'neutral'));
 watch.append(labels);item.append(watch,videoDoneButton(v));return item;
}
// Prioritize catalog videos; written topic links remain available in a closed native disclosure.
function collapseWrittenTheoryNotes(){const content=document.getElementById('content');if(!content?.classList.contains('resource-directory')||!content.querySelector('.file-card')||document.getElementById('reader-theory-notes'))return;const notes=node('details',undefined,'reader-theory-notes');notes.id='reader-theory-notes';notes.append(node('summary','Written theory notes'));content.before(notes);notes.append(content)}
// Match only real YouTube URL hosts and valid video IDs.
function noteVideoId(href){try{
 const url=new URL(href),host=url.hostname.toLowerCase();
 const id=host==='youtu.be'?url.pathname.split('/')[1]:['youtube.com','www.youtube.com','m.youtube.com','www.youtube-nocookie.com'].includes(host)?(url.pathname==='/watch'?url.searchParams.get('v'):url.pathname.match(/^\/(?:embed|shorts|live)\/([^/]+)/)?.[1]):null;
 return validVideoId(id)?id:null;
}catch{return null}}
function noteVideoTarget(v,chapter){
 if(!v||!validVideoId(v.id)||!chapter)return null;
 const anchor='#reader-video-'+v.id,folder={mcq:'MCQs',pyq:'Previous-Year-Questions'}[v.kind];
 return v.kind==='theory'?anchor:folder?(typeof module!=='undefined'&&module.exports?require('./study-routes.js'):window.SarkariPeStudyRoutes).nativeHref('Chapters/'+chapter+'/'+folder+'/',anchor):null;
}
function relocateCataloguedNoteLinks(p,chapter,catalog){
 const content=document.getElementById('content');if(!content)return;
 const byId=new Map();
 for(const v of catalog){if(v.source!==p||!validVideoId(v.id)||!noteVideoTarget(v,chapter))continue;
  const prior=byId.get(v.id);if(!prior||prior.kind==='theory'&&v.kind!=='theory'||prior.kind==='mcq'&&v.kind==='pyq')byId.set(v.id,v);
 }
 for(const link of content.querySelectorAll('a[href]')){
  const id=noteVideoId(link.href),target=noteVideoTarget(byId.get(id),chapter);
  if(!target)continue;
  // Retain the original source link in the DOM and the unmodified source Markdown.
  link.dataset.originalVideoUrl=link.href;link.href=target.startsWith('#')?location.href.split('#')[0]+target:target;link.removeAttribute('target');link.removeAttribute('rel');
  if(target.startsWith('#'))link.addEventListener('click',()=>{const panel=document.getElementById('reader-concept-videos');if(panel)panel.open=true});
 }
}
function readerConceptVideoPanel(p){
 const parts=p.split('/').filter(Boolean),folder=parts[2];
 // A chapter-level video chooser links into the existing canonical per-kind
 // resource panels. Do not create another video reader or duplicate video IDs.
 if(parts.length===3&&folder==='README.md'){
  const videos=studyInventory?.videoCatalog?.[parts[1]]||[],catalog=learnerLinkCatalog,params=new URL(location.href).searchParams,videoStatus=normalizeVideoStatus(params.get('videoStatus')),search=(params.get('q')||'').slice(0,150).toLowerCase();
  const panel=node('section',undefined,'reader-concept-videos chapter-video-chooser');panel.id='chapter-videos';panel.setAttribute('aria-label','Chapter YouTube videos');
  const head=node('div',undefined,'video-library-title');head.append(youtubeIcon(),node('h2','YouTube videos'));panel.append(head);
  const grid=node('div',undefined,'chapter-destination-list index-link-list');
  for(const type of Object.keys(videoSectionNames)){
   const scoped=videos.filter(v=>v.kind===type),matches=filterStudyVideos(scoped,loadVideoDone(),videoStatus,search,pretty(parts[1])),total=uniqueVideoCount(matches,type);if(!total)continue;
   const params=new URLSearchParams();if(videoStatus)params.set('videoStatus',videoStatus);if(search)params.set('q',search);
   const anchor=type==='theory'?'#reader-concept-videos':'#reader-practice-videos',href=window.SarkariPeStudyRoutes.chapterCategoryHref(parts[1],type,catalog,(params.size?'?'+params.toString():'')+anchor);if(!href)continue;
   const a=node('a',undefined,'chapter-destination');a.href=href;a.dataset.videoKind=type;a.append(node('strong',videoSectionNames[type]),node('small',countPhrase(total,'matching video')),bindVideoProgress(node('small'),matches));grid.append(a);
  }
  if(!grid.children.length){if(!videoStatus&&!search)return null;panel.append(node('p','No matching video resources in this chapter.','muted'));}else panel.append(grid);
  if(location.hash==='#chapter-videos')queueMicrotask(()=>panel.isConnected&&panel.scrollIntoView({block:'start'}));
  return panel;
 }
 const kind={Concepts:'theory',MCQs:'mcq','Previous-Year-Questions':'pyq','Mock-Tests':'mcq'}[folder];
 if(!kind||getResourceMeta(p).type==='Mixed theory and MCQ practice')return null;
 const directory=parts.length===3&&p.endsWith('/'),theory=kind==='theory',unique=new Map(),catalog=studyInventory?.videoCatalog?.[parts[1]]||[];
 // Do not insert unrelated videos into an individual practice bank or a running test.
 if(!theory&&!directory)return null;
 // Run before the empty-theory return: practice-only notes still use the dedicated panel.
 if(theory&&!directory)queueMicrotask(()=>relocateCataloguedNoteLinks(p,parts[1],catalog));
 for(const v of catalog){
  if(v.kind!==kind||!validVideoId(v.id)||unique.has(v.id))continue;
  if(folder==='Mock-Tests'&&!v.source.startsWith(p))continue;
  if(directory||v.source===p)unique.set(v.id,v);
 }
 const requestedVideo=new URL(location.href).searchParams,targetedId=location.hash.match(/^#reader-video-([A-Za-z0-9_-]{11})$/)?.[1];
 const allVideos=[...unique.values()].sort(compareStudyVideos),videos=targetedId?allVideos:filterStudyVideos(allVideos,loadVideoDone(),normalizeVideoStatus(requestedVideo.get('videoStatus')),(requestedVideo.get('q')||'').slice(0,150).toLowerCase(),pretty(parts[1]));if(!videos.length)return null;
 const panel=node('details',undefined,'reader-concept-videos study-panel');panel.id=theory?'reader-concept-videos':'reader-practice-videos';
 const summary=node('summary');summary.append(youtubeIcon(),node('strong',theory?(directory?'Watch concept videos':'Watch this topic'):kind==='pyq'?'Watch reported exam discussions':'Watch practice videos'),bindVideoProgress(node('small'),videos),videoChevron());panel.append(summary);
 const body=node('div',undefined,'progress-video-links');panel.append(body);
 function populate(){if(!body.children.length)body.append(...videos.map(v=>{const row=studyVideoItem(v,parts[1]);row.id='reader-video-'+v.id;return row}))}
 const targetId=window.location.hash.match(/^#reader-video-([A-Za-z0-9_-]{11})$/)?.[1],targeted=unique.has(targetId);
 panel.open=theory||targeted||location.hash==='#reader-practice-videos'||location.hash==='#reader-concept-videos';if(panel.open)populate();if(!theory)panel.ontoggle=()=>{if(panel.open)populate()};
 if(targeted)queueMicrotask(()=>{if(panel.isConnected)document.getElementById('reader-video-'+targetId)?.scrollIntoView({block:'center',behavior:'instant'})});
 else if(location.hash==='#'+panel.id)queueMicrotask(()=>{if(panel.isConnected)panel.scrollIntoView({block:'start'})});
 if(theory&&directory)queueMicrotask(collapseWrittenTheoryNotes);
 return panel;
}
function youtubeVideoFolder(chapter,type,videos,records,search='',expanded=new Set()){
 const section=node('details',undefined,'progress-video-folder');section.dataset.videoKind=type;section.dataset.videoDisclosure=JSON.stringify([chapter.id,type]);
 const selected=[],selectedIds=new Set();for(const v of videos.filter(v=>v.kind===type&&(!search||videoSearchText(v,chapter.name).includes(search))).sort(compareStudyVideos)){if(!validVideoId(v.id)||selectedIds.has(v.id))continue;selectedIds.add(v.id);selected.push(v)}
 const head=node('summary');head.append(youtubeIcon(),node('strong',videoSectionNames[type]),bindVideoProgress(node('small'),selected),videoChevron());section.append(head);
 const body=node('div',undefined,'progress-video-body');section.append(body);
 function populate(){
  if(body.children.length)return;
  const recommended=recommendedStudyVideos(selected),shown=new Set(recommended.map(v=>v.id));
  if(recommended.length){const picks=node('div',undefined,'progress-video-links');picks.setAttribute('aria-label','Recommended exam practice');picks.append(node('strong','Recommended practice'),...recommended.map(v=>studyVideoItem(v,chapter.id)));body.append(picks)}
  const topics=new Map();for(const v of selected){if(shown.has(v.id))continue;const topic=v.source||v.topic;if(!topics.has(topic))topics.set(topic,[]);topics.get(topic).push(v)}
  for(const [source,links] of topics){
   const group=node('details',undefined,'progress-video-topic');group.dataset.videoDisclosure=JSON.stringify([chapter.id,type,source]);group.open=expanded.has(group.dataset.videoDisclosure);const title=getResourceMeta(source).title||links[0].topic,summary=node('summary');summary.append(youtubeIcon(),node('strong',title),bindVideoProgress(node('small'),links),videoChevron());group.append(summary);
   const list=node('div',undefined,'progress-video-links');const used=new Set();
   for(const v of links){if(used.has(v.id)||! /^[A-Za-z0-9_-]{11}$/.test(v.id))continue;used.add(v.id);list.append(studyVideoItem(v,chapter.id))}
   group.append(list);body.append(group);
  }
  if(!selected.length)body.append(node('p','No videos added yet.','muted completion-empty'));
 }
 section.open=expanded.has(section.dataset.videoDisclosure);if(section.open)populate();section.ontoggle=()=>{if(section.open)populate()};return section;
}
async function showProgress(){
 const page=$('progress-page'),load=++progressPageLoad;
 const chapter=$('progress-chapter'),kind=$('progress-kind'),query=$('progress-search'),filter=$('progress-filter'),list=$('progress-list'),summary=$('progress-summary'),message=$('progress-status');
 const controls=[$('progress-filter-toggle'),chapter,kind,query,filter,$('clear-progress'),$('reset-progress')];
 // The shell may paint before the asynchronous inventory arrives. Do not accept
 // filter/reset interactions until the matching controls, handlers and rows exist.
 controls.forEach(control=>control.disabled=true);list.setAttribute('aria-busy','true');
 $('home').hidden=true;$('reader').hidden=true;$('metrics').hidden=true;page.hidden=false;document.title='My progress | JustMockAI Nursing';
 try{
 const [data,catalog]=await Promise.all([getMetrics(),getCatalog()]);
 if(load!==progressPageLoad||!page.isConnected||page.hidden)return;
 if(!data){message.textContent='Study inventory unavailable. Your saved progress is unchanged.';return}
 const records=completionRecords(data);progressCatalog=records;
 const chapterInventory=window.SarkariPeExams?.chapterStudyInventory?.(data),eligibleChapterMocks=new Set(chapterInventory?.chapterMockPaths||[]);
 for(const c of data.chapters){const o=node('option',c.name);o.value=c.id;chapter.append(o)}for(const [key,label] of Object.entries(progressTypes)){if(['imported','embedded'].includes(key))continue;const o=node('option',key==='mcq'?'Practice questions':label);o.value=key;kind.append(o)}const videoOption=node('option','YouTube videos');videoOption.value='videos';kind.append(videoOption)
 const requested=params.get('chapter');if(data.chapters.some(c=>c.id===requested))chapter.value=requested;
 const nativeFocus=window.SarkariPeExams?.progressView?.(new URL(location.href))||null;
 const requestedKind=params.get('kind');if(['mock','mcq','pyq','theory','videos','revision','other'].includes(requestedKind)){if(requestedKind==='other'){const option=node('option','Other resources');option.value='other';kind.append(option)}kind.value=requestedKind}
 const dashboard=!!(nativeFocus&&nativeFocus.kind==='')||!nativeFocus&&!requested&&!requestedKind;
 const focused=!!nativeFocus&&Object.hasOwn(progressFocusRoutes,nativeFocus.kind)&&nativeFocus.kind!=='all';
 const focusedType=focused?nativeFocus.kind:'';page.dataset.progressFocus=focusedType;
 if(params.getAll('q').length===1&&params.get('q'))query.value=params.get('q').slice(0,150);
 const back=node('a','← My progress','progress-dashboard-back studio-action');back.hidden=!nativeFocus||dashboard;page.querySelector('.progress-heading').prepend(back);
 const heading=page.querySelector('.progress-heading h1');if(focused)heading.textContent=({mock:'Chapter mock progress',mcq:'Practice MCQ progress',pyq:'Previous-year practice progress',theory:'Theory progress',videos:'Video progress',other:'Other study progress'})[focusedType];
 if(focused)document.title=heading.textContent+' | JustMockAI Nursing';
 function focusHref(type='',chapterId=chapter.value){return window.SarkariPeExams.progressHref('nursing',type,{chapter:chapterId,q:query.value.trim().slice(0,150),status:kind.value!=='videos'&&type!=='videos'?filter.value:'',videoStatus:type==='videos'&&kind.value==='videos'?filter.value:''})||'./nursing-progress/';}
 function resourceHref(type,chapterId=chapter.value,tail=''){return chapterId&&window.SarkariPeStudyRoutes.chapterCategoryHref(chapterId,type,catalog,tail)||null;}
 // A single validated route/filter transfer is used by current cards and
 // historical bookmarks. Unsupported filters stay in progress analytics.
 function categoryTarget(type,chapterId,{q='',status='',videoStatus='',invalid=false}={}){
  const canonical=resourceHref(type,chapterId);if(!canonical)return {href:null,unsupported:false};
  if(invalid||typeof q!=='string'||q.length>150||/\.md(?:$|\W)|(?:^|\s)Chapters\//i.test(q))return {href:null,unsupported:true,canonical};
  const pyq=type==='pyq'&&!videoStatus&&(!status||['not-started','active','done'].includes(status));
  const video=type==='videos'&&!status&&(!videoStatus||['all','pending','done'].includes(videoStatus));
  if((q||status||videoStatus)&&!pyq&&!video)return {href:null,unsupported:true,canonical};
  const forwarded=new URLSearchParams();if(q)forwarded.set('q',q);if(status)forwarded.set('status',status);if(videoStatus)forwarded.set('videoStatus',videoStatus);
  return {href:resourceHref(type,chapterId,(forwarded.size?'?'+forwarded.toString():'')+(type==='videos'?'#chapter-videos':'')),unsupported:false,canonical};
 }
 function currentCategoryTarget(type,chapterId=chapter.value){
  return categoryTarget(type,chapterId,{q:query.value.trim().slice(0,150),status:kind.value==='videos'?'':filter.value,videoStatus:kind.value==='videos'?filter.value:''});
 }
 const rawRoute=new URL(location.href).searchParams,legacyExact=!nativeFocus&&rawRoute.getAll('progress').length===1&&rawRoute.get('progress')==='1',routeType=nativeFocus?.kind||(legacyExact?requestedKind:null),routeChapter=chapter.value;
 const ambiguous=['progress','kind','chapter','q','status','videoStatus','exam'].some(key=>rawRoute.getAll(key).length>1)||nativeFocus&&rawRoute.has('kind')||nativeFocus?.chapter&&rawRoute.has('chapter');
 const routeFilters={q:rawRoute.get('q')||'',status:rawRoute.get('status')||'',videoStatus:rawRoute.get('videoStatus')||'',invalid:Boolean(ambiguous)};
 const transfer=routeType&&routeChapter?categoryTarget(routeType,routeChapter,routeFilters):null;
 if(transfer?.href){const target=new URL(transfer.href,document.baseURI);target.hash=target.hash||location.hash;if(target.origin===location.origin&&target.href!==location.href){location.replace(target.href);return}}
 if(ambiguous&&!transfer){page.querySelector('.progress-heading').after(node('p','This link contains ambiguous filters. No specific study resource was opened.','muted progress-filter-transfer'));}
 if(transfer?.unsupported){const note=node('p',ambiguous?'This link contains ambiguous filters. No specific study resource was opened.':'These filters stay in My Progress. Open the full chapter resource separately to study all items.','muted progress-filter-transfer');if(!ambiguous){const open=node('a','Open all chapter resources →','panel-text-link');open.href=transfer.canonical;note.append(' ',open)}page.querySelector('.progress-heading').after(note);}


 function syncBack(){
  const chosen=data.chapters.find(c=>c.id===chapter.value);
  if(dashboard){heading.textContent=chosen?chosen.name:'My progress';document.title=(chosen?chosen.name+' progress':'My progress')+' | JustMockAI Nursing';back.hidden=!chosen;back.textContent='← All chapters';back.href=focusHref('','');}
  else{back.textContent=chosen?'← '+chosen.name:'← My progress';back.href=focusHref('');}
 }syncBack();
 const opened=new Set(),openedGroups=new Set(),openedVideos=new Set();
 const writtenOptions=[...filter.options].map(o=>[o.value,o.textContent]);let writtenFilter=writtenOptions.some(([value])=>value===params.get('status'))?params.get('status'):'',videoFilter=normalizeVideoStatus(params.get('videoStatus'));
 function syncVideoFilter(){
  const video=kind.value==='videos',mode=video?'video':'written';if(filter.dataset.mode===mode)return;
  if(filter.dataset.mode==='video')videoFilter=normalizeVideoStatus(filter.value);else if(filter.dataset.mode==='written')writtenFilter=filter.value;
  filter.replaceChildren();for(const [value,label] of video?[['','All videos'],['pending','Unwatched videos'],['done','Completed videos']]:writtenOptions){const option=node('option',label);option.value=value;filter.append(option)}
  filter.value=video?videoFilter:writtenFilter;filter.dataset.mode=mode;
 }
 syncVideoFilter();
 function scope(type=''){const rows=progressCategoryScope(records,type,chapter.value);return type==='mock'?rows.filter(r=>eligibleChapterMocks.has(r.path)):rows}
 function chapterLandingCards(snapshot){
  const grid=node('section',undefined,'progress-focus-chapters progress-chapter-directory');grid.setAttribute('aria-label','Progress by chapter');
  const search=query.value.trim().toLowerCase(),show=filter.value,{marks,routine}=snapshot;
  for(const c of data.chapters){
   const rows=records.filter(r=>r.chapter===c.id),matched=rows.filter(r=>{const state=completionState(r,marks,routine);return (!search||(r.title+' '+r.path+' '+c.name).toLowerCase().includes(search))&&(!show||show==='pending'&&!state.done||progressTagInfo(state)[1]===(show==='not-started'?'neutral':show))});
   if((search||show)&&!matched.length)continue;
   const count=type=>rows.filter(r=>studyFolderKind(r.kind)===type).reduce((sum,r)=>sum+Math.max(0,Math.min(Number(r.slots)||0,Number(r.scoreable)||0)),0);
   const mockCount=chapterInventory?rows.filter(r=>eligibleChapterMocks.has(r.path)).length:null;
   const {card,status,meter}=createStudyProgressChapterCard(node,{id:c.id,name:c.name,href:focusHref('',c.id),counts:{mcq:count('mcq').toLocaleString('en-IN'),pyq:count('pyq').toLocaleString('en-IN'),mock:mockCount===null?null:mockCount.toLocaleString('en-IN')},countDescription:'Question counts are answerable slots; chapter mocks count eligible published banks.'});
   grid.append(card);
   liveProgressRefresh(({marks,routine})=>{const cs=completionSummary(rows,marks,routine),a=aggregateProgress(rows,marks,routine);status.textContent=cs.done+' / '+cs.total+' study resources complete · '+a.percent+'%';meter.value=a.percent},card,snapshot);
  }
  list.append(grid);if(!grid.children.length)list.append(node('p','No matching chapters.','empty-state'));else list.append(node('p','Question counts are answerable slots. Chapter mock counts are published chapter banks.','muted progress-chapter-count-note'));
  const shortcuts=node('nav',undefined,'progress-focus-shortcuts');shortcuts.setAttribute('aria-label','Other progress views');
  for(const [type,title] of [['mock','All chapter mocks'],['mcq','All practice MCQs'],['pyq','All PYQ practice'],['all','Full chapter checklist']]){const a=node('a',title+' →','panel-text-link');a.href=focusHref(type,'');shortcuts.append(a)}
  const full=(data.masterSeries?.records||[]).filter(r=>r.scoreable>0);if(full.length){const a=node('a',full.length+' full NORCET mocks →','panel-text-link');a.href='./norcet/mock-tests/';shortcuts.append(a)}list.append(shortcuts);return grid.children.length;
 }
 function dashboardCards(snapshot){
  const cards=node('section',undefined,'progress-dashboard-cards');cards.setAttribute('aria-label','Study progress by category');
  for(const [type,title] of [['mock','Chapter mock tests'],['mcq','Practice MCQs'],['pyq','Previous-year practice']]){
   const {card:a,count,meter,detail}=createStudyProgressCard(node,title,type,currentCategoryTarget(type).href||focusHref(type));
   liveProgressRefresh(({marks,routine})=>{if(type==='mock'&&!chapterInventory){count.textContent='Inventory temporarily unavailable';detail.textContent='Try again later';meter.hidden=true;return}const selected=scope(type),stats=completionSummary(selected,marks,routine),learn=progressLearningSummary(selected,marks,routine);count.textContent=stats.done.toLocaleString('en-IN')+' / '+stats.total.toLocaleString('en-IN')+(type==='mock'?' banks complete':' resources complete');detail.textContent=type==='mock'?progressCheckedText(learn)||'No scoreable questions':learn.checked.toLocaleString('en-IN')+' / '+learn.scoreable.toLocaleString('en-IN')+' answerable question slots checked';meter.value=aggregateProgress(selected,marks,routine).percent},a,snapshot);cards.append(a);
  }
  const more=node('nav',undefined,'progress-focus-shortcuts');more.setAttribute('aria-label','Other progress views');for(const [type,title] of [['theory','Theory'],['videos','Videos'],['other','Other resources'],['all','All chapter checklist']]){const a=node('a',title+' →','panel-text-link');a.href=resourceHref(type)||focusHref(type);more.append(a)}
  const full=(data.masterSeries?.records||[]).filter(r=>r.scoreable>0);if(full.length){const a=node('a',full.length+' full NORCET mocks →','panel-text-link');a.href='./norcet/mock-tests/';more.append(a);}
  list.append(cards,more);
 }
 function categoryChapterCards(snapshot){
  const grid=node('div',undefined,'progress-focus-chapters');const {marks,routine}=snapshot;const selected=focusedType,search=query.value.trim().toLowerCase(),show=filter.value;
  for(const c of data.chapters){const scoped=records.filter(r=>r.chapter===c.id&&selected!=='videos'&&studyFolderKind(r.kind)===selected&&(selected!=='mock'||eligibleChapterMocks.has(r.path))),matching=scoped.filter(r=>{const x=completionState(r,marks,routine);return (!search||(r.title+' '+r.path+' '+c.name).toLowerCase().includes(search))&&(!show||progressTagInfo(x)[1]===(show==='not-started'?'neutral':show))});const vids=data.videoCatalog?.[c.id]||[];const shownVideos=selected==='videos'?filterStudyVideos(vids,loadVideoDone(),show,search,c.name):[];if(!matching.length&&!shownVideos.length)continue;
   const a=node('a',undefined,'progress-chapter-card');const target=currentCategoryTarget(selected,c.id);a.href=target.href||focusHref(selected,c.id);a.dataset.progressChapter=c.id;const title=node('strong',c.name),detail=node('small'),meter=completionMeter(0,c.name+' completion');a.append(title,detail,meter,node('span',target.unsupported?'View filtered progress →':'Open chapter resources →','progress-focus-cta'));grid.append(a);if(selected==='videos'){detail.textContent=shownVideos.length+' matching videos';a.append(bindVideoProgress(node('small',undefined,'muted'),vids,undefined,meter))}else liveProgressRefresh(({marks,routine})=>{const stats=completionSummary(scoped,marks,routine);detail.textContent=stats.done+' / '+stats.total+' complete';meter.value=aggregateProgress(scoped,marks,routine).percent},a,snapshot);
  }
  if(grid.children.length)list.append(grid);else list.append(node('p','No matching study resources.','empty-state'));return grid.children.length;
 }
 function summaryBox(label,s,a,snapshot){
  const box=node('div',undefined,'completion-stat'),caption=node('span'),percent=node('strong'),meter=completionMeter(0,label+' completion'),mockDone=node('small'),checked=node('small');box.append(caption,percent,meter,checked,mockDone);liveProgressRefresh(({marks,routine})=>{const rows=scope(focusedType),s=progressLearningSummary(rows,marks,routine),a=aggregateProgress(rows,marks,routine);caption.textContent=label+' · '+a.label;percent.textContent=rows.length?a.percent+'%':'—';meter.value=a.percent;checked.textContent=progressCheckedText(s);checked.hidden=!checked.textContent;mockDone.textContent=progressMockText(s);mockDone.hidden=!mockDone.textContent;mockDone.title='Mock bank completion means marked complete or all answers checked; it is not an exam score.'},box,snapshot);return box
 }
 function draw(reset=false){
  const focusPath=document.activeElement?.dataset.progressPath,focusVideo=document.activeElement?.dataset.videoDone;
  opened.clear();openedGroups.clear();openedVideos.clear();if(!reset){for(const el of list.querySelectorAll('[data-video-disclosure][open]'))openedVideos.add(el.dataset.videoDisclosure);for(const card of list.querySelectorAll('.completion-chapter[open]'))opened.add(card.dataset.chapter);for(const group of list.querySelectorAll('.completion-category[open]'))openedGroups.add(group.dataset.group)}
const snapshot=readProgressSnapshot(),{marks,routine}=snapshot,scoped=scope(focusedType),s=completionSummary(scoped,marks,routine);
  summary.replaceChildren();if(focusedType==='videos'){const videoPane=node('section',undefined,'completion-stat'),vids=data.chapters.filter(c=>!chapter.value||c.id===chapter.value).flatMap(c=>data.videoCatalog?.[c.id]||[]),meter=completionMeter(0,'Video completion');videoPane.append(node('strong','Video progress'),bindVideoProgress(node('small'),vids,undefined,meter),meter);summary.append(videoPane)}else summary.append(summaryBox(focused?heading.textContent:'Overall completion',s,aggregateProgress(scoped,marks,routine),snapshot));
  if(dashboard){list.replaceChildren();if(chapter.value){dashboardCards(snapshot);message.textContent='Choose a study category for this chapter.'}else{const shown=chapterLandingCards(snapshot);message.textContent=countPhrase(shown,'chapter')+' shown · choose a chapter'}$('clear-progress').hidden=!chapter.value&&!query.value&&!filter.value;syncBack();return;}
  if(focusedType==='mock'&&!chapterInventory){list.replaceChildren(node('p','Chapter mock inventory is temporarily unavailable. Your saved progress is unchanged.','empty-state'));message.textContent='Inventory unavailable';return;}
  if(focused&&!chapter.value){list.replaceChildren();const shown=categoryChapterCards(snapshot);message.textContent=countPhrase(shown,'chapter')+' shown';$('clear-progress').hidden=!filter.value&&!query.value;syncBack();return;}
  if(!focused){const inv=node('section',undefined,'completion-stat progress-inventory');
  inv.setAttribute('aria-label','Chapter question inventory');
  const inventoryChapters=data.chapters.filter(c=>!chapter.value||c.id===chapter.value);
  // Count actual answerable keys once, including cross-listed practice/mocks/PYQs.
  const categories=[{key:'mcq',label:'Practice questions',kinds:['mcq','imported','embedded']},{key:'mock',label:'Mock questions',kinds:['mock']},{key:'pyq',label:'PYQs / reported practice',kinds:['pyq']}];
  const inventoryRecords=inventoryChapters.flatMap(c=>c.records),seenKeys=new Set();
  for(const category of categories){const before=seenKeys.size;for(const r of inventoryRecords)if(category.kinds.includes(r.category))for(const key of r.questionKeys||[])seenKeys.add(key);category.count=seenKeys.size-before}
  const total=seenKeys.size,unscoredSlots=inventoryRecords.reduce((sum,r)=>sum+Math.max(0,Number(r.slots||0)-Number(r.scoreable||0)),0);
  const heading=node('div',undefined,'inventory-heading');
  heading.append(node('span','Chapter questions'));
  const distribution=node('div',undefined,'inventory-donut');
  distribution.setAttribute('role','img');distribution.setAttribute('aria-label',total?total.toLocaleString('en-IN')+' unique answerable questions; '+categories.map(c=>c.label+': '+c.count.toLocaleString('en-IN')).join('; '):'No available questions');
  const colors={mcq:'violet',mock:'teal',pyq:'amber'};let offset=0;const stops=[];
  for(const {key,count} of categories){if(!count||!total)continue;const start=offset;offset+=count/total*100;stops.push('var(--edge-'+colors[key]+') '+start+'% '+Math.min(100,offset)+'%')}
  if(stops.length)distribution.style.backgroundImage='conic-gradient('+stops.join(',')+')';
  distribution.dataset.empty=String(!total);
  const center=node('div',undefined,'inventory-donut-center');center.append(node('strong',total.toLocaleString('en-IN')),node('small','questions'));distribution.append(center);
  const inventoryBody=node('div',undefined,'inventory-body'),tiles=node('div',undefined,'inventory-tiles');
  for(const {key,label,count} of categories){
   const tile=node('div',undefined,'inventory-tile');tile.dataset.kind=key;
   tile.append(node('span',count.toLocaleString('en-IN'),'inventory-tile-count'),node('span',label,'inventory-tile-label'));tiles.append(tile);
  }
  inventoryBody.append(distribution,tiles);inv.append(heading,inventoryBody);if(unscoredSlots)inv.append(node('small',countPhrase(unscoredSlots,'additional question slot')+' without a scoreable answer record.','muted inventory-unscored'));const globalCount=data.missionGoal?.distinctParserKeys;if(!chapter.value&&Number.isInteger(globalCount))inv.append(node('small',globalCount.toLocaleString('en-IN')+' unique site-wide, including full mocks. Chapter completion tracks eligible chapter resources only.','muted'));summary.append(inv);const videos=inventoryChapters.flatMap(c=>data.videoCatalog?.[c.id]||[]),videoSummary=node('section',undefined,'completion-stat progress-video-summary');const videoHead=node('div',undefined,'video-library-head'),videoTitle=node('div',undefined,'video-library-title'),videoTotal=node('div',undefined,'video-library-total');videoTitle.append(youtubeIcon(),node('h3','YouTube video library'));videoTotal.append(node('strong',new Set(videos.map(v=>v.id)).size.toLocaleString('en-IN')),node('span','linked videos'));videoHead.append(videoTitle,videoTotal);const videoGrid=node('div',undefined,'video-library-grid');for(const type of Object.keys(videoSectionNames)){const tile=node('div',undefined,'video-library-tile');tile.dataset.kind=type;tile.append(node('strong',new Set(videos.filter(v=>v.kind===type).map(v=>v.id)).size.toLocaleString('en-IN')),node('span',videoSectionNames[type]));tile.append(bindVideoProgress(node('small',undefined,'muted'),videos,type));videoGrid.append(tile)}videoGrid.title='Videos may appear in more than one category';const videoMeter=completionMeter(0,'Video completion');const videoStatus=bindVideoProgress(node('small',undefined,'video-overall-status'),videos,undefined,videoMeter);videoStatus.setAttribute('aria-live','polite');videoSummary.append(videoHead,videoStatus,videoMeter,videoGrid,pendingVideoLink(chapter.value));summary.append(videoSummary);}

  const search=query.value.trim().toLowerCase(),selected=kind.value,show=filter.value;
  list.replaceChildren();let visible=0;const visibleVideoIds=new Set(),videoDone=loadVideoDone();
  for(const c of data.chapters.filter(c=>!chapter.value||c.id===chapter.value)){
   const all=records.filter(r=>r.chapter===c.id&&(!focused||focusedType==='videos'||studyFolderKind(r.kind)===focusedType)&&(focusedType!=='mock'||eligibleChapterMocks.has(r.path))),matches=all.filter(r=>{const x=completionState(r,marks,routine);return (!selected||r.kind===selected||selected==='mcq'&&studyFolderKind(r.kind)==='mcq'||selected==='other'&&studyFolderKind(r.kind)==='other')&&(!search||(r.title+' '+r.path+' '+c.name).toLowerCase().includes(search))&&(!show||(show==='pending'?!x.done:progressTagInfo(x)[1]===(show==='not-started'?'neutral':show)))});
   const chapterVideos=data.videoCatalog?.[c.id]||[],videoOnly=selected==='videos',shownVideos=videoOnly?filterStudyVideos(chapterVideos,videoDone,show,search,c.name):chapterVideos,videoMatch=(videoOnly||!show)&&shownVideos.some(v=>(!selected||videoOnly||v.kind===studyFolderKind(selected))&&(!search||(v.title+' '+v.topic+' '+v.source+' '+c.name).toLowerCase().includes(search)));
   if(videoOnly){if(!shownVideos.length&&(search||show))continue;for(const v of shownVideos)visibleVideoIds.add(v.id)}else{if(!matches.length&&!videoMatch)continue;visible+=matches.length}
   const card=node('details',undefined,'completion-chapter');card.dataset.chapter=c.id;
   const head=node('summary'),label=node('div'),done=node('small'),percent=node('strong',undefined,'chapter-completion-percent'),meter=completionMeter(0,c.name+' completion');label.append(node('strong',c.name),done);const chapterPriority=chapterPriorityTag(c.id);if(chapterPriority)label.append(chapterPriority);head.append(label,percent);card.append(head,meter);liveProgressRefresh(({marks,routine})=>{const cs=progressLearningSummary(all,marks,routine),ca=aggregateProgress(all,marks,routine);done.textContent=cs.checked?countPhrase(cs.checked,'question')+' checked':'';done.hidden=!done.textContent;percent.textContent=ca.percent+'%';meter.value=ca.percent},card,snapshot);
   const actions=node('div',undefined,'completion-chapter-actions'),reset=node('button',focused?'Reset this chapter category':'Reset chapter','completion-reset');reset.type='button';reset.setAttribute('aria-label',focused?'Reset selected category in '+c.name:'Reset chapter progress');reset.onclick=()=>{if(!resetCompletionScope(all,focused?heading.textContent.toLowerCase()+' in '+c.name:c.name))return};const shortcuts=node('div',undefined,'progress-chapter-shortcuts');for(const folder of primaryStudyFolders){const section=availableSections(catalog,c.id).find(([,path])=>path===folder);if(!section)continue;shortcuts.append(chapterStudyLink(c.id,c.name,section[0],folder))}if(shortcuts.children.length)actions.append(shortcuts);if(focusedType!=='videos')actions.append(reset);card.append(actions);
   const categories=node('div',undefined,'completion-categories');card.append(categories);
   function populate(snapshot=readProgressSnapshot()){
    if(categories.children.length)return;
    const {marks,routine}=snapshot;
    for(const type of ['theory','mcq','mock','pyq','other']){
     const rows=matches.filter(r=>studyFolderKind(r.kind)===type),allType=all.filter(r=>studyFolderKind(r.kind)===type);
     const hasVideo=Object.hasOwn(videoSectionNames,type)&&(videoOnly?(!show&&!search||shownVideos.some(v=>v.kind===type)):!show&&(!selected||studyFolderKind(selected)===type)&&(!search||chapterVideos.some(v=>v.kind===type&&(v.title+' '+v.topic+' '+v.source+' '+c.name).toLowerCase().includes(search))||rows.length>0));
     if(!rows.length&&!hasVideo&&(selected||search||show||!['theory','mcq','mock','pyq'].includes(type)))continue;
     if(videoOnly&&!hasVideo)continue;
     const group=node('details',undefined,'completion-category');group.dataset.kind=type;group.dataset.group=c.id+':'+type;
     const counts=completionSummary(allType,marks,routine),groupHead=node('summary'),copy=node('div',undefined,'completion-category-copy');
     const name=studyFolderLabel(type);
     const ga=aggregateProgress(allType,marks,routine),videoCount=uniqueVideoCount(chapterVideos,type),written=type==='theory'?allType.length:c.records.filter(r=>studyFolderKind(r.category)===type).reduce((n,r)=>n+Number(r.slots||0),0);
     const title=node('div',undefined,'section-count-title');title.append(node('strong',type==='pyq'?'PYQ practice':name));
     const inventory=node('small',undefined,'progress-inventory-label section-count-inventory');inventory.title=sectionResourceText(type,written,videoCount);
     if(type==='mock'){const mocks=c.records.filter(r=>r.category==='mock'),full=mockSummary(data,mocks.filter(r=>r.path.includes('/Mock-Tests/'))),mini=mockSummary(data,mocks.filter(r=>!r.path.includes('/Mock-Tests/')));inventory.append(node('span',mockCountText(full),'section-written-count'));if(mini.tests)inventory.append(node('span',countPhrase(mini.tests,'mini mock')+' · '+countPhrase(mini.questions,'question'),'section-written-count'));if(full.otherQuestions+mini.otherQuestions)inventory.append(node('span',countPhrase(full.otherQuestions+mini.otherQuestions,'other mock question'),'section-written-count'))}else if(written||!videoCount)inventory.append(node('span',type==='theory'?theoryCountText(written):countPhrase(written,'available question'),'section-written-count'));
     if(videoCount){const videoLabel=node('span',undefined,'section-video-count');videoLabel.title=videoCountText(videoCount,type);videoLabel.setAttribute('aria-label',videoLabel.title);videoLabel.append(youtubeIcon(),node('span',countPhrase(videoCount,'video')));inventory.append(videoLabel)}
     copy.append(title,inventory);
     const status=node('div',undefined,'section-count-status');
     const groupDone=node('small');status.append(groupDone);
     if(videoCount){const videoStatus=node('small',undefined,'section-video-status');const refresh=()=>{const done=loadVideoDone(),ids=new Set(chapterVideos.filter(v=>v.kind===type&&validVideoId(v.id)).map(v=>v.id));const complete=[...ids].filter(id=>done.has(id)).length;videoStatus.hidden=complete===0;videoStatus.textContent=complete+' / '+ids.size+' videos done'};refresh();videoStatus.dataset.videoSection=type;videoStatus.dataset.videoChapter=c.id;status.append(videoStatus);}
     copy.append(status);
     const groupPercent=node('span',undefined,'completion-category-percent');groupHead.append(copy,groupPercent);group.append(groupHead);liveProgressRefresh(({marks,routine})=>{const counts=progressLearningSummary(allType,marks,routine),ga=aggregateProgress(allType,marks,routine);groupDone.textContent=videoOnly?'':type==='mock'?[progressMockText(counts),progressCheckedText(counts)].filter(Boolean).join(' · '):['mcq','pyq'].includes(type)?progressCheckedText(counts):'';groupDone.hidden=!groupDone.textContent;groupPercent.textContent=allType.length?ga.percent+'%':'—'},group,snapshot);
     const body=node('div',undefined,'completion-resources');group.append(body);
     function populateRows(snapshot=readProgressSnapshot()){if(body.children.length)return;if(hasVideo)body.append(youtubeVideoFolder(c,type,shownVideos,[...allType,...all.filter(r=>r.kind==='theory')].filter(r=>!search||(r.title+' '+r.path+' '+c.name).toLowerCase().includes(search)),search,openedVideos));if(videoOnly)return;if(rows.length&&hasVideo)body.append(node('div',type==='mcq'?'Practice questions':type==='pyq'?'Previous-year question banks':'Study topics','video-resource-divider'));if(!rows.length){if(!hasVideo)body.append(node('p','No published resources in this section yet.','muted completion-empty'));return}for(const r of rows){
    const x=snapshotState(r,snapshot),tile=node('article',undefined,'completion-resource'),a=node('a',undefined,'completion-resource-link');a.href=route(r.path);tile.dataset.resourceKind=studyFolderKind(r.kind);
    const meta=node('div',undefined,'completion-resource-meta');if(r.kind!==type||type!=='theory')meta.append(['imported','embedded'].includes(r.kind)?studyTag('MCQ practice','mcq'):resourceTypeTag(r.path));const priority=resourcePriorityTag(r.path);if(priority)meta.append(priority);const [state,kind]=progressTagInfo(x);const tag=studyTag(state,kind);tag.dataset.role='status';meta.append(tag);a.append(meta);const titleRow=node('div',undefined,'completion-resource-title');titleRow.append(node('strong',r.title));if(r.slots)titleRow.append(node('small',countPhrase(r.slots,'available question'),'progress-inventory-label'));a.append(titleRow);tile.append(a);
    let checkedLabel,coveredLabel,changedLabel,theoryLabel,meter;if(r.slots){const line=node('div',undefined,'completion-question-label');checkedLabel=node('span');coveredLabel=node('strong');line.append(checkedLabel,coveredLabel);meter=completionMeter(0,r.title+' question coverage');changedLabel=node('small','Updated questions — review again','muted');tile.append(line,meter,changedLabel);if(r.scoreable<r.slots)tile.append(node('small',r.scoreable+' questions can be answered here; read the others in the original notes','muted'))}
    if(r.kind==='theory'&&!r.slots){theoryLabel=node('p',undefined,'theory-topic-status');meter=completionMeter(0,r.title+' progress');tile.append(theoryLabel,meter)}const control=completionControl(r,snapshot);tile.append(control);liveProgressRefresh(snapshot=>{const x=snapshotState(r,snapshot),[state,kind]=progressTagInfo(x),percent=resourceProgressPercent(x);tag.textContent=state;tag.dataset.kind=kind;if(checkedLabel){checkedLabel.textContent=x.checked+' / '+r.slots+' checked'+(x.automatic?' · Auto-completed':'');coveredLabel.textContent=percent+'% covered';changedLabel.hidden=!x.changed}if(theoryLabel)theoryLabel.textContent=x.done?'1 / 1 topic done':'0 / 1 topic done';if(meter)meter.value=percent;tile.classList.toggle('is-completed',x.done);control.refreshCompletion(snapshot)},tile,snapshot);body.append(tile)
     }}
     group.open=focused||openedGroups.has(group.dataset.group);
     if(group.open)populateRows(snapshot);
     group.ontoggle=()=>{if(group.open)populateRows()};
     categories.append(group);
    }
   }
   card.open=focused||opened.has(c.id);if(card.open)populate(snapshot);card.ontoggle=()=>{if(card.open){opened.add(c.id);populate()}else opened.delete(c.id)};list.append(card);
  }
  if(!list.children.length)list.append(node('p',selected==='videos'?'No matching videos.':'No matching study resources.','empty-state'));
  message.textContent=selected==='videos'?visibleVideoIds.size+' linked videos':countPhrase(list.querySelectorAll('.completion-chapter').length,'chapter')+' shown';$('clear-progress').hidden=!chapter.value&&!selected&&!show&&!search;if(focusPath)[...list.querySelectorAll('input[data-progress-path]')].find(x=>x.dataset.progressPath===focusPath)?.focus({preventScroll:true});if(focusVideo){const next=[...list.querySelectorAll('button[data-video-done]')].find(x=>x.dataset.videoDone===focusVideo&&x.getClientRects().length);(next||message).focus({preventScroll:true})}
 }
 function syncProgressUrl(){
  if(nativeFocus||dashboard){history.replaceState(history.state,'',new URL(focusHref(nativeFocus?.kind||''),document.baseURI).href);syncBack();return;}
  const u=new URL(location.href);if(chapter.value)u.searchParams.set('chapter',chapter.value);else u.searchParams.delete('chapter');
  if(kind.value==='videos'){u.searchParams.set('kind','videos');u.searchParams.set('videoStatus',normalizeVideoStatus(filter.value)||'all')}
  else{if(u.searchParams.get('kind')==='videos')u.searchParams.delete('kind');u.searchParams.delete('videoStatus')}
  history.replaceState(history.state,'',u.href)
 }
 chapter.onchange=()=>{syncProgressUrl();draw(true)};
 kind.onchange=()=>{if(nativeFocus||dashboard){location.assign(new URL(focusHref(kind.value==='revision'?'other':kind.value),document.baseURI).href);return}syncVideoFilter();syncProgressUrl();draw(true)};query.oninput=()=>{if(nativeFocus||dashboard)syncProgressUrl();draw(true)};filter.onchange=()=>{syncProgressUrl();draw(true)};$('clear-progress').onclick=()=>{chapter.value='';kind.value=focused?focusedType:'';syncVideoFilter();writtenFilter='';videoFilter='';filter.value='';query.value='';chapter.onchange();query.focus()};
 const resetAll=$('reset-progress'),resetScope=$('reset-progress-scope');function syncResetScope(){resetAll.textContent=focused?'Reset '+heading.textContent.toLowerCase():chapter.value?'Reset chapter progress':'Reset all progress';resetScope.textContent=(chapter.value?'Selected: '+chapter.options[chapter.selectedIndex].textContent:'All chapters selected.')+(focused?' · '+heading.textContent:'');resetAll.closest('details').hidden=focusedType==='videos'}syncResetScope();chapter.addEventListener('change',syncResetScope);resetAll.onclick=()=>{if(focusedType==='videos')return;resetCompletionScope(scope(focusedType),(focused?heading.textContent.toLowerCase()+' for ':'')+(chapter.value?'this chapter':'all tracked chapters'))};
 message.tabIndex=-1;document.addEventListener('video-progress-change',()=>{if(load===progressPageLoad&&page.isConnected&&!page.hidden&&kind.value==='videos'&&filter.value)draw()});document.addEventListener('study-progress-change',()=>{if(load===progressPageLoad&&page.isConnected&&!page.hidden&&kind.value!=='videos'&&filter.value)draw()});draw(true);
 controls.forEach(control=>control.disabled=false);
 }finally{if(load===progressPageLoad)list.setAttribute('aria-busy','false')}
}
if(typeof module!=='undefined')module.exports={createStudyProgressChapterCard,invalidateTheoryScopeEntries,invalidateProgressScopeEntries,scopedProgressRecordsFor,progressCategoryScope,refreshProgressEntries,normalizeVideoStatus,pendingVideoHref,filterStudyVideos,videoCompletionMetrics,resourceInScope,scopedInventoryRecords,uniqueVideoCount,scopedVideoCounts,videoCountText,sectionResourceText,parseVideoRecent,parseVideoDone,validVideoId,videoProvider,verifiedVideoProvider,videoProviderBadge,videoCreatorLabel,videoDuration,noteVideoId,noteVideoTarget,videoRank,compareStudyVideos,recommendedStudyVideos,chapterStudyPriority,priorityNames,completionRecords,completionState,completionSummary,clearScope,countSlots,mockSummary,mockCountText,inventoryLabelParts,progressTagInfo,resourceProgressPercent,aggregateProgress,theoryRecords,theoryCountText};
