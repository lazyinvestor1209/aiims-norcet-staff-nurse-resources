/* SSC JSON catalog, validator and family-scoped attempt engine. Not an activation flag. */
(function(g){
'use strict';
const need=(v,m)=>{if(!v)throw Error(m)};
const safeId=s=>typeof s==='string'&&/^[a-z0-9][a-z0-9-]{0,95}$/.test(s);
const qid=s=>typeof s==='string'&&/^ssc:[a-z0-9][a-z0-9-]{0,95}$/.test(s);
const nonempty=s=>typeof s==='string'&&s.trim().length>0;
const norm=s=>s.normalize('NFKC').trim().replace(/\s+/g,' ').toLowerCase();
const list=(xs,m)=>{need(Array.isArray(xs),m);return xs};
const profile=(id,notice,subjects,counts,mins,mark,penalty,qualifying=[])=>Object.freeze({id,notice,subjects:Object.freeze(subjects),counts:Object.freeze(counts),mins:Object.freeze(mins),mark,penalty,qualifying:Object.freeze(qualifying),questions:counts.reduce((a,b)=>a+b,0),minutes:mins.reduce((a,b)=>a+b,0)});
const CGL='https://ssc.gov.in/api/attachment/uploads/masterData/NoticeBoards/Notice_of_adv_cgl_2026.pdf';
const CHSL='https://sscmpr.gov.in/newlook/downloads/noticeboard/Notice_of_adv_chsl_2026_07092026.pdf';
const MTS='https://ssc.gov.in/api/attachment/uploads/masterData/NoticeBoards/Notice_of_adv_mts_2025.pdf';
const groupedProfile=(id,notice,subjects,counts,mark,subjectPenalties,qualifying,timedWindows)=>Object.freeze({id,notice,subjects:Object.freeze(subjects),counts:Object.freeze(counts),mins:Object.freeze([]),mark,penalty:null,qualifying:Object.freeze(qualifying),questions:counts.reduce((a,b)=>a+b,0),minutes:timedWindows.reduce((a,b)=>a+b.minutes,0),subjectPenalties:Object.freeze(subjectPenalties),timedWindows:Object.freeze(timedWindows.map(w=>Object.freeze({...w,subjects:Object.freeze(w.subjects)})))});
const profiles=Object.freeze([
profile('cgl-2026-tier1',CGL+'#page=25',['reasoning','general-awareness','quant','english'],[25,25,25,25],[15,15,15,15],2,.5),
profile('chsl-2026-tier1',CHSL+'#page=16',['english','reasoning','quant','general-awareness'],[25,25,25,25],[15,15,15,15],2,.5),
profile('cgl-2026-tier2-paper1-session1',CGL+'#page=26',['quant','reasoning','english','general-awareness','computer'],[30,30,45,25,20],[30,30,40,20,15],3,1,['computer']),
profile('chsl-2026-tier2-session1',CHSL+'#page=17',['quant','reasoning','english','general-awareness','computer'],[30,30,40,20,15],[30,30,40,20,15],3,1,['computer']),
groupedProfile('mts-2025-cbe',MTS+'#page=19',['quant','reasoning','general-awareness','english'],[20,20,25,25],3,[0,0,1,1],['quant','reasoning'],[{id:'session-i',label:'Session I',subjects:['quant','reasoning'],minutes:45},{id:'session-ii',label:'Session II',subjects:['general-awareness','english'],minutes:45}]),
profile('cpo-2026-paper1','https://ssc.gov.in/api/attachment/uploads/masterData/NoticeBoards/Notice_of_adv_CAPF_2026.pdf#page=16',['reasoning','general-awareness','quant','english'],[25,25,25,25],[15,15,15,15],1,.25)
]);
const byId=(items,id)=>items.find(x=>x.id===id);
// Exact notice/profile permission; English Language remains English in every mode.
const hindiProfiles=new Set(['cgl-2026-tier1','cgl-2026-tier2-paper1-session1','chsl-2026-tier1','chsl-2026-tier2-session1','mts-2025-cbe','cpo-2026-paper1']);
const presentationLanguages=Object.freeze(['en','hi','bilingual_en_hi']);
const hindiSubject=(profileId,subject)=>hindiProfiles.has(profileId)&&['reasoning','general-awareness','quant','computer'].includes(subject)&&byId(profiles,profileId)?.subjects.includes(subject);
const languagePreferenceKey='sarkaripe-exam:ssc:preferred-language:v1';
function preferredLanguage(storage){try{const v=storage.getItem(languagePreferenceKey);return presentationLanguages.includes(v)?v:''}catch{return ''}}
function rememberLanguage(storage,language){need(presentationLanguages.includes(language),'Unsupported SSC language');try{storage.setItem(languagePreferenceKey,language)}catch{/* preference is optional; the attempt has its immutable own language */}}
function localizationSignature(q){let h=2166136261;for(const ch of JSON.stringify([q.id,q.text,q.options,q.answer,q.rationale,q.optionRationales]))h=Math.imul(h^ch.charCodeAt(0),16777619);return (h>>>0).toString(16)}
function reviewedHindi(q){
 const h=q?.localization?.hi;
 return Boolean(h&&Object.keys(q.localization).length===1&&Object.keys(h).sort().join('|')==='answer|optionRationales|options|rationale|reviewed|sourceSignature|text'&&h.reviewed===true&&h.sourceSignature===localizationSignature(q)&&h.answer===q.answer&&nonempty(h.text)&&Array.isArray(h.options)&&h.options.length===4&&h.options.every(nonempty)&&new Set(h.options.map(norm)).size===4&&Array.isArray(h.optionRationales)&&h.optionRationales.length===4&&h.optionRationales.every(nonempty)&&h.rationale===h.optionRationales.map((r,i)=>'ABCD'[i]+'. '+(i===q.answer?'सही।':'गलत।')+' '+r).join('\n\n'));
}
function mockLanguages(data,mockId){
 const m=byId(data?.mocks||[],mockId),p=m&&byId(profiles,m.profileId);
 if(!p||!hindiProfiles.has(p.id)||!Array.isArray(m.questionIds)||m.questionIds.length!==p.questions)return ['en'];
 const rows=new Map((data.questions||[]).map(q=>[q.id,q]));let offset=0,eligible=0;
 for(let i=0;i<p.subjects.length;i++){const subject=p.subjects[i];for(const id of m.questionIds.slice(offset,offset+p.counts[i])){const q=rows.get(id);if(!q||byId(data.chapters||[],q.chapterId)?.subject!==subject)return ['en'];if(hindiSubject(p.id,subject)){eligible++;if(!reviewedHindi(q))return ['en']}else if(subject!=='english'||q.localization!==undefined)return ['en']}offset+=p.counts[i]}
 return eligible?[...presentationLanguages]:['en'];
}
function questionLocale(q,language='en'){
 if(!reviewedHindi(q)||language==='en')return q;
 const h=q.localization.hi;
 if(language==='hi')return {...q,text:h.text,options:h.options,rationale:h.rationale,optionRationales:h.optionRationales};
 if(language==='bilingual_en_hi'){const merge=(a,b)=>a===b?a:a+'\n'+b;return {...q,text:merge(q.text,h.text),options:q.options.map((v,i)=>merge(v,h.options[i])),rationale:q.rationale+'\n\n'+h.rationale,optionRationales:q.optionRationales.map((v,i)=>merge(v,h.optionRationales[i]))}}
 return q;
}
const windows=p=>p.timedWindows||p.subjects.map((id,i)=>({id,label:id,subjects:[id],minutes:p.mins[i]}));
const subjectPenalty=(p,i)=>p.subjectPenalties?p.subjectPenalties[i]:p.penalty;
const windowCount=(p,w)=>w.subjects.reduce((n,id)=>n+p.counts[p.subjects.indexOf(id)],0);
const windowPenalty=(p,w)=>{const values=w.subjects.map(id=>subjectPenalty(p,p.subjects.indexOf(id)));return values.every(v=>v===values[0])?values[0]:null};
const penaltySummary=(p,zero='no penalty',suffix=' wrong')=>windows(p).map(w=>{const value=windowPenalty(p,w);return w.label+': '+(value===null?w.subjects.map(id=>id+' '+subjectPenalty(p,p.subjects.indexOf(id))).join(', '):value===0?zero:'−'+value+suffix)}).join(' · ');
const exactObject=(a,b)=>a&&b&&Object.keys(a).length===Object.keys(b).length&&Object.keys(b).every(k=>JSON.stringify(a[k])===JSON.stringify(b[k]));
function validGrouped(p){
 const official=byId(profiles,p.id);
 // Grouped snapshots are supported only for an exactly registered immutable profile.
 return Boolean(official?.timedWindows&&exactObject(p,official));
}
function manifestPattern(m,p){
 if(!p||m.questions!==p.questions||m.minutes!==p.minutes||m.correctMarks!==p.mark||m.penalty!==p.penalty)return false;
 if(p.timedWindows)return JSON.stringify(m.timedWindows)===JSON.stringify(p.timedWindows)&&JSON.stringify(m.subjectPenalties)===JSON.stringify(p.subjectPenalties);
 return m.timedWindows===undefined&&m.subjectPenalties===undefined;
}
const purpose=q=>q.purpose===undefined?'practice':q.purpose;
function practiceQuestions(data){return (data?.questions||[]).filter(q=>purpose(q)==='practice')}
function practiceIds(data){return data?.schema===2?(data.chapters||[]).flatMap(c=>c.practiceIds||[]):practiceQuestions(data).map(q=>q.id)}
function catalogCounts(data){if(data?.schema===2)return {total:data.questionCount,practice:data.practiceQuestionCount,mock:data.mockQuestionCount,chapters:data.chapters.length,practiceChapters:data.chapters.filter(c=>c.practiceCount>0).length,mocks:data.mocks.length};const practice=practiceQuestions(data),mock=(data?.questions||[]).filter(q=>purpose(q)==='mock');return {total:practice.length+mock.length,practice:practice.length,mock:mock.length,chapters:(data?.chapters||[]).length,practiceChapters:new Set(practice.map(q=>q.chapterId)).size,mocks:(data?.mocks||[]).length}}
function validate(data){
 need(data&&data.schema===1&&data.exam==='ssc','Invalid SSC schema');
 const chapters=list(data.chapters,'Missing chapters'),questions=list(data.questions,'Missing question bank'),mocks=list(data.mocks,'Missing mocks');
 const chapterIds=new Set,topicIds=new Set,questionIds=new Set,stems=new Set,mockIds=new Set,objectives=new Map,claimed=new Set;
 for(const ch of chapters){need(safeId(ch.id)&&nonempty(ch.name)&&safeId(ch.subject)&&!chapterIds.has(ch.id),'Invalid or duplicate chapter');chapterIds.add(ch.id);
 for(const t of list(ch.topics,'Missing topics')){need(safeId(t.id)&&nonempty(t.name)&&!topicIds.has(ch.id+':'+t.id),'Invalid topic');topicIds.add(ch.id+':'+t.id)}}
 for(const q of questions){need(qid(q.id)&&!questionIds.has(q.id)&&nonempty(q.text)&&!stems.has(norm(q.text)),'Invalid or duplicate question');
 const ch=byId(chapters,q.chapterId);need(ch&&topicIds.has(ch.id+':'+q.topicId),'Unknown topic');need(['easy','medium','difficult'].includes(q.difficulty),'Invalid difficulty');
 need(Array.isArray(q.options)&&q.options.length===4&&q.options.every(nonempty)&&new Set(q.options.map(norm)).size===4,'Four distinct options required');
 need(Number.isInteger(q.answer)&&q.answer>=0&&q.answer<4&&nonempty(q.rationale),'Answer/rationale required');
 need(q.reviewed===true&&q.source&&['original','official-reference','reported-adaptation'].includes(q.source.kind)&&nonempty(q.source.reference),'Unreviewed or missing provenance');
 need(Array.isArray(q.examProfiles)&&q.examProfiles.length>0&&q.examProfiles.every(x=>byId(profiles,x)?.subjects.includes(ch.subject)),'Invalid exam profile mapping');
 need(['practice','mock'].includes(purpose(q)),'Invalid question purpose');
 if(q.localization!==undefined)need(purpose(q)==='mock'&&q.examProfiles.some(id=>hindiSubject(id,ch.subject))&&reviewedHindi(q),'Invalid, stale or forbidden Hindi localization');
 if(purpose(q)==='mock'){
  need(safeId(q.mockId)&&q.source.kind==='original'&&nonempty(q.objective),'Mock-exclusive original and objective required');
  need(Array.isArray(q.optionRationales)&&q.optionRationales.length===4&&q.optionRationales.every(nonempty),'Four mock option rationales required');
  need(q.rationale===q.optionRationales.map((r,j)=>'ABCD'[j]+'. '+(j===q.answer?'Correct.':'Incorrect.')+' '+r).join('\n\n'),'Mock rationale alignment required');
 }else need(q.mockId===undefined,'Practice question cannot have a mock owner');
 if(nonempty(q.objective)){
  const objective=norm(q.objective),previous=objectives.get(objective);
  need(!previous||previous==='practice'&&purpose(q)==='practice','Duplicate mock learning objective');
  objectives.set(objective,purpose(q));
 }
 questionIds.add(q.id);stems.add(norm(q.text))}
 for(const m of mocks){need(safeId(m.id)&&!mockIds.has(m.id)&&nonempty(m.title)&&Number.isSafeInteger(m.version)&&m.version>=1,'Invalid mock identity');const p=byId(profiles,m.profileId);need(p,'Unknown profile');
 need(m.seriesId===p.id&&nonempty(m.seriesTitle)&&nonempty(m.stage)&&manifestPattern(m,p)&&m.seriesHref==='./exams.html?exam=ssc&mocks=1&series='+p.id,'Invalid local mock manifest route or pattern');
 need(Array.isArray(m.questionIds)&&m.questionIds.length===p.questions&&new Set(m.questionIds).size===p.questions,'Incorrect mock size');
 let offset=0;for(let i=0;i<p.subjects.length;i++){
  const histogram={easy:0,medium:0,difficult:0};
  for(const id of m.questionIds.slice(offset,offset+p.counts[i])){
   const q=byId(questions,id);need(q&&q.examProfiles.includes(p.id)&&byId(chapters,q.chapterId).subject===p.subjects[i],'Wrong fixed section question');
   need(purpose(q)==='mock'&&q.mockId===m.id&&!claimed.has(q.id),'Mock-exclusive membership or reused question');claimed.add(q.id);histogram[q.difficulty]++;
  }
  const easy=Math.round(p.counts[i]*.4),medium=Math.round(p.counts[i]*.4);need(histogram.easy===easy&&histogram.medium===medium&&histogram.difficult===p.counts[i]-easy-medium,'Section editorial difficulty mix must be 40/40/20');offset+=p.counts[i];
 }
 const histogram={easy:0,medium:0,difficult:0};for(const id of m.questionIds)histogram[byId(questions,id).difficulty]++;
 need(histogram.easy===Math.round(p.questions*.4)&&histogram.medium===Math.round(p.questions*.4)&&histogram.difficult===p.questions-histogram.easy-histogram.medium,'Editorial difficulty mix must be 40/40/20');
 const languages=mockLanguages(data,m.id),localized=m.questionIds.some(id=>byId(questions,id).localization!==undefined);
 need(!localized||languages.length===3,'Incomplete SSC Hindi mock');
 if(m.languages!==undefined)need(JSON.stringify(m.languages)===JSON.stringify(languages),'SSC manifest language mismatch');
 if(localized)need(JSON.stringify(m.languages)===JSON.stringify(presentationLanguages),'Localized SSC mock must declare complete languages');
 mockIds.add(m.id)}
 for(const q of questions)if(purpose(q)==='mock')need(claimed.has(q.id)&&mockIds.has(q.mockId),'Orphan mock question');
 const counts=catalogCounts(data);need(data.questionCount===questions.length,'Question count does not match reviewed bank');
 if(mocks.length||data.practiceQuestionCount!==undefined||data.mockQuestionCount!==undefined)need(data.practiceQuestionCount===counts.practice&&data.mockQuestionCount===counts.mock,'Practice/mock count mismatch');
 return data;
}
function sectionAt(p,elapsed){let cumulative=0;const ws=windows(p);for(let i=0;i<ws.length;i++){cumulative+=ws[i].minutes*60000;if(elapsed<cumulative)return i}return ws.length}
const copy=x=>JSON.parse(JSON.stringify(x));
function attemptProfile(a){
 const p=a.profileSnapshot||byId(profiles,a.profileId);
 need(p&&p.id===a.profileId&&Array.isArray(p.subjects)&&Array.isArray(p.counts)&&Array.isArray(p.mins)&&Array.isArray(p.qualifying)&&p.subjects.length===p.counts.length&&p.counts.every(x=>Number.isSafeInteger(x)&&x>0)&&p.counts.reduce((n,x)=>n+x,0)===a.questionOrder.length&&p.questions===a.questionOrder.length&&Number.isFinite(p.mark),'Invalid attempt profile snapshot');
 if(p.timedWindows!==undefined||p.subjectPenalties!==undefined||byId(profiles,p.id)?.timedWindows)need(a.profileSnapshot&&validGrouped(p),'Invalid grouped attempt profile snapshot');
 else need(p.counts.length===p.mins.length&&p.mins.every(x=>Number.isFinite(x)&&x>0)&&p.mins.reduce((n,x)=>n+x,0)===p.minutes&&Number.isFinite(p.penalty),'Invalid attempt profile snapshot');
 return p;
}
function makeAttempt(data,mockId,now=Date.now(),mode='strict',language){validate(data);const m=byId(data.mocks,mockId);need(m,'Unknown mock');const p=byId(profiles,m.profileId);
 need(Number.isFinite(now)&&['strict','flexible'].includes(mode),'Invalid attempt mode or time');
 const languages=mockLanguages(data,mockId),localized=languages.length===3,selected=language===undefined&&!localized?'en':language;
 need(languages.includes(selected),'Select an available test language before starting');
 const snapshot=m.questionIds.map(id=>{const q=byId(data.questions,id);return {id:q.id,text:q.text,options:[...q.options],answer:q.answer,rationale:q.rationale,source:copy(q.source),chapterId:q.chapterId,topicId:q.topicId,difficulty:q.difficulty,...(localized&&q.localization?{optionRationales:copy(q.optionRationales),localization:copy(q.localization)}:{})}});
 // The timestamp is preserved for legacy recognition; a suffix prevents same-millisecond starts colliding.
 const suffix=typeof g.crypto?.randomUUID==='function'?g.crypto.randomUUID():Math.random().toString(36).slice(2);
 return {schema:1,family:'ssc',id:m.id+'-'+m.version+'-'+now+'-'+suffix,profileId:p.id,mockId:m.id,mockTitle:m.title,title:m.title,mockVersion:m.version,mode,...(localized?{displayLanguage:selected}:{}),profileSnapshot:copy(p),startedAt:now,revision:0,updatedAt:now,elapsedMs:0,activeSince:now,activeBaseMs:0,pausedAt:null,lastIndex:0,questionOrder:snapshot,answers:{},marked:[],answerDays:{},lastAnswerDay:{},completedAt:null,result:null};
}
function attemptWindow(a,now=Date.now()){
 const p=attemptProfile(a);need(Number.isFinite(now),'Invalid time');const limit=p.minutes*60000,mode=a.mode||'strict',paused=mode==='flexible'&&a.pausedAt!=null;
 // A reload/clock adjustment must not refund any already observed elapsed time.
 const prior=Number.isFinite(a.elapsedMs)?Math.max(0,a.elapsedMs):0;
 let elapsed=prior;
 if(a.completedAt!=null){if(!Number.isFinite(a.elapsedMs))elapsed=Math.max(0,a.completedAt-a.startedAt)}
 else if(mode==='strict'){elapsed=Math.max(prior,now-a.startedAt)}
 else if(!paused){const active=Number.isFinite(a.activeSince)?a.activeSince:a.startedAt,base=Number.isFinite(a.activeBaseMs)?a.activeBaseMs:0;elapsed=Math.max(prior,base+Math.max(0,now-active))}
 a.elapsedMs=Math.min(limit,Math.max(0,elapsed));
 const remainingMs=Math.max(0,limit-a.elapsedMs),expired=remainingMs===0,section=mode==='strict'?sectionAt(p,a.elapsedMs):-1;
 const ws=windows(p),first=mode==='strict'?ws.slice(0,section).reduce((n,w)=>n+windowCount(p,w),0):0,last=mode==='strict'?first+(ws[section]?windowCount(p,ws[section]):0):a.questionOrder.length;
 const sectionRemainingMs=mode==='strict'?Math.max(0,ws.slice(0,section+1).reduce((n,w)=>n+w.minutes,0)*60000-a.elapsedMs):remainingMs;
 return {section,first,last,remainingMs,expired,paused,elapsedMs:a.elapsedMs,sectionRemainingMs};
}
function canUse(a,index,now=Date.now()){if(a.completedAt!==null||!Number.isInteger(index)||index<0||index>=a.questionOrder.length)return false;
 const w=attemptWindow(a,now);return !w.expired&&!w.paused&&index>=w.first&&index<w.last;}
function choose(a,index,answer,now=Date.now()){need(canUse(a,index,now),'Section closed');need(answer===null||Number.isInteger(answer)&&answer>=0&&answer<4,'Invalid answer');const k=a.questionOrder[index].id;a.lastIndex=index;
 if(answer===null)delete a.answers[k];else{
  a.answers[k]=answer;const day=dayAt(new Date(now));a.answerDays||={};a.lastAnswerDay||={};const days=a.answerDays[k]||[];if(!days.includes(day))days.push(day);a.answerDays[k]=days;a.lastAnswerDay[k]=day;
 }return a}
function mark(a,index,marked,now=Date.now()){need(canUse(a,index,now),'Section closed');need(typeof marked==='boolean','Invalid review mark');const id=a.questionOrder[index].id;a.marked=(a.marked||[]).filter(x=>x!==id);if(marked)a.marked.push(id);return a;}
function pause(a,now=Date.now()){need(a.mode==='flexible'&&a.completedAt===null,'Pause is available only in flexible practice');const w=attemptWindow(a,now);need(!w.expired&&!w.paused,'Cannot pause this attempt');a.activeBaseMs=w.elapsedMs;a.activeSince=null;a.pausedAt=now;return a;}
function resume(a,now=Date.now()){need(a.mode==='flexible'&&a.completedAt===null&&a.pausedAt!=null,'Cannot resume this attempt');const w=attemptWindow(a,now);need(!w.expired,'Attempt expired');a.activeBaseMs=w.elapsedMs;a.activeSince=now;a.pausedAt=null;return a;}
function buildResult(a,p,elapsedMs){
 const sections=[];let offset=0;
 for(let i=0;i<p.counts.length;i++){let right=0,wrong=0,blank=0;for(const q of a.questionOrder.slice(offset,offset+p.counts[i])){const v=a.answers[q.id];if(v===undefined)blank++;else if(v===q.answer)right++;else wrong++}offset+=p.counts[i];sections.push({subject:p.subjects[i],qualifying:p.qualifying.includes(p.subjects[i]),right,wrong,blank,score:right*p.mark-wrong*subjectPenalty(p,i)})}
 return {sections,score:sections.filter(x=>p.timedWindows&&a.mode==='flexible'||!x.qualifying).reduce((n,x)=>n+x.score,0),qualifying:sections.filter(x=>x.qualifying),right:sections.reduce((n,x)=>n+x.right,0),wrong:sections.reduce((n,x)=>n+x.wrong,0),blank:sections.reduce((n,x)=>n+x.blank,0),elapsedMs};
}
function finish(a,now=Date.now()){
 if(a.completedAt!=null&&a.result)return copy(a.result);
 const p=attemptProfile(a),w=attemptWindow(a,now);
 if(a.completedAt===null)a.completedAt=Math.max(a.startedAt,now);
 a.result=buildResult(a,p,w.elapsedMs);return copy(a.result);
}
const storageKey='sarkaripe-exam:ssc:attempts:v1';
const object=x=>x!==null&&typeof x==='object'&&!Array.isArray(x);
const answerValue=x=>Number.isInteger(x)&&x>=0&&x<4;
const optionalTime=x=>x===undefined||x===null||Number.isFinite(x);
function sameResult(a,b){
 const fields=['score','right','wrong','blank','elapsedMs'],sectionFields=['subject','qualifying','right','wrong','blank','score'];
 const equalRows=(x,y)=>Array.isArray(x)&&x.length===y.length&&x.every((row,i)=>row&&sectionFields.every(k=>row[k]===y[i][k]));
 return object(a)&&fields.every(k=>a[k]===b[k])&&equalRows(a.sections,b.sections)&&equalRows(a.qualifying,b.qualifying);
}
// Local-only integrity checks guard accidental corruption; they do not make a browser-stored mock a secure competition.
function validAttempt(a){
 try{
  if(!a||a.family!=='ssc'||a.schema!==1||typeof a.id!=='string'||!/^[a-z0-9][a-z0-9-]{0,299}$/.test(a.id)||!safeId(a.mockId)||!safeId(a.profileId)||!Number.isSafeInteger(a.mockVersion)||a.mockVersion<1||!Number.isFinite(a.startedAt)||!Array.isArray(a.questionOrder)||!object(a.answers)||!Array.isArray(a.marked))return false;
  if(a.mode!==undefined&&!['strict','flexible'].includes(a.mode))return false;
  if(a.completedAt!==null&&(!Number.isFinite(a.completedAt)||a.completedAt<a.startedAt))return false;
  const p=attemptProfile(a),limit=p.minutes*60000,ids=new Set;
  if(!p.subjects.every(safeId)||new Set(p.subjects).size!==p.subjects.length||!p.qualifying.every(x=>p.subjects.includes(x))||p.mark<=0||(!p.timedWindows&&p.penalty<0)||typeof p.notice!=='string'||!/^https:\/\/(?:ssc\.gov\.in|sscmpr\.gov\.in)\//.test(p.notice))return false;
  const localized=a.displayLanguage!==undefined;
  if(localized&&(!presentationLanguages.includes(a.displayLanguage)||!hindiProfiles.has(a.profileId)||!exactObject(p,byId(profiles,a.profileId))))return false;
  let index=0;
  for(const q of a.questionOrder){
   if(!q||!qid(q.id)||ids.has(q.id)||!nonempty(q.text)||!Array.isArray(q.options)||q.options.length!==4||!q.options.every(nonempty)||new Set(q.options.map(norm)).size!==4||!answerValue(q.answer)||!nonempty(q.rationale))return false;
   if(q.chapterId!==undefined&&!safeId(q.chapterId)||q.topicId!==undefined&&!safeId(q.topicId))return false;
   if(q.source!==undefined&&(!object(q.source)||!['original','official-reference','reported-adaptation'].includes(q.source.kind)||!nonempty(q.source.reference)))return false;
   if(q.optionRationales!==undefined&&(!Array.isArray(q.optionRationales)||q.optionRationales.length!==4||!q.optionRationales.every(nonempty)))return false;
   const subject=p.subjects.find((_,i)=>index<p.counts.slice(0,i+1).reduce((x,y)=>x+y,0));index++;
   if(localized&&hindiSubject(a.profileId,subject)){if(!Array.isArray(q.optionRationales)||!reviewedHindi(q))return false}
   else if(q.localization!==undefined)return false;
   ids.add(q.id);
  }
  if(!Object.entries(a.answers).every(([id,answer])=>ids.has(id)&&answerValue(answer))||!a.marked.every(id=>ids.has(id))||new Set(a.marked).size!==a.marked.length)return false;
  if(a.elapsedMs!==undefined&&(!Number.isFinite(a.elapsedMs)||a.elapsedMs<0||a.elapsedMs>limit))return false;
  if(a.lastIndex!==undefined&&(!Number.isInteger(a.lastIndex)||a.lastIndex<0||a.lastIndex>=a.questionOrder.length))return false;
  if(!optionalTime(a.activeSince)||!optionalTime(a.pausedAt)||!optionalTime(a.updatedAt)||a.activeBaseMs!==undefined&&(!Number.isFinite(a.activeBaseMs)||a.activeBaseMs<0||a.activeBaseMs>limit))return false;
  if(a.revision!==undefined&&(!Number.isSafeInteger(a.revision)||a.revision<0))return false;
  if(a.mode==='flexible'&&(a.pausedAt==null?!Number.isFinite(a.activeSince):a.activeSince!==null))return false;
  if(a.answerDays!==undefined&&(!object(a.answerDays)||!Object.entries(a.answerDays).every(([id,days])=>ids.has(id)&&Array.isArray(days)&&days.length>0&&days.every(validDay)&&new Set(days).size===days.length)))return false;
  if(a.lastAnswerDay!==undefined&&(!object(a.lastAnswerDay)||!Object.entries(a.lastAnswerDay).every(([id,day])=>ids.has(id)&&validDay(day)&&a.answerDays?.[id]?.includes(day))))return false;
  if(a.result!=null){
   if(a.completedAt===null||!Number.isFinite(a.elapsedMs)||!sameResult(a.result,buildResult(a,p,a.elapsedMs)))return false;
  }
  return true;
 }catch{return false}
}
function rawAttempts(storage){const raw=storage.getItem(storageKey);if(raw===null||raw==='')return [];const x=JSON.parse(raw);need(Array.isArray(x),'Saved mock history is unavailable. Existing data was kept.');return x;}
function load(storage){try{return rawAttempts(storage).filter(validAttempt)}catch{return []}}
// Read-only status distinguishes an empty history from retained but unreadable records.
function historyStatus(storage){try{const rows=rawAttempts(storage),valid=rows.filter(validAttempt).length;return {valid,unreadable:rows.length-valid,parseError:false,blockedNewSaves:false}}catch{return {valid:0,unreadable:null,parseError:true,blockedNewSaves:true}}}
function save(storage,a){
 need(validAttempt(a),'Invalid or unavailable SSC attempt');
 let previous;try{previous=rawAttempts(storage)}catch{throw Error('Saved mock history is unavailable. Existing data was kept.')}
 const matches=previous.filter(x=>x?.id===a.id),prior=matches[0];
 need(matches.length<=1&&(!prior||validAttempt(prior)),'This saved attempt is unavailable. Existing data was kept.');
 if(prior){
  need((prior.revision??0)===(a.revision??0)&&(!Number.isFinite(prior.updatedAt)||Number.isFinite(a.updatedAt)&&a.updatedAt>=prior.updatedAt)&&(!Number.isFinite(prior.elapsedMs)||Number.isFinite(a.elapsedMs)&&a.elapsedMs>=prior.elapsedMs),'This attempt has changed in another tab. Reopen it before continuing.');
  const immutable=['profileId','mockId','mockVersion','startedAt','profileSnapshot','questionOrder','displayLanguage'];
  need(immutable.every(k=>JSON.stringify(a[k])===JSON.stringify(prior[k]))&&(a.mode||'strict')===(prior.mode||'strict'),'Saved mock snapshot cannot be changed.');
  need(Object.entries(prior.answerDays||{}).every(([id,days])=>days.every(day=>a.answerDays?.[id]?.includes(day))),'Saved study-day history cannot be removed.');
  if(prior.completedAt!=null){
   // Keep completed answers/snapshot immutable, while permitting a legacy result to be derived once from its saved inputs.
   const sameInputs=a.completedAt===prior.completedAt&&JSON.stringify(a.questionOrder)===JSON.stringify(prior.questionOrder)&&JSON.stringify(a.answers)===JSON.stringify(prior.answers);
   need(sameInputs&&(!prior.result||sameResult(a.result,prior.result)),'This attempt is already completed. Reopen its results.');
   if(prior.result)return a;
  }
 }
 const revision=(prior?.revision??a.revision??0)+1,updatedAt=Math.max(Date.now(),prior?.updatedAt??0,a.updatedAt??0);
 need(Number.isSafeInteger(revision),'Invalid saved revision');
 const row={...a,revision,updatedAt},entries=previous.filter(x=>x?.id!==a.id);entries.push(row);
 // Commit attempt, then update the redundant study-day marker. Invalid/foreign historical rows remain byte-content preserved in the JSON array.
 storage.setItem(storageKey,JSON.stringify(entries));a.revision=revision;a.updatedAt=updatedAt;
 const days=new Set(Object.values(a.answerDays||{}).flat().filter(validDay));
 for(const day of days)try{storage.setItem(dayKey+day,'1')}catch{/* Activity is reconstructed from the committed attempt even if this optional marker cannot be stored. */}
 return a;
}
const practiceKey='sarkaripe-exam:ssc:practice:v1';
const dayKey='sarkaripe-exam:ssc:study-day-v1:';
function dayAt(d=new Date()){return [d.getFullYear(),String(d.getMonth()+1).padStart(2,'0'),String(d.getDate()).padStart(2,'0')].join('-')}
const validDay=s=>{if(typeof s!=='string'||!/^\d{4}-\d{2}-\d{2}$/.test(s))return false;const d=new Date(s+'T00:00:00Z');return Number.isFinite(+d)&&d.toISOString().slice(0,10)===s};
function practiceRecords(storage){try{const rows=JSON.parse(storage.getItem(practiceKey)||'[]');return Array.isArray(rows)?rows.filter(r=>r&&qid(r.id)&&validDay(r.day)&&Number.isInteger(r.answer)&&r.answer>=0&&r.answer<4&&typeof r.correct==='boolean'):[]}catch{return []}}
function recordPractice(storage,q,answer,date=new Date()){need(qid(q.id)&&purpose(q)==='practice'&&q.reviewed===true&&Number.isInteger(answer)&&answer>=0&&answer<4,'Invalid reviewed practice answer');const day=dayAt(date),entries=practiceRecords(storage).filter(r=>!(r.id===q.id&&r.day===day));entries.push({id:q.id,day,answer,correct:answer===q.answer,chapterId:q.chapterId,topicId:q.topicId});storage.setItem(practiceKey,JSON.stringify(entries));storage.setItem(dayKey+day,'1');return entries.at(-1)}
function summary(records,date){
 const today=dayAt(date),monday=new Date(date);monday.setDate(monday.getDate()-(monday.getDay()+6)%7);const start=dayAt(monday),month=today.slice(0,7);
 const stats=rows=>{const correct=rows.filter(r=>r.correct===true).length,incorrect=rows.filter(r=>r.correct===false).length,solved=rows.length,graded=correct+incorrect;return {solved,correct,incorrect,graded,accuracy:graded?correct/graded:null,unanswered:0,unknown:solved-graded}};
 return {unique:new Set(records.map(r=>r.id)).size,daily:stats(records.filter(r=>r.day===today)),weekly:stats(records.filter(r=>r.day>=start&&r.day<=today)),monthly:stats(records.filter(r=>r.day.slice(0,7)===month&&r.day<=today))};
}
function practiceSummary(storage,data,date=new Date()){const ids=new Set(practiceIds(data));return summary(practiceRecords(storage).filter(r=>ids.has(r.id)),date)}
function recordMockActivity(storage,a,index,now=Date.now()){
 const id=a.questionOrder?.[index]?.id,day=a.lastAnswerDay?.[id];if(a.completedAt!=null||!qid(id)||!Number.isInteger(a.answers?.[id])||!validDay(day)||!a.answerDays?.[id]?.includes(day))return false;
 // The deduplicated marker is written only after the corresponding attempt save succeeds.
 return true;
}
function activitySummary(storage,data,date=new Date()){
 const ids=new Set(practiceIds(data)),byDay=new Map;
 const key=(id,day)=>id+'|'+day;
 for(const r of practiceRecords(storage))if(ids.has(r.id))byDay.set(key(r.id,r.day),r);
 for(const a of load(storage)){
  if(!Array.isArray(a.questionOrder)||!a.answerDays||typeof a.answerDays!=='object')continue;
  const completed=a.completedAt!=null;
  for(const q of a.questionOrder){
   if(!qid(q.id)||!Array.isArray(a.answerDays[q.id]))continue;
   for(const day of a.answerDays[q.id]){
    if(!validDay(day))continue;
    let correct=null,completedAt=null;
    // Only the final answered choice of a submitted attempt is graded; an earlier study day or cleared response remains studied but ungraded.
    const answer=a.answers?.[q.id];
    if(completed&&a.lastAnswerDay?.[q.id]===day&&Number.isInteger(answer)&&answer>=0&&answer<4&&Number.isInteger(q.answer)){correct=answer===q.answer;completedAt=a.completedAt}
    const k=key(q.id,day),prev=byDay.get(k);
    if(!prev||correct!==null&&(prev.correct===null||completedAt>=(prev.completedAt??0)))byDay.set(k,{id:q.id,day,correct,completedAt});
   }
  }
 }
 const rows=[...byDay.values()],days={};for(const r of rows)(days[r.day]??=[]).push(r.id);return {...summary(rows,date),days};
}
const api=Object.freeze({practiceKey,practiceRecords,recordPractice,practiceSummary,practiceQuestions,practiceIds,catalogCounts,activitySummary,recordMockActivity,profiles,validate,localizationSignature,reviewedHindi,hindiSubject,mockLanguages,questionLocale,presentationLanguages,preferredLanguage,rememberLanguage,languagePreferenceKey,manifestPattern,windows,windowCount,subjectPenalty,windowPenalty,penaltySummary,sectionAt,makeAttempt,attemptWindow,canUse,choose,mark,pause,resume,finish,load,historyStatus,save,storageKey});
if(typeof module!=='undefined'&&module.exports)module.exports=api;else g.SarkariPeSSCData=api;
})(typeof window==='undefined'?globalThis:window);
