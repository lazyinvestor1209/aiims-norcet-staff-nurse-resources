import {balanced,dashboard,practiceUrl,ring,solvedIds} from './studio.js';
import {lessons} from './lessons.js';
import {chapterTests} from './chapter-tests.js';
import {localHistoryExport,clearLocalHistory} from './history-privacy.js';
import {mountLearningSync} from './learning-sync-ui.js';
import {buildStudyPlan} from './study-plan.js';
import {attemptClock,sectionSummary,nextUnanswered,sectionWindow,sectionSize,fullAttemptKey,paperFingerprint,encodeFullAttempt,decodeFullAttempt} from './sections.js';
import {cglMockRules,cglNotice,cglPaperNotices} from './cgl-content.js';
import {mountRanked} from './ranked.js';
import {bank,cglMiniMocks,cglFullMock,cglIndependentMock,cglIndependentMock02,exams,syllabus,sources,selectQuestions,verifiedPyqs,mockPool} from './catalog.js';
import {score,subjectStats,remainingSeconds,loadHistory,saveHistory,settings,topicStats,summarize} from './engine.js';
const root=document.querySelector('#app');let session=null,ticker=null,examId='cgl',period='week',progressExam='';
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const card=(title,body)=>'<section class="card"><h3>'+esc(title)+'</h3>'+body+'</section>';
const stat=(title,value)=>card(title,'<p class="big">'+esc(value)+'</p>');
const options=(items,selected)=>items.map(([v,t])=>'<option value="'+esc(v)+'" '+(v===selected?'selected':'')+'>'+esc(t)+'</option>').join('');
const choose=(id,label,items,value)=>'<label>'+esc(label)+'<select id="'+id+'">'+options(items,value)+'</select></label>';
const examSelect=()=>choose('exam','Examination',exams.map(e=>[e.id,e.name]),examId);
const currentExam=()=>exams.find(e=>e.id===examId);
const el=id=>root.querySelector('#'+id);
const timeLabel=t=>Math.floor(t/60)+':'+String(t%60).padStart(2,'0');
const chapterMockConfig=m=>({minutes:m.questions.length*36/60,count:m.questions.length,correctMark:2,penalty:.5});
function mockHistory(history,id){
  const records=new Map();
  for(const h of history){
    if(h.examId!==id||h.mode!=='Mock'||typeof h.mockId!=='string')continue;
    const item=records.get(h.mockId);
    if(!item)records.set(h.mockId,{count:1,latest:h});
    else{
      item.count++;
      if(Date.parse(h.date)>Date.parse(item.latest.date))item.latest=h;
    }
  }
  return records;
}
function chapterMockProgress(mocks,records){
  const attempted=mocks.filter(m=>records.has(m.id)).length;
  return `<div class="mock-progress"><div><strong>${attempted} / ${mocks.length}</strong><span> chapter mocks attempted</span></div><progress aria-label="Chapter mocks attempted" value="${attempted}" max="${Math.max(1,mocks.length)}"></progress></div>`;
}
function chapterMockCards(mocks,records){
  const total=mocks.reduce((n,m)=>n+m.questions.length,0);
  return `<div class="chapter-mock-summary"><div><h2>Chapter mocks</h2><p>${mocks.length} tests · ${total} questions</p></div><p>+2 correct · −0.5 incorrect · 0 skipped</p></div>
    ${chapterMockProgress(mocks,records)}
    <div class="mock-grid">${mocks.map((m,i)=>{
      const {count,minutes,correctMark}=chapterMockConfig(m);
      const record=records.get(m.id),latest=record?.latest;
      const score=latest&&latest.max===count*correctMark&&Number.isFinite(latest.marks)?`${esc(latest.marks)} / ${esc(latest.max)}`:null;
      const kind=count>=15?'Chapter challenge':count>3?'Extended mock':'Quick drill';
      return `<article class="mock-tile${count>=15?' challenge':count>3?' extended':''}"><div class="row"><h3>Mock ${i+1}</h3><span class="pill${record?' attempted':''}">${record?'Attempted':'Not attempted'}</span></div>
        <p class="mock-type">${kind}</p><dl class="mock-stats"><div><dt>Questions</dt><dd>${count}</dd></div><div><dt>Marks</dt><dd>${count*correctMark}</dd></div><div><dt>Time</dt><dd>${timeLabel(Math.round(minutes*60))}</dd></div></dl>
        ${record?`<div class="mock-card-history"><span>${record.count} ${record.count===1?'attempt':'attempts'}</span>${score?`<span>Latest score <strong>${score}</strong></span>`:''}</div>`:''}<button data-test="${i}">Start mock ${i+1}</button></article>`;
    }).join('')}</div>`;
}
let closeRanked,closeLearning;
function route(){closeLearning?.();closeLearning=null;closeRanked?.();closeRanked=null;persistFullAttempt(true);clearInterval(ticker);ticker=null;session=null;const [hash,query='']=location.hash.slice(1).split('?');const callback=new URLSearchParams(location.search).get('view')==='ranked';const page=callback&&(!hash||hash.includes('='))?'ranked':hash||'home';document.querySelectorAll('nav a').forEach(a=>a.getAttribute('href')==='#'+page?a.setAttribute('aria-current','page'):a.removeAttribute('aria-current'));if(page==='ranked')closeRanked=mountRanked(root);else if(page==='practice'&&query){const params=new URLSearchParams(query);const target=params.get('exam');if(exams.some(e=>e.id===target))examId=target;practice(params.get('subject')||'',params.get('chapter')||'',params.get('topic')||'',params.get('tab')||'practice');}else if(page==='mock'){if(!restoreFullAttempt())mock();}else ({practice:practice,pyq:pyq,progress:progress}[page]||home)();root.focus();window.scrollTo(0,0);}
function home(){
  root.innerHTML=dashboard(currentExam(),loadHistory(localStorage),examSelect());
  el('exam').onchange=()=>{examId=el('exam').value;home();el('exam').focus();};
}
function configFields(count,mode){
  const mock=mode==='Mock', n=Math.min(count,mock?16:10);
  return `<div class="filters"><label>Questions<input id="count" type="number" min="1" max="${count}" value="${n}" required></label>
    ${choose('pace','Timer',[...(mock?[]:[['off','Untimed']]),['standard','CGL pace · 36 sec each'],['extended','Extended · 48 sec each'],['custom','Custom settings']],mock?'standard':'off')}
    </div><div id="custom" hidden><div class="filters">
    <label>Minutes<input id="minutes" type="number" min="1" max="180" value="12" required></label>
    <label>Correct marks<input id="mark" type="number" step=".25" min=".25" max="10" value="2" required></label>
    <label>Wrong answer penalty<input id="penalty" type="number" step=".25" min="0" max="10" value=".5" required></label></div></div>
    <p id="rules" class="muted" aria-live="polite"></p><button type="submit">Start ${mode.toLowerCase()}</button><p id="error" class="error" role="alert"></p>`;
}
function setup(pool,mode){
  if(!pool.length)return '<p class="notice">No questions available for this selection yet.</p>';
  return '<form id="setup">'+configFields(pool.length,mode)+'</form>';
}
function bindSetup(pool,mode,context={}){
  if(!el('setup'))return;
  function config(){
    const pace=el('pace').value, custom=pace==='custom', timed=pace!=='off';
    const c=settings({count:el('count').value,minutes:custom?el('minutes').value:Number(timed),
      correctMark:custom?el('mark').value:2,penalty:custom?el('penalty').value:timed ? 0.5 : 0},pool.length,mode);
    if(timed&&!custom)c.minutes=c.count*(pace==='extended'?48:36)/60;
    return c;
  }
  function refresh(){
    el('custom').hidden=el('pace').value!=='custom';
    el('custom').querySelectorAll('input').forEach(input=>input.disabled=el('custom').hidden);
    try{
      const c=config();
      el('rules').textContent=(c.minutes?timeLabel(Math.round(c.minutes*60)):'Untimed')+' · +'+c.correctMark+' correct · −'+c.penalty+' incorrect · 0 skipped';
    }catch(err){el('rules').textContent=err.message;}
  }
  el('setup').oninput=refresh;
  refresh();
  el('setup').onsubmit=e=>{
    e.preventDefault();
    try{
      const c=config();
      const solved=solvedIds(loadHistory(localStorage),examId);
      const ordered=mode==='Practice'?balanced(pool,solved):pool;
      start(mode,ordered.slice(0,c.count),c,context);
    }catch(err){el('error').textContent=err.message;}
  };
}
// Practice-only topic navigation; counts reflect the active examination.
function topicPicker(exam,subject,chapter,topics,active,solved,chapterPool){
  const groups=topics.map(name=>{
    const items=chapterPool.filter(q=>q.topic===name);
    return {name,total:items.length,done:items.filter(q=>solved.has(q.id)).length};
  });
  const completed=chapterPool.filter(q=>solved.has(q.id)).length;
  const url=name=>esc(practiceUrl(exam,subject,chapter,name,'practice'));
  const covered=groups.filter(g=>g.total).length;
  return `<section class="card topic-picker" aria-labelledby="topic-picker-title">
    <div class="topic-picker-heading"><div><h2 id="topic-picker-title">Choose a topic</h2><p>${covered} of ${topics.length} topics available · ${completed} of ${chapterPool.length} questions solved</p></div>
      <a class="topic-all${active?'':' selected'}" href="${url('')}" ${active?'':'aria-current="page"'}>All topics</a></div>
    <div class="topic-grid">${groups.map(({name,total,done})=>{
      const pct=total?Math.floor(100*done/total):0;
      const inside=`<span class="topic-name">${esc(name)}${total?'<span aria-hidden="true">›</span>':''}</span>
        <span class="topic-count">${total?done+' / '+total+' solved':'Not available yet'}</span>
        <span class="topic-track" aria-hidden="true"><span style="width:${pct}%"></span></span>`;
      return total?`<a class="topic-choice${name===active?' selected':''}" href="${url(name)}" ${name===active?'aria-current="page"':''}>${inside}</a>`
        :`<div class="topic-choice unavailable" aria-disabled="true">${inside}</div>`;
    }).join('')}</div><p class="fine">Solved counts unique correct practice answers on this browser.</p>
  </section>`;
}
function practice(subject='',chapter='',topic='',tab='practice'){
  const e=currentExam();
  if(!e.subjects.includes(subject))subject='';
  const chapters=syllabus[subject]||{};
  if(!Object.hasOwn(chapters,chapter))chapter='';
  if(!chapters[chapter]?.includes(topic))topic='';
  if(!chapter||!['videos','practice','mock','pyq'].includes(tab))tab='practice';
  const pool=selectQuestions(examId,{subject,chapter,topic});
  const past=selectQuestions(examId,{subject,chapter,topic},verifiedPyqs());
  const history=loadHistory(localStorage);
  const solved=solvedIds(history,examId);
  const link=(s,c='',t='',section='practice')=>practiceUrl(examId,s,c,t,section);
  const mocks=chapterTests.filter(m=>m.chapter===chapter&&m.examId===examId);
  const attemptedMocks=mockHistory(history,examId);
  const browse=(subject?[subject]:e.subjects).map(s=>card(s,Object.keys(syllabus[s]).map(c=>{
    const items=selectQuestions(examId,{subject:s,chapter:c});
    return `<a class="chapter" href="${link(s,c)}">${ring(items,solved)}<span>${c}<small>${items.length} questions</small></span>›</a>`;
  }).join(''))).join('');
  let body='<p class="practice-availability"><strong>'+pool.length+'</strong> original practice questions available</p>'+setup(pool,'Practice');
  if(chapter&&tab==='practice'){
    const done=pool.filter(q=>solved.has(q.id)).length;
    body=`<h2>${topic?esc(topic):'Mixed chapter practice'}</h2>`+body+
      `<div class="practice-coverage"><span>Correctly solved</span><strong>${done} / ${pool.length}</strong><progress aria-label="Questions correctly solved" max="${Math.max(pool.length,1)}" value="${done}"></progress></div>`;
  }
  if(tab==='videos')body=(topic?[topic]:chapters[chapter]).map(t=>{
    const [id,title]=lessons[subject+'|'+t];
    return `<a class="chapter" href="https://www.youtube.com/watch?v=${id}" target="_blank" rel="noopener noreferrer"><span class="tile">▶</span><span>${esc(t)}<small>${esc(title)}</small></span>↗</a>`;
  }).join('');
  if(tab==='mock')body=mocks.length?chapterMockCards(mocks,attemptedMocks)
    :pool.length?'<p>Custom mock using practice questions</p>'+setup(pool,'Mock'):'No mock questions available yet.';
  if(tab==='pyq')body=(past.length?setup(past,'PYQ'):'<p>No verified past questions for this selection yet.</p>')+'<a href="#pyq">See official SSC paper notices →</a>';
  root.innerHTML=`${chapter?`<div class="breadcrumb"><a href="${link('')}">Practice MCQs</a><span aria-hidden="true">/</span><a href="${link(subject)}">${esc(subject)}</a></div>`: ''}<h1>${esc(chapter||'Practice MCQs')}</h1><div class="filters filter-panel">${examSelect()}
    ${choose('subject','Subject',[['','All subjects'],...e.subjects.map(s=>[s,s])],subject)}
    ${choose('chapter','Chapter',[['','All chapters'],...Object.keys(chapters).map(c=>[c,c])],chapter)}
    ${choose('topic','Topic',[['','All topics'],...(chapters[chapter]||[]).map(t=>[t,t])],topic)}</div>
    ${chapter?`<div class="tabs">${[['videos','Concept videos'],['practice','Practice MCQs'],['mock','Chapter mocks'],['pyq','Previous years']].map(([key,label])=>
      `<a href="${link(subject,chapter,key==='mock'?'':topic,key)}" ${tab===key?'aria-current="page"':''}>${label}</a>`).join('')}${ring(selectQuestions(examId,{subject,chapter}),solved)}</div>`:''}
    ${!chapter?'<h2>Choose a chapter</h2><div class="grid">'+browse+'</div><h2>Quick practice</h2>':''}
    ${chapter&&tab==='practice'
      ?`<div class="practice-workspace"><section class="card practice-config">${body}</section>${topicPicker(examId,subject,chapter,chapters[chapter],topic,solved,selectQuestions(examId,{subject,chapter}))}</div>`
      :`<section class="card">${body}</section>`}`;
  el('exam').onchange=()=>{examId=el('exam').value;location.hash=link('');};
  el('subject').onchange=()=>location.hash=link(el('subject').value);
  el('chapter').onchange=()=>location.hash=link(subject,el('chapter').value,'',tab);
  el('topic').onchange=()=>location.hash=link(subject,chapter,el('topic').value,tab==='mock'?'practice':tab);
  if(mocks.length&&tab==='mock')el('topic').disabled=true;
  root.querySelectorAll('[data-test]').forEach(button=>button.onclick=()=>{
    const m=mocks[button.dataset.test];
    start('Mock',m.questions,chapterMockConfig(m),{title:m.title,mockId:m.id});
  });
  bindSetup(tab==='pyq'?past:pool,tab==='pyq'?'PYQ':tab==='mock'?'Mock':'Practice',{subject,chapter,topic});
}
function badge(q){
  const past=verifiedPyqs().find(p=>p.id===q.id||p.text.trim().toLowerCase()===q.text.trim().toLowerCase());
  const level=({foundation:'Easy',easy:'Easy',medium:'Medium',hard:'Difficult',difficult:'Difficult'})[q.difficulty]||'Unrated';
  return '<span class="pill">'+level+'</span> '+(past?'<a href="'+esc(past.source)+'">'+esc(exams.find(e=>e.id===past.examId)?.name)+' '+past.year+' · Shift '+esc(past.shift)+'</a>':'');
}
function cglMockCards(){
  const {minutes,correctMark,penalty}=cglMockRules;
  return cglMiniMocks.map(item=>card(item.title,
    '<p>Practice simulation · '+item.questions.length+' questions · '+minutes+' minutes · one timer. Time expiry submits the attempt.</p>'+
    '<p>+'+correctMark+' correct · −'+penalty+' incorrect · 0 skipped</p>'+
    '<button data-mini-mock="'+esc(item.id)+'">Start '+esc(item.title)+'</button>'
  )).join('');
}
function mockDirectory(){
  const mocks=chapterTests.filter(m=>m.examId===examId);
  const records=mockHistory(loadHistory(localStorage),examId);
  const total=mocks.reduce((n,m)=>n+m.questions.length,0);
  return `<details class="card mock-directory"><summary>Chapter mocks · ${mocks.length} tests</summary>
    <div class="directory-overview"><div><strong>${total}</strong><span> fixed chapter questions</span></div>${chapterMockProgress(mocks,records)}</div>
    <div class="grid">${currentExam().subjects.map(subject=>`<div class="directory-group"><h3>${esc(subject)}</h3>${Object.keys(syllabus[subject]).map(chapter=>{
      const items=mocks.filter(m=>m.chapter===chapter);
      const count=items.length,questions=items.reduce((n,m)=>n+m.questions.length,0),attempted=items.filter(m=>records.has(m.id)).length;
      return `<a class="chapter" href="${esc(practiceUrl(examId,subject,chapter,'','mock'))}"><span class="directory-title"><strong>${esc(chapter)}</strong><small>${count} tests · ${questions} questions</small></span><span class="directory-attempts">${attempted}/${count} attempted <span aria-hidden="true">›</span></span></a>`;
    }).join('')}</div>`).join('')}</div></details>`;
}
function fullMockCards(){
  const cards=[
    {item:cglFullMock,timing:'section-time',button:'full-mock',label:'Start full-length simulation',detail:'Unranked English-language revision simulation; includes mini-mock questions. Not an official paper or fresh blind assessment.'},
    {item:cglIndependentMock,timing:'independent-section-time',button:'independent-full-mock',label:'Start independent full-length mock',detail:'100 distinct originals, held out from practice, mini mocks and the revision simulation.'},
    {item:cglIndependentMock02,timing:'independent-section-time-02',button:'independent-full-mock-02',label:'Start independent full-length mock 2',detail:'100 additional originals, separate from the revision simulation and independent mock 1.'}
  ];
  return cards.map(({item,timing,button,label,detail})=>card(item.title,
    '<p class="mock-meta">100 questions · 4 sections · 200 marks</p><p>'+esc(detail)+'</p><p class="fine">Unranked English-language practice, not an official SSC paper or secure ranked assessment. 15 or 20 minutes per section (60 or 80 minutes total). Sections lock automatically; no normalization.</p><label>Section timing<select id="'+timing+'"><option value="15">Standard — 15 minutes</option><option value="20">Compensatory — 20 minutes</option></select></label><button id="'+button+'">'+label+'</button>'
  )).join('');
}
function mock(language='English'){
  const notice=recoveryNotice;recoveryNotice='';
  const pool=mockPool(examId,bank.length,language);
  root.innerHTML='<h1>Mock tests</h1>'+(notice?'<p class="notice" role="status">'+esc(notice)+'</p>':'')+'<div class="filters filter-panel">'+examSelect()+(examId==='gd'?choose('language','Language section',[['English','English'],['Hindi','Hindi']],language):'')+'</div>'+
    (examId==='cgl'?mockDirectory()+'<h2>Full-length simulations</h2><div class="grid mock-library">'+fullMockCards()+'</div><h2>Mini mocks</h2><div class="grid mock-library">'+cglMockCards()+'</div><p class="source-link"><a href="'+cglNotice+'">SSC CGL 2026 official syllabus and exam pattern</a></p>':'')+
    '<section class="card custom-mock"><h2>'+esc(currentExam().name)+' custom mixed mock</h2><p class="notice">Custom practice simulation, not a full official exam. No sectional timer or official normalization. Defaults are illustrative.</p><p>'+pool.length+' eligible samples, interleaved by subject.</p>'+setup(pool,'Mock')+'</section><p class="source-link"><a href="'+sources.scheme+'">Check official SSC examination scheme</a></p>';
  el('exam').onchange=()=>{examId=el('exam').value;mock();};if(el('language'))el('language').onchange=()=>mock(el('language').value);bindSetup(pool,'Mock',{language});
  if(el('full-mock'))el('full-mock').onclick=()=>{
    const minutesPerSection=Number(el('section-time').value);
    const config=settings({count:100,minutes:minutesPerSection*4,correctMark:2,penalty:.5},cglFullMock.questions.length,'Mock');
    start('Mock',cglFullMock.questions,config,{mockId:cglFullMock.id,title:cglFullMock.title,minutesPerSection});
  };
  if(el('independent-full-mock'))el('independent-full-mock').onclick=()=>{
    const minutesPerSection=Number(el('independent-section-time').value);
    const config=settings({count:100,minutes:minutesPerSection*4,correctMark:2,penalty:.5},cglIndependentMock.questions.length,'Mock');
    start('Mock',cglIndependentMock.questions,config,{mockId:cglIndependentMock.id,title:cglIndependentMock.title,minutesPerSection});
  };
  if(el('independent-full-mock-02'))el('independent-full-mock-02').onclick=()=>{
    const minutesPerSection=Number(el('independent-section-time-02').value);
    const config=settings({count:100,minutes:minutesPerSection*4,correctMark:2,penalty:.5},cglIndependentMock02.questions.length,'Mock');
    start('Mock',cglIndependentMock02.questions,config,{mockId:cglIndependentMock02.id,title:cglIndependentMock02.title,minutesPerSection});
  };
  root.querySelectorAll('[data-mini-mock]').forEach(button=>{
    button.onclick=()=>{
      const item=cglMiniMocks.find(mock=>mock.id===button.dataset.miniMock);
      const config=settings({...cglMockRules,count:item.questions.length},item.questions.length,'Mock');
      start('Mock',item.questions,config,{mockId:item.id,title:item.title});
    };
  });
}
function cglPaperCards(){
  return cglPaperNotices.map(item=>card('SSC CGL '+item.cycle+' · '+item.tier,
    '<p>'+esc(item.key)+' · released '+esc(item.date)+'</p>'+
    (item.examDates?'<p>Exam dates '+esc(item.examDates)+'</p>':'')+
    '<p>'+esc(item.access)+'</p><p><a href="'+esc(item.url)+'">Official SSC release notice</a>'+
    (item.schedule?' · <a href="'+esc(item.schedule)+'">Official SSC exam schedule</a>':'')+'</p>'
  )).join('');
}
function pyq(){const pool=verifiedPyqs().filter(q=>q.examId===examId);root.innerHTML='<h1>Previous year questions</h1><div class="filters">'+examSelect()+'</div><section class="card"><h2>'+esc(currentExam().name)+' PYQ library</h2><p>'+pool.length+' verified, permission-reviewed questions available.</p><p class="notice">Official source notices are listed separately from verified questions.</p><p><a href="'+sources.papers+'">SSC official website</a> · <a href="'+sources.notices+'">Official notices and answer key announcements</a> · <a href="'+sources.syllabus+'">Official syllabus</a></p>'+ (pool.length?setup(pool,'PYQ'):'')+'</section>'+(examId==='cgl'?'<h2>Official paper and answer-key notices ('+cglPaperNotices.length+')</h2><div class="grid">'+cglPaperCards()+'</div>':'');el('exam').onchange=()=>{examId=el('exam').value;pyq();};bindSetup(pool,'PYQ');}
const fullMocks=[cglFullMock,cglIndependentMock,cglIndependentMock02];
let recoveryNotice='';
function removeFullAttempt(){
  try{sessionStorage.removeItem(fullAttemptKey);}catch{/* Storage may be disabled. */}
}
function persistFullAttempt(force=false){
  const s=session;
  if(!s||s.done||!s.context.minutesPerSection||!s.clientAttemptId)return;
  const now=s.now();
  if(!force&&Math.floor(now/1000)===s.savedSecond)return;
  try{
    sessionStorage.setItem(fullAttemptKey,JSON.stringify(encodeFullAttempt(s,now)));
    s.savedSecond=Math.floor(now/1000);
    s.recoveryAvailable=true;
  }catch{
    s.recoveryAvailable=false;
    removeFullAttempt();
  }
  const status=el('recovery-status');
  const message=s.recoveryAvailable?
    'This tab saves your attempt on refresh. The timer keeps running.':
    'Attempt recovery unavailable. Keep this tab open until submission.';
  if(status&&status.textContent!==message)status.textContent=message;
}
function restoreFullAttempt(){
  let raw;
  try{raw=sessionStorage.getItem(fullAttemptKey);}catch{return false;}
  if(!raw)return false;
  let restored;
  try{restored=decodeFullAttempt(JSON.parse(raw),fullMocks);}
  catch{
    removeFullAttempt();
    recoveryNotice='The previous attempt could not be recovered because the saved data or paper changed.';
    return false;
  }
  // A completed attempt may still have a snapshot if the tab closed between
  // writing history and clearing it. Do not score it twice.
  if(loadHistory(localStorage).some(h=>h.clientAttemptId===restored.clientAttemptId)){
    removeFullAttempt();
    return false;
  }
  examId='cgl';
  const {mock,minutes,now,...saved}=restored;
  session={...saved,mode:'Mock',qs:mock.questions,examId,
    config:{count:100,minutes:minutes*4,correctMark:2,penalty:.5},
    context:{mockId:mock.id,title:mock.title,minutesPerSection:minutes},
    now:attemptClock(now),done:false,recoveryAvailable:true};
  if(!session.section){finish('timeout');return true;}
  render();
  ticker=setInterval(refreshClock,250);
  return true;
}
function start(mode,qs,config,context){
  const now=Date.now();
  session={
    marked:new Set(),mode,qs,config,context,examId,answers:{},index:0,
    clientAttemptId:globalThis.crypto?.randomUUID?.(),
    started:now,now:attemptClock(now),deadline:config.minutes?now+config.minutes*60000:null,
    done:false,section:context.minutesPerSection?sectionWindow(now,now,context.minutesPerSection):null
  };
  if(context.minutesPerSection)session.fingerprint=paperFingerprint(qs);
  render();
  if(session.deadline)ticker=setInterval(refreshClock,250);
}
function refreshClock(){
  const s=session;
  if(!s?.deadline||s.done||expired())return;
  const timer=el('timer');
  const seconds=remainingSeconds(s.section?.deadline??s.deadline,s.now());
  const label=timeLabel(seconds);
  if(timer.textContent!==label)timer.textContent=label;
  timer.classList.toggle('urgent',seconds<=60);
  persistFullAttempt();
}
document.addEventListener('visibilitychange',()=>{
  if(!document.hidden)refreshClock();
  else persistFullAttempt(true);
});
window.addEventListener('pageshow',refreshClock);
window.addEventListener('pagehide',()=>persistFullAttempt(true));

