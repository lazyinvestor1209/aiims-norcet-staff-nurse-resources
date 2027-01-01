'use strict';
(()=>{
 const byId=id=>document.getElementById(id);
 const catalog=byId('catalog'),exam=byId('exam'),results=byId('results'),status=byId('status'),nativeGuide=byId('norcet-native-guide');
 const paperURL=new URL(location.href),paperParams=paperURL.searchParams,registryAPI=window.SarkariPeExams,nativeRoute=registryAPI?.resolve(paperURL,'nursing')?.native,nativePaperId=nativeRoute?.paperId||null,initialResult=nativeRoute?.result===true||paperParams.get('result')==='1';
 const prefix='nursing-master-series-v1:',labels='ABCD',calendar=window.SarkariPePracticeSchedule;
 const paperId=r=>registryAPI?.masterPublicId(r),slotFor=r=>calendar?.state(r.profile,paperId(r));
 const specialId='norcet-mains-new-year-2027-special',isSpecial=r=>paperId(r)===specialId||r?.paperId===specialId;
 const specialVisible=r=>!isSpecial(r)||(slotFor(r)?.special===true&&slotFor(r)?.scheduled===true&&slotFor(r)?.phase!=='held');
 const displayMockTitle=r=>window.SarkariPeExamInstructions?.nursingMockTitle?.(r)||'Nursing full mock';
 let stopCalendar=null;
 function allowNew(r){if(!calendar||!paperId(r)){say('Practice calendar unavailable. Refresh to start a new attempt.',true);return false}const slot=slotFor(r);if(!specialVisible(r)||!calendar.canStart(r.profile,paperId(r))){say(slot.phase==='upcoming'?'New attempts open '+calendar.formatDate(slot.start)+'.':'Release unavailable.',true);return false}return true;}
 const legacyPaper=paperParams.getAll('paper').length===1?paperParams.get('paper'):null,legacyAlias=registryAPI?.masterPathAlias(legacyPaper);
 const requestedAlias=paperParams.getAll('paper-id').length===1?paperParams.get('paper-id'):null;
 const alias=!nativePaperId&&(paperParams.has('paper')?(legacyAlias||'unavailable'):paperParams.has('paper-id')?(registryAPI?.masterAliasSource(requestedAlias)?requestedAlias:'unavailable'):null);
 // A native detail always identifies its own active mock. A legacy paper
 // parameter is replaced immediately by an exact version alias (or unavailable).
 if(paperParams.has('paper')||paperParams.has('paper-id')&&(nativePaperId||requestedAlias!==alias)){
  paperParams.delete('paper');paperParams.delete('paper-id');
  if(alias)paperParams.set('paper-id',alias);
  try{history.replaceState(history.state,'',paperURL.href)}catch{}
 }
 let opening=false,completionPending=false,series=null,chapterStudyInventory=null,bank=null,record=null,profile=null,attempt=null,current=0,timer=null,shownSection=-1,shownQuestion=-1,activeMode='strict',paperImages=new Map(),visit=null,lastTimingSave=0,linkedPaper=alias?registryAPI?.masterAliasSource(alias)||null:null;
 function node(tag,txt,cls){const n=document.createElement(tag);if(txt!==undefined)n.textContent=txt;if(cls)n.className=cls;return n}
 function btn(txt,cb,cls){const b=node('button',txt,cls);b.type='button';b.addEventListener('click',cb);return b}
 function say(msg,bad=false){status.textContent=msg;status.className=bad?'status-error':''}
 function get(key,fallback){try{const v=localStorage.getItem(key);return v?JSON.parse(v):fallback}catch{return fallback}}
 function put(key,value){try{localStorage.setItem(key,JSON.stringify(value));return true}catch{say('This browser could not save your attempt. Keep this page open. You can still complete the test.',true);return false}}
 function durationLabel(ms){if(!Number.isFinite(ms)||ms<0)return 'Not recorded';const s=Math.floor(ms/1000),h=Math.floor(s/3600),m=Math.floor((s%3600)/60);return (h?h+'h ':'')+m+'m '+s%60+'s'}
 function clock(ms){const s=Math.max(0,Math.ceil(ms/1000));return String(Math.floor(s/60)).padStart(2,'0')+':'+String(s%60).padStart(2,'0')}
 function updateRing(ring,time,ms,p,flexible=false){
  const left=Math.max(0,ms),fraction=Math.min(1,left/((flexible?p.minutes:p.sectionMinutes)*60000));ring.style.setProperty('--remaining',String(fraction*100)+'%');ring.dataset.urgent=String(left<=5*60000);time.textContent=clock(left)
 }
 function seriesLabel(){return series?.records?.length&&series.records.every(r=>String(r.profile).startsWith('norcet-'))?'NORCET':'Exam practice'}
 function view(target){if(target!==exam)window.SarkariPeExamInstructions?.dismissAction?.(exam);if(target===exam)window.SarkariPeExamInstructions?.beginSession?.();else window.SarkariPeExamInstructions?.endSession?.();const name=seriesLabel();document.querySelector('main h1').textContent=target===exam?(activeMode==='flexible'?'Flexible practice':name+' timed mock'):target===results?(activeMode==='flexible'?'Flexible practice result':'Mock test result'):name==='NORCET'?(nativeGuide?'Free '+(registryAPI?.cycleConfig?.norcet?.name||'NORCET')+' Mains Mock Tests':(registryAPI?.cycleConfig?.norcet?.name||'NORCET')+' mock test series'):'Full mock test series';if(nativeGuide)nativeGuide.hidden=target!==catalog;catalog.hidden=target!==catalog;exam.hidden=target!==exam;results.hidden=target!==results;document.querySelector('main').dataset.screen=target.id;document.body.dataset.masterScreen=target.id;const more=document.querySelector('.master-mobile-nav');if(more)more.open=false;target.tabIndex=-1;target.focus({preventScroll:true});window.scrollTo(0,0)}
 // The master workspace swaps its screens in one document. Give an opened
 // preview/paper one same-document history entry so browser Back returns to
 // the actual mock catalog instead of skipping it to the previous Home page.
 // The marker is navigation-only; it stores no question, answer or attempt ID.
 const mockNavKey='justmockMasterView',mockNavOwner=String(Date.now())+'-'+Math.random(),initialNavigation=history.state?.[mockNavKey];
 let mockNavReady=false,mockNavBackPending=false,mockNavCanonicalReturn=false,mockNavCallback=null,mockNavTimer=null,mockPreview=null,mockNavClosing=false,openEpoch=0,openCoverRelease=null;
 function mockNavState(){return history.state?.[mockNavKey]}
 function masterRoute(r,result=false){
  if(paperId(r))return registryAPI.masterPublicHref(r,result);
  const version=registryAPI?.masterPathAlias(r?.path);
  return version?'./master-series.html?paper-id='+encodeURIComponent(version)+(result?'&result=1':''):'./norcet/mock-tests/';
 }
 function mockNavWrite(view,push=false,r=null,row=null,keepCurrent=false){
  try{
   const state=history.state&&typeof history.state==='object'?history.state:{},detail=view==='detail'&&r;
   const marker={owner:mockNavOwner,view,...(detail?{paperId:paperId(r),version:registryAPI.masterPathAlias(r.path)}:{}),...(row?{result:true,attemptId:row.id,signature:row.signature,mode:modeOf(row)}:{})};
   const target=keepCurrent?location.href:detail?masterRoute(r,Boolean(row)):'./norcet/mock-tests/';
   return registryAPI.writeRoute(target,{...state,[mockNavKey]:marker},push);
  }catch{return false}
 }
 function initMockNav(){if(!mockNavReady){mockNavReady=true;const matches=initialNavigation?.view==='detail'&&(nativePaperId&&initialNavigation.paperId===nativePaperId||alias&&initialNavigation.version===alias);if(matches){const state=history.state&&typeof history.state==='object'?history.state:{};registryAPI.writeRoute(location.href,{...state,[mockNavKey]:{...initialNavigation,owner:mockNavOwner}})}else mockNavWrite('catalog',false,null,null,true)}}
 function reserveMockNav(r=record,row=null){
  initMockNav();if(mockNavBackPending)return false;
  const state=mockNavState(),same=state?.owner===mockNavOwner&&state.view==='detail';
  if(r)mockNavWrite('detail',!same,r,row);
  else if(!same)mockNavWrite('detail',true,null,null,true);
  return true;
 }
 function nativeCatalogReturn(){
  const current=new URL(location.href),target=new URL('./norcet/mock-tests/',document.baseURI);
  if(target.origin!==current.origin)return false;
  const detailURL=current.searchParams.has('paper-id')||current.searchParams.has('paper')||current.pathname.startsWith(target.pathname)&&current.pathname!==target.pathname;
  if(!detailURL)return false;
  const release=registryAPI?.beginStartupWork?.(true);
  try{location.replace(target.href);return true}catch{release?.();return false}
 }
 function settleMockNav(){
  const canonical=mockNavCanonicalReturn,callback=mockNavCallback;
  mockNavBackPending=false;mockNavCanonicalReturn=false;mockNavCallback=null;
  if(mockNavTimer!==null)clearTimeout(mockNavTimer);mockNavTimer=null;
  catalog.inert=exam.inert=results.inert=false;
  if(canonical&&nativeCatalogReturn())return;
  callback?.();
 }
 function consumeMockNav(canonical=true,callback=null){
  const state=mockNavState();
  if(state?.owner===mockNavOwner&&state.view==='detail'){
   if(mockNavBackPending)return;
   mockNavBackPending=true;mockNavCanonicalReturn=canonical;mockNavCallback=callback;
   catalog.inert=exam.inert=results.inert=true;
   // Back is asynchronous. Keep controls inert until the list entry is
   // reached so a rapid second click cannot create another navigation entry.
   mockNavTimer=setTimeout(()=>{if(mockNavBackPending){mockNavWrite('catalog');settleMockNav()}},1200);
   try{history.back();return}catch{mockNavWrite('catalog');settleMockNav();return}
  }
  if(canonical&&nativeCatalogReturn())return;
  callback?.();
 }
 function cancelOpening(){
  if(!opening)return;
  openEpoch++;opening=false;const release=openCoverRelease;openCoverRelease=null;release?.();
  window.SarkariPeExamInstructions?.dismissAction?.(catalog);
 }
 function saveForCatalog(){
  if(exam.hidden||!attempt||attempt.finishedAt)return true;
  if(!sync())return true; // A changed or completed attempt must not be overwritten.
  if(isPaused(attempt))return true;
  endVisit(elapsed(attempt),true);
  if(updateAttempt())return true;
  const s=sectionAt(attempt,profile);if(s)startVisit(s);return false;
 }
 function returnToList({save=true,fromHistory=false,canonical=true,redraw=true}={}){
  if(save&&!saveForCatalog()){if(fromHistory)reserveMockNav();return}
  cancelOpening();window.SarkariPeExamInstructions?.dismissAction?.(exam);window.SarkariPeExamInstructions?.dismissAction?.(results);mockNavClosing=true;
  if(mockPreview?.open)mockPreview.close();
  mockPreview=null;mockNavClosing=false;
  const needsDraw=redraw||!exam.hidden||!results.hidden||catalog.hidden;
  if(needsDraw&&timer){clearInterval(timer);timer=null;visit=null}
  if(fromHistory){if(needsDraw)drawCatalog();if(canonical)nativeCatalogReturn()}
  else consumeMockNav(canonical,needsDraw?drawCatalog:null);
 }
 addEventListener('popstate',event=>{
  const state=event.state?.[mockNavKey];
  if(!mockNavReady)return;
  const entered=new URL(location.href),resolved=registryAPI?.resolve(entered,'nursing'),atCatalog=resolved?.native?.view==='mocks'&&!resolved.native.paperId;
  if(state?.owner!==mockNavOwner&&!atCatalog)return;
  if(atCatalog||state?.view==='catalog'){
   if(mockNavBackPending){settleMockNav();return}
   // Back during instructions/loading/result or a running/paused exam
   // is a catalog return, never a new attempt or implicit timer reset.
   returnToList({fromHistory:true,redraw:!exam.hidden||!results.hidden||opening||catalog.hidden});
  }else if(state.view==='detail'&&!catalog.hidden&&exam.hidden&&results.hidden&&!opening){
   // Forward can restore a view, never an attempt clock or a new test.
   const r=series?.records?.find(x=>paperId(x)===state.paperId&&registryAPI.masterPathAlias(x.path)===state.version)
      ||series?.archives?.find(x=>x.archived===true&&registryAPI.masterPathAlias(x.path)===state.version);
   if(!r)return;
   if(state.result){const row=localResult(r,state);if(row){open(r,'history',row,modeOf(row));return}resultUnavailable();return}
   linkedPaper=r.path;drawCatalog();
  }
 });
 function setTheme(dark){document.documentElement.dataset.theme=dark?'dark':'light';const fallback=byId('theme');if(fallback)fallback.textContent=dark?'Light mode':'Dark mode'}
 const themeSlot=byId('theme-slot'),sharedThemes=window.SarkariPeThemes;
 if(themeSlot&&typeof sharedThemes?.mount==='function'){
  byId('theme')?.remove();sharedThemes.mount(themeSlot)
 }else{
  try{setTheme(localStorage.getItem('nursing-theme')==='dark')}catch{setTheme(false)}
  byId('theme').onclick=()=>{const dark=document.documentElement.dataset.theme!=='dark';setTheme(dark);try{localStorage.setItem('nursing-theme',dark?'dark':'light')}catch{}}
 }

 // Keep the same navigation preference as the Study Studio. No attempt keys or
 // timer state are touched. On the timed screen navigation remains intentionally
 // hidden until Save and leave or the result screen.
 const railToggle=byId('master-rail-toggle'),mobileMore=document.querySelector('.master-mobile-nav');
 function setRail(collapsed){document.body.classList.toggle('studio-rail-collapsed',collapsed);if(railToggle){railToggle.setAttribute('aria-pressed',String(collapsed));railToggle.setAttribute('aria-label',collapsed?'Expand navigation':'Collapse navigation');const arrow=railToggle.querySelector('path');if(arrow)arrow.setAttribute('d',collapsed?'M9 3v18m4-12 3 3-3 3':'M9 3v18m7-12-3 3 3 3')}}
 let railCollapsed=false;try{railCollapsed=localStorage.getItem('nursing-studio-rail')==='1'}catch{}setRail(railCollapsed);
 if(railToggle)railToggle.onclick=()=>{railCollapsed=!railCollapsed;setRail(railCollapsed);try{localStorage.setItem('nursing-studio-rail',railCollapsed?'1':'0')}catch{}};
 if(mobileMore){document.addEventListener('pointerdown',e=>{if(mobileMore.open&&!mobileMore.contains(e.target))mobileMore.open=false});document.addEventListener('keydown',e=>{if(e.key==='Escape'&&mobileMore.open){e.preventDefault();mobileMore.open=false;mobileMore.querySelector('summary')?.focus()}})}
 function modeOf(a){return a?.mode==='flexible'?'flexible':'strict'}
 function flexibleRecord(r){return r?.profile==='norcet-mains-practice'}
 function modePrefix(mode){return prefix+(mode==='flexible'?'flex:':'')}
 function liveKey(r,mode='strict'){return modePrefix(mode)+'active:'+r.path}
 function historyKey(r,mode='strict'){return modePrefix(mode)+'history:'+r.path}
 function safePath(p){return !!window.JustMockNursingJsonMaster?.parseIdentity(p)||/^Mock-Tests\/(?:NORCET-Mains-Test-Series-\d{3}-160(?:-v(?:[2-9]|[1-9]\d))?|NORCET-12-Staff-Nurse-Test-Series-\d{3}-100)\.md$/.test(p)}
 function validPauseClock(a){if(modeOf(a)!=='flexible')return true;const total=a.pausedMs??0,revision=a.clockRevision??0,at=a.pausedAt;return Number.isFinite(total)&&total>=0&&total<=a.lastSeen-a.start&&Number.isSafeInteger(revision)&&revision>=0&&(at===undefined||Number.isFinite(at)&&at>=a.start+total&&at<=a.lastSeen)}
 function validState(a,r,mode='strict'){return a&&modeOf(a)===mode&&a.signature===r.signature&&typeof a.id==='string'&&Number.isFinite(a.start)&&Number.isFinite(a.lastSeen)&&a.lastSeen>=a.start&&a.answers&&typeof a.answers==='object'&&a.marked&&typeof a.marked==='object'&&validPauseClock(a)}
 function wallNow(a){return Math.max(Date.now(),a.lastSeen,a.start)}
 function isPaused(a){return modeOf(a)==='flexible'&&Number.isFinite(a?.pausedAt)}
 function pausedMs(a){return modeOf(a)==='flexible'&&Number.isFinite(a?.pausedMs)?a.pausedMs:0}
 // The persisted start is immutable. Flexible pauses extend the deadline exactly once on resume.
 function elapsed(a){return isPaused(a)?a.pausedAt:wallNow(a)}
 function overallDeadline(a,p){return a.start+p.minutes*60000+pausedMs(a)}
 function clockRevision(a){return modeOf(a)==='flexible'&&Number.isSafeInteger(a?.clockRevision)?a.clockRevision:0}
 function sectionAt(a,p){const flex=modeOf(a)==='flexible';if(flex&&remaining(a,p)<=0)return null;const n=flex?Math.floor(Math.max(0,Math.min(p.questions-1,Number.isInteger(a.current)?a.current:0))/p.sectionQuestions):Math.floor((elapsed(a)-a.start)/(p.sectionMinutes*60000));return n>=p.sections?null:{index:n,first:n*p.sectionQuestions,last:(n+1)*p.sectionQuestions-1,deadline:flex?overallDeadline(a,p):a.start+(n+1)*p.sectionMinutes*60000}}
 function remaining(a,p){return Math.max(0,overallDeadline(a,p)-elapsed(a))}
 function initTiming(a,partial=false){if(!a.timing)a.timing={version:1,partial,questionMs:{},sectionMs:{}}}
 function endVisit(now=elapsed(attempt),stop=false){
  if(!visit||!attempt?.timing)return;
  const end=Math.max(visit.since,Math.min(now,visit.deadline)),delta=end-visit.since;
  if(delta>0){const t=attempt.timing;t.questionMs[visit.id]=(t.questionMs[visit.id]||0)+delta;t.sectionMs[visit.section]=(t.sectionMs[visit.section]||0)+delta}
  if(stop||end>=visit.deadline)visit=null;else visit.since=end
 }
 function startVisit(s){visit=null;if(document.visibilityState==='hidden'||!attempt?.timing||isPaused(attempt))return;visit={id:bank[current].id,section:s.index,since:elapsed(attempt),deadline:s.deadline};attempt.timing.questionMs[visit.id]??=0}
 function updateAttempt(){attempt.lastSeen=wallNow(attempt);attempt.current=current;const saved=put(liveKey(record,modeOf(attempt)),attempt);if(saved)window.NursingStreak?.persistAnswerEvents?.(record.path,bank,attempt.answerActivity,attempt.id);lastTimingSave=Date.now();return saved}
 function timeInExam(a,p){return Math.max(0,Math.min(p.minutes*60000,elapsed(a)-a.start-pausedMs(a)))}
 function sectionElapsed(duration,p,index){return Math.max(0,Math.min(p.sectionMinutes*60000,duration-index*p.sectionMinutes*60000))}
 function subjectResults(items,a){
  const totals=new Map(),times=a.timing?.questionMs;
  for(const q of items){const chapter=q.chapter||q.extra?.match(/^\s*(?:\*\*)?Chapter(?:\*\*)?\s*:\s*(?:\*\*)?\s*([A-Za-z0-9-]+)\s*$/m)?.[1]||'Unmapped-subject';
   if(!totals.has(chapter))totals.set(chapter,{chapter,attempted:0,correct:0,wrong:0,skipped:0,activeMs:times&&!a.timing.partial?0:null,activeMsPartial:!!a.timing?.partial});
   const r=totals.get(chapter),answer=a.answers?.[q.id];if(!answer)r.skipped++;else{r.attempted++;if(answer===q.key)r.correct++;else r.wrong++}
   if(Number.isFinite(times?.[q.id]))r.activeMs=(r.activeMs||0)+times[q.id]
  }
  return [...totals.values()].sort((a,b)=>a.chapter.localeCompare(b.chapter))
 }
 function historyDuration(row){return Number.isFinite(row.timing?.durationMs)?durationLabel(row.timing.durationMs):'time not recorded'}
 function getHistory(r,mode='strict'){const rows=get(historyKey(r,mode),[]);return Array.isArray(rows)?rows.filter(a=>a&&modeOf(a)===mode&&typeof a.id==='string'&&a.finishedAt&&a.outcome):[]}
 function archivedHistory(r,mode='strict'){const p=series.profiles[r.profile];const matches=a=>validState(a,r,mode)&&Number.isFinite(a.finishedAt)&&!!a.outcome&&Number.isFinite(a.outcome.score)&&a.outcome.total===p?.questions;const rows=getHistory(r,mode).filter(matches),saved=get(liveKey(r,mode),null);if(matches(saved)&&!rows.some(a=>a.id===saved.id))rows.push(saved);return rows}
 function hasArchivedAttempt(r){return ['strict','flexible'].some(mode=>{const saved=get(liveKey(r,mode),null);return validState(saved,r,mode)&&!saved.finishedAt||archivedHistory(r,mode).length>0})}
 async function loadPaper(r){if(!specialVisible(r))throw Error('This special mock is not available.');if(!safePath(r.path))throw Error('Invalid catalog path');const p=series.profiles[r.profile];if(!p||p.questions!==r.scoreable||p.questions!==p.sections*p.sectionQuestions||p.minutes!==p.sections*p.sectionMinutes)throw Error('Invalid exam profile');
  if(r.format==='nursing-json-v1'){
   const typed=window.JustMockNursingJsonMaster;if(!typed||!typed.recordIdentity(r))throw Error('The approved JSON paper could not be loaded.');
   const items=await typed.load(r);return {record:r,profile:p,bank:items,paperImages:new Map()}
  }
  if(window.JustMockNursingJsonMaster?.parseIdentity(r.path))throw Error('The approved catalog format is unavailable.');
  const resp=await fetch('./source-cache/'+r.path.split('/').map(encodeURIComponent).join('/'),{cache:'no-cache'});if(!resp.ok)throw Error('The approved paper could not be loaded.');
  const parsed=parseBank(await resp.text());if(parsed.items.length!==p.questions||parsed.rejected.length||bankSignature(parsed.items)!==r.signature)throw Error('The approved source does not match the catalog. Please try again after refreshing.');
  const images=await loadPromptImages(parsed.items);return {record:r,profile:p,bank:parsed.items,paperImages:images}
 }
 // Only approved same-origin image prompts listed in generated site-catalog.json. No HTML, remote URLs, percent-encoding or arbitrary traversal.
 function promptImageRefs(q){const refs=[];for(const line of String(q.extra||'').split(/\r?\n/)){if(/<\s*img\b/i.test(line))throw Error('This paper contains an unsupported image prompt.');if(!line.includes('!['))continue;const match=/^\s*!\[([^\]\r\n]{1,300})\]\(\.\.\/(Chapters\/[A-Za-z0-9-]+\/Assets\/ibq-[A-Za-z0-9-]+\.(?:svg|png|jpg|jpeg|webp))\)\s*$/.exec(line);if(!match||!match[1].trim())throw Error('This paper contains an unsupported image prompt.');refs.push({alt:match[1].trim(),path:match[2]})}return refs}
 async function loadPromptImages(items){const refs=new Map();for(const q of items){const found=promptImageRefs(q);if(found.length)refs.set(q.id,found)}if(!refs.size)return refs;const res=await fetch('./site-catalog.json',{cache:'no-cache'});if(!res.ok)throw Error('The approved image catalog could not be loaded.');const data=await res.json(),allowed=new Set(Array.isArray(data.assets)?data.assets:[]);const paths=new Set([...refs.values()].flat().map(x=>x.path));for(const path of paths)if(!allowed.has(path))throw Error('An approved question image is unavailable.');await Promise.all([...paths].map(path=>new Promise((resolve,reject)=>{const img=new Image(),timeout=setTimeout(()=>reject(Error('A question image could not load. Please retry.')),12000);img.onload=()=>{clearTimeout(timeout);resolve()};img.onerror=()=>{clearTimeout(timeout);reject(Error('A question image could not load. Please retry.'))};img.src='./media-cache/'+path.split('/').map(encodeURIComponent).join('/')})));return refs}
 function appendPromptImages(host,q){for(const ref of paperImages.get(q.id)||[]){const figure=node('figure',undefined,'master-image-prompt'),img=node('img');img.alt=ref.alt;img.src='./media-cache/'+ref.path.split('/').map(encodeURIComponent).join('/');img.decoding='async';figure.append(img);host.append(figure)}}
 function format(r){const p=series.profiles[r.profile];return p.questions+' questions · '+p.minutes+' min · '+p.sections+' locked sections'}

 let cycleCountdownTimer=null;
 function refreshCycleCountdown(){
  clearTimeout(cycleCountdownTimer);cycleCountdownTimer=null;
  const el=byId('norcet-cycle-countdown');if(!el)return;
  const days=registryAPI?.norcetPrelimsDays?.()??null;
  el.textContent=days===null?'':days===0?' · Prelims today':' · '+days+' days until Prelims';
  if(days===null||document.visibilityState==='hidden')return;
  // IST is UTC+05:30 with no seasonal clock adjustment. Refresh just after midnight.
  const day=86400000,now=Date.now(),delay=day-((now+19800000)%day)+250;
  cycleCountdownTimer=setTimeout(refreshCycleCountdown,delay);
 }
 addEventListener('pageshow',refreshCycleCountdown);
 document.addEventListener('visibilitychange',refreshCycleCountdown);
 addEventListener('pagehide',()=>{clearTimeout(cycleCountdownTimer);cycleCountdownTimer=null});
 function drawCatalog(){
  initMockNav();
  stopCalendar?.();stopCalendar=null;if(timer)clearInterval(timer);timer=null;visit=null;say('');catalog.replaceChildren();catalog.classList.add('mock-series-premium');view(catalog);
  const rank=window.SarkariPeExamInstructions?.rankNotice?.();
  const list=series.records.filter(specialVisible);byId('exam-context').textContent=seriesLabel()==='NORCET'?'NURSING':'EXAM PRACTICE';if(!nativeGuide)document.title=(seriesLabel()==='NORCET'?(registryAPI?.cycleConfig?.norcet?.name||'NORCET')+' mock test series':'Full mock test series')+' · JustMockAI';if(!list.length){catalog.append(node('p','No full-syllabus mock papers have been released yet. All papers are reviewed before becoming available.','card'));return}
  const mains=list.filter(r=>r.profile==='norcet-mains-practice'&&r.scoreable===160),allMains=mains.length===list.length;
  const ready=node('section',undefined,'series-overview series-premium-hero');ready.setAttribute('aria-label','Exam format');
  const profileTitle=node('div',undefined,'overview-heading');profileTitle.append(node('span',mains.length&&registryAPI?.cycleConfig?.norcet?.name&&registryAPI?.cycleConfig?.year?registryAPI.cycleConfig.norcet.name+' · '+registryAPI.cycleConfig.year+' free mocks':(registryAPI?.preparationLabel?.('nursing')||'Independent preparation')+' · Free mock tests','eyebrow'),node('p',mains.length?mains.length+' full mocks':list.length+' published mocks','muted'),node('h2',mains.length?'NORCET Mains · Stage II':'Full exam practice'));ready.append(profileTitle);
  const metrics=node('div',undefined,'overview-metrics');
  const p=mains.length?series.profiles[mains[0].profile]:null;
  if(p){for(const [value,label] of [[String(p.questions),'Questions'],[String(p.minutes)+' min','Exam duration'],[String(p.sections)+' × '+p.sectionQuestions,'Sections'],[Math.abs(p.penalty-1/3)<1e-9?'−⅓':String(-Math.abs(p.penalty)),'Wrong answer']]){const metric=node('div',undefined,'overview-metric');metric.append(node('strong',value),node('span',label));metrics.append(metric)}}
  ready.append(metrics);
  const context=node('div',undefined,'practice-series-context compact-series-context');
  if(mains.length&&registryAPI?.cycleConfig){const c=registryAPI.cycleConfig.norcet,dates=node('p',undefined,'muted practice-cycle-date');const fmt=d=>new Date(d+'T00:00:00Z').toLocaleDateString('en-GB',{day:'numeric',month:'short',year:'numeric',timeZone:'UTC'});const countdown=node('span');countdown.id='norcet-cycle-countdown';dates.append(document.createTextNode('Tentative AIIMS dates: Prelims '+fmt(c.prelims)+' · Mains '+fmt(c.mains)),countdown);const official=node('a','Official calendar ↗','series-calendar-link');official.href=c.calendar;official.target='_blank';official.rel='noopener noreferrer';context.append(dates,official);}
  if(rank){rank.querySelector('.exam-rank-copy')?.remove();context.append(rank)}
  const rules=node('details',undefined,'series-rules');rules.append(node('summary','Exam rules'),node('p',mains.length?'NORCET-11 practice pattern; check the next official notice. 48-hour windows. Past mocks stay open.':'Independent 48-hour practice windows; past mocks stay open.','muted'),node('p','Regular practice allows free navigation between all sections. Strict simulation follows the official section limits. '+(p?'Each '+p.sectionMinutes+'-minute section stays open for its full time window. The next section opens automatically when that time ends; previous sections cannot be revisited. ':'Each section opens automatically after the previous one ends. Earlier sections cannot be revisited. ')+'Saving or leaving alone does not pause the timer. In flexible practice, Pause Timer freezes time until you resume. Strict simulation never pauses. +1 correct, '+(p&&Math.abs(p.penalty-1/3)<1e-9?'−⅓':'negative marking as shown on the test')+' incorrect, 0 unanswered.','muted'));
  if(p){const source=node('a','AIIMS NORCET-11 exam pattern (official notice)','official-pattern');source.href='https://aiimsnagpur.edu.in/upload/recruitment/Advertisement_Norcet_11_24072026.pdf#page=11';source.target='_blank';source.rel='noopener noreferrer';rules.append(node('p','Stage I (Prelims) is a qualifying exam: 100 questions in 90 minutes (80 nursing + 20 general knowledge and aptitude). Stage II (Mains) tests nursing knowledge and clinical application: 160 questions in 180 minutes.','muted'),source)}
  ready.append(context);catalog.append(ready);refreshCycleCountdown();
  const explore=node('nav',undefined,'master-chapter-actions');explore.setAttribute('aria-label','Chapter-wise study');
  for(const [name,href,count,unit] of [['Chapter-wise Mock Tests','./nursing-progress/mocks/',chapterStudyInventory?.chapterMockPaths?.length,'chapter mock tests'],['Practice Questions by Chapter','./nursing-progress/practice/',chapterStudyInventory?.practiceCount,'unique answerable questions']]){
   const a=node('a',undefined,'master-chapter-action chapter-action-link');a.href=href;a.classList.add(href.includes('/practice/')?'series-tool-practice':'series-tool-chapter');a.append(node('strong',name),node('small',Number.isSafeInteger(count)?count.toLocaleString('en-IN')+' '+unit:'Count temporarily unavailable','muted'));explore.append(a);
  }

  if(!calendar)catalog.append(node('p','Practice calendar unavailable. Refresh before starting a new test.','muted'));
  const scheduled=calendar?calendar.partition(list,r=>[r.profile,paperId(r)]):{live:[],upcoming:[],past:list.map(record=>({record}))},past=scheduled.past.map(x=>x.record);
  const featured=node('section',undefined,'weekly-feature practice-schedule-section');featured.dataset.scheduleSection='live';featured.setAttribute('aria-label','Current mock tests');
  const heading=(title,count,extra='')=>{const row=node('div',undefined,'catalog-heading practice-section-heading '+extra),chip=node('span',String(count),'practice-section-count');row.append(node('h2',title),chip);return {row,chip}};
  const liveTitle=heading('Live mock tests',scheduled.live.length,'weekly-heading');featured.append(liveTitle.row);
  const featuredGrid=window.SarkariPeExamInstructions?.seriesGrid?.('cards weekly-card-grid')||node('div',undefined,'cards weekly-card-grid');featured.append(featuredGrid);catalog.append(featured,window.SarkariPeExamInstructions?.seriesTools?.(rules,explore)||rules);if(!explore.isConnected)catalog.append(explore);
  if(!scheduled.live.length)featuredGrid.append(node('p','No live practice window right now. You can practise past mocks below.','muted'));
  const upcomingSection=node('section',undefined,'practice-schedule-section'),upcomingGrid=window.SarkariPeExamInstructions?.seriesGrid?.('cards')||node('div',undefined,'cards');upcomingSection.dataset.scheduledUpcoming='true';upcomingSection.dataset.scheduleSection='upcoming';const upcomingTitle=heading('Upcoming mock tests',scheduled.upcoming.length);upcomingSection.append(upcomingTitle.row,upcomingGrid);catalog.append(upcomingSection);upcomingSection.hidden=!scheduled.upcoming.length;
  const pastTitle=heading('Past mocks',past.length),pastCount=pastTitle.chip,pastSection=node('section',undefined,'practice-schedule-section');pastSection.dataset.scheduleSection='past';
  const grid=window.SarkariPeExamInstructions?.seriesGrid?.('cards')||node('div',undefined,'cards');pastSection.append(pastTitle.row,grid);catalog.append(pastSection);
  const jump=window.SarkariPeExamInstructions?.seriesSectionNav?.({live:{region:featured,count:liveTitle.chip},upcoming:{region:upcomingSection,count:upcomingTitle.chip},past:{region:pastSection,count:pastCount}});
  if(!past.length)grid.append(node('p','More practice papers will appear here when published.','muted'));
  const releasedCards=[];
  function appendPaper(r,target,archived=false){
   const p=series.profiles[r.profile];
   const hist=archived?archivedHistory(r):getHistory(r),saved=get(liveKey(r),null),active=validState(saved,r)&&!saved.finishedAt&&!saved.convertedToFlexible,stillRunning=active&&remaining(saved,p)>0;
   const flexSaved=get(liveKey(r,'flexible'),null),flexActive=validState(flexSaved,r,'flexible')&&!flexSaved.finishedAt,flexRunning=flexActive&&remaining(flexSaved,p)>0,flexHist=archived?archivedHistory(r,'flexible'):getHistory(r,'flexible');
   const stateLabel=stillRunning?'In progress':active?'Past attempt':hist.length?'Completed':archived?'Archived':'Not started';
   const frame=window.SarkariPeExamInstructions?.seriesCard?.({title:displayMockTitle(r),state:stateLabel,running:stillRunning,meta:allMains?'':format(r),className:'card',actionsClass:'buttons',mockDifficulty:r.mockDifficulty??null});
   const card=frame?.card||node('article',undefined,'card');card.dataset.paper=r.path;if(archived)card.dataset.archived='true';
   if(!frame){const cardHead=node('div',undefined,'card-heading'),state=node('span',stateLabel,stillRunning?'card-state running':'card-state');cardHead.append(node('h3',displayMockTitle(r)),state);card.append(cardHead);if(!allMains)card.append(node('p',format(r),'card-meta'))}
   const locked=!archived&&(!calendar||!paperId(r)||!calendar.canStart(r.profile,paperId(r)));
   if(!archived&&calendar)card.append(calendar.badge(document,r.profile,paperId(r)));
    if(p.general)card.append(node('p','80 nursing + 20 general knowledge/aptitude','muted'));
   const buttons=frame?.actions||node('div',undefined,'buttons');let regularPrimary=null;
   if(active)buttons.append(btn(stillRunning?'Resume timed attempt':'View past attempt',()=>open(r,'resume'),'primary'));
   if(!archived&&!locked){regularPrimary=btn('Open Mock Test',()=>previewTest(r,flexibleRecord(r)?'flexible':'strict'),'primary');buttons.append(regularPrimary)}
   if(flexibleRecord(r)&&!archived&&!locked)buttons.append(btn('Start Strict Simulation',()=>previewTest(r,'strict'),'strict-simulation-button'));
   
   if(flexActive)buttons.append(btn(flexRunning?(isPaused(flexSaved)?'Resume paused practice':'Resume flexible practice'):'View past flexible practice',()=>open(r,'resume',null,'flexible'),'flex-practice-button'));
   if(buttons.children.length)card.append(buttons);
   if(regularPrimary&&!active&&!flexActive&&!hist.length&&!flexHist.length)window.SarkariPeExamInstructions?.linkCard?.(card,regularPrimary);
   // Mode guidance is shared in Exam rules and pre-test instructions. State is shown by resume/review actions.
   if(archived)card.append(node('p','This earlier version is kept for your saved results or an existing attempt. New tests use the current version.','muted'));
   else if(saved&&!validState(saved,r))card.append(node('p','Saved attempt from an older paper version. Completed results are kept.','muted'));
   if(hist.length){const h=node('details',undefined,'history'),seen=new Set(),ordered=hist.slice().sort((a,b)=>(Number(new Date(b.finishedAt))||0)-(Number(new Date(a.finishedAt))||0)||a.id.localeCompare(b.id)).filter(row=>!seen.has(row.id)&&seen.add(row.id)),latest=ordered[0],historyBody=node('div',undefined,'master-history-body');let page=0;h.append(node('summary','Saved results · '+ordered.length),node('p','Latest: '+latest.outcome.score.toFixed(2)+' / '+latest.outcome.total+' · '+historyDuration(latest),'latest-score'),historyBody);function paintHistory(){historyBody.replaceChildren();const info=historyPageInfo(ordered.length,page);page=info.page;for(const row of ordered.slice(info.start,info.end)){const score=row.outcome.score.toFixed(2);historyBody.append(btn(new Date(row.finishedAt).toLocaleString()+' · '+score+'/'+row.outcome.total+' · '+historyDuration(row),()=>open(r,'history',row)))}const nav=historyPager(info,'saved test results',(next,control)=>{page=next;paintHistory();focusHistoryPage(historyBody,control)});if(nav)historyBody.append(nav)}h.addEventListener('toggle',()=>{if(h.open&&!historyBody.children.length)paintHistory()});card.append(h)}
   if(flexHist.length){const h=node('details',undefined,'history flexible-history'),seen=new Set(),ordered=flexHist.slice().sort((a,b)=>(Number(new Date(b.finishedAt))||0)-(Number(new Date(a.finishedAt))||0)||a.id.localeCompare(b.id)).filter(row=>!seen.has(row.id)&&seen.add(row.id)),historyBody=node('div',undefined,'master-history-body');let page=0;h.append(node('summary','Flexible practice results · '+ordered.length),historyBody);function paintFlexHistory(){historyBody.replaceChildren();const info=historyPageInfo(ordered.length,page);page=info.page;for(const row of ordered.slice(info.start,info.end))historyBody.append(btn(new Date(row.finishedAt).toLocaleString()+' · '+row.outcome.score.toFixed(2)+'/'+row.outcome.total+' · '+historyDuration(row),()=>open(r,'history',row,'flexible')));const nav=historyPager(info,'flexible practice results',(next,control)=>{page=next;paintFlexHistory();focusHistoryPage(historyBody,control)});if(nav)historyBody.append(nav)}h.addEventListener('toggle',()=>{if(h.open&&!historyBody.children.length)paintFlexHistory()});card.append(h)}
   target.append(card);if(!archived)releasedCards.push({record:r,card});if(linkedPaper===r.path&&safePath(linkedPaper)){card.tabIndex=-1;const highlight=()=>{if(card.isConnected){card.focus({preventScroll:true});card.scrollIntoView({block:'center'})}};const registry=window.SarkariPeExams;if(registry?.afterStartup)registry.afterStartup(highlight);else highlight();linkedPaper=null}
  }
  for(const {record:r} of scheduled.live)appendPaper(r,featuredGrid);
  for(const {record:r} of scheduled.upcoming)appendPaper(r,upcomingGrid);
  for(const r of past)appendPaper(r,grid);
  const difficultyUI=window.SarkariPeExamInstructions;if(difficultyUI?.mockDifficultyFilter){
   const empty=node('p','No past mocks match this difficulty.','muted');empty.hidden=true;grid.append(empty);
   const filter=difficultyUI.mockDifficultyFilter(list,level=>{
    for(const {record,card} of releasedCards)card.hidden=!difficultyUI.mockDifficultyMatches(record,level);
    featured.hidden=level!=='all'&&!scheduled.live.some(({record})=>difficultyUI.mockDifficultyMatches(record,level));
    upcomingSection.hidden=!scheduled.upcoming.some(({record})=>difficultyUI.mockDifficultyMatches(record,level));
    const count=rows=>rows.filter(({record})=>difficultyUI.mockDifficultyMatches(record,level)).length;
    liveTitle.chip.textContent=String(count(scheduled.live));upcomingTitle.chip.textContent=String(count(scheduled.upcoming));
    const visible=past.filter(r=>difficultyUI.mockDifficultyMatches(r,level)).length;pastCount.textContent=String(visible);empty.hidden=level==='all'||visible>0;jump?.update();
   });const toolbar=node('div',undefined,'series-filter-toolbar');if(jump)toolbar.append(jump.nav);toolbar.append(filter);featured.after(toolbar);
  }else if(jump)featured.after(jump.nav);
  const archiveRows=(Array.isArray(series.archives)?series.archives:[]).filter(r=>r.archived===true&&safePath(r.path)&&(hasArchivedAttempt(r)||linkedPaper===r.path));
  if(archiveRows.length){const archived=node('details',undefined,'history archived-master-history'),archiveGrid=window.SarkariPeExamInstructions?.seriesGrid?.('cards')||node('div',undefined,'cards');archived.append(node('summary','Previous mock versions · '+archiveRows.length),archiveGrid);archived.open=archiveRows.some(r=>linkedPaper===r.path||['strict','flexible'].some(mode=>{const saved=get(liveKey(r,mode),null);return validState(saved,r,mode)&&!saved.finishedAt}));catalog.append(archived);for(const r of archiveRows)appendPaper(r,archiveGrid,true)}
  // The approved NORCET-Mains-Series-Plan.md target is 100 distinct full tests.
  // Upcoming is an editorial status only: never add held/pending papers to the grid.
  const plannedMore=mains.length>0&&mains.length<100,heldMains=Array.isArray(series.held)&&series.held.some(r=>typeof r?.path==='string'&&/^Mock-Tests\/NORCET-Mains-Test-Series-\d{3}-160(?:-v(?:[2-9]|[1-9]\d))?\.md$/.test(r.path)&&!list.some(p=>p.path===r.path));
  if(plannedMore||heldMains){const upcoming=node('p',undefined,'series-upcoming');upcoming.append(node('strong','In preparation'),node('span','More NORCET Mains mock tests in preparation.'));upcoming.dataset.upcomingFamily='nursing';catalog.append(upcoming)}
  stopCalendar=calendar?.watch(catalog,drawCatalog,{canRefresh:()=>!catalog.hidden&&!opening&&!mockPreview?.open&&!mockNavBackPending});
 }
 function previewTest(r,initialMode){
  if(opening||mockNavBackPending||mockPreview?.open||r.archived===true||!allowNew(r))return;
  const instructions=window.SarkariPeExamInstructions,p=series.profiles[r.profile];
  if(!instructions||!p){say('Test instructions could not load. Refresh this page and try again.',true);return}
  const flexibleRules=flexibleRecord(r)?instructions.masterRules(p,'flexible'):null;if(flexibleRules)flexibleRules.rules=flexibleRules.rules.map(rule=>rule.startsWith('Saving and leaving')?'Use Pause Timer to freeze flexible practice. Questions are hidden until you resume. Saving and leaving without pausing keeps the timer running.':rule);
  const modeOptions=flexibleRules?{flexible:flexibleRules,strict:instructions.masterRules(p,'strict')}:null;
  let started=false;
  const config={...instructions.masterRules(p,initialMode),title:displayMockTitle(r),mockDifficulty:r.mockDifficulty??null,preview:'Free independent '+(registryAPI?.preparationLabel?.('nursing')||'nursing preparation')+' · '+p.questions+' questions · '+p.minutes+' minutes. Read the official-pattern reference and practice controls before starting.',master:true,modeOptions,initialMode,
   savedNotice(mode){const saved=get(liveKey(r,mode),null);return validState(saved,r,mode)&&!saved.finishedAt&&!saved.convertedToFlexible?'A saved unfinished attempt exists in this mode. Starting a replacement requires confirmation. Your completed results are retained.':'Your completed results are retained. The timer starts only when the approved paper opens after you are ready.'},
   onStart(mode){if(!allowNew(r))return;started=true;open(r,'new',null,mode)}
  };
  instructions.open(config);
  const dialog=document.querySelector('dialog.exam-instructions[open]');
  if(dialog){mockPreview=dialog;reserveMockNav(r);dialog.addEventListener('close',()=>{if(mockPreview!==dialog)return;mockPreview=null;if(!started&&!mockNavClosing&&mockNavState()?.view==='detail')consumeMockNav()},{once:true})}
 }
 async function open(r,mode,row,practiceMode='strict'){
  if(opening||mockNavBackPending)return;
  if(mode==='new'&&!allowNew(r))return;
  if(practiceMode==='flexible'&&!flexibleRecord(r)){say('Flexible practice is available for Mains papers only.',true);return}
  if(r.archived===true&&mode!=='resume'&&(mode!=='history'||!row||!archivedHistory(r,practiceMode).some(a=>a.id===row.id&&a.signature===r.signature))){say('This earlier paper is kept only for your saved results and existing attempts.',true);return}
  if(!reserveMockNav(r,mode==='history'?row:null))return;
  const epoch=++openEpoch;opening=true;activeMode=practiceMode;say('Loading test…');
  // The instruction dialog has just closed. Acquire the existing centered
  // startup cover synchronously, before awaiting the approved paper or images.
  // A new timed attempt is still created only after that load (and consent).
  const trigger=document.activeElement,releaseLoading=window.SarkariPeExams?.beginStartupWork?.(true);openCoverRelease=releaseLoading;
  let confirmationView=null,focusAfterLoad=false;
  try{const loaded=await loadPaper(r);if(epoch!==openEpoch)return;({record,profile,bank,paperImages}=loaded);say('');if(mode==='history'){if(row.signature!==r.signature){showSummary(row,true);return}showSummary(row);return}
   const saved=get(liveKey(r,practiceMode),null);
   if(mode==='resume'){if(!validState(saved,r,practiceMode)||saved.finishedAt||saved.convertedToFlexible){drawCatalog();return}attempt=saved;attempt.answerActivity=window.NursingStreak?.restoreAnswerEvents?.(saved.answerActivity,bank,saved.answers)||{};initTiming(attempt,true)}
   else{if(!allowNew(r))return;if(validState(saved,r,practiceMode)&&!saved.finishedAt&&!saved.convertedToFlexible){if(!remaining(saved,profile)){attempt=saved;finish();return}const id=saved.id;
    // Do not apply the network startup timeout to a learner's decision.
    // Keep catalogue cards out of view during the explicit replacement prompt.
    confirmationView={catalog:catalog.hidden,guide:nativeGuide?.hidden};catalog.hidden=true;if(nativeGuide)nativeGuide.hidden=true;
    const decision=window.SarkariPeExamInstructions?.confirmAction?.({owner:catalog,title:'Replace Unfinished Attempt?',message:'Your completed results are retained, but your current unfinished attempt will be replaced.',confirmLabel:'Replace Attempt'});
    releaseLoading?.();const confirmed=await decision;if(epoch!==openEpoch||!confirmed)return;const latest=get(liveKey(r,practiceMode),null);if(!validState(latest,r,practiceMode)||latest.id!==id||latest.finishedAt||latest.convertedToFlexible){say('The saved attempt changed. Reopen the mock before starting again.',true);return}}if(!allowNew(r))return;const now=Date.now();current=0;attempt={id:globalThis.crypto?.randomUUID?.()||String(now)+'-'+Math.random(),signature:r.signature,start:now,lastSeen:now,answers:{},answerActivity:{},marked:{},...(practiceMode==='flexible'?{mode:'flexible'}:{})};initTiming(attempt);updateAttempt()}
   shownSection=-1;shownQuestion=-1;const sect=sectionAt(attempt,profile);if(!sect){finish();return}const savedPosition=Number.isInteger(attempt.current)&&attempt.current>=sect.first&&attempt.current<=sect.last;current=savedPosition?attempt.current:sect.first;view(exam);drawQuestion();focusAfterLoad=!exam.hidden;if(mode==='resume'&&!savedPosition&&!exam.hidden){say('Section '+(shownSection+1)+' is open.'+(activeMode==='strict'?' Earlier sections are locked.':''));focusQuestion()}timer=exam.hidden?null:setInterval(tick,500)
  }catch(e){if(epoch===openEpoch)say(e.message||'Unable to open mock test.',true)}finally{
   if(epoch!==openEpoch){releaseLoading?.();return}
   openCoverRelease=null;
   if(confirmationView&&exam.hidden&&results.hidden){catalog.hidden=confirmationView.catalog;if(nativeGuide)nativeGuide.hidden=confirmationView.guide}
   releaseLoading?.();opening=false;
   // The existing view focus ran while the cover was visible. Restore focus
   // only after the actual question is ready, without touching the clock.
   if(focusAfterLoad&&!exam.hidden&&document.visibilityState!=='hidden'){
    if(exam.dataset.paused==='true')(exam.querySelector('h2')||exam).focus({preventScroll:true});
    else if(byId('master-question-heading'))focusQuestion();else exam.focus({preventScroll:true});
   }else if(!results.hidden)results.focus({preventScroll:true});else if(!catalog.hidden&&trigger?.isConnected)trigger.focus({preventScroll:true});
   if(exam.hidden&&results.hidden&&!catalog.hidden)consumeMockNav(false);
  }
 }
 function sync(){
  const saved=get(liveKey(record,modeOf(attempt)),null);
  if(validState(saved,record,modeOf(attempt))&&saved.id===attempt.id){
   if(saved.convertedToFlexible){drawCatalog();say('This attempt has moved to flexible practice. Resume it from the mock series.');return false}
   if(saved.finishedAt){attempt=saved;showSummary(attempt);return false}
   if(clockRevision(saved)>clockRevision(attempt)||clockRevision(saved)===clockRevision(attempt)&&saved.lastSeen>attempt.lastSeen){attempt=saved;attempt.answerActivity=window.NursingStreak?.restoreAnswerEvents?.(saved.answerActivity,bank,saved.answers)||{};initTiming(attempt,true);visit=null;if(modeOf(attempt)==='flexible'&&Number.isInteger(saved.current))current=saved.current;const s=sectionAt(attempt,profile);if(s&&current>=s.first&&current<=s.last)startVisit(s)}
  }else if(saved&&saved.id!==attempt.id){clearInterval(timer);timer=null;visit=null;drawCatalog();say('This attempt was changed in another tab.',true);return false}
  return true
 }
 async function convertToFlexible(){
  if(activeMode!=='strict'||!flexibleRecord(record)||!sync()||!remaining(attempt,profile))return;
  const prior=get(liveKey(record,'flexible'),null);if(validState(prior,record,'flexible')&&!prior.finishedAt){say('A flexible attempt already exists. Save and leave, then finish that attempt before switching this one.',true);return}
  const id=attempt.id,confirmed=await window.SarkariPeExamInstructions?.confirmAction?.({owner:exam,title:'Switch to Flexible Practice?',message:'Your answers, review marks and remaining overall time are kept. You can revisit all sections. This will no longer be a strict simulation result.',confirmLabel:'Switch Mode'});
  if(!confirmed||exam.hidden||activeMode!=='strict'||attempt?.id!==id||!sync()||!remaining(attempt,profile))return;
  const latestPrior=get(liveKey(record,'flexible'),null);if(validState(latestPrior,record,'flexible')&&!latestPrior.finishedAt){say('A flexible attempt already exists. Finish it before switching this one.',true);return}
  endVisit(elapsed(attempt),true);if(!updateAttempt())return;const before={...attempt},converted={...before,mode:'flexible',current};
  if(!put(liveKey(record,'flexible'),converted))return;
  if(!put(liveKey(record,'strict'),{...before,convertedToFlexible:true})){try{if(latestPrior===null)localStorage.removeItem(liveKey(record,'flexible'));else localStorage.setItem(liveKey(record,'flexible'),JSON.stringify(latestPrior))}catch{}say('Could not safely switch modes. Your strict attempt is retained.',true);return}
  attempt=converted;activeMode='flexible';shownSection=-1;shownQuestion=-1;view(exam);drawQuestion();focusQuestion()
 }
 function pauseFlexible(){
  if(!sync()||modeOf(attempt)!=='flexible'||isPaused(attempt)||attempt.finishedAt)return;
  // Check the remaining time before recording a pause. Never pause an expired attempt.
  const now=wallNow(attempt);if(now>=overallDeadline(attempt,profile)){finish();return}
  endVisit(now,true);const before={...attempt};
  attempt.pausedAt=now;attempt.pausedMs=pausedMs(before);attempt.clockRevision=clockRevision(before)+1;
  if(!updateAttempt()){attempt=before;const s=sectionAt(attempt,profile);if(s)startVisit(s);return}
  drawPaused()
 }
 function resumeFlexible(){
  if(!sync()||modeOf(attempt)!=='flexible'||!isPaused(attempt)||attempt.finishedAt)return;
  const before={...attempt},now=wallNow(attempt);
  attempt.pausedMs=pausedMs(before)+Math.max(0,now-before.pausedAt);delete attempt.pausedAt;attempt.clockRevision=clockRevision(before)+1;
  if(!updateAttempt()){attempt=before;drawPaused();return}
  shownSection=-1;shownQuestion=-1;drawQuestion();focusQuestion()
 }
 function drawPaused(){
  if(!isPaused(attempt))return;
  window.SarkariPeExamInstructions?.stopCamera?.();
  visit=null;shownSection=-1;shownQuestion=-1;exam.dataset.paused='true';exam.replaceChildren();
  const panel=node('section',undefined,'result-card'),heading=node('h2','Practice paused');panel.style.gridColumn='1 / -1';heading.tabIndex=-1;
  const time=node('p','Time remaining · '+clock(remaining(attempt,profile)),'timer');time.setAttribute('aria-label','Paused time remaining');time.setAttribute('role','timer');
  const note=node('p','Your answers and remaining time are saved. Questions are hidden until you resume. You can leave this page while paused.','muted'),actions=node('div',undefined,'buttons');
  actions.append(btn('Resume Timer',resumeFlexible,'primary'),btn('Save and Leave',()=>returnToList()));panel.append(heading,time,note,actions);const focusControls=window.SarkariPeExamInstructions?.focusControls?.();if(focusControls)panel.append(focusControls);exam.append(panel);
  say('');if(document.visibilityState!=='hidden')heading.focus({preventScroll:true})
 }
 function tick(){if(completionPending)return;
  if(!attempt||!sync())return;
  if(isPaused(attempt)){if(exam.dataset.paused!=='true')drawPaused();return}
  if(exam.dataset.paused==='true'){drawQuestion();focusQuestion()}
  const s=sectionAt(attempt,profile);if(!s){finish();return}
  if(s.index!==shownSection||(modeOf(attempt)==='flexible'&&shownQuestion!==current)){endVisit(elapsed(attempt),true);if(modeOf(attempt)!=='flexible')current=s.first;updateAttempt();drawQuestion();if(!exam.hidden){say('Section '+(shownSection+1)+' is open.'+(modeOf(attempt)==='strict'?' Earlier sections are locked.':''));focusQuestion()}}
  const time=byId('section-clock'),ring=byId('section-ring'),total=byId('total-clock');if(time&&ring)updateRing(ring,time,s.deadline-elapsed(attempt),profile,modeOf(attempt)==='flexible');if(total)total.textContent=clock(remaining(attempt,profile));updateSectionEnd(s);if(visit&&Date.now()-lastTimingSave>=2000){endVisit();updateAttempt()}
 }
 function edit(cb,kind,expectedSection=shownSection,expectedQuestion=current){
  if(!sync()||isPaused(attempt)){if(isPaused(attempt))drawPaused();return}
  const s=sectionAt(attempt,profile);if(!s){finish();return}
  if(s.index!==shownSection||s.index!==expectedSection||current!==expectedQuestion||current<s.first||current>s.last){tick();return}
  const q=bank[current],now=kind==='answer'?new Date():null;endVisit(elapsed(attempt),true);if(!attempt.answerActivity)attempt.answerActivity=window.NursingStreak?.restoreAnswerEvents?.(null,bank,attempt.answers)||{};const hadActivity=Object.hasOwn(attempt.answerActivity,q.id),activity=now?window.NursingStreak?.captureAnswer?.(attempt.answerActivity,q,now):null;cb(q);const saved=updateAttempt();if(!saved&&!hadActivity)delete attempt.answerActivity[q.id];if(saved&&kind==='answer'&&activity?.day===window.NursingStreak?.localStudyDay?.(now)){try{window.NursingStreak?.recordStudyDay?.('master-answer',{now})}catch{/* Streak tracking must never interrupt a timed attempt. */}}startVisit(s);
  for(const input of exam.querySelectorAll('input[name=answer]'))input.checked=attempt.answers[q.id]===input.value;
  const mark=byId('mark-review');if(mark){mark.textContent=attempt.marked[q.id]?'Remove Review Mark':'Mark for Review';mark.setAttribute('aria-pressed',String(!!attempt.marked[q.id]))}
  const clear=byId('clear-answer');if(clear)clear.disabled=!attempt.answers[q.id];updateSectionEnd(s);
  const palette=exam.querySelector('.palette button[aria-current=true]');if(palette){palette.dataset.state=attempt.marked[q.id]?'review':attempt.answers[q.id]?'answered':'unanswered';palette.setAttribute('aria-label','Question '+(current+1)+' '+palette.dataset.state)}
 }
 function focusQuestion(){const heading=byId('master-question-heading');if(!heading)return;window.scrollTo(0,0);if(document.visibilityState!=='hidden')heading.focus({preventScroll:true})}
 function updateSectionEnd(s){const t=byId('section-end-clock'),summary=byId('section-end-count');if(!t||!summary||s.index!==shownSection)return;const left=clock(s.deadline-elapsed(attempt));if(t.textContent!==left)t.textContent=left;let answered=0,marked=0;for(let i=s.first;i<=s.last;i++){const id=bank[i].id;if(attempt.answers[id])answered++;if(attempt.marked[id])marked++}const label=answered+' / '+profile.sectionQuestions+' answered · '+marked+' marked for review';if(summary.textContent!==label)summary.textContent=label}
 function reviewSection(expectedSection){if(!sync()||isPaused(attempt))return;const s=sectionAt(attempt,profile);if(!s||s.index!==shownSection||s.index!==expectedSection){tick();return}const indexes=Array.from({length:s.last-s.first+1},(_,i)=>s.first+i),target=indexes.find(i=>attempt.marked[bank[i].id])??indexes.find(i=>!attempt.answers[bank[i].id])??s.first;navigate(target,s.index);if(!exam.hidden)focusQuestion()}
 function navigate(i,expectedSection=shownSection){if(!sync()||isPaused(attempt))return;const s=sectionAt(attempt,profile);if(s&&s.index===shownSection&&s.index===expectedSection&&Number.isInteger(i)&&(modeOf(attempt)==='flexible'?i>=0&&i<profile.questions:i>=s.first&&i<=s.last)){endVisit(elapsed(attempt),true);current=i;updateAttempt();drawQuestion();if(modeOf(attempt)==='flexible'&&!exam.hidden)focusQuestion()}else tick()}
 function drawQuestion(){
  if(isPaused(attempt)){drawPaused();return}delete exam.dataset.paused;
  const s=sectionAt(attempt,profile);if(!s){finish();return}shownSection=s.index;const flexible=modeOf(attempt)==='flexible';
  if(current<s.first||current>s.last)current=s.first;shownQuestion=current;
  startVisit(s);exam.replaceChildren();const header=node('div',undefined,'exam-header'),section=node('strong','Section '+(s.index+1)+' of '+profile.sections);
  const clocks=node('div',undefined,'clock-group'),ring=node('div',undefined,'countdown-ring'),face=node('div',undefined,'countdown-face'),st=node('span',undefined,'timer'),tt=node('span',clock(remaining(attempt,profile)),'timer');ring.id='section-ring';ring.setAttribute('role','timer');ring.setAttribute('aria-label',flexible?'Overall practice time remaining':'Section time remaining');st.id='section-clock';tt.id='total-clock';face.append(st);ring.append(face);updateRing(ring,st,s.deadline-elapsed(attempt),profile,flexible);const sectionTimer=node('div',undefined,'section-countdown');sectionTimer.append(ring,node('span',flexible?'Overall time':'Section time','clock-caption'));clocks.append(sectionTimer);if(!flexible){const total=node('div',undefined,'total-countdown');total.setAttribute('role','timer');total.setAttribute('aria-label','Total exam time remaining');total.append(node('span','Total exam time','clock-caption'),tt);clocks.append(total)}else clocks.append(node('span','Flexible practice · not official format','flex-timer-label'));
  const leave=node('div',undefined,'save-leave');const save=btn('Save and Leave',()=>returnToList());save.setAttribute('aria-describedby','leave-note');const note=node('small',flexible?'Overall timer keeps running.':'Timer keeps running. Sections still lock.','muted');note.id='leave-note';leave.append(save,note);if(flexible)leave.append(btn('Pause Timer',pauseFlexible));if(!flexible&&flexibleRecord(record))leave.append(btn('Switch to Flexible Practice',convertToFlexible));header.append(section,clocks,leave);const focusControls=window.SarkariPeExamInstructions?.focusControls?.();if(focusControls)header.append(focusControls);exam.append(header);
  const questionIndex=current,q=bank[questionIndex],box=node('article',undefined,'question'),questionHeading=node('h3',q.stem);questionHeading.id='master-question-heading';questionHeading.tabIndex=-1;box.append(node('p','Question '+(current+1)+' of '+profile.questions,'muted'),questionHeading);appendPromptImages(box,q);const choices=node('fieldset',undefined,'choices');choices.append(node('legend','Select one answer'));
  for(let i=0;i<4;i++){const lab=node('label',undefined,'choice'),input=node('input');input.type='radio';input.name='answer';input.value=labels[i];input.checked=attempt.answers[q.id]===labels[i];input.onchange=()=>{if(input.checked)edit(q=>attempt.answers[q.id]=input.value,'answer',s.index,questionIndex)};lab.append(input,node('span',labels[i]+'. '+q.options[i]));choices.append(lab)}box.append(choices);
  const controls=node('div',undefined,'buttons');const prev=btn('Previous Question',()=>navigate(questionIndex-1,s.index));prev.disabled=flexible?current===0:current===s.first;const atSectionEnd=current===s.last;const reviewAtEnd=(!flexible&&atSectionEnd)||(flexible&&current===profile.questions-1);const next=btn(reviewAtEnd?'Review Section':'Next Question',()=>reviewAtEnd?reviewSection(s.index):navigate(questionIndex+1,s.index),'primary exam-action-accent');if(atSectionEnd&&!flexible)next.setAttribute('aria-describedby','section-end-note');const clear=btn('Clear Answer',()=>edit(q=>delete attempt.answers[q.id],undefined,s.index,questionIndex));clear.id='clear-answer';clear.disabled=!attempt.answers[q.id];const review=btn(attempt.marked[q.id]?'Remove Review Mark':'Mark for Review',()=>edit(q=>{if(attempt.marked[q.id])delete attempt.marked[q.id];else attempt.marked[q.id]=true},undefined,s.index,questionIndex));review.id='mark-review';review.setAttribute('aria-pressed',String(!!attempt.marked[q.id]));controls.append(prev,next,clear,review);box.append(controls);
  if(flexible){const sectionNav=node('div',undefined,'buttons flex-section-controls');const back=btn('Previous Section',()=>navigate(s.first-profile.sectionQuestions,s.index));back.disabled=s.index===0;const forward=btn('Next Section',()=>navigate(s.last+1,s.index));forward.disabled=s.index===profile.sections-1;sectionNav.append(back,forward);box.append(sectionNav)}
  if(atSectionEnd&&!flexible){const finalSection=s.index===profile.sections-1,boundary=node('section',undefined,'section-end-note');boundary.id='section-end-note';boundary.setAttribute('aria-label','End of current section');const title=node('strong',finalSection?'Last question of the final section':'End of section '+(s.index+1)),count=node('p',undefined,'section-end-count');count.id='section-end-count';const message=node('p'),endClock=node('span',undefined,'section-end-clock');endClock.id='section-end-clock';endClock.setAttribute('role','timer');endClock.setAttribute('aria-label',finalSection?'Time until automatic exam submission':'Time until next section opens');message.append(node('span',finalSection?'The exam submits automatically in ':'Section '+(s.index+2)+' opens automatically in '),endClock,node('span','. Earlier sections stay locked. You can review this section until the timer ends.'));boundary.append(title,count,message);box.append(boundary)}
  exam.append(box);updateSectionEnd(s);
  const sidebar=node('aside',undefined,'exam-palette-sidebar');sidebar.setAttribute('aria-label','Question navigation and submission');const guest=window.SarkariPeExamInstructions?.guest?.(true);if(guest)sidebar.append(guest);
  const navigationLabel=flexible?'Question navigation · section '+(s.index+1)+' of '+profile.sections:'Question navigation · current section only',nav=window.SarkariPeExamInstructions?.paletteDisclosure?.(navigationLabel,'review-panel')||node('details',undefined,'review-panel');nav.open=true;if(!nav.children.length)nav.append(node('summary',navigationLabel));nav.append(node('p','Green: answered · Dashed: marked for review.','muted'));const palette=node('div',undefined,'palette');for(let i=s.first;i<=s.last;i++){const qi=bank[i],b=btn(String(i+1),()=>navigate(i,s.index));b.dataset.state=attempt.marked[qi.id]?'review':attempt.answers[qi.id]?'answered':'unanswered';b.setAttribute('aria-label','Question '+(i+1)+' '+b.dataset.state);if(i===current)b.setAttribute('aria-current','true');palette.append(b)}nav.append(palette);sidebar.append(nav);
  const foot=node('div',undefined,'buttons');foot.append(btn('Submit Test',submitTest,'primary exam-action-accent'));sidebar.append(foot);window.SarkariPeExamInstructions?.decorateSimulator?.(exam,header,box,sidebar);exam.append(sidebar)
 }
 async function submitTest(){
  if(!attempt||attempt.finishedAt||completionPending||exam.hidden||!sync())return;
  const id=attempt.id,accepted=await window.SarkariPeExamInstructions?.confirmAction?.({owner:exam,title:'Submit Test?',message:'Your test will end. Answers and explanations will become available. Unanswered questions receive zero.',confirmLabel:'Submit Test'});
  if(accepted&&!exam.hidden&&attempt?.id===id&&!completionPending&&sync())finish()
 }
 function finish(){
  if(completionPending)return;
  if(isPaused(attempt)){drawPaused();return}
  const showCompletion=!attempt.finishedAt&&!exam.hidden;
  if(!attempt.finishedAt){endVisit(elapsed(attempt),true);if(attempt.timing){attempt.timing.durationMs=timeInExam(attempt,profile);if(modeOf(attempt)==='strict')attempt.timing.sectionElapsedMs=Object.fromEntries(Array.from({length:profile.sections},(_,i)=>[i,sectionElapsed(attempt.timing.durationMs,profile,i)]))}attempt.finishedAt=Math.min(elapsed(attempt),overallDeadline(attempt,profile));attempt.lastSeen=Math.max(attempt.lastSeen,attempt.finishedAt);attempt.outcome=scoreBank(bank,attempt.answers,profile.penalty);const subjects=subjectResults(bank,attempt);if(subjects)attempt.subjects=subjects;const mode=modeOf(attempt),rows=getHistory(record,mode).filter(a=>a.id!==attempt.id);const historySaved=put(historyKey(record,mode),[{...attempt},...rows]),liveSaved=put(liveKey(record,mode),attempt);if(historySaved||liveSaved)window.NursingStreak?.persistAnswerEvents?.(record.path,bank,attempt.answerActivity,attempt.id,{selected:attempt.answers,finished:true})}
  if(showCompletion&&window.SarkariPeExamInstructions?.completedAction){
   if(timer)clearInterval(timer);timer=null;visit=null;completionPending=true;
   const finished=attempt;window.SarkariPeExamInstructions.dismissAction?.(exam);window.SarkariPeExamInstructions.endSession?.();
   exam.replaceChildren(node('p','Test completed. Your results are ready.','result-card'));
   window.SarkariPeExamInstructions.completedAction({owner:exam}).then(()=>{completionPending=false;if(attempt?.id===finished.id&&!exam.hidden)showSummary(finished)});return
  }
  showSummary(attempt)
 }
 function resultKind(answer,key){return answer===key?'correct':answer?'incorrect':'unanswered'}
 function resultLabel(kind){return kind==='correct'?'✓ Correct':kind==='incorrect'?'✕ Incorrect':'Unanswered'}
 function plainText(value){return String(value||'').replace(/\[([^\]\r\n]+)\]\(https?:\/\/[^\s)]+\)/g,'$1').replace(/\*\*|__|`/g,'').trim()}
 function officialReference(raw){
  try{const url=new URL(raw),host=url.hostname.toLowerCase();if(url.protocol!=='https:'||url.username||url.password)return null;
   const authorities=new Set(["www.nice.org.uk","www.cdc.gov","stacks.cdc.gov","dailymed.nlm.nih.gov","www.dailymed.nlm.nih.gov","www.fda.gov","www.accessdata.fda.gov","nhm.gov.in","www.nhm.gov.in","sickle.nhm.gov.in","www.mohfw.gov.in","tbcindia.mohfw.gov.in","dghs.mohfw.gov.in","www.dghs.mohfw.gov.in","www.icmr.gov.in","www.who.int","iris.who.int","cdn.who.int","tbksp.who.int","www.cancer.gov","newbornscreening.hrsa.gov","medlineplus.gov","www.ahrq.gov","psnet.ahrq.gov","ies.ed.gov","ods.od.nih.gov","www.nhlbi.nih.gov","www.nimh.nih.gov","cpr.heart.org","professional.heart.org","www.heart.org","publications.aap.org","kdigo.org","www.aaos.org","myadlm.org","gi.org","guidelines.ukkidney.org","www.ukkidney.org","www.hematology.org","goldcopd.org","ginasthma.org","www.ginasthma.org","www.asge.org","www.aabb.org","www.acc.org","www.nmc.org.uk","www.endocrine.org","sccm.org","www.resus.org.uk","www.internationalguideline.com","aao.org","www.aao.org","www.esicm.org","www.mhaus.org","www.thyroid.org","www.aasld.org","www.brit-thoracic.org.uk","www1.wfh.org","www.rcog.org.uk","ashpublications.org","diabetesjournals.org"]);
   if(!url.port&&authorities.has(host))return url.href
  }catch{}return null
 }
 function drawRationale(q){
  const box=node('section',undefined,'rationale');box.append(node('h4','Explanation'));
  if(q.rationales&&Array.isArray(q.references)){
   for(const label of labels){const row=node('div',undefined,'rationale-option');row.append(node('strong',label+'.'),node('span',q.rationales[label]));box.append(row)}
   const refs=node('div',undefined,'result-references');refs.append(node('span','Clinical reference','muted'));
   for(const ref of q.references){const href=window.JustMockNursingJsonMaster?.referenceURL(ref.url);if(!href)continue;const link=node('a',ref.title);link.href=href;link.target='_blank';link.rel='noopener noreferrer';refs.append(link)}
   box.append(refs);return box
  }
  const lines=String(q.explanation||'').split(/\r?\n/),refs=new Map();
  for(const raw of lines){const line=raw.trim();if(!line)continue;
   // The accepted key is already displayed above. Preserve every other rationale line.
   if(/^(?:\*\*)?(?:Correct answer|Answer)(?:\*\*)?\s*:\s*(?:\*\*)?[A-D](?:\*\*)?\.?$/i.test(line))continue;
   if(/^(?:[-*]\s*)?(?:\*\*)?(?:Clinical reference|Reference|Source|Guidance)(?:\*\*)?\s*:/i.test(line)){
    for(const match of line.matchAll(/\[([^\]\r\n]+)\]\((https:\/\/[^\s)]+)\)/g)){const href=officialReference(match[2]);if(href)refs.set(href,match[1])}
    // Keep any explanatory prose in a reference line, but never expose raw or competitor URLs.
    const prose=plainText(line).replace(/^[-*]?\s*(?:Clinical reference|Reference|Source|Guidance)\s*:\s*/i,'').replace(/https?:\/\/\S+/g,'').trim();
    if(prose&&!/^(?:Source|Reference|Guidance|Clinical reference)\.?$/i.test(prose)&&!line.includes(']('))box.append(node('p',prose));
    continue
   }
   const text=plainText(line).replace(/https?:\/\/\S+/g,'').trim();if(!text)continue;
   const option=text.match(/^[-*]?\s*([A-D])[.)]\s*(.+)$/);if(option){const row=node('div',undefined,'rationale-option');row.append(node('strong',option[1]+'.'),node('span',option[2]));box.append(row)}else box.append(node('p',text))
  }
  if(refs.size){const references=node('div',undefined,'result-references');references.append(node('span','Clinical reference','muted'));for(const [href,label] of refs){const link=node('a',label==='Source'?'View source':plainText(label)||'View source');link.href=href;link.target='_blank';link.rel='noopener noreferrer';references.append(link)}box.append(references)}
  return box
 }
 function renderAnswerReview(row){
  const rows=bank.map((q,index)=>({q,index,answer:row.answers?.[q.id],kind:resultKind(row.answers?.[q.id],q.key)}));
  const counts={all:rows.length,incorrect:0,unanswered:0,correct:0};for(const item of rows)counts[item.kind]++;
  const section=node('section',undefined,'answer-review');section.append(node('h2','Answer review'));
  const tools=node('div',undefined,'review-tools'),filters=node('div',undefined,'review-filters');filters.setAttribute('role','group');filters.setAttribute('aria-label','Filter answer review');
  const list=node('div',undefined,'result-list'),pager=node('div',undefined,'review-pager'),pageStatus=node('span',undefined,'muted');pageStatus.setAttribute('role','status');
  const controls=new Map(),pageSize=10;let filter='all',page=0;
  for(const [key,label] of [['all','All'],['incorrect','Incorrect'],['unanswered','Unanswered'],['correct','Correct']]){const button=btn(label+' '+counts[key],()=>{filter=key;page=0;draw()});button.setAttribute('aria-pressed',String(key==='all'));controls.set(key,button);filters.append(button)}
  const prev=btn('Previous',()=>{page--;draw()}),next=btn('Next',()=>{page++;draw()});prev.setAttribute('aria-label','Previous review page');next.setAttribute('aria-label','Next review page');pager.append(prev,pageStatus,next);tools.append(filters,pager);section.append(tools,list);results.append(section);
  function card(item){
   const {q,index,answer,kind}=item,d=node('details',undefined,'result-card answer-review-card');d.dataset.result=kind;d.dataset.question=String(index+1);
   const summary=node('summary'),head=node('span',undefined,'review-heading');head.append(node('strong','Question '+(index+1),'review-number'),node('span',resultLabel(kind),'review-badge '+kind));summary.append(head,node('span',q.stem,'review-stem'));d.append(summary);
   const body=node('div',undefined,'review-body');appendPromptImages(body,q);body.append(node('p','Your answer: '+(answer||'Unanswered')+' · Correct answer: '+q.key,'review-answer-note'));
   body.append(node('p','Time on this question: '+(Number.isFinite(row.timing?.questionMs?.[q.id])?durationLabel(row.timing.questionMs[q.id]):row.timing&&!row.timing.partial?'Not visited':'Not recorded'),'muted review-time'));
   const options=node('ul',undefined,'review-options');for(let j=0;j<4;j++){const label=labels[j],correct=label===q.key,chosen=label===answer,option=node('li',undefined,'review-option');option.dataset.correct=String(correct);option.dataset.selected=String(chosen);const choice=node('span',label+'. '+q.options[j]);option.append(choice);if(correct||chosen){const badge=node('span',correct?(chosen?'✓ Correct · Your answer':'✓ Correct answer'):'✕ Your answer','review-option-badge');option.append(badge)}options.append(option)}body.append(options,drawRationale(q));d.append(body);return d
  }
  function draw(){const matches=filter==='all'?rows:rows.filter(r=>r.kind===filter),last=Math.max(0,Math.ceil(matches.length/pageSize)-1);page=Math.max(0,Math.min(last,page));const start=page*pageSize,visible=matches.slice(start,start+pageSize);
   for(const [key,button] of controls)button.setAttribute('aria-pressed',String(key===filter));prev.disabled=page===0;next.disabled=page===last;pageStatus.textContent=matches.length?(start+1)+'–'+(start+visible.length)+' of '+matches.length:'No matching questions';list.replaceChildren(...visible.map(card));if(!visible.length)list.append(node('p','No questions in this category.','muted'))
  }draw()
 }
 function showSummary(row,old=false){
  completionPending=false;window.SarkariPeExamInstructions?.dismissAction?.(exam);
  if(timer)clearInterval(timer);timer=null;visit=null;activeMode=modeOf(row);mockNavWrite('detail',false,record,row);results.replaceChildren();results.classList.add('exam-result-surface');view(results);say('');
  const score=row.outcome,attempted=score.correct+score.wrong,accuracy=attempted?Math.round(score.correct*100/attempted)+'%':'No answers';results.append(node('p','Test Completed','exam-result-kicker'),node('h2',displayMockTitle(record),'result-title'),node('p',new Date(row.finishedAt).toLocaleString(),'muted result-date'));
  const ratingUI=window.SarkariPeExamInstructions,difficultyBadge=ratingUI?.mockDifficultyBadge?.(ratingUI.mockDifficultyForMasterResult?.(record,row,old)??null);if(difficultyBadge)results.append(difficultyBadge);
  if(activeMode==='flexible')results.append(node('p','Flexible practice · same marking, free section navigation, not official simulation or weekly ranking.','muted flex-result-note'));
  const top=node('section',undefined,'result-card result-summary'),scoreHead=node('div',undefined,'result-score-heading');scoreHead.append(node('h3','Score: '+score.score.toFixed(2)+' / '+score.total),btn('Back to Mock Series',()=>returnToList({save:false}),'primary exam-action-accent exam-result-back'));top.append(scoreHead);
  const stats=node('div',undefined,'result-stats');for(const [count,label,kind] of [[score.correct,'Correct','correct'],[score.wrong,'Incorrect','incorrect'],[score.skipped,'Unanswered','unanswered']]){const stat=node('div',undefined,'result-stat '+kind);stat.append(node('strong',String(count)),node('span',label));stats.append(stat)}top.append(stats);
  const timeLine=node('div',undefined,'result-totals');timeLine.append(node('span','Accuracy: '+accuracy));if(row.timing&&Number.isFinite(row.timing.durationMs))timeLine.append(node('span',(activeMode==='flexible'?'Practice duration: ':'Exam duration: ')+durationLabel(row.timing.durationMs)));else timeLine.append(node('span',activeMode==='flexible'?'Practice duration: Not recorded':'Exam duration: Not recorded'));top.append(timeLine);results.append(top);
  window.JustMockAIResultShare?.mount(results,{completed:Number.isFinite(row.finishedAt)&&row.finishedAt>0&&score.total===profile.questions,title:displayMockTitle(record),expectedQuestions:profile.questions,mode:activeMode==='flexible'?'flexible':'strict',score:score.score,maximum:score.total,correct:score.correct,wrong:score.wrong,unanswered:score.skipped,durationMs:row.timing?.durationMs});
  if(row.timing&&Number.isFinite(row.timing.durationMs)){
   const t=row.timing,active=Object.values(t.questionMs||{}).reduce((a,b)=>a+b,0),solved=Object.keys(row.answers||{}).map(k=>t.questionMs?.[k]).filter(Number.isFinite);
   const timePanel=node('details',undefined,'result-card time-details');timePanel.append(node('summary','Time details'),node('p','Recorded question time: '+durationLabel(active)),node('p','Average time on answered questions: '+(solved.length?durationLabel(solved.reduce((a,b)=>a+b,0)/solved.length):'Not recorded')),node('p','Question time counts visible visits, including review. The overall duration includes time away because the clock continues. '+(t.partial?'Timing began after an older attempt was resumed; individual times may be incomplete.':''),'muted'));
   const sectionRows=node('div',undefined,'section-time-list');for(let i=0;i<profile.sections;i++){const sectionRow=node('div',undefined,'section-time-row');sectionRow.append(node('strong','Section '+(i+1)));if(activeMode==='strict')sectionRow.append(node('span',durationLabel(t.sectionElapsedMs?.[i])+' elapsed'));sectionRow.append(node('span',t.sectionMs?.[i]===undefined?(t.partial?'Question time not recorded':'No recorded question visits'):durationLabel(t.sectionMs[i])+' on questions'));sectionRows.append(sectionRow)}timePanel.append(sectionRows);results.append(timePanel)
  }else results.append(node('p','Timing is not recorded for this older attempt.','muted'));
  window.JustMockAIResultShare?.mountTimeWaste?.(results,old?[]:bank.map((q,i)=>({number:i+1,outcome:resultKind(row.answers?.[q.id],q.key),durationMs:row.timing?.questionMs?.[q.id],budgetMs:profile.minutes*60000/profile.questions})),row.timing?.partial);
  const subjectRows=Array.isArray(row.subjects)&&row.subjects.length?row.subjects:!old?subjectResults(bank,row):null;if(subjectRows?.length){const details=node('details',undefined,'result-card subject-results');details.append(node('summary','Subject performance'));const subjects=node('ul',undefined,'subject-list');for(const r of subjectRows){const item=node('li',undefined,'subject-row'),parts=[],attempted=Number.isFinite(r.attempted)?r.attempted:(r.correct||0)+(r.wrong||0);if(attempted){parts.push(r.correct+' / '+attempted+' correct');if(r.wrong)parts.push(r.wrong+' incorrect')}else parts.push('Not attempted');if(r.skipped)parts.push(r.skipped+' unanswered');if(Number.isFinite(r.activeMs)&&r.activeMs>0)parts.push(durationLabel(r.activeMs)+(r.activeMsPartial?' (partial)':''));item.append(node('strong',r.chapter.replaceAll('-',' ')),node('span',parts.join(' · '),'muted'));subjects.append(item)}details.append(subjects);results.append(details)}
  if(old){results.append(node('p','This result is saved from an older version. Individual answer review is unavailable because the question source changed.'));return}
  renderAnswerReview(row)
 }
 addEventListener('storage',e=>{if(record&&e.key===liveKey(record,modeOf(attempt))&&!exam.hidden)tick()});
 document.addEventListener('visibilitychange',()=>{if(!attempt||attempt.finishedAt||exam.hidden)return;if(document.visibilityState==='hidden'){if(sync()){endVisit(elapsed(attempt),true);updateAttempt()}}else{tick();const s=sectionAt(attempt,profile);if(!exam.hidden&&!visit&&s)startVisit(s)}});
 addEventListener('pagehide',()=>{if(attempt&&!attempt.finishedAt&&!exam.hidden){const saved=get(liveKey(record,modeOf(attempt)),null);if(!saved||saved.id===attempt.id&&!saved.finishedAt&&clockRevision(saved)===clockRevision(attempt)&&saved.lastSeen<=attempt.lastSeen){endVisit(elapsed(attempt),true);updateAttempt()}}});
 function localResult(r,selection=null){
  const modes=['strict','flexible'].filter(mode=>mode==='strict'||flexibleRecord(r)),p=series.profiles[r.profile];
  // A completed historical score is valid only under the exact original paper's
  // existing history key and mode, with a preserved score and total. It remains score-only.
  const saved=modes.flatMap(mode=>getHistory(r,mode).filter(row=>row&&typeof row.id==='string'&&typeof row.signature==='string'&&modeOf(row)===mode&&Number.isFinite(row.finishedAt)&&Number.isFinite(row.outcome?.score)&&row.outcome.total===p?.questions&&['correct','wrong','skipped'].every(k=>Number.isSafeInteger(row.outcome[k])&&row.outcome[k]>=0)&&row.outcome.correct+row.outcome.wrong+row.outcome.skipped===p.questions));
  const rows=modes.flatMap(mode=>archivedHistory(r,mode));
  for(const row of saved)if(!rows.some(x=>x.id===row.id&&x.signature===row.signature&&modeOf(x)===modeOf(row)))rows.push(row);
  if(selection?.result){
   if(selection.version!==registryAPI.masterPathAlias(r.path)||!modes.includes(selection.mode))return null;
   return rows.find(row=>row.id===selection.attemptId&&modeOf(row)===selection.mode&&row.signature===selection.signature)||null;
  }
  return rows.sort((a,b)=>b.finishedAt-a.finishedAt||a.id.localeCompare(b.id)||modeOf(a).localeCompare(modeOf(b)))[0]||null;
 }
 function resultUnavailable(){
  results.replaceChildren(node('h2','Saved result unavailable'),node('p','No matching completed result is saved on this device. Open your mock series to view saved attempts.'),btn('Back to Mock Series',()=>returnToList({save:false}),'primary exam-result-back'));
  view(results);
 }
 let masterNavigationReplacing=false;
 async function init(){
  try{
   const response=await fetch('./study-metrics.json',{cache:'no-cache'});if(!response.ok)throw Error('Mock catalog unavailable.');
   const data=await response.json();series=data.masterSeries||{profiles:{},records:[]};chapterStudyInventory=registryAPI?.chapterStudyInventory?.(data)||null;
   if(nativePaperId){
    const matches=series.records.filter(r=>specialVisible(r)&&registryAPI?.masterPublicId(r)===nativePaperId);
    if(matches.length===1)linkedPaper=matches[0].path;
    else{drawCatalog();say('This full mock is not available. Browse the released papers below.',true);return}
   }else if(alias){
    const active=series.records.filter(r=>specialVisible(r)&&r.path===linkedPaper&&safePath(r.path)),archives=(series.archives||[]).filter(r=>r.archived===true&&r.path===linkedPaper&&safePath(r.path));
    if(active.length===1&&!archives.length&&registryAPI?.masterPublicId(active[0])){
     const target=new URL(registryAPI.masterPublicHref(active[0],initialResult),document.baseURI);
     const current=new URL(location.href);
     for(const [key,value] of current.searchParams)if(key!=='paper'&&key!=='paper-id'&&key!=='result')target.searchParams.append(key,value);
     target.hash=current.hash;
     if(target.origin===current.origin&&target.href!==current.href){location.replace(target.href);masterNavigationReplacing=true;return}
    }
    if(active.length+archives.length!==1){linkedPaper=null;drawCatalog();say('This full mock version is not available. Browse the released papers below.',true);return}
   }
   const selected=linkedPaper&&(series.records.find(r=>r.path===linkedPaper)||(series.archives||[]).find(r=>r.path===linkedPaper));
   drawCatalog();
   if(initialResult){const row=selected&&localResult(selected,initialNavigation?.result?initialNavigation:null);if(row)await open(selected,'history',row,modeOf(row));else resultUnavailable()}
  }catch(e){say(e.message,true)}
 }
 const releaseStartup=window.SarkariPeExams?.beginStartupWork?.();
 // Keep the old shell covered during a verified replacement. A fallback or
 // thrown navigation error still follows the ordinary startup release path.
 init().finally(()=>{if(!masterNavigationReplacing)releaseStartup?.()})
})();