/* Explicit opt-in SSC reader adapter. No auto mount; existing workspace stays inactive. */
(function(g){
'use strict';
const S=g.SarkariPeSSCData;
function el(tag,text='',cls=''){const n=document.createElement(tag);n.textContent=text;if(cls)n.className=cls;return n}
function button(label,action){const b=el('button',label,'quiet-action');b.type='button';b.addEventListener('click',action);return b}
async function load(url){const u=new URL(url,location.href);if(u.origin!==location.origin||!u.pathname.endsWith('.json'))throw Error('Expected same-origin SSC JSON');const r=await fetch(u.href,{cache:'no-cache'});if(!r.ok)throw Error('SSC catalog unavailable');return S.validate(await r.json())}
function mountPractice(host,data,chapterId,topicId,difficulty='all'){
 S.validate(data);const qs=data.questions.filter(q=>q.chapterId===chapterId&&(!topicId||q.topicId===topicId)&&(difficulty==='all'||q.difficulty===difficulty));host.replaceChildren();host.classList.add('ssc-practice-reader');
 if(!qs.length){host.append(el('p','No reviewed questions available for this selection.','empty-state'));return}
 let index=0;const previous=new Map(S.practiceRecords(g.localStorage).map(r=>[r.id,r]));let selected=null;
 function render(focus=false){
  const q=qs[index];selected=null;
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
   check.disabled=true;inputs.forEach(input=>input.disabled=true);retry.hidden=false;
   g.dispatchEvent(new CustomEvent('ssc-study-progress-change'))
  });check.className='ssc-practice-action';check.disabled=true;
  const retry=button('Try again',()=>{
   selected=null;inputs.forEach(input=>{input.disabled=false;input.checked=false});options.forEach(option=>option.classList.remove('correct-choice','wrong-choice'));outcomes.forEach(outcome=>{outcome.hidden=true;outcome.textContent=''});feedback.replaceChildren();delete feedback.dataset.outcome;check.disabled=true;retry.hidden=true;inputs[0].focus()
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
function mountMock(host,data,mockId,storage=g.localStorage){
 S.validate(data);const m=data.mocks.find(x=>x.id===mockId);if(!m)throw Error('No reviewed mock');const p=S.profiles.find(x=>x.id===m.profileId);let attempt=null,timer=null,index=0;
 const stop=()=>{if(timer!==null){clearInterval(timer);timer=null}};
 function showResult(){stop();const score=S.finish(attempt);S.save(storage,attempt);host.replaceChildren(el('h2','Practice result'),el('p','Score (excluding qualifying computer module): '+score.score));for(const section of score.sections)host.append(el('p',section.subject+': '+section.score+' · '+section.right+' right · '+section.wrong+' wrong · '+section.blank+' blank'+(section.qualifying?' · Qualifying module':'')));for(const q of attempt.questionOrder){const answer=attempt.answers[q.id];host.append(el('h3',q.text),el('p','Correct: '+q.options[q.answer]),el('p',answer===undefined?'Unanswered':'Your answer: '+q.options[answer]),el('p',q.rationale))}}
 function render(){if(!attempt)return;const now=Date.now(),section=S.sectionAt(p,Math.max(0,now-attempt.startedAt));if(section>=p.counts.length||attempt.completedAt!==null){showResult();return}
 const first=p.counts.slice(0,section).reduce((a,b)=>a+b,0),last=first+p.counts[section]-1;if(index<first||index>last)index=first;
 host.replaceChildren(el('h2',m.title),el('p','Section '+(section+1)+' · '+p.subjects[section]),el('p','Question '+(index+1)+' / '+p.questions));const time=el('p');time.setAttribute('role','timer');host.append(time);
 const update=()=>{const now=Date.now(),s=S.sectionAt(p,Math.max(0,now-attempt.startedAt));if(s!==section){render();return}const remaining=Math.max(0,Math.ceil((attempt.startedAt+p.mins.slice(0,section+1).reduce((a,b)=>a+b,0)*60000-now)/1000));time.textContent=Math.floor(remaining/60)+':'+String(remaining%60).padStart(2,'0')};
 const q=attempt.questionOrder[index];host.append(el('h3',q.text));q.options.forEach((opt,i)=>{const b=button(String.fromCharCode(65+i)+'. '+opt,()=>{try{S.choose(attempt,index,i);S.save(storage,attempt)}finally{render()}});b.setAttribute('aria-pressed',String(attempt.answers[q.id]===i));host.append(b)});
 host.append(button('Clear answer',()=>{try{S.choose(attempt,index,null);S.save(storage,attempt)}finally{render()}}),button('Mark for review',()=>{if(S.canUse(attempt,index,Date.now())){attempt.marked=attempt.marked.includes(q.id)?attempt.marked.filter(x=>x!==q.id):[...attempt.marked,q.id];S.save(storage,attempt)}render()}));
 const nav=el('nav');nav.setAttribute('aria-label','Current section questions');for(let j=first;j<=last;j++){const x=attempt.questionOrder[j];const b=button(String(j+1),()=>{index=j;render()});b.setAttribute('aria-label','Question '+(j+1)+(attempt.answers[x.id]!==undefined?', answered':'')+(attempt.marked.includes(x.id)?', marked':''));if(j===index)b.setAttribute('aria-current','true');nav.append(b)}host.append(nav,button('Save and leave',()=>{S.save(storage,attempt);stop();host.replaceChildren(el('p','Saved. The exam clock continues.'));host.append(button('Resume',()=>render()))}),button('Submit test',()=>{if(g.confirm('Submit this test?'))showResult()}));stop();timer=setInterval(update,1000);update();
 }
 const start=()=>{attempt=S.makeAttempt(data,mockId);S.save(storage,attempt);render()};
 host.replaceChildren(el('h2',m.title),el('p','Independent exam-style practice; not an official SSC examination.'));
 const previous=S.load(storage).filter(x=>x.mockId===m.id&&x.mockVersion===m.version&&x.completedAt===null).at(-1);
 if(previous)host.append(button('Resume saved test',()=>{attempt=previous;render()}));
 host.append(button('Start test',()=>{const I=g.SarkariPeExamInstructions;if(!I)throw Error('Shared test instructions not loaded');I.open({title:m.title,master:true,modeLabel:'Strict timed practice',stage:p.id,questions:p.questions,minutes:p.minutes,correctMarks:p.mark,penalty:p.penalty,flexible:false,rules:['Sections use the timing published for this exam; earlier and later sections are locked.','Saving and leaving does not stop the clock.'],notice:p.notice,noticeLabel:'Official SSC notice',disclaimer:'Independent exam-style practice. No official rank or qualifying certification.',onStart:start})}));return stop;
}
g.SarkariPeSSCReader=Object.freeze({load,mountPractice,mountMock});
})(window);
