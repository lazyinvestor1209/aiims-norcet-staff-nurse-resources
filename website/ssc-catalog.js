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
const profiles=Object.freeze([
profile('cgl-2026-tier1',CGL+'#page=25',['reasoning','general-awareness','quant','english'],[25,25,25,25],[15,15,15,15],2,.5),
profile('chsl-2026-tier1',CHSL+'#page=16',['english','reasoning','quant','general-awareness'],[25,25,25,25],[15,15,15,15],2,.5),
profile('cgl-2026-tier2-paper1-session1',CGL+'#page=26',['quant','reasoning','english','general-awareness','computer'],[30,30,45,25,20],[30,30,40,20,15],3,1,['computer']),
profile('chsl-2026-tier2-session1',CHSL+'#page=17',['quant','reasoning','english','general-awareness','computer'],[30,30,40,20,15],[30,30,40,20,15],3,1,['computer'])
]);
const byId=(items,id)=>items.find(x=>x.id===id);
function validate(data){
 need(data&&data.schema===1&&data.exam==='ssc','Invalid SSC schema');
 const chapters=list(data.chapters,'Missing chapters'),questions=list(data.questions,'Missing question bank'),mocks=list(data.mocks,'Missing mocks');
 const chapterIds=new Set,topicIds=new Set,questionIds=new Set,stems=new Set,mockIds=new Set;
 for(const ch of chapters){need(safeId(ch.id)&&nonempty(ch.name)&&safeId(ch.subject)&&!chapterIds.has(ch.id),'Invalid or duplicate chapter');chapterIds.add(ch.id);
 for(const t of list(ch.topics,'Missing topics')){need(safeId(t.id)&&nonempty(t.name)&&!topicIds.has(ch.id+':'+t.id),'Invalid topic');topicIds.add(ch.id+':'+t.id)}}
 for(const q of questions){need(qid(q.id)&&!questionIds.has(q.id)&&nonempty(q.text)&&!stems.has(norm(q.text)),'Invalid or duplicate question');
 const ch=byId(chapters,q.chapterId);need(ch&&topicIds.has(ch.id+':'+q.topicId),'Unknown topic');need(['easy','medium','difficult'].includes(q.difficulty),'Invalid difficulty');
 need(Array.isArray(q.options)&&q.options.length===4&&q.options.every(nonempty)&&new Set(q.options.map(norm)).size===4,'Four distinct options required');
 need(Number.isInteger(q.answer)&&q.answer>=0&&q.answer<4&&nonempty(q.rationale),'Answer/rationale required');
 need(q.reviewed===true&&q.source&&['original','official-reference','reported-adaptation'].includes(q.source.kind)&&nonempty(q.source.reference),'Unreviewed or missing provenance');
 need(Array.isArray(q.examProfiles)&&q.examProfiles.length>0&&q.examProfiles.every(x=>byId(profiles,x)?.subjects.includes(ch.subject)),'Invalid exam profile mapping');
 questionIds.add(q.id);stems.add(norm(q.text))}
 for(const m of mocks){need(safeId(m.id)&&!mockIds.has(m.id)&&nonempty(m.title)&&Number.isSafeInteger(m.version)&&m.version>=1,'Invalid mock identity');const p=byId(profiles,m.profileId);need(p,'Unknown profile');
 need(Array.isArray(m.questionIds)&&m.questionIds.length===p.questions&&new Set(m.questionIds).size===p.questions,'Incorrect mock size');
 let offset=0;for(let i=0;i<p.subjects.length;i++){for(const id of m.questionIds.slice(offset,offset+p.counts[i])){const q=byId(questions,id);need(q&&q.examProfiles.includes(p.id)&&byId(chapters,q.chapterId).subject===p.subjects[i],'Wrong fixed section question')}offset+=p.counts[i]}
 const histogram={easy:0,medium:0,difficult:0};for(const id of m.questionIds)histogram[byId(questions,id).difficulty]++;
 need(histogram.easy===Math.round(p.questions*.4)&&histogram.medium===Math.round(p.questions*.4)&&histogram.difficult===p.questions-histogram.easy-histogram.medium,'Editorial difficulty mix must be 40/40/20');
 mockIds.add(m.id)}
 need(data.questionCount===questions.length,'Question count does not match reviewed bank');
 return data;
}
function sectionAt(p,elapsed){let cumulative=0;for(let i=0;i<p.mins.length;i++){cumulative+=p.mins[i]*60000;if(elapsed<cumulative)return i}return p.mins.length}
function makeAttempt(data,mockId,now=Date.now()){validate(data);const m=byId(data.mocks,mockId);need(m,'Unknown mock');const p=byId(profiles,m.profileId);
 const snapshot=m.questionIds.map(id=>{const q=byId(data.questions,id);return {id:q.id,text:q.text,options:[...q.options],answer:q.answer,rationale:q.rationale}});
 return {schema:1,family:'ssc',id:m.id+'-'+m.version+'-'+now,profileId:p.id,mockId:m.id,mockVersion:m.version,startedAt:now,questionOrder:snapshot,answers:{},marked:[],completedAt:null};
}
function canUse(a,index,now){const p=byId(profiles,a.profileId);if(!p||a.completedAt!==null||!Number.isInteger(index)||index<0||index>=a.questionOrder.length)return false;
 const s=sectionAt(p,Math.max(0,now-a.startedAt)),start=p.counts.slice(0,s).reduce((n,x)=>n+x,0);return s<p.counts.length&&index>=start&&index<start+p.counts[s]}
