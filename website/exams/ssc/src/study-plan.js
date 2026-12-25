import {selectQuestions,syllabus,exams} from './catalog.js';
import {summarize} from './engine.js';

const key = ({subject,chapter,topic}) => JSON.stringify([subject,chapter,topic]);

// Suggestions only: no invented mastery, completion state or national ranking.
export function buildStudyPlan(history, examId, {period='week',now=Date.now()}={}) {
  if (!exams.some(exam=>exam.id===examId)) return [];
  const evidence = new Map(summarize(history,period,now,examId).topics.map(row=>[key(row),row]));
  const available = new Map();
  for (const q of selectQuestions(examId)) {
    if (!syllabus[q.subject]?.[q.chapter]?.includes(q.topic)) continue;
    const id=key(q);
    if (!available.has(id)) available.set(id,{subject:q.subject,chapter:q.chapter,topic:q.topic,count:0});
    available.get(id).count++;
  }
  const rows=[...available.values()].map(row=>{
    const data=evidence.get(key(row));
    const attempted=data?.attempted||0, incorrect=data?.incorrect||0;
    return {...row,examId,attempted,incorrect,accuracy:attempted?data.accuracy:null,
      reason:incorrect?'Review mistakes':attempted?'Reinforce practice':'Explore topic',
      priority:incorrect?0:attempted?2:1,target:Math.min(10,row.count)};
  });
  rows.sort((a,b)=>a.priority-b.priority||
    (a.priority===0?(a.accuracy-b.accuracy||b.incorrect-a.incorrect):0)||
    b.count-a.count||key(a).localeCompare(key(b),'en'));
  // Unique eligible topics, at most one suggested session per day.
  return rows.slice(0,7).map(({priority,...row},index)=>({...row,day:index+1}));
}
