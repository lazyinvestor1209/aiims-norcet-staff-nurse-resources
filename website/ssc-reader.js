/* Explicit opt-in SSC reader adapter. No auto mount; existing workspace stays inactive. */
(function(g){
'use strict';
const S=g.SarkariPeSSCData;
function el(tag,text='',cls=''){const n=document.createElement(tag);n.textContent=text;if(cls)n.className=cls;return n}
function button(label,action){const b=el('button',label,'quiet-action');b.type='button';b.addEventListener('click',action);return b}
async function load(url){const u=new URL(url,location.href);if(u.origin!==location.origin||!u.pathname.endsWith('.json'))throw Error('Expected same-origin SSC JSON');const r=await fetch(u.href,{cache:'no-cache'});if(!r.ok)throw Error('SSC catalog unavailable');return S.validate(await r.json())}
function mountPractice(host,data,chapterId,topicId,difficulty='all'){
 S.validate(data);const reviewed=S.practiceQuestions?S.practiceQuestions(data):data.mocks.length===0&&!data.questions.some(q=>q.purpose==='mock')?data.questions:[];const qs=reviewed.filter(q=>q.chapterId===chapterId&&(!topicId||q.topicId===topicId)&&(difficulty==='all'||q.difficulty===difficulty));host.replaceChildren();host.classList.add('ssc-practice-reader');
 if(!qs.length){host.append(el('p','No reviewed questions available for this selection.','empty-state'));return}
 let visitStart,activeMs;
 function restartClock(){activeMs=0;visitStart=document.hidden?null:performance.now()}
 function checkpoint(){
  const now=performance.now();
  if(visitStart!==null)activeMs+=now-visitStart;
  visitStart=document.hidden?null:now;
 }
 function visibility(){if(!host.isConnected){document.removeEventListener('visibilitychange',visibility);return}checkpoint()}
 document.addEventListener('visibilitychange',visibility);
 let index=0;const previous=new Map(S.practiceRecords(g.localStorage).map(r=>[r.id,r]));let selected=null;
 function render(focus=false){
  const q=qs[index];selected=null;restartClock();
  const head=el('div','','ssc-practice-heading'),title=el('h2','Practice questions'),meta=el('div','','ssc-practice-meta');
  const badge=el('span','','difficulty-label'),icon=el('span','','difficulty-icon');icon.setAttribute('aria-hidden','true');for(let i=0;i<3;i++)icon.append(el('i'));badge.dataset.level=q.difficulty;badge.append(icon,el('span',q.difficulty[0].toUpperCase()+q.difficulty.slice(1)));
  meta.append(el('span','Question '+(index+1)+' / '+qs.length,'ssc-practice-count'),badge);head.append(title,meta);
  const stem=el('h3',q.text,'ssc-question-stem');stem.tabIndex=-1;
  const field=el('fieldset','','ssc-practice-options');field.append(el('legend','Choose one answer'));
  const feedback=el('div','','quiz-feedback ssc-practice-feedback');feedback.setAttribute('role','status');
  const options=[],inputs=[],outcomes=[];
  const actions=el('div','','ssc-practice-actions');
  const check=button('Check answer',()=>{
   if(selected===null||check.disabled)return;
   let saved;try{saved=S.recordPractice(g.localStorage,q,selected)}catch{feedback.dataset.outcome='incorrect';feedback.replaceChildren(el('strong','Could not save your answer on this device. Please try again.'));return}
   previous.set(q.id,saved);feedback.dataset.outcome=saved.correct?'correct':'incorrect';
   options[q.answer].classList.add('correct-choice');outcomes[q.answer].textContent='✓ Correct answer';outcomes[q.answer].hidden=false;
   if(!saved.correct){options[selected].classList.add('wrong-choice');outcomes[selected].textContent='✕ Your answer';outcomes[selected].hidden=false}
   feedback.replaceChildren(el('strong',saved.correct?'Correct':'Incorrect. Correct answer: '+String.fromCharCode(65+q.answer)+'. '+q.options[q.answer]),el('p',q.rationale));
   checkpoint();
   const analysis=g.JustMockAIResultShare;
   analysis?.mountPace?.(feedback,analysis.paceRows([{question:q,untimed:true,baseMs:60000,durationMs:activeMs,outcome:saved.correct?'correct':'incorrect'}])[0]);
   check.disabled=true;inputs.forEach(input=>input.disabled=true);retry.hidden=false;
   g.dispatchEvent(new CustomEvent('ssc-study-progress-change'))
  });check.className='ssc-practice-action';check.disabled=true;
  const retry=button('Try again',()=>{
   restartClock();selected=null;inputs.forEach(input=>{input.disabled=false;input.checked=false});options.forEach(option=>option.classList.remove('correct-choice','wrong-choice'));outcomes.forEach(outcome=>{outcome.hidden=true;outcome.textContent=''});feedback.replaceChildren();delete feedback.dataset.outcome;check.disabled=true;retry.hidden=true;inputs[0].focus()
  });retry.className='ssc-practice-action ssc-practice-secondary';retry.hidden=true;
  q.options.forEach((option,i)=>{
   const label=el('label','','quiz-option'),input=el('input'),outcome=el('span','','ssc-answer-outcome');
   input.type='radio';input.name='ssc-practice-choice';input.value=String(i);input.addEventListener('change',()=>{selected=i;check.disabled=false});outcome.hidden=true;
   label.append(input,el('span',String.fromCharCode(65+i)+'. '+option,'ssc-option-text'),outcome);field.append(label);options.push(label);inputs.push(input);outcomes.push(outcome)
  });
  actions.append(check,retry);const nav=el('div','','ssc-practice-navigation');
  const prev=button('Previous question',()=>{if(index>0){index--;render(true)}}),next=button('Next question',()=>{if(index<qs.length-1){index++;render(true)}});prev.className=next.className='ssc-practice-action';prev.disabled=index===0;next.disabled=index===qs.length-1;nav.append(prev,next);
  host.replaceChildren(head,stem,field,actions,feedback);if(previous.has(q.id))host.append(el('p','Previously practised on '+previous.get(q.id).day+'.','muted ssc-prior-practice'));host.append(nav);if(focus)stem.focus()
 }
 render();
}

const subjectNames={'reasoning':'General Intelligence and Reasoning','general-awareness':'General Awareness','quant':'Quantitative Aptitude','english':'English Comprehension','computer':'Computer'};
const subjectName=id=>subjectNames[id]||id;
const modeName=a=>(a.mode||'strict')==='flexible'?'Flexible timed practice':'Strict exam simulation';
const clockText=ms=>{const n=Math.max(0,Math.ceil((Number(ms)||0)/1000));return Math.floor(n/60)+':'+String(n%60).padStart(2,'0')};
const formatDate=t=>Number.isFinite(t)?new Date(t).toLocaleString('en-IN'):'Date unavailable';
function mountMock(host,data,mockId,storage,options={}){
 const railway=options.family==='railway',S=railway?g.JustMockAIRailwayData:g.SarkariPeSSCData;
 if(!S||railway&&(!options.routes||['paper','attempt','bindAttempt','unavailable'].some(key=>typeof options.routes[key]!=='function')))throw Error('Exam adapter unavailable');
 const routes=railway?options.routes:{paper:(p,m)=>g.SarkariPeExams.sscMockHref(p,m),attempt:(a,known)=>g.SarkariPeExams.writeSSCAttempt(a,false,known),bindAttempt:(a,attempt,known)=>g.SarkariPeExams.bindSSCAttemptLink(a,attempt,known),unavailable:(p,m,known,explicit)=>{const href=known?g.SarkariPeExams.sscMockHref(p,m,true):g.SarkariPeExams.sscSavedHref(p,m,true);if(href)g.SarkariPeExams.writeSSCUnavailable(href,p,m,explicit)}};
 const viewQuestion=q=>railway?S.locale(q,attempt.language):S.questionLocale(q,localeOf(q)),formatScore=x=>railway?S.formatScore(x):String(x),examName=railway?'Railway':'SSC',subject=id=>railway&&id==='science'?'General Science':subjectName(id);
 if(data)S.validate(data);
 host.classList.add('ssc-mock-reader','ssc-practice-reader');
 const m=data?.mocks.find(x=>x.id===mockId),saved=S.load(storage);
 const historyState=()=>S.historyStatus?S.historyStatus(storage):{valid:saved.length,unreadable:0,parseError:false,blockedNewSaves:false};
 const seriesHref=options.seriesHref||g.SarkariPeExams.href(railway?'railway':'ssc','mocks');
 const profileFor=a=>a?.profileSnapshot||S.profiles.find(x=>x.id===a?.profileId);
 const profile=m?S.profiles.find(x=>x.id===m.profileId):null;
 let attempt=null,timer=null,index=0,examUI=null,blocked=false,reviewPage=0,resultPending=false,listeners=false,lastPersistedElapsed=0,lastPersistedIndex=0,stopCalendar=null;
 const visitTracker=g.JustMockAIResultShare?.createQuestionVisitTracker?.();
 const calendar=g.SarkariPePracticeSchedule;
 const allowNew=()=>Boolean(calendar&&m&&calendar.canStart(m.profileId,m.id));
 const CLOCK_SAVE_INTERVAL_MS=10000;
 const questionViews=new Map();
 function localeOf(q){return questionViews.get(q.id)||attempt?.displayLanguage||'en'}
 function localeControl(q,onChange){
  if(railway||!attempt?.displayLanguage)return null;
  if(!S.reviewedHindi(q))return el('span','English Language · English only','ssc-language-only muted');
  const wrap=el('label','','ssc-question-language'),select=el('select');select.setAttribute('aria-label','Question display language');select.dataset.sscQuestionLanguage=q.id;
  for(const [value,label] of [['en','English'],['hi','Hindi (हिन्दी)'],['bilingual_en_hi','English + Hindi']]){const o=el('option',label);o.value=value;select.append(o)}select.value=localeOf(q);wrap.append(el('span','Language'),select);
  select.addEventListener('change',()=>{if(!S.presentationLanguages.includes(select.value))return;questionViews.set(q.id,select.value);onChange();host.querySelector('[data-ssc-question-language="'+q.id+'"]')?.focus({preventScroll:true})});return wrap;
 }
 function noteSaved(){lastPersistedElapsed=Number.isFinite(attempt?.elapsedMs)?attempt.elapsedMs:0;lastPersistedIndex=Number.isInteger(attempt?.lastIndex)?attempt.lastIndex:0}
 const protectedSave=()=>{try{if(attempt.completedAt===null)visitTracker?.checkpoint(attempt.questionTiming,attempt.elapsedMs);S.save(storage,attempt);const stored=S.load(storage).find(a=>a.id===attempt.id);if(!stored)throw Error('Saved attempt unavailable');if(stored.completedAt!==null&&attempt.completedAt===null){attempt=stored;showResult();return false}if(stored.completedAt!==null&&stored.result)attempt=stored;noteSaved();return true}catch(error){const unavailable=typeof error?.message==='string'&&/saved mock history is unavailable|existing data was kept/i.test(error.message),changed=typeof error?.message==='string'&&/another tab|changed|invalid saved|corrupt/i.test(error.message);fail(unavailable?'Saved mock history is unavailable. Existing data was kept. Reopen Resume study before continuing.':changed?'This saved attempt has changed or could not be safely restored. Reopen it from test history before continuing.':'Your test could not be saved on this device. Free some browser storage or allow local storage, then reopen your saved attempt.');return false}};
 const clearTimer=()=>{if(timer!==null){g.clearInterval(timer);timer=null}};
 function updateVisit(w,open=true){
  const timing=attempt?.questionTiming;if(!visitTracker||!timing)return;
  visitTracker.checkpoint(timing,w.elapsedMs);
  const q=attempt.questionOrder[index],id=open&&!w.expired&&!w.paused&&document.visibilityState!=='hidden'&&index>=w.first&&index<w.last?q?.id:null;
  if(!id){visitTracker.leave(timing,w.elapsedMs);return}
  if(visitTracker.current()!==id)visitTracker.enter(timing,id,w.elapsedMs,w.elapsedMs+w.sectionRemainingMs);
 }
 function stop(){visitTracker?.leave(attempt?.questionTiming,attempt?.elapsedMs);stopCalendar?.();stopCalendar=null;g.SarkariPeExamInstructions?.dismissAction?.(host);g.SarkariPeExamInstructions?.endSession?.();clearTimer();if(listeners){document.removeEventListener('visibilitychange',onVisibility);g.removeEventListener('pagehide',onLeave);listeners=false}}
 function fail(message){blocked=true;stop();examUI=null;const messageNode=el('p',message,'ssc-mock-error');messageNode.setAttribute('role','alert');host.replaceChildren(el('h2','Test unavailable'),messageNode,backLink())}
 function backLink(label='Back to Mock Series'){const a=el('a',label,'panel-text-link ssc-mock-back exam-result-back');a.href=seriesHref;return a}
 function action(label,fn,secondary=false){const b=button(label,fn);b.className='ssc-practice-action'+(secondary?' ssc-practice-secondary':' exam-action-accent');return b}
 function saveAndLeave(){if(blocked||!attempt)return;if(attempt.completedAt===null){const w=S.attemptWindow(attempt,Date.now());updateVisit(w,false)}if(protectedSave()){stop();g.location.assign(seriesHref)}}
 function clockNeedsSave(w,force=false){
  // Real mutations persist immediately; this only throttles timer-only writes.
  // A paused timer has no additional elapsed floor to checkpoint.
  return Number.isFinite(w?.elapsedMs)&&w.elapsedMs>lastPersistedElapsed&&(force||w.elapsedMs-lastPersistedElapsed>=CLOCK_SAVE_INTERVAL_MS)
 }
 function onVisibility(){if(host.isConnected&&attempt&&attempt.completedAt===null)tick(true)}
 function onLeave(){if(host.isConnected&&attempt&&attempt.completedAt===null&&!blocked){try{const now=Date.now(),w=S.attemptWindow(attempt,now);updateVisit(w,false);if(w.expired){S.finish(attempt,now);S.save(storage,attempt);noteSaved()}else if(clockNeedsSave(w,true)||attempt.lastIndex!==lastPersistedIndex){S.save(storage,attempt);noteSaved()}}catch{/* On unload, leave stored data intact if another tab changed it. */}}stop()}
 // The shared workspace re-mounts the saved reader on persisted pageshow.
 // Dispose the previous reader here instead of retaining stale attempt listeners.
 function attach(){if(!listeners){document.addEventListener('visibilitychange',onVisibility);g.addEventListener('pagehide',onLeave);listeners=true}}
 function attemptLink(a){return g.SarkariPeExams.sscAttemptHref(a)}
 function checkAttempt(a){
  const p=profileFor(a);return (!railway||S.validAttempt(a))&&a&&p&&p.id===a.profileId&&Array.isArray(p.counts)&&Array.isArray(p.subjects)&&Array.isArray(p.mins)&&Array.isArray(p.qualifying)&&a.family===(railway?'railway':'ssc')&&a.schema===1&&a.mockId===mockId&&Array.isArray(a.questionOrder)&&a.questionOrder.length===p.counts.reduce((n,x)=>n+x,0)&&a.questionOrder.every(q=>q&&typeof q.id==='string'&&typeof q.text==='string'&&Array.isArray(q.options)&&q.options.length===4&&Number.isInteger(q.answer)&&q.answer>=0&&q.answer<4&&typeof q.rationale==='string')&&a.answers&&Array.isArray(a.marked);
 }
 function setAttempt(a,newRoute=false){
  if(!checkAttempt(a)){fail('This saved attempt could not be restored. Its stored record has not been changed.');return}
  attempt=a;index=Number.isInteger(a.lastIndex)?a.lastIndex:0;reviewPage=0;noteSaved();
  if(a.completedAt===null&&(!a.questionTiming||a.questionTiming.version!==1||!a.questionTiming.questionMs||typeof a.questionTiming.questionMs!=='object'))a.questionTiming={version:1,partial:true,questionMs:{}};
  routes.attempt(a,Boolean(data||options.knownPaper));
  if(a.completedAt!==null){showResult();return}
  attach();displayExam(undefined,true);
 }
 function showResult(){
  if(resultPending||blocked||!attempt)return;
  const justCompleted=attempt.completedAt===null;
  if(justCompleted){try{updateVisit(S.attemptWindow(attempt,Date.now()),false)}catch{fail('The saved timer could not be restored.');return}}
  stop();examUI=null;
  let score;try{
   if(justCompleted){score=S.finish(attempt,Date.now());if(!protectedSave())return;score=attempt.result||score}
   else{attempt=JSON.parse(JSON.stringify(attempt));score=attempt.result||S.finish(attempt,attempt.completedAt)}
   routes.attempt(attempt,Boolean(data||options.knownPaper));
  }catch{fail('This result could not be read. Your stored attempt is unchanged.');return}
  if(justCompleted&&g.SarkariPeExamInstructions?.completedAction){
   const id=attempt.id;resultPending=true;host.replaceChildren(el('p','Test completed. Your results are ready.','ssc-mock-completion-pending'));
   g.SarkariPeExamInstructions.completedAction({owner:host}).then(()=>{resultPending=false;if(!blocked&&host.isConnected&&attempt?.id===id)renderResult(score,true)});return
  }
  renderResult(score)
 }
 function renderResult(score,fresh=false){
  const box=el('section','','ssc-mock-result exam-result-surface');box.id='ssc-mock-result';const p=profileFor(attempt),grouped=Boolean(p.timedWindows),combined=grouped&&attempt.mode==='flexible',maximum=p.counts.reduce((n,c,i)=>n+(!combined&&p.qualifying.includes(p.subjects[i])?0:c*p.mark),0);
  if(fresh)g.JustMockAICelebrate?.(document.body,score.score,maximum);
  const header=el('header','','ssc-mock-result-heading'),copy=el('div'),resultTitle=el('h2',railway?(attempt.mockTitle||attempt.title||m?.title||attempt.mockId):(g.SarkariPeExamInstructions?.sscMockTitle?.(attempt.profileId,attempt.mockId)||'SSC saved full mock'));resultTitle.tabIndex=-1;copy.append(el('p','Test Completed','exam-result-kicker'),resultTitle,el('p',modeName(attempt)+' · '+formatDate(attempt.completedAt),'muted'));const ratingUI=g.SarkariPeExamInstructions,difficulty=ratingUI?.mockDifficultyBadge?.(railway?(data&&m?m.mockDifficulty??null:null):ratingUI.mockDifficultyForSSCResult?.(data,m,profile,attempt)??null);if(difficulty)copy.append(difficulty);header.append(copy,backLink());box.append(header);
  const totals=el('div','','ssc-mock-result-grid');
  const metric=(label,value,kind='')=>{const item=el('div','','ssc-mock-metric '+kind);item.append(el('span',label),el('strong',String(value)));return item};
  const right=score.right??score.sections.reduce((n,x)=>n+x.right,0),wrong=score.wrong??score.sections.reduce((n,x)=>n+x.wrong,0),blank=score.blank??score.sections.reduce((n,x)=>n+x.blank,0),elapsed=score.elapsedMs??attempt.elapsedMs??Math.max(0,attempt.completedAt-attempt.startedAt);
  box.dataset.score=String(score.score);box.dataset.right=String(right);box.dataset.wrong=String(wrong);box.dataset.blank=String(blank);
  totals.append(metric(grouped?(combined?'Combined practice score':'Session II merit practice score'):'Score',formatScore(score.score)+' / '+maximum),metric('Correct',right,'ssc-good'),metric('Incorrect',wrong,'ssc-bad'),metric('Unanswered',blank),metric('Time used',Number.isFinite(elapsed)?clockText(elapsed):'Unavailable'),metric('Accuracy',right+wrong?Math.round(100*right/(right+wrong))+'%':'—'));box.append(totals);
  box.append(el('p','Independent practice result. No official rank, percentile or qualification is calculated.','muted'));
  if(!railway)g.JustMockAIResultShare?.mount(box,{completed:Number.isFinite(attempt.completedAt)&&attempt.completedAt>0,title:g.SarkariPeExamInstructions?.sscMockTitle?.(attempt.profileId,attempt.mockId)||'SSC saved full mock',expectedQuestions:p.counts.reduce((n,c)=>n+c,0),mode:attempt.mode==='flexible'?'flexible':'strict',score:score.score,maximum,correct:right,wrong,unanswered:blank,durationMs:score.elapsedMs??attempt.elapsedMs,scoreLabel:grouped?(combined?'Combined practice score':'Session II merit practice score'):'Score'});
  const timing=attempt.questionTiming,windows=S.windows(p),pace=attempt.mode==='flexible'||railway?p.minutes*60000/attempt.questionOrder.length:null;
  const rows=attempt.questionOrder.map((q,i)=>{let group=0,budgetMs=pace;if(budgetMs===null){let end=0;for(const w of windows){const n=S.windowCount(p,w);end+=n;if(i<end){group=end;budgetMs=w.minutes*60000/n;break}}}const answer=attempt.answers[q.id];return {number:i+1,outcome:answer===undefined?'unanswered':answer===q.answer?'correct':'incorrect',durationMs:timing?.questionMs?.[q.id],question:q,group,baseMs:budgetMs}});
  const targets=g.JustMockAIResultShare?.paceRows?.(rows)||[];
  g.JustMockAIResultShare?.mountTimeWaste?.(box,targets,timing?.partial,index=>{
   reviewPage=Math.floor(index/pageSize);drawReview();
   return list.children[index%pageSize];
  });
  const sections=el('div','','ssc-mock-section-results');sections.append(el('h3','Subject performance'));
  if(grouped){const sessionMarks=S.windows(p).map(w=>({w,score:score.sections.filter(r=>w.subjects.includes(r.subject)).reduce((n,r)=>n+r.score,0),max:S.windowCount(p,w)*p.mark}));for(const x of sessionMarks)sections.append(el('p',x.w.label+' · '+x.score+' / '+x.max+(x.w.subjects.every(id=>p.qualifying.includes(id))?' · qualifying practice':' · merit practice'),'muted'));sections.append(el('p','Practice marks only; no official qualification, cutoff or national rank is calculated.','muted'));}
  for(const r of score.sections){const row=el('div','','ssc-mock-section-result'),copy=el('div');copy.append(el('strong',subject(r.subject)),el('small',r.right+' correct · '+r.wrong+' incorrect · '+r.blank+' unanswered'+(r.qualifying?' · Qualifying module':''),'muted'));row.append(copy,el('strong',formatScore(r.score)));sections.append(row)}box.append(sections);
  const review=el('section','','ssc-mock-review');review.append(el('h3','Review answers'));if(railway){const label=el('label','Review language '),select=languageSelector(attempt.language);label.append(select);select.addEventListener('change',()=>{attempt.language=select.value;drawReview()});review.append(label)}const list=el('div','','ssc-mock-review-list'),pager=el('div','','ssc-mock-pagination'),pageLabel=el('span','','muted');pageLabel.setAttribute('aria-live','polite');const prev=action('Previous review page',()=>{reviewPage--;drawReview()},true),next=action('Next review page',()=>{reviewPage++;drawReview()});pager.append(prev,pageLabel,next);review.append(pager,list);box.append(review);host.replaceChildren(box);
  const pageSize=5;
  function drawReview(){
   const pageCount=Math.max(1,Math.ceil(attempt.questionOrder.length/pageSize));reviewPage=Math.min(pageCount-1,Math.max(0,reviewPage));list.replaceChildren();
   attempt.questionOrder.slice(reviewPage*pageSize,(reviewPage+1)*pageSize).forEach((q,i)=>{
    const answer=attempt.answers[q.id],card=el('article','','ssc-mock-review-card'),status=answer===undefined?'Unanswered':answer===q.answer?'Correct':'Incorrect',head=el('div','','ssc-mock-review-header');
    head.append(el('strong','Question '+(reviewPage*pageSize+i+1)),el('span',status,'ssc-mock-review-status'));head.dataset.outcome=answer===undefined?'blank':answer===q.answer?'correct':'incorrect';const localized=viewQuestion(q);card.append(head);const language=localeControl(q,drawReview);if(language)card.append(language);card.append(el('h4',localized.text,railway?'':'ssc-language-copy'));
    g.JustMockAIResultShare?.mountPace?.(card,targets[reviewPage*pageSize+i],targets);
    const choices=el('ol','','ssc-mock-review-options');choices.type='A';
    localized.options.forEach((opt,j)=>{const row=el('li',String.fromCharCode(65+j)+'. '+opt,railway?'':'ssc-language-copy');if(j===q.answer){row.classList.add('correct-choice');row.append(el('strong',j===answer?'✓ Your answer · Correct':'✓ Correct answer','ssc-answer-outcome'))}else if(j===answer){row.classList.add('wrong-choice');row.append(el('strong','✕ Your answer','ssc-answer-outcome'))}choices.append(row)});card.append(choices);
    const details=el('details','','ssc-mock-explanation');details.append(el('summary','Show explanation'),el('p',localized.rationale,railway?'':'ssc-language-copy'));card.append(details);list.append(card)
   });
   prev.disabled=reviewPage===0;next.disabled=reviewPage>=pageCount-1;pageLabel.textContent='Page '+(reviewPage+1)+' of '+pageCount;
  }
  drawReview();resultTitle.focus();
 }
 function tick(forceClock=false){
  if(blocked||!attempt||!host.isConnected){stop();return}
  if(attempt.completedAt!==null){showResult();return}
  let w;try{w=S.attemptWindow(attempt,Date.now())}catch{fail('The saved timer is invalid. The stored attempt has not been deleted.');return}
  updateVisit(w);
  if(w.expired){showResult();return}
  if(!examUI||examUI.section!==w.section||examUI.paused!==w.paused||index<w.first||index>=w.last){displayExam(w,true);return}
  updateTimers(w);if(clockNeedsSave(w,forceClock)&&!protectedSave())return;
 }
 function updateTimers(w){
  const overall=clockText(w.remainingMs);
  if(examUI.overall.textContent!==overall)examUI.overall.textContent=overall;
  if(examUI.sectionTime){const sect=clockText(w.sectionRemainingMs);if(examUI.sectionTime.textContent!==sect)examUI.sectionTime.textContent=sect}
 }
 function displayExam(initial,forceClock=false){
  clearTimer();if(!attempt||blocked)return;let w;try{w=initial||S.attemptWindow(attempt,Date.now())}catch{fail('The saved timer could not be restored.');return}
  if(w.expired||attempt.completedAt!==null){showResult();return}
  g.SarkariPeExamInstructions?.beginSession?.();if(w.paused)g.SarkariPeExamInstructions?.stopCamera?.();
  const oldUI=examUI,sectionChanged=Boolean(oldUI&&oldUI.section!==w.section);
  if(index<w.first||index>=w.last)index=w.first;
  attempt.lastIndex=index;updateVisit(w);
  const p=profileFor(attempt),strict=(attempt.mode||'strict')==='strict',ws=S.windows(p),grouped=Boolean(p.timedWindows),windowName=w=>grouped?w.label+' · '+w.subjects.map(subjectName).join(' + '):subjectName(w.subjects[0]),shell=el('section','','ssc-mock-exam');shell.dataset.sscMode=strict?'strict':'flexible';
  const header=el('header','','ssc-mock-header'),title=el('div','','ssc-mock-header-copy');title.append(el('p',modeName(attempt),'kicker'),el('h2',railway?(attempt.mockTitle||attempt.title||m?.title||attempt.mockId):(g.SarkariPeExamInstructions?.sscMockTitle?.(attempt.profileId,attempt.mockId)||'SSC saved full mock')),el('p',railway?'One overall 90-minute timer · All questions available':strict?(grouped?'Session ':'Section ')+(w.section+1)+' of '+ws.length+' · '+windowName(ws[w.section]):'All sections available in flexible practice','muted'));header.append(title);
  const clockGroup=el('div','','ssc-mock-clocks');
  function makeClock(label,id){const item=el('div','','ssc-mock-clock'),time=el('strong');time.id=id;time.setAttribute('role','timer');time.setAttribute('aria-label',label);time.setAttribute('aria-live','off');item.append(el('span',label),time);clockGroup.append(item);return time}
  const overall=makeClock('Total remaining','ssc-mock-timer'),sectionTime=strict&&!railway?makeClock(grouped?'Session remaining':'Section remaining','ssc-mock-section-timer'):null;header.append(clockGroup);shell.append(header);
  if(sectionChanged){const announcement=el('p',(grouped?'Session ':'Section ')+(w.section+1)+' opened: '+windowName(ws[w.section])+'.','muted ssc-mock-section-status');announcement.setAttribute('role','status');shell.append(announcement)}
  const body=el('div','','ssc-mock-layout'),question=el('section','','ssc-mock-question-pane'),aside=el('aside','','ssc-mock-palette-pane');
  const guest=g.SarkariPeExamInstructions?.guest?.(!w.paused);if(guest)aside.append(guest);
  const focusControls=g.SarkariPeExamInstructions?.focusControls?.();if(focusControls)header.append(focusControls);
  const sectionStatus=el('p',railway?'Navigate freely across all 100 questions.':strict?(grouped?'Both subjects in the current session are available. Earlier sessions stay locked.':'Only the current timed section is available. Earlier sections stay locked.'):'Navigate freely; pause and resume explicitly.','muted ssc-mock-section-status');
  const paletteDetails=g.SarkariPeExamInstructions?.paletteDisclosure?.('Question navigator')||el('details');if(!paletteDetails.children.length){paletteDetails.open=true;paletteDetails.append(el('summary','Question navigator'))}paletteDetails.append(sectionStatus);
  const legend=el('div','','ssc-mock-legend');for(const [name,state] of [['Unanswered','blank'],['Answered','answered'],['Marked','marked']]){const item=el('span',name);item.dataset.state=state;legend.append(item)}paletteDetails.append(legend);
  const palette=el('nav','','ssc-mock-palette');palette.setAttribute('aria-label',strict&&!railway?(grouped?'Current session questions':'Current section questions'):'All questions');
  const paletteButtons=new Map();
  for(let j=w.first;j<w.last;j++){const b=button(String(j+1),()=>go(j));b.className='ssc-mock-number';b.dataset.questionIndex=String(j);paletteButtons.set(j,b);palette.append(b)}
  const totals=el('p','','muted ssc-mock-palette-total');paletteDetails.append(totals,palette);aside.append(paletteDetails);
  const controls=el('div','','ssc-mock-controls');let pauseControl=null;
  if(!strict){const pause=action(w.paused?'Resume Timer':'Pause Timer',()=>{try{const now=Date.now(),current=S.attemptWindow(attempt,now);if(current.expired){showResult();return}updateVisit(current,false);if(current.paused)S.resume(attempt,now);else S.pause(attempt,now);if(protectedSave())displayExam()}catch{fail('Could not update the saved timer.')}},true);pauseControl=pause;controls.append(pause)}
  controls.append(action('Save and Leave',saveAndLeave,true),action('Submit Test',submitTest));aside.append(controls);
  if(w.paused){const notice=el('p','Paused. Resume the timer to answer or navigate.','ssc-mock-pause-note');notice.setAttribute('role','status');shell.append(notice)}
  body.classList.add('exam-simulator-columns');g.SarkariPeExamInstructions?.decorateSimulator?.(shell,header,question,aside);
  body.append(question,aside);shell.append(body);host.replaceChildren(shell);examUI={section:w.section,paused:w.paused,window:w,overall,sectionTime,question,paletteButtons,totals,shell};
  paintQuestion(!oldUI||sectionChanged?'scroll':false);if(oldUI&&oldUI.paused!==w.paused)pauseControl?.focus({preventScroll:true});updateTimers(w);if((attempt.lastIndex!==lastPersistedIndex||clockNeedsSave(w,forceClock))&&!protectedSave())return;timer=g.setInterval(tick,1000);
 }
 async function submitTest(){
  if(blocked||resultPending||!attempt||attempt.completedAt!==null)return;
  const I=g.SarkariPeExamInstructions,id=attempt.id;if(!I?.confirmAction)return;
  const accepted=await I.confirmAction({owner:host,title:'Submit Test?',message:'Your test will end. Answers and explanations will become available. Unanswered questions receive zero.',confirmLabel:'Submit Test'});
  if(!accepted||blocked||!host.isConnected||attempt?.id!==id||attempt.completedAt!==null)return;
  try{S.attemptWindow(attempt,Date.now());showResult()}catch{fail('The saved timer could not be restored.')}
 }
 function go(j){
  if(blocked||!attempt)return;
  let w;try{w=S.attemptWindow(attempt,Date.now())}catch{fail('The saved timer could not be restored.');return}
  if(w.expired){showResult();return}if(w.paused)return;
  if(w.section!==examUI.section){displayExam(w,true);return}
  if(!S.canUse(attempt,j,Date.now()))return;
  updateVisit(w,false);index=j;attempt.lastIndex=j;updateVisit(w);if(protectedSave())paintQuestion(true)
 }
 function refreshChoices(){
  if(!examUI)return;
  const q=attempt.questionOrder[index],answer=attempt.answers[q.id],marked=attempt.marked.includes(q.id);
  for(const input of examUI.question.querySelectorAll('input[name=ssc-mock-choice]'))input.checked=Number(input.value)===answer;
  if(examUI.clear)examUI.clear.disabled=examUI.paused||answer===undefined;
  if(examUI.mark){examUI.mark.textContent=marked?'Remove Review Mark':'Mark for Review';examUI.mark.setAttribute('aria-pressed',String(marked))}
  for(const [j,b] of examUI.paletteButtons){const x=attempt.questionOrder[j],answered=attempt.answers[x.id]!==undefined,isMarked=attempt.marked.includes(x.id);
   b.dataset.state=isMarked?'marked':answered?'answered':'blank';b.dataset.answered=String(answered);b.dataset.marked=String(isMarked);b.disabled=examUI.paused;
   b.setAttribute('aria-label','Question '+(j+1)+(answered?', answered':', unanswered')+(isMarked?', marked for review':''));if(j===index)b.setAttribute('aria-current','true');else b.removeAttribute('aria-current')
  }
  examUI.totals.textContent=Object.keys(attempt.answers).length+' of '+attempt.questionOrder.length+' answered · '+attempt.marked.length+' marked for review';
 }
 function updateAnswer(value){
  if(blocked)return;
  try{const now=Date.now(),w=S.attemptWindow(attempt,now);if(w.expired){showResult();return}if(w.section!==examUI.section){displayExam(w,true);return}if(w.paused||!S.canUse(attempt,index,now)){refreshChoices();return}
   S.choose(attempt,index,value,now);if(value!==null)S.recordMockActivity(storage,attempt,index,now);if(protectedSave()){refreshChoices();if(value!==null)g.dispatchEvent(new CustomEvent('ssc-study-progress-change'))}
  }catch{fail('Could not save this answer. Reopen your saved attempt to continue.')}
 }
 function paintQuestion(focus){
  if(!examUI)return;
  const {question,window:w,shell,paused}=examUI,q=attempt.questionOrder[index],p=profileFor(attempt);
  shell.dataset.sscQuestionIndex=String(index);
  const top=el('div','','ssc-mock-question-heading'),section=p.subjects.find((_,i)=>index<p.counts.slice(0,i+1).reduce((a,b)=>a+b,0));
  top.append(el('span','Question '+(index+1)+' / '+attempt.questionOrder.length,'ssc-practice-count'),el('span',subject(section)||'Current section','muted'));
  // Difficulty is intentionally not disclosed while a simulated exam is active.
  const localized=viewQuestion(q),stem=el('h3',localized.text,'ssc-question-stem ssc-mock-stem'+(railway?'':' ssc-language-copy'));stem.tabIndex=-1;
  const options=el('fieldset','','ssc-practice-options');options.append(el('legend','Choose one answer'));options.disabled=paused;
  localized.options.forEach((opt,i)=>{const label=el('label','','quiz-option'),input=el('input');input.type='radio';input.name='ssc-mock-choice';input.value=String(i);input.checked=attempt.answers[q.id]===i;input.addEventListener('change',()=>updateAnswer(i));label.append(input,el('span',String.fromCharCode(65+i)+'. '+opt,'ssc-option-text'+(railway?'':' ssc-language-copy')));options.append(label)});
  const actions=el('div','','ssc-practice-actions');const clear=action('Clear Answer',()=>updateAnswer(null),true),mark=action('Mark for Review',()=>{
   try{const now=Date.now(),current=S.attemptWindow(attempt,now);if(current.expired){showResult();return}if(current.section!==examUI.section){displayExam(current,true);return}if(current.paused||!S.canUse(attempt,index,now))return;S.mark(attempt,index,!attempt.marked.includes(q.id),now);if(protectedSave())refreshChoices()}catch{fail('Could not save the review mark.')}
  },true);mark.disabled=paused;examUI.clear=clear;examUI.mark=mark;actions.append(clear,mark);
  const navigation=el('div','','ssc-practice-navigation'),prev=action('Previous Question',()=>go(index-1),true),next=action('Next Question',()=>go(index+1));prev.disabled=paused||index<=w.first;next.disabled=paused||index>=w.last-1;navigation.append(prev,next);
  if(railway){const label=el('label','Question language '),select=languageSelector(attempt.language);label.append(select);select.disabled=paused;select.addEventListener('change',()=>{try{S.setLanguage(attempt,select.value);if(protectedSave())paintQuestion(false)}catch{fail('Could not save the language choice.')}});top.append(label)}
  const language=localeControl(q,()=>paintQuestion(false));question.replaceChildren(top,...(language?[language]:[]),stem,options,actions,navigation);refreshChoices();if(focus)stem.focus({preventScroll:focus!=='scroll'})
 }
 let selectedLanguage='';
 function languageSelector(choice){const s=el('select');s.setAttribute('aria-label','Question language');for(const [value,label] of [['','Choose language'],['en','English'],['hi','Hindi'],['bilingual_en_hi','English + Hindi']]){const item=el('option',label);item.value=value;item.disabled=!value;s.append(item)}s.value=choice;return s}
 function openInstructions(){
  if(!allowNew()||railway&&!S.presentationLanguages.includes(selectedLanguage))return;
  if(historyState().blockedNewSaves){fail('Saved mock history is unavailable. Existing data was kept. No new attempt was started.');return}
  const I=g.SarkariPeExamInstructions;if(!I){fail('Test instructions are unavailable. No attempt was started.');return}
  const languages=railway?null:S.mockLanguages(data,m.id),localized=!railway&&languages.length===3,languageNote=localized?'Choose English, Hindi or both. English Language questions remain English-only.':'This practice uses English only.';
  const grouped=Boolean(profile.timedWindows),uniform=!grouped&&profile.counts.every(n=>n===profile.counts[0])&&profile.mins.every(n=>n===profile.mins[0]);const common={stage:m.stage||'Full mock test',questions:profile.questions,minutes:profile.minutes,correctMarks:profile.mark,penalty:profile.penalty,penaltyLabel:grouped?S.penaltySummary(profile,'0',''):undefined,sections:uniform?profile.counts.length:undefined,sectionQuestions:profile.counts[0],sectionMinutes:profile.mins[0],notice:profile.notice,noticeLabel:'Official '+examName+' examination notice',disclaimer:'Independent exam-style practice; not an official '+examName+' examination, rank or qualification.'+(profile.id==='cpo-2026-paper1'?(localized?' Standard-time practice; eligible time accommodations are not simulated.':' English-only, standard-time practice; official language options and eligible time accommodations are not simulated.'):'')};
  const officialRules=grouped?['Official MTS 2025 CBE: two mandatory 45-minute sessions. Session I has 40 questions: Quantitative Aptitude and Reasoning; +3 correct, zero wrong. Session II has 50 questions: General Awareness and English; +3 correct, −1 wrong. Session I is qualifying; Session II is merit-based.','Earlier official sessions cannot be reopened. See the notice for eligibility and language/time accommodations.']:['Official subject windows: '+profile.subjects.map((id,i)=>subjectName(id)+' · '+profile.counts[i]+' questions / '+profile.mins[i]+' min').join('; ')+'.','Marking: +'+profile.mark+' correct; −'+profile.penalty+' incorrect. See the official notice for language and eligible time accommodations.'];
  common.officialRules=railway?['Earlier CEN 09/2025 Level 1 CBT: 100 questions in one 90-minute window; +1 correct, −1/3 incorrect.','Indicative subjects: 25 General Science, 25 Mathematics, 30 Reasoning, 20 General Awareness and Current Affairs. Official eligible time accommodations and other languages are not simulated.']:officialRules;
  const strict={...common,maximumMarksLabel:grouped?S.windows(profile).map(w=>w.label+': '+S.windowCount(profile,w)*profile.mark).join(' · '):undefined,modeLabel:'Strict exam simulation',flexible:false,rules:[(grouped?'Move freely between the two subjects of the active session only. The next session opens when the timer expires; earlier sessions are locked. Standard-time practice.':'Only the active timed section is available. The next section opens automatically; earlier sections cannot be reopened. Standard-time practice.'),'Select one answer or leave it blank. Mark for review without revealing any answer.','Saving and leaving does not pause the timer. Resume your exact saved attempt.','Submit manually or when the overall timer expires; then review answers and explanations.']};
  const flexible={...common,maximumMarksLabel:grouped?(profile.questions*profile.mark)+' combined practice':undefined,modeLabel:'Flexible timed practice',flexible:true,rules:[(grouped?'Move freely between all 90 questions in flexible practice; combined practice out of 270. Session I has no negative marking; Session II deducts 1 per incorrect answer. Session scores are shown separately. This is not official timed-session simulation. Eligible accommodation options are not simulated.':'Move freely between all questions and sections. This mode is flexible practice, not the official sectional exam.'),'Use Pause Timer to pause explicitly, and Resume Timer to continue. Leaving without pausing keeps the clock running.','Choose one answer, clear it or mark it for review. Answers appear only after submission.','Submit manually or when the overall timer runs out.']};
  if(railway){strict.rules[0]='Move freely between all 100 questions during one 90-minute overall timer. Saving and leaving does not pause the timer.';flexible.rules[0]='Move freely between all 100 questions. Flexible practice permits an explicit pause.';common.penaltyLabel='−1/3 wrong';strict.penaltyLabel=common.penaltyLabel;flexible.penaltyLabel=common.penaltyLabel;}
  if(!railway){strict.rules.push(languageNote);flexible.rules.push(languageNote)}
  I.open({languageOptions:languages,preferredLanguage:localized?S.preferredLanguage(storage):'',title:railway?m.title:(I.sscMockTitle?.(m.profileId,m.id)||'SSC full mock'),mockDifficulty:m.mockDifficulty??null,preview:'Free independent 2027 preparation for '+(m.stage||'this exam')+' · '+profile.questions+' questions · '+profile.minutes+' minutes. Choose strict simulation or flexible timed practice on the next step.',master:true,initialMode:'strict',modeOptions:{strict,flexible},savedNotice:'Your saved attempts remain available in test history.',onStart:(mode,language)=>{if(!allowNew()){refreshLock();return}try{const fresh=railway?S.makeAttempt(data,m.id,Date.now(),mode,selectedLanguage):S.makeAttempt(data,m.id,Date.now(),mode,localized?language:'en');fresh.questionTiming={version:1,partial:false,questionMs:{}};attempt=fresh;if(protectedSave()){if(localized)S.rememberLanguage(storage,language);setAttempt(fresh,true)}}catch{fail('Could not start and save a new attempt. No test is available until local storage works.')}}})
 }
 if(options.resultUnavailable){routes.unavailable(options.seriesId,mockId,options.knownPaper,options.explicitUnavailable);fail(historyState().parseError?'Saved mock history is unavailable. Existing data was kept.':'No matching completed result is saved on this device. Open your saved test history.');return stop}
 if(options.attemptId){
  const selected=saved.find(a=>a.id===options.attemptId&&a.mockId===mockId&&a.profileId===options.seriesId);
  if(!selected){fail(historyState().parseError?'Saved mock history is unavailable. Existing data was kept.':'Saved attempt not found on this device.');return stop}setAttempt(selected);return stop
 }
 if(!m||!profile){fail('This mock is not currently published. Open a saved attempt from Resume study if available.');return stop}
 const route=routes.paper(m.profileId,m.id);if(route)g.SarkariPeExams.writeRoute(route,null);
 const top=el('header','','ssc-mock-landing-heading');top.append(backLink(),el('h2',railway?m.title:(g.SarkariPeExamInstructions?.sscMockTitle?.(m.profileId,m.id)||'SSC full mock')),el('p','Free exam-style practice for 2027 · '+profile.questions+' questions · '+profile.minutes+' minutes','muted'));
 const difficultyBadge=g.SarkariPeExamInstructions?.mockDifficultyBadge?.(m.mockDifficulty??null);if(difficultyBadge)top.append(difficultyBadge);
 const facts=el('div','','ssc-mock-landing-facts');facts.append(el('span','+'+profile.mark+' correct'),el('span',railway?'−1/3 incorrect':profile.timedWindows?S.penaltySummary(profile):'−'+profile.penalty+' incorrect'),el('span','0 unanswered'),el('span',railway?'One timed window':profile.timedWindows?profile.timedWindows.length+' timed sessions':profile.counts.length+' sections'));
 const choices=el('div','','ssc-practice-actions'),historyStatus=historyState(),start=action('Open Mock Test',openInstructions);if(railway){const label=el('label','Choose test language '),select=languageSelector('');label.append(select);select.addEventListener('change',()=>{selectedLanguage=select.value;refreshLock()});choices.append(label)}choices.append(start);
 const scheduleBadge=calendar?.badge(host.ownerDocument,m.profileId,m.id),lockNote=el('p','','practice-window-lock');
 function refreshLock(){
  // Keep the button and watched badge in the same phase even if instructions
  // reject a clock change before the next calendar tick has observed it.
  const now=Date.now(),slot=calendar?.state(m.profileId,m.id,now),allowed=Boolean(slot&&calendar.canStart(m.profileId,m.id,now));
  start.disabled=historyState().blockedNewSaves||!allowed||railway&&!S.presentationLanguages.includes(selectedLanguage);lockNote.hidden=Boolean(calendar&&slot?.phase!=='held');
  lockNote.textContent=slot?.phase==='held'?'Release unavailable. Saved attempts remain available.':calendar?'':'Practice calendar unavailable. Refresh before starting a new test.';
  if(scheduleBadge&&slot)calendar.refreshBadge(scheduleBadge,now);
 }
 refreshLock();
 const previous=saved.filter(a=>a.mockId===mockId&&checkAttempt(a)).sort((a,b)=>(b.startedAt||0)-(a.startedAt||0)).find(a=>a.completedAt===null);
 if(previous){const resume=el('a','Resume Saved Test','panel-text-link ssc-mock-back');routes.bindAttempt(resume,previous,Boolean(data||options.knownPaper));choices.append(resume)}
 host.replaceChildren(top,facts,...(scheduleBadge?[scheduleBadge]:[]),lockNote,choices,el('p','Strict exam simulation or flexible timed practice. The timer starts only after you accept the instructions.','muted'));
 stopCalendar=calendar?.watch(host,refreshLock);
 if(historyStatus.parseError||historyStatus.unreadable>0){const note=el('p',historyStatus.parseError?'Saved mock history is unavailable. Existing data was kept. New attempts are disabled.':'Some saved mock records ('+historyStatus.unreadable+') could not be read and remain stored.','ssc-mock-error');note.setAttribute('role','status');host.append(note)}
 return stop;
}
g.SarkariPeSSCReader=Object.freeze({load,mountPractice,mountMock,subjectName,modeName,clockText,formatDate});
})(window);
