// Absolute sectional deadlines: delayed browser ticks cannot extend the test.
export const sectionOrder=['Reasoning','General Awareness','Quantitative Aptitude','English'];
export const sectionSize=25;
export const sectionMinutes=15;
export function sectionWindow(started,now,minutes=sectionMinutes){
  const duration=minutes*60_000;
  if(!Number.isFinite(started)||!Number.isFinite(now)||![15,20].includes(minutes))throw Error('Invalid section timing');
  const index=Math.max(0,Math.floor((now-started)/duration));
  if(index>=sectionOrder.length)return null;
  return {index,first:index*sectionSize,last:(index+1)*sectionSize-1,deadline:started+(index+1)*duration};
}
export function inSection(window,index){
  return !!window&&Number.isInteger(index)&&index>=window.first&&index<=window.last;
}

// Wall time catches sleep and throttled tabs. A monotonic floor keeps a
// backwards clock adjustment from reopening a section or extending a test.
export function attemptClock(started, monotonic=()=>performance.now(), wall=Date.now){
  let anchor=monotonic(), latest=started;
  return ()=>{
    const tick=monotonic();
    latest=Math.max(wall(),latest+Math.max(0,tick-anchor));
    anchor=tick;
    return latest;
  };
}

export function sectionSummary(questions,answers,active){
  return sectionOrder.map((subject,index)=>{
    const first=index*sectionSize;
    const answered=questions.slice(first,first+sectionSize)
      .filter(q=>Number.isInteger(answers[q.id])).length;
    const state=index<active?'Closed':index===active?'Active':'Locked';
    return {subject,state,answered};
  });
}

export function nextUnanswered(questions,answers,current,section){
  const first=section?.first??0, last=section?.last??questions.length-1;
  if(current<first||current>last)return -1;
  const length=last-first+1;
  for(let offset=1;offset<length;offset++){
    const i=first+(current-first+offset)%length;
    if(!Number.isInteger(answers[questions[i].id]))return i;
  }
  return -1;
}

// Recovery is same-tab and unranked. Store only attempt state and a paper
// fingerprint, never question bodies, account data, or ranked credentials.
export const fullAttemptKey='govprep.full-attempt.v1';
export function paperFingerprint(questions){
  let h=2166136261;
  const text=JSON.stringify(questions.map(q=>[q.id,q.subject,q.text,q.options,q.answer]));
  for(let i=0;i<text.length;i++)h=Math.imul(h^text.charCodeAt(i),16777619);
  return (h>>>0).toString(16);
}

export function encodeFullAttempt(s,now){
  return {
    version:1, id:s.clientAttemptId, mockId:s.context.mockId,
    fingerprint:s.fingerprint, minutes:s.context.minutesPerSection,
    started:s.started, lastSeen:Math.max(s.started,now), index:s.index,
    answers:{...s.answers}, marked:[...s.marked]
  };
}

export function decodeFullAttempt(raw,mocks,wall=Date.now()){
  const fail=()=>{throw Error('Invalid or outdated full mock recovery data');};
  const validId=typeof raw?.id==='string'&&/^[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}$/i.test(raw.id);
  if(raw?.version!==1||!validId||![15,20].includes(raw.minutes)||
      !Number.isFinite(raw.started)||raw.started<0||!Number.isFinite(raw.lastSeen)||
      raw.lastSeen<raw.started||!Number.isFinite(wall))fail();
  const mock=mocks.find(m=>m.id===raw.mockId);
  if(!mock||mock.questions.length!==sectionSize*sectionOrder.length||
      paperFingerprint(mock.questions)!==raw.fingerprint)fail();
  const deadline=raw.started+raw.minutes*sectionOrder.length*60000;
  if(!Number.isFinite(deadline)||deadline>8.64e15)fail();
  // A snapshot taken while leaving a sleeping tab can have an old question,
  // but it cannot contain edits in a section that has never opened.
  const maxIndex=sectionWindow(raw.started,raw.lastSeen,raw.minutes)?.last??mock.questions.length-1;
  if(!Number.isInteger(raw.index)||raw.index<0||raw.index>maxIndex||
      !raw.answers||typeof raw.answers!=='object'||Array.isArray(raw.answers)||
      !Array.isArray(raw.marked)||raw.marked.length>mock.questions.length)fail();
  const positions=new Map(mock.questions.map((q,i)=>[q.id,i]));
  const answers=Object.create(null);
  for(const [id,option] of Object.entries(raw.answers)){
    const i=positions.get(id);
    if(i===undefined||i>maxIndex||!Number.isInteger(option)||option<0||option>=mock.questions[i].options.length)fail();
    answers[id]=option;
  }
  if(raw.marked.some(i=>!Number.isInteger(i)||i<0||i>maxIndex))fail();
  const now=Math.max(wall,raw.lastSeen);
  const section=sectionWindow(raw.started,now,raw.minutes);
  return {mock,clientAttemptId:raw.id,started:raw.started,now,deadline,section,
    index:section?(inSection(section,raw.index)?raw.index:section.first):raw.index,
    minutes:raw.minutes,answers,marked:new Set(raw.marked),fingerprint:raw.fingerprint};
}
