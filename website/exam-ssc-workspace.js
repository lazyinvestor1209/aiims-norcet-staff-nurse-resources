/* SSC-only presentation. The shared family registry and delivered study inventory
 * remain authoritative; this workspace never reads or writes Nursing history. */
(function(root){
 'use strict';
 const EXAM_TYPES=Object.freeze([
  ['SSC CGL','Combined Graduate Level'],
  ['SSC CHSL','Combined Higher Secondary Level'],
  ['SSC MTS','Multi-Tasking Staff and Havaldar'],
  ['SSC CPO','Sub-Inspector in Delhi Police and CAPFs'],
  ['SSC GD','Constable (General Duty)'],
  ['SSC Stenographer','Grade C and D'],
  ['SSC JE','Junior Engineer'],
  ['SSC Selection Post','Selection Post examinations'],
  ['SSC Hindi Translators','Combined Hindi Translators']
 ]);
 // Exam names: official SSC examination calendar, https://ssc.gov.in/for-candidates/examination-calendar.
 // These are planned study tracks, not a claim of published content or official affiliation.
 const STREAK_PREFIX='sarkaripe-exam:ssc:study-day-v1:';
 const INNER_DAY='nursing-study-streak-day-v1:';
 const DAY=/^\d{4}-\d{2}-\d{2}$/;
 const emptyRoutine=()=>({days:{},banks:{},outcomes:{}});
 function streakStore(backing){
  const validKey=key=>typeof key==='string'&&key.startsWith(INNER_DAY)&&DAY.test(key.slice(INNER_DAY.length));
  const storageKey=key=>STREAK_PREFIX+key.slice(INNER_DAY.length);
  function keys(){const out=[];try{for(let i=0;i<(backing?.length||0);i++){const key=backing.key(i);if(typeof key==='string'&&key.startsWith(STREAK_PREFIX)&&DAY.test(key.slice(STREAK_PREFIX.length)))out.push(INNER_DAY+key.slice(STREAK_PREFIX.length))}}catch{}return out}
  return Object.freeze({
   get length(){return keys().length},
   key(index){return keys()[index]??null},
   getItem(key){if(!validKey(key))return null;try{return backing?.getItem(storageKey(key))??null}catch{return null}},
   setItem(key,value){if(!validKey(key)||value!=='1'||!backing)throw Error('Invalid SSC study day');backing.setItem(storageKey(key),value)}
  });
 }
 function mockRoute(row,params,storage){
  if(!['series','mock','attempt','result'].some(k=>params.has(k)))return null;
  if(['series','mock','attempt','result'].some(k=>params.getAll(k).length>1))return {invalid:true};
  const series=params.get('series'),mockId=params.get('mock'),legacyAttempt=params.get('attempt'),result=params.get('result')==='1',savedOnly=params.get('saved-paper')==='1',D=root.SarkariPeSSCData,E=root.SarkariPeExams;
  if(!D||!series||!D.profiles.some(p=>p.id===series)||params.has('mock')&&!mockId||params.has('attempt')&&!legacyAttempt||legacyAttempt&&!mockId||params.has('result')&&(!result||!mockId))return {invalid:true};
  const published=row?.loaded?(row.catalog?.mocks||[]):[],seriesMocks=published.filter(m=>m.seriesId===series&&m.profileId===series);
  const state=mockId?E.sscAttemptSelection?.():null;
  const stateMatches=state&&state.profileId===series&&state.mockId===mockId;
  if(legacyAttempt||stateMatches||result||savedOnly){
   const saved=D.load(storage).filter(a=>a.mockId===mockId&&a.profileId===series);
   let attempt=null;
   if(legacyAttempt)attempt=saved.find(a=>a.id===legacyAttempt&&(!result||a.completedAt!==null));
   else if(stateMatches&&!state.unavailable)attempt=saved.find(a=>a.id===state.attemptId&&a.mockVersion===state.mockVersion&&(!result||a.completedAt!==null));
   else if(!state&&(result||savedOnly))attempt=saved.filter(a=>result?a.completedAt!==null:a.completedAt===null).sort((a,b)=>(b.completedAt??b.lastSeen??b.startedAt??0)-(a.completedAt??a.lastSeen??a.startedAt??0)||a.id.localeCompare(b.id))[0];
   if(attempt)return {series,mockId,attemptId:attempt.id,seriesMocks,attempt,result:attempt.completedAt!==null};
   // A direct result without a saved local record is never a new attempt.
   if(result||legacyAttempt||stateMatches||savedOnly)return {series,mockId,attemptId:null,seriesMocks,result:true,resultUnavailable:true,explicitUnavailable:Boolean(legacyAttempt||state)};
  }
  if(!seriesMocks.length||mockId&&!seriesMocks.some(m=>m.id===mockId))return {invalid:true};
  return {series,mockId,attemptId:null,seriesMocks,result:false}
 }
 function render(surface,row,view,api){
  if(!surface||row?.f?.id!=='ssc')return false;
  const {E,n,link,card,heading:sharedHeading,panel,studyArea,stats,empty,manifestList,number,labels,resultPeriods,mockRoute:route}=api;
  const href=kind=>E.href('ssc',kind);
  const displayMockTitle=(profile,id)=>root.SarkariPeExamInstructions?.sscMockTitle?.(profile,id)||'SSC saved full mock';
  const amount=x=>Number.isSafeInteger(x)&&x>=0?number(x):'Unavailable';
  const sourceEmpty=row.upcoming===true,ready=row.loaded===true;
  const zero={solved:0,correct:0,incorrect:0,graded:0,accuracy:null,unanswered:0,unknown:0};
  const dataAPI=root.SarkariPeSSCData;const hasBank=Boolean(ready&&!sourceEmpty&&dataAPI&&row.questions>0);const counts=hasBank?dataAPI.catalogCounts(row.catalog):{total:0,practice:0,mock:0,chapters:0,practiceChapters:0,mocks:0};
  const chapterCountFor=c=>row.catalog?.schema===2?c.practiceCount:dataAPI.practiceQuestions(row.catalog).filter(q=>q.chapterId===c.id).length;
  const topicCountFor=(c,t)=>row.catalog?.schema===2?t.practiceCount:dataAPI.practiceQuestions(row.catalog).filter(q=>q.chapterId===c.id&&q.topicId===t.id).length;
  let storage=null;try{storage=root.localStorage}catch{}
  const store=streakStore(storage),S=root.NursingStreak;
  const practice=()=>hasBank?dataAPI.practiceSummary(storage,row.catalog):{unique:0,daily:zero,weekly:zero,monthly:zero};
  const activity=()=>hasBank?dataAPI.activitySummary(storage,row.catalog):{unique:0,daily:zero,weekly:zero,monthly:zero,days:{}};
  const routine=()=>{const result=emptyRoutine();for(const [day,ids] of Object.entries(activity().days||{}))if(DAY.test(day)&&Array.isArray(ids)&&ids.length)result.days[day]={'ssc-study':ids};return result};
  const label=ready?(sourceEmpty?'Coming soon':'Study workspace'):'Catalog unavailable';
  const mockCount=ready?amount(row.mocks):'Unavailable';
  const questionCount=ready?amount(row.questions):'Unavailable';
  const chapterCount=ready?amount(row.chapters):'Unavailable';
  const countLabel=ready&&sourceEmpty?'0 published tests · Coming soon':ready?mockCount+' published tests':'Catalog unavailable';
  const statusCopy=sourceEmpty?'SSC questions and mock tests are coming soon.':ready?(number(counts.practice)+' original practice questions available. '+(counts.mock?number(counts.mock)+' additional mock questions. ':'')+'Full mock tests '+(Number.isSafeInteger(row.mocks)&&row.mocks>0?'are available.':'are not yet published.')):'SSC study resources could not be loaded. Try again later.';
  surface.replaceChildren();surface.classList.add('ssc-workspace');surface.dataset.family='ssc';
  // Opt the ordinary study/discovery pages into the shared heading, stats
  // and action styles. Keep the practice and active mock readers untouched.
  const standardView=['progress','metrics','saved','resume'].includes(view)||(view==='mocks'&&(!route||route.invalid||!route.mockId));
  surface.classList.toggle('exam-standard-view',standardView);
  const sectionPanel=(title,content,{open=true,count}={})=>panel(title,content,{open,count,variant:standardView?'ssc-panel exam-shared-panel':'ssc-panel',titleTag:'span'});
  const heading=(title,description,library=true)=>{
   const head=sharedHeading(title,description,{kicker:'SSC PREPARATION',action:library?link('Library',href('library'),'studio-action'):null});
   if(standardView)head.classList.add('exam-page-heading');
   return head
  };
  function audience(){const box=n('nav','','eyebrow hero-exam-category');box.setAttribute('aria-label','Exam category');const badge=n('span','','hero-category-active');badge.setAttribute('aria-current','page');badge.append(n('span','SSC'),n('span','STAFF SELECTION COMMISSION'));box.append(badge);return box}
  function tracks(){
   const box=n('section','','ssc-exam-tracks');box.setAttribute('aria-label','Planned SSC exam tracks');
   box.append(n('p','Planned exam tracks','ssc-track-caption'));
   const items=n('div','','ssc-track-pills');for(const [short,full] of EXAM_TYPES){const pill=n('span',short,'ssc-track-pill');pill.title=full;items.append(pill)}box.append(items);return box;
  }
  function hero(){
   const box=n('div','','hero exam-family-hero ssc-hero'),copy=n('div','','hero-copy');
   copy.append(audience(),n('p','Welcome to your study space!','welcome-greeting'),n('time',new Date().toLocaleDateString('en-IN',{weekday:'long',day:'numeric',month:'long'}),'welcome-date'),n('h1','SSC Preparation'),n('p',statusCopy,'ssc-hero-description'),tracks());
   const actions=n('div','','hero-actions');actions.append(link('Start today','#daily-study','cta'),link('Saved questions',href('saved'),'hero-secondary'));copy.append(actions);
   const side=n('div','','studio-hero-side');
   // The shared hero mock rule already supplies its leading clipboard mask.
   // Keep only copy + trailing arrow as children so its three grid cells do
   // not receive a fourth item. Use the same vector icon language as Nursing.
   function vector(paths,cls=''){
    const doc=surface.ownerDocument,svg=doc.createElementNS('http://www.w3.org/2000/svg','svg');
    for(const [key,value] of Object.entries({width:'19',height:'19',viewBox:'0 0 24 24',fill:'none',stroke:'currentColor','stroke-width':'1.8','stroke-linecap':'round','stroke-linejoin':'round','aria-hidden':'true'}))svg.setAttribute(key,value);
    if(cls)svg.setAttribute('class',cls);
    for(const d of paths){const path=doc.createElementNS(svg.namespaceURI,'path');path.setAttribute('d',d);svg.append(path)}
    return svg
   }
   const arrow=()=>vector(['M5 12h14','m12 5 7 7-7 7'],'ssc-mock-arrow');
   const mock=link('',href('mocks'),'hero-mock-series'),mockCopy=n('span','','ssc-mock-copy');mockCopy.append(n('strong',Number.isSafeInteger(row.mocks)&&row.mocks>0?'SSC 2027 mock series':'Mock test availability'),n('small',countLabel));mock.append(mockCopy,arrow());
   const library=link('',href('library'),'hero-library'),libraryIcon=n('span','','hero-library-icon'),libraryCopy=n('span');libraryIcon.setAttribute('aria-hidden','true');libraryIcon.append(vector(['M12 7v14','M3 18a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h5a4 4 0 0 1 4 4 4 4 0 0 1 4-4h5a1 1 0 0 1 1 1v13a1 1 0 0 1-1 1h-6a3 3 0 0 0-3 3 3 3 0 0 0-3-3z']));libraryCopy.append(n('strong','Explore chapters'),n('small',sourceEmpty?'Not yet published':'Practice MCQs'));library.append(libraryIcon,libraryCopy);
   const resume=link('',href('resume'),'studio-resume');resume.append(vector(['M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8','M3 3v5h5','M12 7v5l4 2']),n('span','Resume study'));side.append(mock,library,resume);box.append(copy,side);return box;
  }
  function dailyStreak({annual=false,interactive=false}={}){
   if(!S?.renderStudyStreak)return empty('Study streak is unavailable.');
   // Explicit SSC store and empty SSC routine: the shared visual component must
   // never fall back to global Nursing storage or Nursing answer history.
   const section=S.renderStudyStreak({getRoutine:routine,store,readOnly:true,annual});
   if(!section)return empty('Study streak is unavailable.');
   if(interactive){
    const button=n('button','I studied today','streak-check-in'),status=section.querySelector('.streak-status');button.type='button';
    const sync=()=>{const state=S.getStudyStreak({routine:routine(),store});button.textContent=state.todayDone?'Today counted ✓':'I studied today';button.setAttribute('aria-disabled',String(state.todayDone));return state};
    button.onclick=()=>{if(sync().todayDone)return;const saved=S.recordStudyDay('check-in',{store});section.refreshStudyStreak();sync();if(!saved.saved&&status)status.textContent='Could not save your SSC study check-in on this device.';else if(status)status.textContent='SSC study counted today. Keep your routine going.'};
    if(status)status.before(button);else section.append(button);
    const refresh=section.refreshStudyStreak;section.refreshStudyStreak=()=>{refresh();sync()};sync();
   }
   return section;
  }
  function daily(){
   const panel=n('details','','study-panel daily-panel ssc-panel');panel.open=true;const headerSummary=n('summary');const solved=activity().daily.solved;headerSummary.append(n('span','Daily study'),n('small',solved+' / 50','panel-count'));panel.append(headerSummary);
   const body=n('section','','daily-study ssc-daily-study');body.id='daily-study';body.setAttribute('aria-label','SSC daily study routine');body.dataset.goalReached=String(solved>=50);
   const head=n('div','','daily-header'),copy=n('div');copy.append(n('p','YOUR DAILY STUDY','kicker'),n('h2','Start your SSC study routine'),n('p',new Date().toLocaleDateString('en-IN',{weekday:'long',day:'numeric',month:'long',year:'numeric'}),'daily-calendar-date'),n('p',sourceEmpty?'Questions are coming soon. Check in after studying on your own to build your SSC streak.':statusCopy,'muted daily-encouragement'));
   const target=n('div','','daily-target');target.append(n('span','DAILY GOAL'),n('strong','50 MCQs'));head.append(copy,target);body.append(head);
   const progress=n('div','','daily-progress'),total=n('div','','daily-total');total.append(n('span','Total studied today'),n('strong',solved+' MCQs'));progress.append(total);
   const progressLabel=n('div','','daily-progress-label');progressLabel.append(n('strong',solved+' / 50 MCQs'),n('span',Math.max(0,50-solved)+' remaining'));const meter=n('progress');meter.max=50;meter.value=Math.min(50,solved);meter.setAttribute('aria-label','SSC daily 50-MCQ goal progress');progress.append(progressLabel,meter);
   const milestones=n('div','','daily-milestones');for(const m of [10,25,40,50]){const item=n('span',m+' MCQs','daily-milestone');item.dataset.reached=String(solved>=m);item.dataset.milestone=String(m);milestones.append(item)}progress.append(milestones,n('p',Math.round(solved/50*100)+'% of daily goal','daily-goal-status'));
   const quick=hasBank?link('Quick practice → SSC library',href('library'),'panel-text-link'):n('p','Quick practice · Coming soon','muted ssc-practice-status');progress.append(quick,link('View my chapter and topic progress',href('progress'),'panel-text-link daily-progress-link'));body.append(progress,dailyStreak({interactive:true}));panel.append(body);return panel;
  }
  function performance(){
   const data=activity();
   // Use the established performance period cards; no Nursing records or fabricated accuracy.
   if(typeof resultPeriods==='function')return resultPeriods(data);
   const grid=n('div','','performance-periods');
   for(const title of ['Today','This week','This month']){const tile=n('div','','performance-period');tile.append(n('span',title,'period-title'),n('strong','0'),n('small','Questions solved','period-solved-label'));const badges=n('span','','period-badges');for(const [kind,text,value] of [['correct','Correct','0'],['wrong','Incorrect','0'],['accuracy','Accuracy','—']]){const badge=n('span','','period-badge period-'+kind);badge.append(n('span',text,'period-badge-label'),n('b',value,'period-badge-value'));badges.append(badge)}tile.append(badges);grid.append(tile)}return grid;
  }
  function workspaceCards(){
   const grid=n('div','','chapter-grid exam-family-grid');
   for(const key of ['library','mocks','progress','metrics'])grid.append(card(labels[key],key==='library'||key==='mocks'?label:'Your SSC study workspace',href(key),key));
   return grid;
  }
  function savedHistoryStatus(){return dataAPI?.historyStatus?dataAPI.historyStatus(storage):{valid:attempts().length,unreadable:0,parseError:false,blockedNewSaves:false}}
  function historyNotice(status){
   if(!status.parseError&&!(status.unreadable>0))return null;
   const note=n('p',status.parseError?'Saved mock history is unavailable. Existing data was kept.':'Some saved mock records ('+status.unreadable+') could not be read and remain stored.','muted ssc-mock-error');note.setAttribute('role','status');return note;
  }
  function attempts(series=null){
   if(!dataAPI)return [];
   return dataAPI.load(storage).filter(a=>a&&typeof a.id==='string'&&typeof a.mockId==='string'&&dataAPI.profiles.some(p=>p.id===a.profileId)&&(!series||a.profileId===series)).sort((a,b)=>(b.completedAt||b.startedAt||0)-(a.completedAt||a.startedAt||0))
  }
  function attemptHref(a){return E.sscAttemptHref(a,Boolean(row.catalog?.mocks?.some(m=>m.id===a.mockId&&m.profileId===a.profileId)))}
  function history(kind,{series=null,preview=false}={}){
   const host=n('div','','ssc-empty-history');
   if(kind==='saved'){host.append(empty('No SSC saved questions yet.'));if(preview)host.append(link('Open Saved questions →',href(kind),'panel-text-link personal-preview-link'));return host}
   const rows=attempts(series),status=savedHistoryStatus(),notice=historyNotice(status);if(notice)host.append(notice);
   if(!rows.length){if(!status.parseError)host.append(empty(status.unreadable>0?'No readable saved mock attempts on this device.':'No recent SSC study resources yet.'));if(preview)host.append(link('Open Resume study →',href(kind),'panel-text-link personal-preview-link'));return host}
   const grid=n('div','','ssc-mock-history-grid'),pager=n('div','','ssc-mock-pagination');let page=0;const size=preview?3:10;
   const prev=n('button','Previous history page','quiet-action'),next=n('button','Next history page','quiet-action'),pageLabel=n('span','','muted');for(const b of [prev,next])b.type='button';pageLabel.setAttribute('aria-live','polite');pager.append(prev,pageLabel,next);
   function draw(){
    const pages=Math.max(1,Math.ceil(rows.length/size));page=Math.max(0,Math.min(page,pages-1));grid.replaceChildren();
    for(const a of rows.slice(page*size,(page+1)*size)){const item=n('article','','ssc-mock-attempt-card'),copy=n('div'),complete=a.completedAt!==null,title=displayMockTitle(a.profileId,a.mockId);item.dataset.sscAttempt=a.id;
     const mode=root.SarkariPeSSCReader.modeName(a);copy.append(n('strong',title),n('small',mode+' · '+root.SarkariPeSSCReader.formatDate(a.completedAt||a.startedAt),'muted'),n('small',complete?(Number.isFinite(a.result?.score)?'Completed · Score '+a.result.score:'Completed · Result saved'):'Saved attempt · '+Object.keys(a.answers||{}).length+' answered','muted'));
     item.append(copy,E.bindSSCAttemptLink(link(complete?'View result':'Resume saved test',attemptHref(a),'studio-action ssc-mock-entry-action'),a,Boolean(row.catalog?.mocks?.some(m=>m.id===a.mockId&&m.profileId===a.profileId))));grid.append(item)
    }
    prev.disabled=page===0;next.disabled=page>=pages-1;pageLabel.textContent='Page '+(page+1)+' of '+pages;pager.hidden=preview||pages<=1;
   }
   prev.onclick=()=>{page--;draw()};next.onclick=()=>{page++;draw()};host.append(grid,pager);
   if(preview)host.append(link('Open Resume study →',href('resume'),'panel-text-link personal-preview-link'));draw();return host;
  }
  function mockSeries(){
   const host=n('section','','ssc-mock-series mock-series-premium');host.dataset.sscSeries=route.series;
   const calendar=root.SarkariPePracticeSchedule;const tests=(route.seriesMocks||[]).filter(m=>calendar?calendar.state(route.series,m.id).phase!=='held':!E.isReservedSpecialMock?.(m.id)),first=tests[0],p=dataAPI.profiles.find(x=>x.id===route.series);
   const title=first?.seriesTitle||'SSC mock series';
   const top=sharedHeading(title,p.questions+' questions · '+p.minutes+' min · +'+p.mark+' correct'+(p.timedWindows?' · Session I: no penalty / Session II: −1 wrong':' / −'+p.penalty+' incorrect'),{kicker:(root.SarkariPeExams?.preparationLabel?.('ssc',route.series)||'SSC preparation')+' · Free mock tests',action:link('← All SSC test series',href('mocks'),'panel-text-link ssc-mock-back')});
   top.classList.add('exam-page-heading','ssc-mock-series-heading','series-premium-hero');
   const saved=attempts(route.series),historyStatus=savedHistoryStatus(),best=mode=>{const scores=saved.filter(a=>a.completedAt!==null&&(a.mode||'strict')===mode&&Number.isFinite(a.result?.score)).map(a=>a.result.score);return scores.length?String(Math.max(...scores)):'—'};
   const personal=stats([['Published full mocks',number(tests.length)],[historyStatus.unreadable>0?'Readable attempts':'Tests attempted',historyStatus.parseError?'Unavailable':number(saved.length)],['Strict best score',historyStatus.parseError?'Unavailable':best('strict')],['Flexible best score',historyStatus.parseError?'Unavailable':best('flexible')]]);
   const context=n('div','','practice-series-context compact-series-context'),rank=root.SarkariPeExamInstructions?.rankNotice?.();
   const calendarLink=link('Official calendar ↗',E.cycleConfig.ssc.calendar,'series-calendar-link');calendarLink.target='_blank';calendarLink.rel='noopener noreferrer';context.append(calendarLink);
   if(rank){rank.querySelector('.exam-rank-copy')?.remove();context.append(rank)}
   const rules=n('details','','series-rules compact-series-rules');rules.append(n('summary','Exam rules & your progress'),n('p','Independent practice based on the cited exam pattern. Check the latest official SSC notice and tentative calendar. 48-hour windows; past mocks stay open.','muted'),personal);
   top.append(context);host.append(top);
   const shared=root.SarkariPeExamInstructions;
   const partition=calendar?calendar.partition(tests,m=>[route.series,m.id]):{live:[],upcoming:[],past:tests.map(record=>({record}))};
   const buckets={};
   if(!calendar)host.append(n('p','Practice calendar unavailable. Refresh before starting a new test.','muted'));
   for(const [phase,label] of [['live','Live mock tests'],['upcoming','Upcoming mock tests'],['past','Past mocks']]){
    const region=n('section','','practice-schedule-section'),grid=shared?.seriesGrid?.('ssc-mock-series-grid')||n('div','','ssc-mock-series-grid');region.dataset.scheduleSection=phase;
    const heading=n('div','','practice-section-heading'),count=n('span',String(partition[phase].length),'practice-section-count');heading.append(n('h2',label),count);region.append(heading,grid);host.append(region);region.hidden=phase==='upcoming'&&!partition[phase].length;
    if(!partition[phase].length&&phase!=='upcoming')grid.append(n('p',phase==='live'?'No live practice window right now.':'No past mocks currently available.','muted'));
    buckets[phase]={region,grid,count};
    if(phase==='live'){const explore=chapterStudyActions(),dock=shared?.seriesTools?.(rules,explore);if(dock)host.append(dock);else host.append(rules,explore)}
   }
   const jump=shared?.seriesSectionNav?.(buckets);const mockCards=[];
   for(const phase of ['live','upcoming','past'])for(const {record:m} of partition[phase]){
    const grid=buckets[phase].grid,locked=!calendar||phase==='upcoming';
    const meta=m.questions+' questions · '+m.minutes+' min · '+(m.questions*m.correctMarks)+' marks';
    const frame=shared?.seriesCard?.({title:displayMockTitle(m.profileId,m.id),meta,headingTag:'h2',className:'ssc-mock-series-card',actionsClass:'ssc-mock-series-card-actions',mockDifficulty:m.mockDifficulty??null});
    const item=frame?.card||n('article','','ssc-mock-series-card');item.dataset.sscMock=m.id;
    const open=link('Open Mock Test',E.href('ssc','mocks',{series:route.series,mock:m.id}),'studio-action ssc-mock-entry-action');
    if(frame){if(!locked)frame.actions.append(open)}else{const copy=n('div');copy.append(n('h2',displayMockTitle(m.profileId,m.id)),n('p',meta,'muted'));item.append(copy)}
    if(calendar)item.append(calendar.badge(surface.ownerDocument,route.series,m.id));if(!locked)item.append(frame?.actions||open);
    const title=item.querySelector('h2');if(title){title.id='ssc-mock-card-title-'+m.id;open.setAttribute('aria-describedby',title.id)}
    if(!locked)shared?.linkCard?.(item,open);grid.append(item);mockCards.push({record:m,card:item,phase})
   }
   if(shared?.mockDifficultyFilter&&tests.length){const empty=n('p','No mock tests match this difficulty.','muted');empty.hidden=true;const filter=shared.mockDifficultyFilter(tests,level=>{let shown=0;for(const {record,card} of mockCards){card.hidden=!shared.mockDifficultyMatches(record,level);if(!card.hidden)shown++}for(const phase of ['live','upcoming','past']){const visible=mockCards.filter(x=>x.phase===phase&&!x.card.hidden).length;buckets[phase].count.textContent=String(visible);buckets[phase].region.hidden=level==='all'?phase==='upcoming'&&!partition[phase].length:visible===0;}empty.hidden=shown>0;jump?.update()});const toolbar=n('div','','series-filter-toolbar');if(jump)toolbar.append(jump.nav);toolbar.append(filter);buckets.live.region.after(toolbar,empty);}else if(jump)buckets.live.region.after(jump.nav);
   const upcoming=n('p','More SSC mock tests are in preparation.','muted');upcoming.dataset.upcomingFamily='ssc';host.append(upcoming);
   host.append(sectionPanel('Mock test history',history('resume',{series:route.series})));
   const stop=calendar?.watch(host,()=>{stop?.();if(host.isConnected)host.replaceWith(mockSeries())});return host
  }
  function mountVerified(reader,load,mount){let generation=0;async function start(){const token=++generation,release=E.beginStartupWork?.(true),loading=n('p','Loading study resources…','muted');loading.setAttribute('role','status');reader.replaceChildren(loading);try{const data=await Promise.resolve().then(load);if(reader.isConnected&&token===generation)mount(data)}catch{if(!reader.isConnected||token!==generation)return;const error=n('p','Study resources could not be loaded. Your saved progress is safe.','ssc-mock-error');error.setAttribute('role','alert');const retry=n('button','Retry','studio-action');retry.type='button';retry.onclick=start;reader.replaceChildren(error,retry)}finally{release?.()}}start();}
  function catalog(kind){
   const host=n('div');
   if(kind==='chapters'&&hasBank){
    const p=E.routeParams(new URL(location.href)),chapter=row.catalog.chapters.find(c=>c.id===p.get('chapter')),topic=p.get('topic');
    if(chapter&&chapterCountFor(chapter)>0){
     // Legacy query bookmarks continue working; once the actual catalog confirms
     // the chapter identity, consolidate their indexing to the native chapter.
     if(!E.resolve(new URL(location.href),E.getPreference()).native){const canonical=document.querySelector('link[rel=canonical]');if(canonical)canonical.href='https://www.justmockai.com/ssc/chapters/'+chapter.id+'/';}
     const selection=chapter.topics.find(t=>t.id===topic);
     const header=n('div','','ssc-chapter-heading');header.append(link('← All SSC chapters',href('library'),'panel-text-link'),n('h2',chapter.name));host.append(header);
     const chooser=n('details','','ssc-topic-chooser'),summary=n('summary'),current=n('span',selection?selection.name:'All topics','ssc-topic-selection');
     summary.append(n('span','Practice topics'),current);const topics=n('div','','chapter-grid exam-family-grid');
     const allCount=chapterCountFor(chapter);
     const addTopic=(name,count,params,active)=>{const item=card(name,count+' reviewed questions',E.href('ssc','library',params),'library');if(active){const anchor=item.matches('a')?item:item.querySelector('a');anchor?.setAttribute('aria-current','page');item.classList.add('ssc-topic-current')}topics.append(item)};
     addTopic('All topics',allCount,{chapter:chapter.id},!topic);
     for(const t of chapter.topics){const count=topicCountFor(chapter,t);if(count)addTopic(t.name,count,{chapter:chapter.id,topic:t.id},topic===t.id)}
     chooser.append(summary,topics);host.append(chooser);const reader=n('div');reader.id='ssc-question-reader';host.append(reader);mountVerified(reader,()=>row.loader.practice(row.catalog,chapter.id),data=>{root.SarkariPeSSCReader.mountPractice(reader,data,chapter.id,topic);api.onPracticeReady?.()});return host
    }
    // Reuse the Nursing library's study-area panels and chapter cards.
    // Only published, nonempty SSC chapters are listed; their links are unchanged.
    host.className='cards exam-library-deck ssc-chapter-deck';
    const names={quant:'Quantitative Aptitude',reasoning:'General Intelligence & Reasoning','general-awareness':'General Awareness',english:'English'};
    const groups=new Map();
    for(const c of row.catalog.chapters){const count=chapterCountFor(c);if(!count)continue;if(!groups.has(c.subject))groups.set(c.subject,[]);groups.get(c.subject).push({chapter:c,count})}
    for(const [subject,chapters] of groups){
     const entries=chapters.map(({chapter:c,count})=>({title:c.name,detail:count+' reviewed practice questions',url:E.href('ssc','library',{chapter:c.id})}));
     host.append(studyArea(names[subject]||subject,entries,{gridClass:'ssc-library-grid'}));
    }
    return host
   }
   host.append(manifestList(row,kind));
   if(sourceEmpty)host.append(tracks());
   return host;
  }
  function resources(){
   return stats([['Available questions',questionCount],...(counts.mock?[['Practice questions',amount(counts.practice)],['Mock questions',amount(counts.mock)],['Practice chapters',amount(counts.practiceChapters)]]:[['Chapters',chapterCount]]),['Full mocks',mockCount]]);
  }
  function progressOverview(){
   const host=n('div','','ssc-progress-overview');host.append(resources(),n('p',sourceEmpty?'No published SSC resources to complete yet.':statusCopy,'muted'));
   if(!ready||!counts.practice)return host;
   const meter=n('progress');meter.max=100;const pct=hasBank&&counts.practice?Math.round(100*practice().unique/counts.practice):0;meter.value=pct;meter.setAttribute('aria-label','SSC question completion');host.append(n('strong',pct+'% completed · '+practice().unique+' reviewed questions practised'),meter);return host;
  }
  const progressURL=new URL(location.href),rawProgress=progressURL.searchParams,nativeProgress=E.progressView?.(progressURL),legacyProgress=view==='progress'&&!nativeProgress&&rawProgress.getAll('exam').length===1&&rawProgress.get('exam')==='ssc'&&rawProgress.getAll('progress').length===1&&rawProgress.get('progress')==='1';
  const ambiguousProgress=['exam','progress','kind','chapter','q','status','videoStatus'].some(k=>rawProgress.getAll(k).length>1)||Boolean(nativeProgress&&rawProgress.has('kind'));
  const selectedProgress=nativeProgress||(legacyProgress&&!ambiguousProgress&&['mcq','mock','pyq'].includes(rawProgress.get('kind'))?{kind:rawProgress.get('kind')}:null);
  const progressParams=E.progressParams?.(progressURL)||(legacyProgress&&!ambiguousProgress?rawProgress:null);
  const focusHref=(kind='',chapter='')=>E.progressHref('ssc',kind,{chapter});
  const historyState=()=>savedHistoryStatus();
  function publishedCompletedMocks(){if(!ready)return null;const status=historyState();if(status.parseError||status.unreadable>0)return null;const current=new Map((row.catalog?.mocks||[]).map(m=>[m.id,m.profileId]));return new Set(attempts().filter(a=>a.completedAt!==null&&current.get(a.mockId)===a.profileId).map(a=>a.mockId)).size}
  function chapterStudyActions(){
   const nav=n('nav','','master-chapter-actions');nav.setAttribute('aria-label','Chapter-wise study');
   const practiceLink=link('',E.href('ssc','library'),'master-chapter-action chapter-action-link series-tool-practice');practiceLink.append(n('strong','Practice Questions by Chapter'),n('small',ready?amount(counts.practice)+' reviewed practice questions':'Count temporarily unavailable'));nav.append(practiceLink);
   const unavailable=n('div','','master-chapter-action chapter-action-unavailable series-tool-chapter');unavailable.append(n('strong','Chapter-wise Mock Tests'),n('small',ready?'Coming soon · no separately published chapter mocks':'Availability temporarily unavailable','muted'));nav.append(unavailable);return nav
  }
  const progressChapter=progressParams?.get('chapter')||'';
  const progressChapterIds=c=>row.catalog.schema===2?c.practiceIds||[]:dataAPI.practiceQuestions(row.catalog).filter(q=>q.chapterId===c.id).map(q=>q.id);
  function sscProgressDashboard(){
   const host=n('section','','ssc-focus-progress'),make=root.JustMockAIProgressCard;
   if(typeof make!=='function')return empty('Study progress is temporarily unavailable.');
   if(!ready||!dataAPI)return empty('Chapter inventory temporarily unavailable.');
   const chapters=row.catalog?.chapters||[],current=chapters.find(c=>c.id===progressChapter);
   if(progressChapter&&!current)return empty('This chapter is unavailable.');
   const checked=new Set(dataAPI.practiceRecords(storage).map(r=>r.id));
   function chapterStats(c){const ids=new Set(progressChapterIds(c));return {total:ids.size,done:[...ids].filter(id=>checked.has(id)).length};}
   if(current){
    const grid=n('section','','progress-dashboard-cards');grid.setAttribute('aria-label','Study progress by category');
    for(const [key,title,url] of [['mcq','Practice MCQs',E.href('ssc','library',{chapter:current.id})],['pyq','Previous-year practice',null],['mock','Chapter mock tests',null]]){
     const {card:tile,count,meter,detail,cta}=make(n,title,key,url);
     if(key==='mcq'){const stats=chapterStats(current);count.textContent=number(stats.done)+' / '+number(stats.total)+' checked';detail.textContent=number(stats.total)+' reviewed chapter questions';meter.value=stats.total?Math.round(stats.done*100/stats.total):0;meter.hidden=!stats.total;}
     else{count.textContent='Not available yet';detail.textContent=key==='mock'?'No separately published SSC chapter mocks.':'No separately published SSC PYQ practice inventory.';meter.hidden=true;cta.textContent='Coming soon'}
     grid.append(tile);
    }
    host.append(grid);
   }else{
    const filter=n('input','','progress-chapter-search');filter.type='search';filter.placeholder='Search chapters';filter.setAttribute('aria-label','Search progress chapters');
    const grid=n('section','','progress-focus-chapters progress-chapter-directory');grid.setAttribute('aria-label','Progress by chapter');
    const status=n('p','','muted');status.setAttribute('role','status');host.append(filter,status,grid);
    for(const c of chapters){const stats=chapterStats(c);if(!stats.total)continue;const a=link('',focusHref('',c.id),'progress-chapter-card progress-chapter-entry'),meter=n('progress','','completion-meter'),counts=n('div','','progress-chapter-counts');a.dataset.progressChapter=c.id;
     for(const [key,label,value] of [['mcq','Practice MCQs',number(stats.total)],['pyq','PYQ practice','—'],['mock','Chapter mocks','—']]){const cell=n('span','','progress-chapter-count');cell.dataset.progressCount=key;cell.append(n('strong',value),n('small',label));counts.append(cell)}
     meter.max=100;meter.value=Math.round(stats.done*100/stats.total);meter.setAttribute('aria-label',c.name+' completion');a.append(n('strong',c.name),counts,n('small',number(stats.done)+' / '+number(stats.total)+' checked'),meter,n('span','View chapter →','progress-focus-cta'));grid.append(a);}
    function filterChapters(){const term=filter.value.trim().toLowerCase();let visible=0;for(const c of grid.children){c.hidden=!c.querySelector('strong').textContent.toLowerCase().includes(term);if(!c.hidden)visible++}status.textContent=number(visible)+' chapters shown';}
    filter.addEventListener('input',filterChapters);filterChapters();
   }
   const more=n('nav','','progress-focus-shortcuts');more.setAttribute('aria-label','Other progress views');const completed=publishedCompletedMocks();more.append(link('Full mock progress · '+(completed===null?'Completion unavailable':number(completed)+' / '+mockCount+' completed')+' →',focusHref('mock'),'panel-text-link'),link('All practice chapters →',focusHref('mcq'),'panel-text-link'));host.append(more);return host
  }
  function sscPracticeProgress(){
   const host=n('section','','ssc-focus-progress'),selected=progressParams?.get('chapter');
   if(!ready||!dataAPI)return empty('Practice inventory temporarily unavailable.');
   if(!hasBank||!counts.practice)return empty('No reviewed SSC chapter practice is available yet.');
   const checked=new Set(dataAPI.practiceRecords(storage).map(r=>r.id));const grid=n('div','','progress-focus-chapters');
   const idsFor=c=>row.catalog.schema===2?c.practiceIds||[]:dataAPI.practiceQuestions(row.catalog).filter(q=>q.chapterId===c.id).map(q=>q.id);
   const current=row.catalog.chapters.find(c=>c.id===selected);if(selected&&!current)return empty('This practice chapter is unavailable.');
   if(current){const href=E.href('ssc','library',{chapter:current.id}),target=new URL(href,surface.ownerDocument.baseURI),filtered=ambiguousProgress||['q','status','videoStatus'].some(k=>rawProgress.has(k)&&rawProgress.get(k)!=='');if(!filtered&&target.origin===root.location.origin&&target.href!==root.location.href){host.append(n('p','Opening chapter practice…','muted'));root.location.replace(target.href);return host}const ids=new Set(idsFor(current)),done=[...ids].filter(id=>checked.has(id)).length;host.append(n('h2',current.name),n('p',number(done)+' / '+number(ids.size)+' reviewed chapter questions checked','muted'),n('p','These legacy filters are not supported by the shared chapter reader. Open the full chapter separately.','muted'),link('Open all chapter practice →',href,'studio-action'));return host}
   const cards=row.catalog.chapters.map(c=>({name:c.name,ids:idsFor(c),href:E.href('ssc','library',{chapter:c.id})}));
   for(const result of cards){const ids=new Set(result.ids);if(!ids.size)continue;const done=[...ids].filter(id=>checked.has(id)).length,a=link('',result.href,'progress-chapter-card'),meter=n('progress','','completion-meter');meter.max=100;meter.value=Math.round(done*100/ids.size);meter.setAttribute('aria-label',result.name+' completion');a.append(n('strong',result.name),n('small',number(done)+' / '+number(ids.size)+' checked'),meter,n('span','Open chapter practice →','progress-focus-cta'));grid.append(a)}
   if(grid.children.length)host.append(grid);else host.append(empty('No reviewed practice topics in this view.'));return host
  }
  function sscMockProgress(){
   const host=n('section','','ssc-focus-progress');host.append(chapterStudyActions(),link('Open full mock series →',href('mocks'),'studio-action'));
   if(!ready)return host;
   const status=historyState(),done=publishedCompletedMocks(),grid=n('div','','progress-focus-chapters'),completed=new Set(attempts().filter(a=>a.completedAt!==null).map(a=>a.profileId+'|'+a.mockId));
   const calendar=root.SarkariPePracticeSchedule,cards=[];
   function refreshCard({m,cta,lock}){const upcoming=!calendar||!calendar.canStart(m.profileId,m.id);cta.textContent=upcoming?'View release status →':'Open mock →';lock.hidden=Boolean(calendar);lock.textContent=calendar?'':'Release status unavailable';}
   for(const m of row.catalog?.mocks||[]){
    if(calendar?calendar.state(m.profileId,m.id).phase==='held':E.isReservedSpecialMock?.(m.id))continue;
    const a=link('',E.href('ssc','mocks',{series:m.profileId,mock:m.id}),'progress-chapter-card'),cta=n('span','','progress-focus-cta'),lock=n('small','','practice-window-lock');
    a.dataset.progressMock=m.id;
    a.append(n('strong',displayMockTitle(m.profileId,m.id)),n('small',done===null?'Completion unavailable':completed.has(m.profileId+'|'+m.id)?'Completed':'Not completed'));
    if(calendar)a.append(calendar.badge(surface.ownerDocument,m.profileId,m.id));a.append(lock,cta);const card={m,cta,lock};cards.push(card);refreshCard(card);grid.append(a)
   }
   if(grid.children.length)host.append(grid);if(status.parseError||status.unreadable)host.append(historyNotice(status));host.append(sectionPanel('Saved mock attempts',history('resume'),{open:false}));calendar?.watch(host,()=>cards.forEach(refreshCard));return host
  }
  if(view==='home'){
   surface.id='home';
   surface.append(hero(),daily(),sectionPanel('My performance',performance()),sectionPanel('Recent study',history('resume',{preview:true})),sectionPanel('Bookmarked questions',history('saved',{preview:true}),{open:false}),sectionPanel('Your workspace',workspaceCards(),{open:false}));
  }else if(view==='library'){
   const selectedChapter=row.catalog?.chapters?.some(c=>c.id===E.routeParams(new URL(location.href)).get('chapter'));
   surface.classList.add('exam-library-view','ssc-library-view');
   const head=heading('Chapters','Browse SSC study topics and practice resources.',false);head.classList.add('exam-library-heading','ssc-library-heading');
   const overview=sectionPanel('Library overview',resources(),{open:!selectedChapter});
   if(!selectedChapter){
    // Apply the shared #library skin to the chapter deck, not the practice reader.
    surface.id='library';surface.classList.add('library','compact-library');
    overview.id='library-overview';overview.classList.add('library-overview');
    const chapters=catalog('chapters');chapters.id='chapters';
    const deckHeading=n('div','','section-heading');deckHeading.append(n('h2','SSC chapter library','library-deck-title'));surface.append(head,overview,deckHeading,chapters);
   }else surface.append(head,overview,sectionPanel('SSC chapter library',catalog('chapters')));
  }else if(view==='mocks'&&route&&!route.invalid){
   if(route.mockId){const reader=n('div');reader.id='ssc-mock-reader';surface.append(reader);const native=E.resolve(new URL(root.location.href),'ssc').native;const known=Boolean(route.seriesMocks?.some(m=>m.id===route.mockId)||native?.paperId===route.mockId);const back=known?E.href('ssc','mocks',{series:route.series}):E.href('ssc','mocks');const options={seriesId:route.series,seriesHref:back,attemptId:route.attemptId,resultUnavailable:route.resultUnavailable,explicitUnavailable:route.explicitUnavailable,knownPaper:known};if(route.attemptId||route.resultUnavailable)root.SarkariPeSSCReader.mountMock(reader,null,route.mockId,storage,options);else mountVerified(reader,()=>row.loader.mock(row.catalog,route.mockId),data=>root.SarkariPeSSCReader.mountMock(reader,data,route.mockId,storage,options))}
   else {const clean=E.sscMockHref(route.series);if(clean)E.writeRoute(clean,null);surface.append(mockSeries())}
  }else if(view==='mocks'){
   surface.append(heading('SSC full mock series','Practise complete SSC exams when the first tests become available.'));const rank=root.SarkariPeExamInstructions?.rankNotice?.();if(rank)surface.append(rank);surface.append(sectionPanel('Mock test history',history('resume')));
  }else if(view==='progress'){
   if(ambiguousProgress)surface.append(n('p','This link contains ambiguous filters. No specific study resource was opened.','muted progress-filter-transfer'));
   const type=selectedProgress?.kind||'';
   const current=ready?row.catalog?.chapters?.find(c=>c.id===progressChapter):null;
   if(type){const title=type==='mcq'?'Practice MCQ progress':type==='mock'?'Full mock progress':'Previous-year practice';const head=heading(title,'Track SSC study completion, not test scores.',false);head.append(link(current?'← '+current.name:'← My progress',focusHref('',current?.id||''),'studio-action progress-dashboard-back'));surface.append(head,type==='mcq'?sscPracticeProgress():type==='mock'?sscMockProgress():empty(ready?'No separately published SSC previous-year practice yet.':'Inventory temporarily unavailable.'));}
   else{const head=heading(current?current.name:'My progress',current?'Choose a study category for this chapter.':'Choose a chapter to track your practice.');if(current)head.append(link('← All chapters',focusHref(),'studio-action progress-dashboard-back'));surface.append(head,sscProgressDashboard(),sectionPanel('Progress overview',progressOverview()),sectionPanel('Daily study streak',dailyStreak()));}
  }else if(view==='metrics'){
   surface.append(heading('Study metrics','Personal study activity and available SSC resources.'),sectionPanel('Personal study activity',performance()),sectionPanel('Daily study streak',dailyStreak({annual:true})),sectionPanel('Study resources',resources()));
  }else if(view==='saved'||view==='resume'){
   const saved=view==='saved';surface.append(heading(saved?'Saved questions':'Resume study',saved?'Revisit SSC questions you bookmark.':'Pick up from your latest SSC study resource.'),sectionPanel(saved?'Bookmarked questions':'Recent study',history(view)));
  }else return false;
  return true;
 }
 // Cross-tab SSC check-ins refresh only the SSC view; Nursing events never
 // import Nursing data into the explicit scoped streak component.
 if(root.document?.documentElement?.dataset.exam==='ssc'&&typeof root.addEventListener==='function'){
  root.addEventListener('storage',event=>{if(event.key===null||typeof event.key==='string'&&event.key.startsWith(STREAK_PREFIX))for(const section of root.document.querySelectorAll('.ssc-workspace .study-streak'))section.refreshStudyStreak?.()});
 }
 const api=Object.freeze({render,mockRoute,streakStore,EXAM_TYPES,STREAK_PREFIX});
 if(typeof module==='object'&&module.exports)module.exports=api;else root.SarkariPeSSC=api;
})(typeof globalThis==='object'?globalThis:this);