function expired(){
  const s=session;
  if(!s||s.done)return true;
  const now=s.now();
  if(s.deadline&&now>=s.deadline){finish('timeout');return true;}
  if(s.section){
    const active=sectionWindow(s.started,now,s.context.minutesPerSection);
    if(!active){finish('timeout');return true;}
    if(active.index!==s.section.index){
      s.section=active;
      s.index=active.first;
      render();
      el('section-status').focus();
      return true;
    }
  }
  return false;
}

function sectionStrip(s){
  if(!s.section)return '';
  const n=s.section.index;
  const items=sectionSummary(s.qs,s.answers,n).map(({subject,state,answered},i)=>
    `<li ${i===n?'aria-current="step"':''}><b>${esc(subject)}</b>
       <small>${state}${i>n?'':` · <span ${i===n?'id="section-count"':''}>${answered}</span>/${sectionSize} answered`}</small></li>`
  ).join('');
  return `<ol class="section-strip" aria-label="Exam sections">${items}</ol>
    <p tabindex="-1" id="section-status" aria-live="polite">Section ${n+1} of 4 · ${esc(s.qs[s.index].subject)} ·
    ${n===3?'The test submits when time runs out.':'The next section opens automatically. You cannot return to this section.'}</p>`;
}
function bindReview(s,first,last,active){
  const toggle=el('mark'), revisit=el('revisit');
  const current=s.index;
  function visibleMarks(){
    return [...s.marked].filter(i=>i>=first&&i<=last).sort((a,b)=>a-b);
  }
  function update(){
    const marked=visibleMarks();
    toggle.setAttribute('aria-pressed',String(s.marked.has(current)));
    revisit.disabled=!marked.length;
    revisit.textContent='Review marked ('+marked.length+')';
    for(const button of root.querySelectorAll('[data-jump]')){
      const index=Number(button.dataset.jump), flagged=s.marked.has(index);
      button.classList.toggle('marked',flagged);
      button.setAttribute('aria-label','Question '+(index+1)+(flagged?', marked for review':''));
    }
  }
  toggle.onclick=()=>{
    if(!active())return;
    if(!s.marked.delete(current))s.marked.add(current);
    update();
    persistFullAttempt(true);
  };
  revisit.onclick=()=>{
    if(!active())return;
    const marked=visibleMarks();
    if(!marked.length)return;
    s.index=marked.find(i=>i>current)??marked[0];
    render();
    root.querySelector('.options input').focus();
  };
  update();
}
function submissionPrompt(s){
  const answered=Object.keys(s.answers).length;
  const prompt=s.section?'Submit the entire simulation and skip all remaining questions?':'Submit this attempt?';
  return prompt+'\n'+answered+' answered · '+(s.qs.length-answered)+' unanswered · '+s.marked.size+' marked for review.\nAll selected answers count, including marked ones.';
}
function render(){
  window.scrollTo(0,0);
  const s=session,index=s.index,q=s.qs[index],a=s.answers[q.id];
  const first=s.section?.first??0,last=s.section?.last??s.qs.length-1;
  const title=s.context.title||exams.find(e=>e.id===s.examId).name+' · '+s.mode;
  const timer=s.deadline?timeLabel(remainingSeconds(s.section?.deadline??s.deadline,s.now())):'Untimed';
  const palette=s.qs.slice(first,last+1).map((item,k)=>{
    const i=first+k;
    return `<button data-jump="${i}" class="${Number.isInteger(s.answers[item.id])?'answered':''}"
      ${i===index?'aria-current="step"':''} aria-label="Question ${i+1}">${i+1}</button>`;
  }).join('');
  root.innerHTML=`<h2>${esc(title)}</h2>
    <div class="exam-bar"><b>Question ${index+1} of ${s.qs.length}</b>
      <span>${s.section?'Section time ':''}<strong id="timer" role="timer">${timer}</strong></span></div>
    ${sectionStrip(s)}
    ${s.section?'<p id="recovery-status" class="muted" role="status"></p>':''}
    <p class="muted">+${s.config.correctMark} correct / −${s.config.penalty} incorrect ·
      <span id="answer-count">${Object.keys(s.answers).length}</span> answered of ${s.qs.length}</p>
    <div class="row"><button type="button" class="secondary" id="revisit"></button>
      <button type="button" class="secondary" id="unanswered">Next unanswered</button>
      <small>★ Marked · ✓ Answered</small></div>
    <div class="palette" aria-label="Question navigation">${palette}</div>
    <section class="card">${badge(q)}<span class="pill">${esc(q.subject)} · ${esc(q.chapter)} · ${esc(q.topic)}</span>
      <h2>${esc(q.text)}</h2>
      <fieldset class="options"><legend>Choose one answer</legend>
      ${q.options.map((o,i)=>`<label class="option"><input type="radio" name="answer" value="${i}" ${a===i?'checked':''}>${esc(o)}</label>`).join('')}
      </fieldset>
      <div id="feedback" aria-live="polite"></div>
      <div class="row"><button class="secondary" id="prev" ${index===first?'disabled':''}>Previous</button>
        <button type="button" class="secondary" id="mark">Mark for review</button>
        <button class="secondary" id="clear">Clear answer</button>
        ${s.mode!=='Mock'?'<button class="secondary" id="check">Check answer</button>':''}
        <button id="next" ${s.section&&index===last?'disabled':''}>${s.section&&index===last?'Wait for section timer':index===last?'Finish':'Next'}</button>
      </div></section>
    <p><button class="secondary" id="submit">${s.section?'Submit entire test':'Submit attempt'}</button></p>`;

  // A queued event from an old view must never modify a closed section.
  persistFullAttempt(true);
  if(s.section&&!s.clientAttemptId)el('recovery-status').textContent='Attempt recovery unavailable. Keep this tab open until submission.';
  const view=el('answer-count');
  const active=()=>session===s&&view.isConnected&&!expired();
  bindReview(s,first,last,active);
  const jump=i=>{
    if(!active()||i<first||i>last)return;
    s.index=i;
    render();
  };
  const findNext=()=>nextUnanswered(s.qs,s.answers,index,s.section);
  el('unanswered').disabled=findNext()<0;
  el('unanswered').onclick=()=>jump(findNext());
  root.querySelectorAll('[data-jump]').forEach(b=>b.onclick=()=>jump(Number(b.dataset.jump)));
  root.querySelectorAll('input').forEach(i=>i.onchange=()=>{
    if(!active())return;
    s.answers[q.id]=Number(i.value);
    el('feedback').textContent='';
    root.querySelector('[data-jump="'+index+'"]').classList.add('answered');
    view.textContent=Object.keys(s.answers).length;
    if(s.section)el('section-count').textContent=sectionSummary(s.qs,s.answers,s.section.index)[s.section.index].answered;
    el('unanswered').disabled=findNext()<0;
    persistFullAttempt(true);
  });
  el('prev').onclick=()=>jump(index-1);
  el('clear').onclick=()=>{if(active()){delete s.answers[q.id];render();}};
  if(el('check'))el('check').onclick=()=>{
    if(!active())return;
    const v=s.answers[q.id];
    el('feedback').innerHTML=v===undefined?'<p>Select an answer.</p>':'<p class="feedback">'+(v===q.answer?'Correct':'Incorrect')+' — '+esc(q.explanation)+'</p>';
  };
  const submit=()=>{
    if(!active())return;
    const confirmed=confirm(submissionPrompt(s));
    if(active()&&confirmed)finish('submitted');
  };
  el('next').onclick=()=>!s.section&&index===last?submit():jump(index+1);
  el('submit').onclick=submit;
}
function table(rows,topics=false){if(!rows.length)return '<p class="empty">No detailed data for this period.</p>';return '<div class="tablewrap"><table><thead><tr><th>'+(topics?'Topic':'Subject')+'</th><th>Correct</th><th>Incorrect</th><th>Skipped</th><th>Accuracy</th></tr></thead><tbody>'+rows.map(x=>'<tr><td>'+esc(topics?x.subject+' / '+x.topic:x.subject)+'</td><td>'+x.correct+'</td><td>'+x.incorrect+'</td><td>'+x.unanswered+'</td><td>'+(x.accuracy===null||(!x.correct&&!x.incorrect)?'—':x.accuracy+'%')+'</td></tr>').join('')+'</tbody></table></div>';}
function finish(reason){const s=session;if(!s||s.done)return;s.done=true;clearInterval(ticker);const r=score(s.qs,s.answers,s.config.correctMark,s.config.penalty);const subjects=subjectStats(s.qs,s.answers,s.config.correctMark,s.config.penalty),topics=topicStats(s.qs,s.answers);const end=Math.min(s.now(),s.deadline||Infinity);const entry={solvedIds:s.mode==='Practice'?s.qs.filter(q=>s.answers[q.id]===q.answer).map(q=>q.id):[],title:s.context.title||s.context.topic||s.context.chapter||s.context.subject||s.mode,clientAttemptId:s.clientAttemptId,mode:s.mode,mockId:s.context.mockId,examId:s.examId,date:new Date().toISOString(),elapsedSeconds:Math.max(0,Math.floor((end-s.started)/1000)),config:s.config,reason,subjects,topics,...r};const saved=(s.context.minutesPerSection&&s.clientAttemptId&&loadHistory(localStorage).some(h=>h.clientAttemptId===s.clientAttemptId))||saveHistory(localStorage,entry);if(s.context.minutesPerSection)removeFullAttempt();root.innerHTML='<h1>Attempt complete</h1><p class="result">'+Math.round(100*r.marks/r.max)+'% · '+(r.marks>=.8*r.max?'Excellent work!':r.marks>=.5*r.max?'Good progress. Review the misses below.':'Try the explanations below, then practise again.')+'</p><p>'+ (reason==='timeout'?'Time expired — automatically submitted.':'Attempt submitted.')+'</p><div class="grid">'+stat('Score',r.marks+' / '+r.max)+stat('Accuracy',r.attempted?r.accuracy+'%':'—')+stat('Correct / incorrect / skipped',r.correct+' / '+r.incorrect+' / '+r.unanswered)+stat('Time spent',timeLabel(entry.elapsedSeconds))+'</div><h2>Subject breakdown</h2>'+table(subjects)+'<h2>Topic breakdown</h2>'+table(topics,true)+'<h2>Answer review</h2><section class="card">'+s.qs.map(q=>'<article class="review">'+badge(q)+'<strong>'+esc(q.text)+'</strong><p>Your answer: '+esc(q.options[s.answers[q.id]]??'Skipped')+' · Correct: '+esc(q.options[q.answer])+'</p><p>'+esc(q.explanation)+'</p>'+(q.source?'<a href="'+esc(q.source)+'">Source '+esc(q.factDate||'')+'</a>':'')+'</article>').join('')+'</section><p>'+(saved?'Attempt saved on this browser.':'Local storage unavailable.')+'</p><a class="button" href="#progress">View analytics</a>';root.focus();window.scrollTo(0,0);}
function weakPracticeCards(history){
  const recommendations=exams.flatMap(exam=>summarize(history,'all',Date.now(),exam.id).weak.map(row=>{
    const {subject,chapter,topic}=row;
    if(!syllabus[subject]?.[chapter]?.includes(topic))return null;
    const count=selectQuestions(exam.id,{subject,chapter,topic}).length;
    return count?{...row,exam,count}:null;
  }).filter(Boolean)).sort((a,b)=>a.accuracy-b.accuracy||b.incorrect-a.incorrect).slice(0,5);
  if(!recommendations.length)return '<p class="muted">No matching weak-topic practice available for this period yet.</p>';
  return '<div class="grid">'+recommendations.map(row=>{
    const query=new URLSearchParams({exam:row.exam.id,subject:row.subject,chapter:row.chapter,topic:row.topic});
    return card(row.exam.name+' · '+row.topic,'<p>'+esc(row.subject+' / '+row.chapter)+'</p><p>'+esc(row.accuracy)+'% accuracy · '+row.incorrect+' incorrect · '+row.count+' practice questions</p><a class="button" href="#practice?'+esc(query.toString())+'">Practice '+esc(row.topic)+'</a>');
  }).join('')+'</div>';
}
function studyPlanCards(history,now){
  const exam=exams.find(e=>e.id===(progressExam||examId));
  const plan=buildStudyPlan(history,exam.id,{period:'all',now});
  return '<section class="card" id="study-plan"><h2>Seven-day study plan · '+esc(exam.name)+'</h2><p class="muted">Suggestions use the selected period and exam; when All exams is selected, the plan uses your current practice exam. One topic per day, up to 10 available questions. This is a local recommendation, not a saved schedule or mastery prediction.</p>'+
    (plan.length?'<ol>'+plan.map(row=>{
      const query=new URLSearchParams({exam:row.examId,subject:row.subject,chapter:row.chapter,topic:row.topic});
      const detail=row.attempted?row.accuracy+'% accuracy from '+row.attempted+' recorded answers':'No recorded answers in this period';
      return '<li><strong>'+esc(row.topic)+'</strong> · '+esc(row.subject)+'<p>'+esc(row.reason)+' · '+esc(detail)+' · '+row.target+' suggested questions</p><a href="#practice?'+esc(query.toString())+'">Start day '+row.day+' practice</a></li>';
    }).join('')+'</ol>':'<p>No eligible practice topics are available.</p>')+'</section>';
}
function bindLocalDataControls(){
 const status=el('local-data-status');
 el('export-local-history').onclick=()=>{
  try{
   // A storage permission failure must not be described as a successful backup.
   localStorage.getItem('govprep.history.v1');
   const backup=localHistoryExport(localStorage);
   const url=URL.createObjectURL(new Blob([JSON.stringify(backup,null,2)],{type:'application/json'}));
   const link=document.createElement('a');link.href=url;link.download='govprep-local-history.json';document.body.append(link);link.click();link.remove();
   setTimeout(()=>URL.revokeObjectURL(url),1000);
   status.textContent='Export requested for '+backup.attempts.length+' local attempts.';
  }catch{status.textContent='Could not export local history.';}
 };
 el('clear-local-history').onclick=()=>{
  if(!confirm('Delete all local practice and mock history on this browser, across all exams? Export a copy first if needed. Ranked and account records are not affected.'))return;
  if(!clearLocalHistory(localStorage)){status.textContent='Could not delete local history.';return;}
  progress();el('local-data-status').textContent='Local history deleted.';el('clear-local-history').focus();
 };
}
function progress(){closeLearning?.();closeLearning=null;const history=loadHistory(localStorage);const now=Date.now();const data=summarize(history,period,now,progressExam);root.innerHTML='<h1>Performance analytics</h1><p class="muted">Local browser data only; weeks start Monday, months use your device calendar. Repeated attempts count as separate answers. No national rankings yet.</p><div class="filters">'+choose('period','Time period',[['today','Today'],['yesterday','Yesterday'],['week','This week'],['lastWeek','Last week'],['month','This month'],['year','This year'],['lastYear','Last year'],['all','All time']],period)+choose('filterExam','Examination',[['','All exams'],...exams.map(e=>[e.id,e.name])],progressExam)+'</div><div class="grid">'+stat('Attempts',data.attempts)+stat('Questions attempted',data.attempted)+stat('Correct',data.correct)+stat('Incorrect',data.incorrect)+stat('Unanswered',data.unanswered)+stat('Weighted accuracy',data.accuracy===null?'—':data.accuracy+'%')+stat('Recorded study time',timeLabel(data.elapsedSeconds))+'</div><p class="muted">Detailed answer counts available for '+data.detailedAttempts+' of '+data.attempts+' attempts; recorded time for '+data.timedAttempts+'. Older attempts may lack breakdowns.</p><h2>Subject performance</h2>'+table(data.subjects)+'<h2>Weak topics — practice again</h2>'+weakPracticeCards(data.history)+table(data.weak,true)+studyPlanCards(data.history,now)+'<section class="card" id="learning-sync"></section><h2>All topic performance</h2>'+table(data.topics,true)+'<h2>Attempt history</h2>'+ (data.history.length?data.history.map(h=>card((exams.find(e=>e.id===h.examId)?.name||'Legacy')+' · '+(h.title||h.mode),'<p>'+esc(new Date(h.date).toLocaleString())+' · '+esc(h.marks)+'/'+esc(h.max)+(h.max?' ('+Math.round(100*h.marks/h.max)+'%)':'')+' · '+esc(h.accuracy)+'% accuracy</p>')).join(''):'<p>No attempts yet. <a href="#practice">Start practicing</a>.</p>')+card('Your local study data','<p>Export all local practice and mock summaries across exams, regardless of the selected filter. The file is self-reported, not ranked evidence. Deleting removes this browser’s local history only; it does not delete account or ranked data.</p><div class="row"><button id="export-local-history" class="secondary">Export local history</button><button id="clear-local-history" class="secondary">Delete local history</button></div><p id="local-data-status" role="status" aria-live="polite"></p>');bindLocalDataControls();closeLearning=mountLearningSync(el('learning-sync'),history);el('period').onchange=()=>{period=el('period').value;progress();};el('filterExam').onchange=()=>{progressExam=el('filterExam').value;progress();};}
document.querySelector('.skip-link').addEventListener('click', event=>{event.preventDefault();root.focus();root.scrollIntoView({block:'start'});});
window.addEventListener('hashchange', route);
for (const link of document.querySelectorAll('nav a')) {
  link.addEventListener('click', event => {
    if (link.hash !== location.hash || (session && !session.done)) return;
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    route();
  });
}
route();
