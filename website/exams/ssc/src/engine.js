export function score(questions, answers, correctMark=2, penalty=0.5){let correct=0,incorrect=0,unanswered=0;for(const q of questions){const a=answers[q.id];if(!Number.isInteger(a)||a<0||a>=q.options.length)unanswered++;else if(a===q.answer)correct++;else incorrect++;}const attempted=correct+incorrect;return {correct,incorrect,unanswered,attempted,marks:correct*correctMark-incorrect*penalty,max:questions.length*correctMark,accuracy:attempted?Math.round(correct/attempted*100):0};}
export function subjectStats(questions,answers,correctMark=2,penalty=0.5){return [...new Set(questions.map(q=>q.subject))].map(subject=>({subject,...score(questions.filter(q=>q.subject===subject),answers,correctMark,penalty)}));}
export function remainingSeconds(deadline,now=Date.now()){return Math.max(0,Math.ceil((deadline-now)/1000));}
export function loadHistory(storage){try{const a=JSON.parse(storage.getItem('govprep.history.v1')||'[]');return Array.isArray(a)?a.filter(x=>x&&typeof x.mode==='string'&&Number.isFinite(x.marks)&&Number.isFinite(x.max)&&Number.isFinite(x.accuracy)&&typeof x.date==='string'):[];}catch{return [];}}
export function saveHistory(storage,entry){try{storage.setItem('govprep.history.v1',JSON.stringify([entry,...loadHistory(storage)].slice(0,1000)));return true;}catch{return false;}}

export function settings(raw,available,mode){
 const minutes=Number(raw.minutes),correctMark=Number(raw.correctMark),penalty=Number(raw.penalty),count=Number(raw.count);
 if(!Number.isInteger(count)||count<1||count>available)throw Error('Select a valid question count.');
 if(!Number.isInteger(minutes)||minutes<0||minutes>180||(mode==='Mock'&&minutes===0))throw Error('Choose a valid timer (mock: 1–180 minutes; practice: 0–180).');
 if(!Number.isFinite(correctMark)||correctMark<0.25||correctMark>10||!Number.isFinite(penalty)||penalty<0||penalty>correctMark)throw Error('Choose valid marks and penalty.');
 return {count,minutes,correctMark,penalty};
}
export function topicStats(qs,answers){
 const rows=new Map();for(const q of qs){const key=JSON.stringify([q.subject,q.chapter,q.topic]);if(!rows.has(key))rows.set(key,{subject:q.subject,chapter:q.chapter,topic:q.topic,qs:[]});rows.get(key).qs.push(q);}
 return [...rows.values()].map(({qs,...meta})=>({...meta,...score(qs,answers,1,0)}));
}
export function summarize(history,period='all',now=Date.now(),examId=''){
 const current=new Date(now);const start=new Date(current);start.setHours(0,0,0,0);
 let end=now;
 if(period==='yesterday'){end=start.getTime()-1;start.setDate(start.getDate()-1);}
 else if(period==='lastWeek'){start.setDate(start.getDate()-((start.getDay()+6)%7));end=start.getTime()-1;start.setDate(start.getDate()-7);}
 else if(period==='year')start.setMonth(0,1);
 else if(period==='lastYear'){start.setMonth(0,1);end=start.getTime()-1;start.setFullYear(start.getFullYear()-1);}
 else if(period==='week')start.setDate(start.getDate()-((start.getDay()+6)%7));
 else if(period==='month')start.setDate(1);
 else if(period==='all')start.setTime(0);
 const selected=history.filter(h=>{const t=Date.parse(h.date);return Number.isFinite(t)&&t>=start.getTime()&&t<=end&&(!examId||h.examId===examId);});
 const totals={attempts:selected.length,correct:0,incorrect:0,unanswered:0,elapsedSeconds:0,timedAttempts:0,detailedAttempts:0};
 const bySubject=new Map(),byTopic=new Map();
 function add(map,key,row){if(!map.has(key))map.set(key,{subject:row.subject,chapter:row.chapter,topic:row.topic,correct:0,incorrect:0,unanswered:0});const t=map.get(key);for(const k of ['correct','incorrect','unanswered'])t[k]+=Number.isFinite(row[k])?Math.max(0,row[k]):0;}
 for(const h of selected){if(['correct','incorrect','unanswered'].every(k=>Number.isFinite(h[k]))){totals.detailedAttempts++;for(const k of ['correct','incorrect','unanswered'])totals[k]+=Math.max(0,h[k]);}if(Number.isFinite(h.elapsedSeconds)&&h.elapsedSeconds>=0){totals.elapsedSeconds+=h.elapsedSeconds;totals.timedAttempts++;}
 for(const row of Array.isArray(h.subjects)?h.subjects:[])if(row&&typeof row.subject==='string')add(bySubject,row.subject,row);
 for(const row of Array.isArray(h.topics)?h.topics:[])if(row&&typeof row.subject==='string'&&typeof row.topic==='string')add(byTopic,JSON.stringify([row.subject,row.chapter,row.topic]),row);}
 const metrics=x=>({...x,attempted:x.correct+x.incorrect,accuracy:x.correct+x.incorrect?Math.round(100*x.correct/(x.correct+x.incorrect)):null});
 const subjects=[...bySubject.values()].map(metrics);const topics=[...byTopic.values()].map(metrics);const weak=topics.filter(x=>x.incorrect>0).sort((a,b)=>a.accuracy-b.accuracy||b.incorrect-a.incorrect);
 return {...metrics(totals),subjects,topics,weak,history:selected};
}
