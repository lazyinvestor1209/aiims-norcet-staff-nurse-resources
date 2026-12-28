/* Explicit opt-in SSC reader adapter. No auto mount; existing workspace stays inactive. */
(function(g){
'use strict';
const S=g.SarkariPeSSC;
function el(tag,text='',cls=''){const n=document.createElement(tag);n.textContent=text;if(cls)n.className=cls;return n}
function button(label,action){const b=el('button',label,'quiet-action');b.type='button';b.addEventListener('click',action);return b}
async function load(url){const u=new URL(url,location.href);if(u.origin!==location.origin||!u.pathname.endsWith('.json'))throw Error('Expected same-origin SSC JSON');const r=await fetch(u.href,{cache:'no-cache'});if(!r.ok)throw Error('SSC catalog unavailable');return S.validate(await r.json())}
function mountPractice(host,data,chapterId,topicId,difficulty='all'){
 S.validate(data);const qs=data.questions.filter(q=>q.chapterId===chapterId&&(!topicId||q.topicId===topicId)&&(difficulty==='all'||q.difficulty===difficulty));host.replaceChildren();
 if(!qs.length){host.append(el('p','No reviewed questions available for this selection.','empty-state'));return}
 const label=el('h2','Practice questions');host.append(label);
 for(const q of qs){const article=el('article','','study-panel');article.append(el('h3',q.text),el('small',q.difficulty,'study-tag'));const result=el('p');result.setAttribute('role','status');
 q.options.forEach((option,i)=>article.append(button(String.fromCharCode(65+i)+'. '+option,()=>{result.textContent=(i===q.answer?'Correct. ':'Incorrect. Correct answer: '+String.fromCharCode(65+q.answer)+'. ')+q.rationale})));article.append(result);host.append(article)}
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
