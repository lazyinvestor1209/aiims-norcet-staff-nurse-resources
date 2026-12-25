import {syllabus,selectQuestions,verifiedPyqs,cglMiniMocks,cglFullMock,cglIndependentMock,cglIndependentMock02} from './catalog.js';
import {summarize} from './engine.js';
import {chapterTests} from './chapter-tests.js';

export function solvedIds(history,exam){
  return new Set(history.filter(h=>h.examId===exam&&h.mode==='Practice')
    .flatMap(h=>Array.isArray(h.solvedIds)?h.solvedIds:[]));
}
export function ring(pool,solved){
  const n=pool.filter(q=>solved.has(q.id)).length;
  const pct=pool.length?Math.floor(100*n/pool.length):0;
  return `<span class="ring" style="--pct:${pct}%" title="${n} of ${pool.length} practice questions solved">${pool.length?pct+'%':'—'}</span>`;
}
export function practiceUrl(exam,subject='',chapter='',topic='',tab='practice'){
  return '#practice?'+new URLSearchParams({exam,subject,chapter,topic,tab});
}
const paths=[
'M4 6h6M7 3v6M15 6h6M4 15l6 6m0-6-6 6m11-4h6m-6 3h6',
'M9 4H4v6h4a2 2 0 1 1 0 4H4v6h6v-3a2 2 0 1 1 4 0v3h6v-6h-3a2 2 0 1 1 0-4h3V4h-6v3a2 2 0 1 1-4 0V4Z',
'M12 6Q8 3 2 5v14q6-2 10 1 4-3 10-1V5q-6-2-10 1v14',
'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M2 12h20M12 2q-9 10 0 20 9-10 0-20',
'M4 6h16M8 6v7q0 4 4 4h5M17 6v15'
];
export function dashboard(exam,history,selector){
  const now=new Date(), id=exam.id;
  const pool=selectQuestions(id), solved=solvedIds(history,id);
  const daily=summarize(history,'today',+now,id), total=summarize(history,'all',+now,id);
  const days=Array.from({length:7},(_,i)=>{
    const d=new Date(now);
    d.setDate(now.getDate()+i-6);
    return {day:d.toLocaleDateString('en-IN',{weekday:'short'}),n:summarize(history,'today',+d,id).attempted};
  });
  const peak=Math.max(1,...days.map(d=>d.n));
  const fixedCount=id==='cgl'?chapterTests.filter(t=>t.examId===id).length+cglMiniMocks.length+[cglFullMock,cglIndependentMock,cglIndependentMock02].length:0;
  const pyqCount=verifiedPyqs().filter(q=>q.examId===id).length;
  const solvedCount=pool.filter(q=>solved.has(q.id)).length;
  return `<div class="row title"><h1>Study dashboard</h1>${selector}</div>
    <section class="hero">
      <div class="hero-copy"><span class="eyebrow">${exam.name} · ${exam.stage}</span>
        <h2>${daily.attempted?'Keep it going.':'Ready for today?'}</h2>
        <p>${daily.attempted?daily.attempted+' answered today · '+daily.correct+' correct':'Build your confidence, one practice set at a time.'}</p>
        <div class="hero-actions"><a class="button" href="${practiceUrl(id)}">Start practice →</a><a class="ghost" href="#mock">Take a mock</a></div>
      </div>
      <div class="hero-progress"><span class="eyebrow">Practice completion</span>
        ${ring(pool,solved)}
        <strong>${solvedCount} / ${pool.length}</strong><span>Unique questions solved</span>
      </div>
    </section>
    <section class="study-paths" aria-label="Study paths">
      <a class="path-card" href="${practiceUrl(id)}"><span>Practice MCQs</span><strong>${pool.length}</strong><small>Browse subjects and chapters →</small></a>
      <a class="path-card" href="#mock"><span>Fixed mock tests</span><strong>${fixedCount}</strong><small>Timed and custom tests →</small></a>
      <a class="path-card" href="#pyq"><span>Verified PYQs</span><strong>${pyqCount}</strong><small>Official paper notices →</small></a>
    </section>
    <div class="layout"><section><div class="row"><h2>Subjects</h2><small>${pool.length} practice questions</small></div>
    <div class="subjects">${exam.subjects.map((s,i)=>{
      const items=pool.filter(q=>q.subject===s);
      return `<a class="subject card" href="${practiceUrl(id,s)}"><span class="tile t${i}"><svg aria-hidden="true" width="24" viewBox="0 0 24 24" stroke="currentColor" stroke-linecap="round" stroke-width="1.9" fill="none"><path d="${paths[i]}"/></svg></span>
       <span><b>${s}</b><small>${Object.keys(syllabus[s]).length} chapters · ${items.length} questions</small></span>${ring(items,solved)}</a>`;
    }).join('')}</div><p class="muted fine">Completion uses unique correct practice answers on this browser.</p></section>
    <section><div class="row"><h2>Activity</h2><a href="#progress">View progress →</a></div>
    <div class="card activity-card"><div class="row"><div><small>Correct answers (all time)</small><b class="big">${total.correct}</b></div>
    <div><small>Accuracy</small><b class="big">${total.accuracy===null?'—':total.accuracy+'%'}</b></div></div>
    <div class="bars" aria-label="Answers per day over the last seven days">${days.map(d=>`<div><small>${d.n}</small><i style="height:${4+48*d.n/peak}px"></i><small>${d.day}</small></div>`).join('')}</div>
    <small>Answers per day · last 7 days</small></div></section></div>`;
}

// Prefer unsolved items, cycling levels within each pass. Sparse topics
// exhaust their available levels without repeating an item to fill a quota.
export function balanced(pool,solved=new Set()){
  const result=[];
  for(const done of [false,true]){
    const groups=[[],[],[]];
    for(const q of pool){
      if(solved.has(q.id)!==done)continue;
      groups[q.difficulty==='hard'?2:q.difficulty==='medium'?1:0].push(q);
    }
    for(let i=0;i<Math.max(...groups.map(g=>g.length));i++){
      for(const group of groups)if(group[i])result.push(group[i]);
    }
  }
  return result;
}
