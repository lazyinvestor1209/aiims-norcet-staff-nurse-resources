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
  if(!['series','mock','attempt'].some(k=>params.has(k)))return null;
  if(['series','mock','attempt'].some(k=>params.getAll(k).length>1))return {invalid:true};
  const series=params.get('series'),mockId=params.get('mock'),attemptId=params.get('attempt'),D=root.SarkariPeSSCData;
  if(!D||!series||!D.profiles.some(p=>p.id===series)||params.has('mock')&&!mockId||params.has('attempt')&&!attemptId||attemptId&&!mockId)return {invalid:true};
  const published=row?.loaded?(row.catalog?.mocks||[]):[],seriesMocks=published.filter(m=>m.seriesId===series&&m.profileId===series);
  if(attemptId){
   const attempt=D.load(storage).find(a=>a.id===attemptId&&a.mockId===mockId&&a.profileId===series);
   return attempt?{series,mockId,attemptId,seriesMocks,attempt}:{invalid:true};
  }
  if(!seriesMocks.length||mockId&&!seriesMocks.some(m=>m.id===mockId))return {invalid:true};
  return {series,mockId,attemptId:null,seriesMocks}
 }
 function render(surface,row,view,api){
  if(!surface||row?.f?.id!=='ssc')return false;
  const {E,n,link,card,heading:sharedHeading,panel,studyArea,stats,empty,manifestList,number,labels,resultPeriods,mockRoute:route}=api;
  const href=kind=>E.href('ssc',kind);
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
   const mock=link('',href('mocks'),'hero-mock-series'),mockCopy=n('span','','ssc-mock-copy');mockCopy.append(n('strong',Number.isSafeInteger(row.mocks)&&row.mocks>0?'SSC full mock series':'Mock test availability'),n('small',countLabel));mock.append(mockCopy,arrow());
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
  function attemptHref(a){return E.href('ssc','mocks',{series:a.profileId,mock:a.mockId,attempt:a.id})}
  function history(kind,{series=null,preview=false}={}){
   const host=n('div','','ssc-empty-history');
   if(kind==='saved'){host.append(empty('No SSC saved questions yet.'));if(preview)host.append(link('Open Saved questions →',href(kind),'panel-text-link personal-preview-link'));return host}
   const rows=attempts(series),status=savedHistoryStatus(),notice=historyNotice(status);if(notice)host.append(notice);
   if(!rows.length){if(!status.parseError)host.append(empty(status.unreadable>0?'No readable saved mock attempts on this device.':'No recent SSC study resources yet.'));if(preview)host.append(link('Open Resume study →',href(kind),'panel-text-link personal-preview-link'));return host}
   const grid=n('div','','ssc-mock-history-grid'),pager=n('div','','ssc-mock-pagination');let page=0;const size=preview?3:10;
   const prev=n('button','Previous history page','quiet-action'),next=n('button','Next history page','quiet-action'),pageLabel=n('span','','muted');for(const b of [prev,next])b.type='button';pageLabel.setAttribute('aria-live','polite');pager.append(prev,pageLabel,next);
   function draw(){
    const pages=Math.max(1,Math.ceil(rows.length/size));page=Math.max(0,Math.min(page,pages-1));grid.replaceChildren();
    for(const a of rows.slice(page*size,(page+1)*size)){const item=n('article','','ssc-mock-attempt-card'),copy=n('div'),complete=a.completedAt!==null,title=a.mockTitle||a.title||a.mockId;item.dataset.sscAttempt=a.id;
     const mode=root.SarkariPeSSCReader.modeName(a);copy.append(n('strong',title),n('small',mode+' · '+root.SarkariPeSSCReader.formatDate(a.completedAt||a.startedAt),'muted'),n('small',complete?(Number.isFinite(a.result?.score)?'Completed · Score '+a.result.score:'Completed · Result saved'):'Saved attempt · '+Object.keys(a.answers||{}).length+' answered','muted'));
     item.append(copy,link(complete?'View result':'Resume saved test',attemptHref(a),'studio-action ssc-mock-entry-action'));grid.append(item)
    }
    prev.disabled=page===0;next.disabled=page>=pages-1;pageLabel.textContent='Page '+(page+1)+' of '+pages;pager.hidden=preview||pages<=1;
   }
   prev.onclick=()=>{page--;draw()};next.onclick=()=>{page++;draw()};host.append(grid,pager);
   if(preview)host.append(link('Open Resume study →',href('resume'),'panel-text-link personal-preview-link'));draw();return host;
  }
  function mockSeries(){
   const host=n('section','','ssc-mock-series');host.dataset.sscSeries=route.series;
   const tests=route.seriesMocks||[],first=tests[0],p=dataAPI.profiles.find(x=>x.id===route.series);
   const title=first?.seriesTitle||'SSC mock series';
   const top=sharedHeading(title,p.questions+' questions · '+p.minutes+' min · +'+p.mark+' correct'+(p.timedWindows?' · Session I: no penalty / Session II: −1 wrong':' / −'+p.penalty+' incorrect'),{kicker:'SSC PREPARATION',action:link('← All SSC test series',href('mocks'),'panel-text-link ssc-mock-back')});
   top.classList.add('exam-page-heading','ssc-mock-series-heading');
   const saved=attempts(route.series),historyStatus=savedHistoryStatus(),best=mode=>{const scores=saved.filter(a=>a.completedAt!==null&&(a.mode||'strict')===mode&&Number.isFinite(a.result?.score)).map(a=>a.result.score);return scores.length?String(Math.max(...scores)):'—'};
   top.append(stats([['Published full mocks',number(tests.length)],[historyStatus.unreadable>0?'Readable attempts':'Tests attempted',historyStatus.parseError?'Unavailable':number(saved.length)],['Strict best score',historyStatus.parseError?'Unavailable':best('strict')],['Flexible best score',historyStatus.parseError?'Unavailable':best('flexible')]]));
   host.append(top);const rank=root.SarkariPeExamInstructions?.rankNotice?.();if(rank)host.append(rank);
   const shared=root.SarkariPeExamInstructions,grid=shared?.seriesGrid?.('ssc-mock-series-grid')||n('div','','ssc-mock-series-grid');
   for(const m of tests){
    const meta=m.questions+' questions · '+m.minutes+' min · '+(m.questions*m.correctMarks)+' marks';
    const frame=shared?.seriesCard?.({title:m.title,meta,headingTag:'h2',className:'ssc-mock-series-card',actionsClass:'ssc-mock-series-card-actions'});
    const item=frame?.card||n('article','','ssc-mock-series-card');item.dataset.sscMock=m.id;
    const open=link('Open Mock Test',E.href('ssc','mocks',{series:route.series,mock:m.id}),'studio-action ssc-mock-entry-action');
    if(frame){frame.actions.append(open);item.append(frame.actions)}else{const copy=n('div');copy.append(n('h2',m.title),n('p',meta,'muted'));item.append(copy,open)}
    const title=item.querySelector('h2');if(title){title.id='ssc-mock-card-title-'+m.id;open.setAttribute('aria-describedby',title.id)}
    shared?.linkCard?.(item,open);grid.append(item)
   }
   host.append(sectionPanel('Available mock tests',grid),sectionPanel('Mock test history',history('resume',{series:route.series})));return host
  }
  function mountVerified(reader,load,mount){let generation=0;async function start(){const token=++generation,release=E.beginStartupWork?.(true),loading=n('p','Loading study resources…','muted');loading.setAttribute('role','status');reader.replaceChildren(loading);try{const data=await Promise.resolve().then(load);if(reader.isConnected&&token===generation)mount(data)}catch{if(!reader.isConnected||token!==generation)return;const error=n('p','Study resources could not be loaded. Your saved progress is safe.','ssc-mock-error');error.setAttribute('role','alert');const retry=n('button','Retry','studio-action');retry.type='button';retry.onclick=start;reader.replaceChildren(error,retry)}finally{release?.()}}start();}
  function catalog(kind){
   const host=n('div');
   if(kind==='chapters'&&hasBank){
    const p=new URLSearchParams(location.search),chapter=row.catalog.chapters.find(c=>c.id===p.get('chapter')),topic=p.get('topic');
    if(chapter&&chapterCountFor(chapter)>0){
     const selection=chapter.topics.find(t=>t.id===topic);
     const header=n('div','','ssc-chapter-heading');header.append(link('← All SSC chapters',href('library'),'panel-text-link'),n('h2',chapter.name));host.append(header);
     const sourceMode=p.getAll('pyq').length===1&&p.get('pyq')==='1';
     host.append(chapterModes(chapter,sourceMode,selection?.id));
     if(sourceMode){host.append(previousYearSources(chapter));return host}
     const chooser=n('details','','ssc-topic-chooser'),summary=n('summary'),current=n('span',selection?selection.name:'All topics','ssc-topic-selection');
     summary.append(n('span','Practice topics'),current);const topics=n('div','','chapter-grid exam-family-grid');
     const allCount=chapterCountFor(chapter);
     const addTopic=(name,count,params,active)=>{const item=card(name,count+' reviewed questions',E.href('ssc','library',params),'library');if(active){const anchor=item.matches('a')?item:item.querySelector('a');anchor?.setAttribute('aria-current','page');item.classList.add('ssc-topic-current')}topics.append(item)};
     addTopic('All topics',allCount,{chapter:chapter.id},!topic);
     for(const t of chapter.topics){const count=topicCountFor(chapter,t);if(count)addTopic(t.name,count,{chapter:chapter.id,topic:t.id},topic===t.id)}
     chooser.append(summary,topics);host.append(chooser);const reader=n('div');reader.id='ssc-question-reader';host.append(reader);mountVerified(reader,()=>row.loader.practice(row.catalog,chapter.id),data=>root.SarkariPeSSCReader.mountPractice(reader,data,chapter.id,topic));return host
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
  // Public, issuer-owned notice links only. They are references, not bank questions.
  // No candidate response sheet, login link, paper text, date/shift claim or
  // implied redistribution permission. Scoreable related practice reuses current IDs.
  const previousYearIndex='https://ssc.gov.in/home/answer-key';
  const noticeSources=Object.freeze([
   ['CGL 2026 syllabus','https://ssc.gov.in/api/attachment/uploads/masterData/NoticeBoards/Notice_of_adv_cgl_2026.pdf#page=30'],
   ['CHSL 2026 syllabus','https://sscmpr.gov.in/newlook/downloads/noticeboard/Notice_of_adv_chsl_2026_07092026.pdf#page=21'],
   ['MTS 2025 notice syllabus','https://ssc.gov.in/api/attachment/uploads/masterData/NoticeBoards/Notice_of_adv_mts_2025.pdf#page=21'],
   ['CPO 2026 syllabus','https://ssc.gov.in/api/attachment/uploads/masterData/NoticeBoards/Notice_of_adv_CAPF_2026.pdf#page=17']
  ]);
  function chapterModes(chapter,sourceMode,topic){
   const menu=n('nav','','ssc-chapter-modes');menu.setAttribute('aria-label','SSC chapter resources');
   for(const [label,params,active] of [
    ['Practice',{chapter:chapter.id,...(topic?{topic}:{})},!sourceMode],
    ['Previous-year sources',{chapter:chapter.id,pyq:1},sourceMode]
   ]){
    const a=link(label,E.href('ssc','library',params),'ssc-chapter-mode');if(active)a.setAttribute('aria-current','page');menu.append(a)
   }
   return menu
  }
  function previousYearSources(chapter){
   const box=n('section','','ssc-previous-year-sources');box.id='ssc-previous-year-sources';box.setAttribute('aria-labelledby','ssc-previous-year-heading');
   const title=n('h3','Previous-year sources & related practice');title.id='ssc-previous-year-heading';box.append(title,
    n('p','No licensed exact previous-year question items are published here yet. Official notices are references, not questions in this bank.','muted'),
    n('p','SSC answer-key announcements may provide time-limited, personal-use access to papers or response sheets. Check the issuer for the relevant exam, stage and year. We do not collect candidate credentials, reproduce restricted papers or claim that archived papers are currently available.','muted'));
   const external=(label,url)=>{const a=link(label,url,'panel-text-link');a.target='_blank';a.rel='noopener noreferrer';return a};
   const official=n('div','','ssc-previous-year-links');official.append(n('h4','Official examination references'),external('SSC public answer-key announcements ↗',previousYearIndex));
   const list=n('ul');for(const [label,url] of noticeSources){const li=n('li');li.append(external(label+' ↗',url));list.append(li)}official.append(list);box.append(official);
   const related=n('div','','ssc-previous-year-related');related.append(n('h4','Original related practice'),n('p',amount(chapterCountFor(chapter))+' reviewed original practice questions in '+chapter.name+'. These are exam-aligned examples, not previous-year questions.','muted'),
    link('Practise all topics',E.href('ssc','library',{chapter:chapter.id}),'panel-text-link'));
   const topics=n('ul');for(const topic of chapter.topics){const count=topicCountFor(chapter,topic);if(count){const li=n('li');li.append(link(topic.name+' · '+amount(count)+' questions',E.href('ssc','library',{chapter:chapter.id,topic:topic.id}),'panel-text-link'));topics.append(li)}}related.append(topics);box.append(related);return box
  }
  function resources(){
   return stats([['Available questions',questionCount],...(counts.mock?[['Practice questions',amount(counts.practice)],['Mock questions',amount(counts.mock)],['Practice chapters',amount(counts.practiceChapters)]]:[['Chapters',chapterCount]]),['Full mocks',mockCount]]);
  }
  function progressOverview(){
   const host=n('div','','ssc-progress-overview');host.append(resources(),n('p',sourceEmpty?'No published SSC resources to complete yet.':statusCopy,'muted'));
   const meter=n('progress');meter.max=100;const pct=hasBank&&counts.practice?Math.round(100*practice().unique/counts.practice):0;meter.value=pct;meter.setAttribute('aria-label','SSC question completion');host.append(n('strong',pct+'% completed · '+practice().unique+' reviewed questions practised'),meter);return host;
  }
  if(view==='home'){
   surface.id='home';
   surface.append(hero(),daily(),sectionPanel('My performance',performance()),sectionPanel('Recent study',history('resume',{preview:true})),sectionPanel('Bookmarked questions',history('saved',{preview:true}),{open:false}),sectionPanel('Your workspace',workspaceCards(),{open:false}));
  }else if(view==='library'){
   const selectedChapter=row.catalog?.chapters?.some(c=>c.id===new URLSearchParams(location.search).get('chapter'));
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
   if(route.mockId){const reader=n('div');reader.id='ssc-mock-reader';surface.append(reader);const back=route.seriesMocks.length?E.href('ssc','mocks',{series:route.series}):href('mocks');const options={seriesId:route.series,seriesHref:back,attemptId:route.attemptId};if(route.attemptId)root.SarkariPeSSCReader.mountMock(reader,null,route.mockId,storage,options);else mountVerified(reader,()=>row.loader.mock(row.catalog,route.mockId),data=>root.SarkariPeSSCReader.mountMock(reader,data,route.mockId,storage,options))}
   else surface.append(mockSeries());
  }else if(view==='mocks'){
   surface.append(heading('SSC full mock series','Practise complete SSC exams when the first tests become available.'));const rank=root.SarkariPeExamInstructions?.rankNotice?.();if(rank)surface.append(rank);surface.append(sectionPanel('Mock test history',history('resume')));
  }else if(view==='progress'){
   surface.append(heading('My progress','Track SSC study completion, not test scores.'),sectionPanel('Progress overview',progressOverview()),sectionPanel('Daily study streak',dailyStreak()));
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