function choose(a,index,answer,now=Date.now()){need(canUse(a,index,now),'Section closed');need(answer===null||Number.isInteger(answer)&&answer>=0&&answer<4,'Invalid answer');const k=a.questionOrder[index].id;if(answer===null)delete a.answers[k];else a.answers[k]=answer;return a}
function finish(a,now=Date.now()){if(a.completedAt===null)a.completedAt=now;const p=byId(profiles,a.profileId),sections=[];let offset=0;for(let i=0;i<p.counts.length;i++){let right=0,wrong=0,blank=0;for(const q of a.questionOrder.slice(offset,offset+p.counts[i])){const v=a.answers[q.id];if(v===undefined)blank++;else if(v===q.answer)right++;else wrong++}offset+=p.counts[i];sections.push({subject:p.subjects[i],qualifying:p.qualifying.includes(p.subjects[i]),right,wrong,blank,score:right*p.mark-wrong*p.penalty})}return {sections,score:sections.filter(x=>!x.qualifying).reduce((n,x)=>n+x.score,0),qualifying:sections.filter(x=>x.qualifying)}}
const storageKey='sarkaripe-exam:ssc:attempts:v1';
function load(storage){try{const x=JSON.parse(storage.getItem(storageKey)||'[]');return Array.isArray(x)?x.filter(a=>a&&a.family==='ssc'&&a.schema===1):[]}catch{return []}}
function save(storage,a){need(a.family==='ssc'&&a.schema===1,'Wrong family');const entries=load(storage).filter(x=>x.id!==a.id);entries.push(a);storage.setItem(storageKey,JSON.stringify(entries))}

const practiceKey='sarkaripe-exam:ssc:practice:v1';
const dayKey='sarkaripe-exam:ssc:study-day-v1:';
function dayAt(d=new Date()){return [d.getFullYear(),String(d.getMonth()+1).padStart(2,'0'),String(d.getDate()).padStart(2,'0')].join('-')}
function practiceRecords(storage){try{const rows=JSON.parse(storage.getItem(practiceKey)||'[]');return Array.isArray(rows)?rows.filter(r=>r&&qid(r.id)&&/^\d{4}-\d{2}-\d{2}$/.test(r.day)&&Number.isInteger(r.answer)&&r.answer>=0&&r.answer<4&&typeof r.correct==='boolean'):[]}catch{return []}}
function recordPractice(storage,q,answer,date=new Date()){need(qid(q.id)&&q.reviewed===true&&Number.isInteger(answer)&&answer>=0&&answer<4,'Invalid reviewed answer');const day=dayAt(date),entries=practiceRecords(storage).filter(r=>!(r.id===q.id&&r.day===day));entries.push({id:q.id,day,answer,correct:answer===q.answer,chapterId:q.chapterId,topicId:q.topicId});storage.setItem(practiceKey,JSON.stringify(entries));storage.setItem(dayKey+day,'1');return entries.at(-1)}
function practiceSummary(storage,data,date=new Date()){const ids=new Set(data.questions.map(q=>q.id)),records=practiceRecords(storage).filter(r=>ids.has(r.id));const today=dayAt(date);const monday=new Date(date);monday.setDate(monday.getDate()-(monday.getDay()+6)%7);const start=dayAt(monday),month=today.slice(0,7);const stats=rows=>{const correct=rows.filter(r=>r.correct).length,solved=rows.length;return {solved,correct,incorrect:solved-correct,graded:solved,accuracy:solved?correct/solved:null,unanswered:0,unknown:0}};return {unique:new Set(records.map(r=>r.id)).size,daily:stats(records.filter(r=>r.day===today)),weekly:stats(records.filter(r=>r.day>=start&&r.day<=today)),monthly:stats(records.filter(r=>r.day.slice(0,7)===month&&r.day<=today))}}
const api=Object.freeze({practiceKey,practiceRecords,recordPractice,practiceSummary,profiles,validate,sectionAt,makeAttempt,canUse,choose,finish,load,save,storageKey});
if(typeof module!=='undefined'&&module.exports)module.exports=api;else g.SarkariPeSSCData=api;
})(typeof window==='undefined'?globalThis:window);
