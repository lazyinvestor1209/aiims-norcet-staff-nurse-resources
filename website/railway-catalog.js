/* Separate Railway local mock bank and exact one-third grading. Shared UI only; no SSC/Nursing storage access. */
(function(g){
'use strict';
const need=(v,m)=>{if(!v)throw Error(m)};
const copy=x=>JSON.parse(JSON.stringify(x)),norm=s=>s.normalize('NFKC').toLowerCase().replace(/[^\p{L}\p{N}]/gu,'');
const object=x=>x&&typeof x==='object'&&!Array.isArray(x),text=x=>typeof x==='string'&&x.trim().length>0,answer=x=>Number.isInteger(x)&&x>=0&&x<4,validId=x=>typeof x==='string'&&/^rrb:level1-cbt-m[0-9]{2}-[sqrg][0-9]{2}$/.test(x);
const family='railway',storageKey='justmockai-exam:railway:attempts:v1',dayKey='justmockai-exam:railway:study-day-v1:';
const dayAt=(d=new Date())=>[d.getFullYear(),String(d.getMonth()+1).padStart(2,'0'),String(d.getDate()).padStart(2,'0')].join('-');
const validDay=s=>typeof s==='string'&&/^\d{4}-\d{2}-\d{2}$/.test(s)&&Number.isFinite(Date.parse(s+'T00:00:00Z'))&&new Date(s+'T00:00:00Z').toISOString().slice(0,10)===s;
const profile=Object.freeze({id:'rrb-level1-cen09-2025-cbt',notice:'https://wcr.indianrailways.gov.in/wcr-view/HQ/Head%20Quarter/1770725910987-Eng.pdf#page=28',subjects:['science','quant','reasoning','general-awareness'],counts:[25,25,30,20],mins:[90],minutes:90,questions:100,mark:1,penalty:1/3,penaltyNumerator:1,penaltyDenominator:3,qualifying:[],overallTimed:true,languages:['en','hi']});
const presentationLanguages=Object.freeze(['en','hi','bilingual_en_hi']);
const profiles=Object.freeze([profile]),windows=p=>[{id:'overall',label:'Overall',subjects:p.subjects,minutes:p.minutes}],windowCount=p=>p.questions,subjectPenalty=p=>p.penalty,penaltySummary=()=> '−1/3 wrong';
const exact=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const locale=(q,language)=>language==='hi'?q.translations.hi:language==='bilingual_en_hi'?{text:q.text+'\n'+q.translations.hi.text,options:q.options.map((v,i)=>v===q.translations.hi.options[i]?v:v+'\n'+q.translations.hi.options[i]),optionRationales:q.optionRationales.map((v,i)=>v+'\n'+q.translations.hi.optionRationales[i]),rationale:q.rationale+'\n\n'+q.translations.hi.rationale}:q;
function contentValid(q){
 if(!validId(q.id)||!text(q.text)||!text(q.objective)||!answer(q.answer)||!['easy','medium','difficult'].includes(q.difficulty)||q.reviewed!==true||q.source?.kind!=='original'||!text(q.source.reference)||!profile.subjects.includes(q.section)||q.examProfiles?.length!==1||q.examProfiles[0]!==profile.id||q.purpose!=='mock')return false;
 for(const lang of profile.languages){
  const x=locale(q,lang);if(!x||!text(x.text)||!Array.isArray(x.options)||x.options.length!==4||!x.options.every(text)||new Set(x.options.map(v=>v.normalize('NFKC').trim())).size!==4||!Array.isArray(x.optionRationales)||x.optionRationales.length!==4||!x.optionRationales.every(text)||!text(x.rationale))return false;
  const expected=x.optionRationales.map((r,i)=>'ABCD'[i]+'. '+(lang==='en'?(i===q.answer?'Correct.':'Incorrect.'):(i===q.answer?'सही.':'गलत.'))+' '+r).join('\n\n');
  if((lang==='hi'?x.rationale.replaceAll('सही।','सही.').replaceAll('गलत।','गलत.'):x.rationale)!==expected)return false;
 }
 return true;
}
function validate(data){
 need(data?.schema===1&&data.exam===family&&Array.isArray(data.questions)&&Array.isArray(data.mocks),'Invalid Railway catalog');
 const qs=new Map,ids=new Set,stems=new Set,hiStems=new Set,objectives=new Set,claimed=new Set,mockIds=new Set;
 for(const q of data.questions){
  need(contentValid(q)&&!ids.has(q.id)&&!stems.has(norm(q.text))&&!hiStems.has(norm(q.translations.hi.text))&&!objectives.has(norm(q.objective)),'Invalid or duplicate Railway question');
  qs.set(q.id,q);ids.add(q.id);stems.add(norm(q.text));hiStems.add(norm(q.translations.hi.text));objectives.add(norm(q.objective));
 }
 for(const m of data.mocks){
  need(typeof m.id==='string'&&/^rrb-level1-cen09-2025-cbt-mock-[0-9]{2}$/.test(m.id)&&!mockIds.has(m.id)&&m.profileId===profile.id&&m.version===1&&text(m.title)&&m.questions===100&&m.minutes===90&&exact(m.scoring,{correct:{numerator:1,denominator:1},incorrect:{numerator:-1,denominator:3},blank:{numerator:0,denominator:1}})&&exact(m.languages,['en','hi'])&&exact(m.sectionCounts,profile.subjects.map((id,i)=>({id,count:profile.counts[i]})))&&Array.isArray(m.questionIds)&&m.questionIds.length===100&&new Set(m.questionIds).size===100,'Invalid Railway mock profile or manifest');
  let offset=0;const histogram={easy:0,medium:0,difficult:0},keys=[0,0,0,0];
  for(let i=0;i<profile.subjects.length;i++)for(const id of m.questionIds.slice(offset,offset+=profile.counts[i])){
   const q=qs.get(id);need(q&&q.mockId===m.id&&q.section===profile.subjects[i]&&!claimed.has(id),'Invalid Railway fixed section membership');claimed.add(id);histogram[q.difficulty]++;keys[q.answer]++;
  }
  need(m.id!=='rrb-level1-cen09-2025-cbt-mock-01'||(exact(histogram,{easy:45,medium:45,difficult:10})&&exact(keys,[25,25,25,25])),'Railway editorial distribution and answer balance mismatch');mockIds.add(m.id);
 }
 need(data.questionCount===qs.size&&claimed.size===qs.size&&data.mocks.length>0,'Railway bank count or orphan mismatch');return data;
}
function validateSummary(data){
 need(data?.schema===1&&data.exam===family&&data.profileId===profile.id&&Array.isArray(data.mocks)&&data.mocks.length>0&&data.questionCount===100*data.mocks.length,'Invalid Railway manifest');
 const ids=new Set;for(const m of data.mocks){need(typeof m.id==='string'&&/^rrb-level1-cen09-2025-cbt-mock-(0[1-9]|[1-9][0-9])$/.test(m.id)&&!ids.has(m.id)&&m.profileId===profile.id&&m.questions===100&&m.minutes===90&&text(m.title)&&exact(m.languages,['en','hi']),'Invalid Railway summary');ids.add(m.id)}return data;
}
const catalogCounts=d=>({total:d.questionCount,practice:0,mock:d.questionCount,chapters:0,practiceChapters:0,mocks:d.mocks.length});
function makeAttempt(data,mockId,now=Date.now(),mode='strict',language){
 validate(data);const m=data.mocks.find(x=>x.id===mockId);need(m&&Number.isFinite(now)&&['strict','flexible'].includes(mode)&&presentationLanguages.includes(language),'Invalid Railway attempt start');
 const byId=new Map(data.questions.map(q=>[q.id,q]));
 const suffix=typeof g.crypto?.randomUUID==='function'?g.crypto.randomUUID():Math.random().toString(36).slice(2);
 return {schema:1,family,id:m.id+'-'+m.version+'-'+now+'-'+suffix,profileId:profile.id,mockId:m.id,mockTitle:m.title,title:m.title,mockVersion:m.version,mode,language,profileSnapshot:copy(profile),startedAt:now,revision:0,updatedAt:now,elapsedMs:0,activeSince:now,activeBaseMs:0,pausedAt:null,lastIndex:0,questionOrder:m.questionIds.map(id=>copy(byId.get(id))),answers:{},marked:[],answerDays:{},lastAnswerDay:{},completedAt:null,result:null};
}
function attemptWindow(a,now=Date.now()){
 need(a?.family===family&&exact(a.profileSnapshot,profile)&&Number.isFinite(now),'Invalid Railway attempt profile or time');
 const limit=90*60000,paused=a.mode==='flexible'&&a.pausedAt!=null,prior=Math.max(0,a.elapsedMs);
 let elapsed=prior;if(a.completedAt==null){if(a.mode==='strict')elapsed=Math.max(prior,now-a.startedAt);else if(!paused)elapsed=Math.max(prior,a.activeBaseMs+Math.max(0,now-a.activeSince))}
 a.elapsedMs=Math.min(limit,Math.max(0,elapsed));const remainingMs=limit-a.elapsedMs;
 return {section:0,first:0,last:100,remainingMs,expired:remainingMs===0,paused,elapsedMs:a.elapsedMs,sectionRemainingMs:remainingMs};
}
function canUse(a,i,now=Date.now()){if(a.completedAt!==null||!Number.isInteger(i)||i<0||i>=100)return false;const w=attemptWindow(a,now);return !w.expired&&!w.paused}
function choose(a,i,v,now=Date.now()){need(canUse(a,i,now)&&(v===null||answer(v)),'Answer unavailable');const id=a.questionOrder[i].id;if(v===null)delete a.answers[id];else {a.answers[id]=v;const day=dayAt(new Date(now));const days=a.answerDays[id]||[];if(!days.includes(day))days.push(day);a.answerDays[id]=days;a.lastAnswerDay[id]=day;}a.lastIndex=i;return a;}
function mark(a,i,v,now=Date.now()){need(canUse(a,i,now)&&typeof v==='boolean','Review unavailable');const id=a.questionOrder[i].id;a.marked=a.marked.filter(x=>x!==id);if(v)a.marked.push(id);return a;}
function pause(a,now=Date.now()){need(a.mode==='flexible'&&a.completedAt===null,'Pause available only in flexible practice');const w=attemptWindow(a,now);need(!w.expired&&!w.paused,'Cannot pause');a.activeBaseMs=w.elapsedMs;a.activeSince=null;a.pausedAt=now;return a;}
function resume(a,now=Date.now()){need(a.mode==='flexible'&&a.completedAt===null&&a.pausedAt!==null,'Cannot resume');const w=attemptWindow(a,now);need(!w.expired,'Attempt expired');a.activeBaseMs=w.elapsedMs;a.activeSince=now;a.pausedAt=null;return a;}
function setLanguage(a,lang){need(presentationLanguages.includes(lang),'Unsupported Railway language');a.language=lang;return a}
function result(a){
 let offset=0;const sections=profile.subjects.map((subject,i)=>{let right=0,wrong=0,blank=0;for(const q of a.questionOrder.slice(offset,offset+=profile.counts[i])){const v=a.answers[q.id];if(v===undefined)blank++;else if(v===q.answer)right++;else wrong++}const scoreThirds=3*right-wrong;return {subject,qualifying:false,right,wrong,blank,scoreThirds,score:scoreThirds/3}});
 const right=sections.reduce((n,s)=>n+s.right,0),wrong=sections.reduce((n,s)=>n+s.wrong,0),blank=100-right-wrong,scoreThirds=3*right-wrong;
 return {sections,scoreThirds,score:scoreThirds/3,qualifying:[],right,wrong,blank,elapsedMs:a.elapsedMs};
}
function finish(a,now=Date.now()){if(a.completedAt!==null&&a.result)return copy(a.result);attemptWindow(a,now);a.completedAt=Math.max(a.startedAt,now);a.result=result(a);return copy(a.result)}
function validAttempt(a){try{
 if(a?.schema!==1||a.family!==family||typeof a.id!=='string'||!/^[a-z0-9][a-z0-9-]{0,199}$/.test(a.id)||typeof a.mockId!=='string'||!/^rrb-level1-cen09-2025-cbt-mock-(0[1-9]|[1-9][0-9])$/.test(a.mockId)||!a.id.startsWith(a.mockId+'-1-')||a.profileId!==profile.id||a.mockVersion!==1||!exact(a.profileSnapshot,profile)||!['strict','flexible'].includes(a.mode)||!presentationLanguages.includes(a.language)||!Number.isFinite(a.startedAt)||!Number.isFinite(a.updatedAt)||!Number.isFinite(a.elapsedMs)||a.elapsedMs<0||a.elapsedMs>90*60000||!Number.isSafeInteger(a.revision)||a.revision<0||!Number.isSafeInteger(a.lastIndex)||a.lastIndex<0||a.lastIndex>=100||!Number.isFinite(a.activeBaseMs)||a.activeBaseMs<0||a.activeBaseMs>90*60000||!Array.isArray(a.questionOrder)||a.questionOrder.length!==100||!object(a.answers)||!Array.isArray(a.marked))return false;
 const ids=new Set;let offset=0;for(let i=0;i<profile.subjects.length;i++)for(const q of a.questionOrder.slice(offset,offset+=profile.counts[i])){if(!contentValid(q)||ids.has(q.id)||q.mockId!==a.mockId||q.section!==profile.subjects[i])return false;ids.add(q.id)}
 if(!Object.entries(a.answers).every(([k,v])=>ids.has(k)&&answer(v))||!a.marked.every(k=>ids.has(k))||new Set(a.marked).size!==a.marked.length)return false;
 if(!object(a.answerDays)||!object(a.lastAnswerDay)||!Object.entries(a.answerDays).every(([id,days])=>ids.has(id)&&Array.isArray(days)&&days.length>0&&days.every(validDay)&&new Set(days).size===days.length)||!Object.entries(a.lastAnswerDay).every(([id,day])=>ids.has(id)&&validDay(day)&&a.answerDays[id]?.includes(day)))return false;
 if(a.mode==='strict'&&(a.pausedAt!==null||!Number.isFinite(a.activeSince)))return false;
 if(a.mode==='flexible'&&(a.pausedAt===null?!Number.isFinite(a.activeSince):!Number.isFinite(a.pausedAt)||a.activeSince!==null))return false;
 if(a.completedAt!==null&&(!Number.isFinite(a.completedAt)||a.completedAt<a.startedAt||!exact(a.result,result(a))))return false;
 if(a.completedAt===null&&a.result!==null)return false;
 return true;
}catch{return false}}
function raw(storage){const stored=storage.getItem(storageKey),x=JSON.parse(stored===null?'[]':stored);need(Array.isArray(x),'Saved mock history is unavailable. Existing data was kept.');return x}
function uniqueValid(rows){const counts=new Map;for(const row of rows)if(typeof row?.id==='string')counts.set(row.id,(counts.get(row.id)||0)+1);return rows.filter(row=>validAttempt(row)&&counts.get(row.id)===1)}
function load(storage){try{return uniqueValid(raw(storage))}catch{return []}}
function historyStatus(storage){try{const rows=raw(storage),valid=uniqueValid(rows).length;return {valid,unreadable:rows.length-valid,parseError:false,blockedNewSaves:valid!==rows.length}}catch{return {valid:0,unreadable:null,parseError:true,blockedNewSaves:true}}}
function save(storage,a){
 need(validAttempt(a),'Invalid Railway attempt');const old=raw(storage);need(uniqueValid(old).length===old.length,'Saved mock history is unavailable. Existing data was kept.');const matches=old.filter(x=>x?.id===a.id),p=matches[0];need(matches.length<=1&&(!p||validAttempt(p)),'Saved mock history is unavailable. Existing data was kept.');
 if(p){need(p.revision===a.revision&&a.elapsedMs>=p.elapsedMs,'This attempt has changed in another tab. Reopen before continuing.');need(['profileId','profileSnapshot','mockId','mockVersion','questionOrder','startedAt','mode','family'].every(k=>exact(p[k],a[k])),'Saved mock snapshot cannot be changed.');
 need(Object.entries(p.answerDays).every(([id,days])=>days.every(day=>a.answerDays[id]?.includes(day))),'Saved study day history cannot be removed.');
 if(p.completedAt!==null){need(a.completedAt===p.completedAt&&exact(a.result,p.result)&&exact(a.answers,p.answers)&&exact(a.marked,p.marked)&&exact(a.answerDays,p.answerDays)&&exact(a.lastAnswerDay,p.lastAnswerDay),'Completed Railway attempt cannot be changed.');if(p.language===a.language)return a;}
 }
 const revision=(p?.revision??a.revision)+1,updatedAt=Math.max(Date.now(),p?.updatedAt??0,a.updatedAt);const row={...a,revision,updatedAt};storage.setItem(storageKey,JSON.stringify([...old.filter(x=>x?.id!==a.id),row]));a.revision=revision;a.updatedAt=updatedAt;for(const day of new Set(Object.values(a.answerDays).flat()))try{storage.setItem(dayKey+day,'1')}catch{}return a;
}
function activitySummary(storage,_data,date=new Date()){
 const rows=new Map;for(const a of load(storage))for(const q of a.questionOrder){for(const day of a.answerDays[q.id]||[]){const k=q.id+'|'+day,prior=rows.get(k),graded=a.completedAt!==null&&a.lastAnswerDay[q.id]===day&&answer(a.answers[q.id]),correct=graded?a.answers[q.id]===q.answer:null,completedAt=graded?a.completedAt:null;if(!prior||graded&&(prior.correct===null||completedAt>=(prior.completedAt??0)))rows.set(k,{id:q.id,day,correct,completedAt})}}
 const values=[...rows.values()],today=dayAt(date),monday=new Date(date);monday.setDate(monday.getDate()-(monday.getDay()+6)%7);const start=dayAt(monday),month=today.slice(0,7);
 const stats=xs=>{const correct=xs.filter(x=>x.correct===true).length,incorrect=xs.filter(x=>x.correct===false).length,graded=correct+incorrect;return {solved:xs.length,correct,incorrect,graded,accuracy:graded?correct/graded:null,unanswered:0,unknown:xs.length-graded}};
 const days={};for(const x of values)(days[x.day]??=[]).push(x.id);
 return {unique:new Set(values.map(x=>x.id)).size,daily:stats(values.filter(x=>x.day===today)),weekly:stats(values.filter(x=>x.day>=start&&x.day<=today)),monthly:stats(values.filter(x=>x.day.slice(0,7)===month&&x.day<=today)),days};
}
const formatScore=x=>Number.isInteger(x)?String(x):Number(x.toFixed(2)).toString();
const api=Object.freeze({family,profile,profiles,presentationLanguages,validate,validateSummary,catalogCounts,makeAttempt,attemptWindow,canUse,choose,mark,pause,resume,setLanguage,locale,finish,load,save,historyStatus,validAttempt,storageKey,windows,windowCount,subjectPenalty,penaltySummary,recordMockActivity:()=>true,activitySummary,dayKey,formatScore});
if(typeof module!=='undefined'&&module.exports)module.exports=api;else g.JustMockAIRailwayData=api;
})(typeof window==='undefined'?globalThis:window);
