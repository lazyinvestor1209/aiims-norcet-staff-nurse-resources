'use strict';
/* Shared, read-only pre-test instructions. Starting a timed attempt remains the caller's job. */
(()=>{
 const NORCET_NOTICE='https://aiimsnagpur.edu.in/upload/recruitment/Advertisement_Norcet_11_24072026.pdf';
 const SSC_CGL_TIER1=Object.freeze({id:'ssc-cgl-2026-tier1',questions:100,minutes:60,sections:4,sectionQuestions:25,sectionMinutes:15,correctMarks:2,penalty:.5,subjects:Object.freeze(['General Intelligence and Reasoning','General Awareness','Quantitative Aptitude','English Comprehension']),notice:'https://ssc.gov.in/api/attachment/uploads/masterData/NoticeBoards/Notice_of_adv_cgl_2026.pdf#page=25',noticeLabel:'SSC CGL 2026 notice, section 13.8',available:false});
 function marks(n){return Math.abs(n-1/3)<1e-9?'⅓':String(n)}
 function masterRules(p,mode){
  const flexible=mode==='flexible',norcet=['norcet-prelims-practice','norcet-mains-practice'].includes(p.id);
  const stage=p.id==='norcet-mains-practice'?'NORCET Mains · Stage II':p.id==='norcet-prelims-practice'?'NORCET Preliminary · Stage I':'Full mock test';
  const officialRules=norcet?[p.id==='norcet-prelims-practice'?'The official Preliminary stage is qualifying only: 80 nursing and 20 general knowledge/aptitude questions.':'The official Mains stage contains nursing-only questions, focused on clinical scenarios and skills.',p.questions+' questions in '+p.minutes+' minutes; '+p.sections+' sections of '+p.sectionQuestions+' questions, '+p.sectionMinutes+' minutes each. Correct answers earn +1; wrong answers reduce the score by ⅓.','Official sections open in sequence and lock permanently when their time expires. The official exam submits automatically.']:[];
  const rules=[
   flexible?'Move between all questions and sections in either direction until the overall timer runs out. This mode is flexible practice, not the official sectional exam.':'You may navigate and change answers within the currently active section. Its time window runs in full; the next section opens automatically and earlier sections cannot be reopened.',
   'Choose one answer per question. You may clear it or mark the question for review. The question navigator indicates answered and marked questions.',
   'Saving and leaving does not pause the clock. Resume the same saved attempt from the mock series.',
   'Submit when you are ready, or the test submits automatically when the overall time ends. Answers and explanations appear after submission.'
  ];
  return {modeLabel:flexible?'Flexible practice':'Strict exam simulation',stage,questions:p.questions,minutes:p.minutes,correctMarks:p.correctMarks??1,penalty:p.penalty,sections:p.sections,sectionQuestions:p.sectionQuestions,sectionMinutes:p.sectionMinutes,flexible,rules,officialRules,notice:norcet?NORCET_NOTICE+(p.id==='norcet-mains-practice'?'#page=11':'#page=10'):null,noticeLabel:norcet?'AIIMS NORCET-11 Notice 103/2026 · exam pattern':null,disclaimer:'Independent exam-style practice by JustMockAI, not an official exam or official rank result.'};
 }
 function chapterRules(questions,minutes,penalty){
  return {modeLabel:'Timed chapter practice',questions,minutes,correctMarks:1,penalty,flexible:true,rules:['All questions in this bank are available. Navigate freely, skip questions and change answers before you submit.','Choose one answer per question. You may clear it or bookmark a question for later revision.','Saving and exiting keeps your attempt, but the timer continues.','Submit manually or let the timer end; the test then shows your score, answers and explanations.'],disclaimer:'This is a timed practice bank with your selected duration and marking settings, not an official exam simulation.'};
 }
 function node(tag,text,cls){const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n}
 // Whole-mock difficulty is a separate editorial rating, never inferred
 // from the existing question-level labels, paper number or learner score.
 const MOCK_LEVELS=Object.freeze({L1:'Very Easy',L2:'Easy',L3:'Moderate',L4:'Hard',L5:'Very Hard',L6:'Expert'});
 function mockDifficultyLevel(meta){
  return meta&&typeof meta==='object'&&!Array.isArray(meta)&&Object.keys(meta).sort().join('|')==='confidence|level|reviewed'&&meta.reviewed===true&&Object.hasOwn(MOCK_LEVELS,meta.level)&&['medium','high'].includes(meta.confidence)?meta.level:'pending';
 }
 function mockDifficultyLabel(level){return Object.hasOwn(MOCK_LEVELS,level)?level+' '+MOCK_LEVELS[level]:'Difficulty review pending'}
 function mockDifficultyBadge(meta){
  const level=mockDifficultyLevel(meta),badge=node('span',undefined,'mock-difficulty-badge');
  badge.dataset.mockDifficulty=level;
  badge.title=level==='pending'?'Whole-mock difficulty has not been reviewed yet.':'Reviewed whole-mock editorial level, calibrated to this exam; not an official difficulty rating.';
  const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');
  svg.setAttribute('viewBox','0 0 16 16');svg.setAttribute('aria-hidden','true');svg.setAttribute('focusable','false');svg.setAttribute('class','mock-difficulty-bars');
  const filled=level==='pending'?0:Number(level.slice(1));
  for(let i=0;i<6;i++){
   const bar=document.createElementNS('http://www.w3.org/2000/svg','rect'),height=3+i*2;
   bar.setAttribute('x',String(.6+i*2.5));bar.setAttribute('y',String(15-height));bar.setAttribute('width','1.8');bar.setAttribute('height',String(height));bar.setAttribute('rx','.45');bar.setAttribute('class',i<filled?'mock-difficulty-bar mock-difficulty-filled':'mock-difficulty-bar');svg.append(bar);
  }
  badge.append(svg,node('span',mockDifficultyLabel(level)));return badge;
 }
 // A source version or simulation profile mismatch must never inherit a
 // current editorial level when reviewing a previously saved result.
 function mockDifficultyForMasterResult(record,row,old=false){
  return !old&&record&&row&&typeof record.signature==='string'&&/^[a-f0-9]+-\d+$/.test(record.signature)&&record.signature===row.signature&&mockDifficultyLevel(record.mockDifficulty)!=='pending'?record.mockDifficulty:null;
 }
 function mockDifficultyForSSCResult(data,m,profile,attempt){
  if(!m||!data||!Array.isArray(data.questions)||!profile||!attempt||attempt.mockId!==m.id||attempt.mockVersion!==m.version||attempt.profileId!==m.profileId||profile.id!==m.profileId||!attempt.profileSnapshot||JSON.stringify(attempt.profileSnapshot)!==JSON.stringify(profile)||!Array.isArray(m.questionIds)||!Array.isArray(attempt.questionOrder)||m.questionIds.length!==attempt.questionOrder.length||mockDifficultyLevel(m.mockDifficulty)==='pending')return null;
  const current=new Map(data.questions.map(q=>[q.id,q]));
  const exact=attempt.questionOrder.every((old,i)=>{const q=current.get(m.questionIds[i]);return q&&q.id===old.id&&q.text===old.text&&q.answer===old.answer&&q.rationale===old.rationale&&q.difficulty===old.difficulty&&q.chapterId===old.chapterId&&q.topicId===old.topicId&&JSON.stringify(q.options)===JSON.stringify(old.options)&&JSON.stringify(q.source)===JSON.stringify(old.source)});
  return exact?m.mockDifficulty:null;
 }
 function mockDifficultyMatches(record,level){return level==='all'||mockDifficultyLevel(record?.mockDifficulty)===level}
 function mockDifficultyFilter(records,onChange){
  const controls=node('div',undefined,'mock-difficulty-controls'),label=node('label','Mock difficulty','mock-difficulty-filter'),select=node('select');
  // Name the native control explicitly: option text must not become its label.
  select.setAttribute('aria-label','Mock difficulty');
  const status=node('span',undefined,'mock-difficulty-count');status.setAttribute('role','status');
  const levels=['all',...Object.keys(MOCK_LEVELS),'pending'];
  for(const level of levels){const count=records.filter(r=>mockDifficultyMatches(r,level)).length,option=node('option',(level==='all'?'All difficulties':mockDifficultyLabel(level))+' ('+count+')');option.value=level;select.append(option)}
  label.append(select);controls.append(label,status);
  const report=()=>{const count=records.filter(r=>mockDifficultyMatches(r,select.value||'all')).length;status.textContent=count+' of '+records.length+(records.length===1?' mock test':' mock tests')};
  select.value='all';report();select.addEventListener('change',()=>{const selected=levels.includes(select.value)?select.value:'all';onChange(selected);report()});
  return controls;
 }
 // Shared paper card frame; exam-specific engines supply real metadata, status,
 // controls, and historical results without exposing their score/timer logic.
 function seriesCard({title,meta='',state='',running=false,headingTag='h3',className='',actionsClass='',mockDifficulty=undefined}={}){
  const card=node('article',undefined,(className+' exam-series-card').trim());
  card.setAttribute('aria-label',title);
  const head=node('div',undefined,'card-heading exam-series-card-heading');
  head.append(node(headingTag,title,'exam-series-card-title'));
  if(mockDifficulty!==undefined){const aside=node('div',undefined,'exam-series-card-info');card.dataset.mockDifficulty=mockDifficultyLevel(mockDifficulty);if(state!=='Archived')aside.append(node('span','Free','exam-free'));
   if(state&&!['Available','Not started'].includes(state))aside.append(node('span',state,'card-state exam-series-card-state'+(running?' running':'')));aside.append(mockDifficultyBadge(mockDifficulty));head.append(aside)}
  else if(state)head.append(node('span',state,'card-state exam-series-card-state'+(running?' running':'')));
  card.append(head);if(meta)card.append(node('p',meta,'card-meta exam-series-card-meta'));
  const actions=node('div',undefined,(actionsClass+' exam-series-card-actions').trim());
  return {card,actions};
 }
 // Manifest-backed papers use the same action and metadata. A missing href
 // deliberately creates no navigation target, including for future releases.
 function manifestCard({family,mock,title,state,href,windowBadge}){
  const meta=mock.questions+' questions · '+mock.minutes+' min · '+mock.questions*mock.correctMarks+' marks';
  const {card,actions}=seriesCard({title,meta,
   state:state==='Locked'&&windowBadge?.dataset?.practicePhase==='upcoming'?'':state,className:'ssc-mock-series-card',
   actionsClass:'ssc-mock-series-card-actions',mockDifficulty:mock.mockDifficulty??null});
  card.dataset[family+'Mock']=mock.id;
  if(windowBadge)card.append(windowBadge);
  if(href){
   const open=node('a','Open Mock Test','studio-action ssc-mock-entry-action');
   open.href=href;
   const heading=card.querySelector('.exam-series-card-title');
   heading.id=family+'-mock-card-title-'+mock.id;
   open.setAttribute('aria-describedby',heading.id);
   actions.append(open);card.append(actions);linkCard(card,open);
  }
  return card;
 }
 // Shared, informational catalog-only status. No rank, percentile, backend,
 // interaction, account or estimate is provided by this announcement.
 // Display only: no source, attempt or route identity is rewritten.
 function nursingMockTitle(record){
  if(record?.profile==='norcet-mains-practice'&&record?.paperId==='norcet-mains-new-year-2027-special')return 'NORCET 12 Mains · New Year 2027 Special Mock';
  const number=record?.number,stage=record?.profile==='norcet-mains-practice'?'Mains':record?.profile==='norcet-prelims-practice'?'Prelims':null;
  if(!stage||!Number.isSafeInteger(number)||number<1||number>100)return 'Nursing full mock';
  const title='NORCET 12 · 2027 '+stage+' Full Mock '+String(number).padStart(2,'0');
  return record.archived===true?title+' · Earlier version':title;
 }
 function sscMockTitle(profile,id){
  const special={'cgl-2026-tier1-mock-14':['cgl-2026-tier1','SSC CGL Tier I'],'chsl-2026-tier1-mock-08':['chsl-2026-tier1','SSC CHSL Tier I'],'mts-2025-cbe-new-year-2027':['mts-2025-cbe','SSC MTS CBE'],'cpo-2026-paper1-new-year-2027':['cpo-2026-paper1','SSC CPO Paper I']}[id];
  if(special&&special[0]===profile)return special[1]+' · New Year 2027 Special Mock';
  const match=/^((cgl|chsl|mts|cpo)-\d{4}-(tier1|cbe|paper1))-mock-(\d{2,3})$/.exec(typeof id==='string'?id:'');
  const known={cgl:['tier1','Tier I'],chsl:['tier1','Tier I'],mts:['cbe','CBE'],cpo:['paper1','Paper I']};
  const stage=match&&known[match[2]];
  if(!stage||profile!==match[1]||stage[0]!==match[3]||Number(match[4])<1)return 'SSC saved full mock';
  return 'SSC '+match[2].toUpperCase()+' · 2027 '+stage[1]+' Mock '+String(Number(match[4])).padStart(2,'0');
 }
 function rankNotice(){
  const note=node('aside',undefined,'exam-rank-notice');note.setAttribute('aria-label','All India Rank availability');
  note.append(node('strong','All India Rank · Coming soon','exam-rank-label'),node('p','National ranks and leaderboards are not available yet.','exam-rank-copy'));
  return note;
 }
 // Pointer activation for a discovery card. Its existing anchor or native button remains the
 // single native Tab/Enter target; links, text selection and secondary controls
 // keep their own behaviour. No synthetic navigation to a guessed destination.
 function linkCard(card,primary){
  if(!card||!primary||!card.contains(primary))return false;
  if(primary.tagName==='A'){
   if(!primary.hasAttribute('href'))return false;
   let target;try{target=new URL(primary.href,location.href)}catch{return false}
   if(target.origin!==location.origin||!/^https?:$/.test(target.protocol)||primary.target&&primary.target!=='_self')return false;
  }else if(primary.tagName!=='BUTTON'||primary.type!=='button'||primary.disabled)return false;
  if(card.classList.contains('exam-clickable-card'))return false;
  card.classList.add('exam-clickable-card');primary.classList.add('exam-card-primary-link');
  card.addEventListener('click',event=>{
   if(primary.disabled||event.defaultPrevented||event.button!==0||event.ctrlKey||event.metaKey||event.altKey||event.shiftKey)return;
   const interactive=event.target?.closest?.('a,button,input,select,textarea,label,summary,[role="button"],[role="link"],[contenteditable],[tabindex],video,audio');
   // A deep-linked paper or its surrounding workspace may be programmatically
   // focusable. Only controls nested inside this card suppress its primary action.
   if(interactive&&interactive!==card&&card.contains(interactive))return;
   const selection=window.getSelection?.();
   if(selection&&!selection.isCollapsed&&selection.rangeCount&&selection.getRangeAt(0).intersectsNode(card))return;
   primary.click();
  });
  return true;
 }
 function seriesGrid(className=''){return node('div',undefined,(className+' exam-series-grid').trim())}
 // Catalog-only presentation helpers. Reuse native controls and engine-owned
 // elements; no attempt, calendar, filter or route state is duplicated.
 function seriesToolIcon(kind){
  const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');svg.setAttribute('viewBox','0 0 24 24');svg.setAttribute('fill','none');svg.setAttribute('stroke','currentColor');svg.setAttribute('stroke-width','1.7');svg.setAttribute('stroke-linecap','round');svg.setAttribute('stroke-linejoin','round');svg.setAttribute('aria-hidden','true');svg.setAttribute('focusable','false');svg.setAttribute('class','series-tool-icon');
  const paths={rules:['M7 3h10a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2Z','M9 8h6M9 12h6M9 16h4'],chapter:['M4 6h6a2 2 0 0 1 2 2v12a4 4 0 0 0-3-1H4z','M20 6h-6a2 2 0 0 0-2 2v12a4 4 0 0 1 3-1h5z','M7 10h2M15 10h2'],practice:['M5 5h14a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2Z','m7 12 3 3 6-6']};
  for(const d of paths[kind]||paths.rules){const p=document.createElementNS('http://www.w3.org/2000/svg','path');p.setAttribute('d',d);svg.append(p)}return svg;
 }
 function seriesTools(rules,studyNav){
  const dock=node('section',undefined,'series-study-tools');dock.setAttribute('aria-label','Study tools');
  const header=node('div',undefined,'series-tools-heading');header.append(node('h3','Study tools'),node('span','Keep practising','series-tools-subtitle'));dock.append(header);
  studyNav.classList.add('series-tools-links');
  for(const item of studyNav.children){const kind=item.classList.contains('series-tool-practice')?'practice':'chapter';const icon=node('span',undefined,'series-tool-art');icon.append(seriesToolIcon(kind));item.prepend(icon)}
  rules.classList.add('series-tools-rules');const summary=rules.querySelector('summary');if(summary){const icon=node('span',undefined,'series-tool-art');icon.append(seriesToolIcon('rules'));summary.prepend(icon)}
  dock.append(studyNav,rules);return dock;
 }
 function seriesSectionNav(buckets){
  const nav=node('nav',undefined,'series-jump-nav');nav.setAttribute('aria-label','Jump to mock test sections');
  const update=()=>{for(const button of nav.children){const part=buckets[button.dataset.phase];button.hidden=part.region.hidden;button.querySelector('.series-jump-count').textContent=part.count.textContent}};
  for(const [phase,label] of [['live','Live'],['upcoming','Upcoming'],['past','Past']]){
   if(!buckets[phase])continue;
   const part=buckets[phase],button=node('button',undefined,'series-jump-button');button.type='button';button.dataset.phase=phase;button.append(node('span',label),node('span',part.count.textContent,'series-jump-count'));
   button.addEventListener('click',()=>{if(part.region.hidden)return;const heading=part.region.querySelector('h2');if(heading){heading.tabIndex=-1;heading.focus({preventScroll:true})}part.region.scrollIntoView({block:'start',behavior:'auto'})});nav.append(button);
  }
  update();return {nav,update};
 }
 /**
  * Mount the listing between the exam overview and its history/resources.
  * Adapters supply released records only. They own routing, locks and actions.
  * @template T
  * @param {{host:HTMLElement, groups:Partial<Record<'live'|'upcoming'|'past'|'available',Array<{record:T}>>>,
  * render:(record:T,phase:string,grid:HTMLElement)=>HTMLElement|null,
  * tools?:HTMLElement, gridClass?:string, weekly?:boolean}} config
  */
 function examPageTemplate({host,groups,render,tools,gridClass='',weekly=false}){
  const labels={live:'Live mock tests',upcoming:'Upcoming mock tests',past:'Past mocks',available:'Available mock tests'};
  const buckets={},entries=[];
  for(const [phase,label] of Object.entries(labels)){
   if(!groups[phase])continue;
   const live=phase==='live',featured=weekly&&live;
   const region=node('section',undefined,'practice-schedule-section'+(featured?' weekly-feature':''));
   region.dataset.scheduleSection=phase;
   region.setAttribute('aria-label',featured?'Current mock tests':label);
   if(weekly&&phase==='upcoming')region.dataset.scheduledUpcoming='true';
   const heading=node('div',undefined,'practice-section-heading'+(weekly?' catalog-heading':'')+(featured?' weekly-heading':''));
   const count=node('span','0','practice-section-count');
   heading.append(node('h2',label),count);
   const grid=seriesGrid(gridClass+(featured?' weekly-card-grid':''));
   region.append(heading,grid);
   host.append(region);
   if(live&&tools)host.append(tools);
   const rows=[];
   for(const {record} of groups[phase]){
    const card=render(record,phase,grid);
    if(card){if(card.parentNode!==grid)grid.append(card);rows.push({record,card})}
   }
   entries.push(...rows);
   count.textContent=String(rows.length);
   if(!rows.length){
    region.hidden=phase==='upcoming';
    if(!region.hidden)grid.append(node('p',live?'No live practice window right now.':'No practice papers available yet.','muted'));
   }
   buckets[phase]={region,count,rows};
  }
  if(!buckets.live&&tools)host.append(tools);
  if(!entries.length)return;
  const toolbar=node('div',undefined,'series-filter-toolbar');
  const jump=Object.keys(buckets).length>1?seriesSectionNav(buckets):null;
  const empty=node('p','No mock tests match this difficulty.','muted series-empty');
  empty.hidden=true;
  toolbar.append(mockDifficultyFilter(entries.map(entry=>entry.record),level=>{
   let total=0;
   for(const [phase,{region,count,rows}] of Object.entries(buckets)){
    let visible=0;
    for(const {record,card} of rows){
     card.hidden=!mockDifficultyMatches(record,level);
     if(!card.hidden)visible++;
    }
    total+=visible;
    count.textContent=String(visible);
    region.hidden=!visible&&(level!=='all'||phase==='upcoming');
   }
   empty.hidden=total>0;
   jump?.update();
  }));
  // Filter every section from one stable position. Keep jumps below the live
  // papers so the first launch action stays reachable on short screens.
  Object.values(buckets)[0].region.before(toolbar,empty);
  if(jump)(buckets.live?.region||empty).after(jump.nav);
 }
 function paletteDisclosure(label,className=''){const details=node('details',undefined,(className+' exam-simulator-palette-disclosure').trim());details.open=true;details.append(node('summary',label));return details}
 // Decorate the existing engine-owned nodes; no moving or serializing learner
 // state. The caller retains its original DOM IDs, ordering and event handlers.
 function decorateSimulator(shell,header,question,palette){
  shell?.classList.add('exam-simulator-shell');header?.classList.add('exam-simulator-header');
  question?.classList.add('exam-simulator-question');palette?.classList.add('exam-simulator-palette');
  if(palette&&!palette.getAttribute('aria-label'))palette.setAttribute('aria-label','Question navigation and submission');
 }
 function open(config){
  if(document.querySelector('dialog.exam-instructions[open]'))return;
  const trigger=document.activeElement,dialog=node('dialog',undefined,'exam-instructions'),panel=node('div',undefined,'exam-instructions-panel');
  dialog.setAttribute('aria-labelledby','exam-instructions-title');dialog.setAttribute('aria-describedby','exam-instructions-summary');
  let started=false,page=1,chosen=config.initialMode||'default',current=config.modeOptions?.[chosen]||config;
  const languages=JSON.stringify(config.languageOptions)===JSON.stringify(['en','hi','bilingual_en_hi'])?config.languageOptions:null;
  let selectedLanguage=languages?(languages.includes(config.preferredLanguage)?config.preferredLanguage:''):'en';
  const heading=(title,subtitle)=>{const head=node('header',undefined,'exam-instructions-head');head.append(node('span','Step '+page+' of 2','exam-instructions-badge'));const h=node('h2',title,'exam-instructions-title');h.id='exam-instructions-title';h.tabIndex=-1;const desc=node('p',subtitle,'exam-instructions-paper');desc.id='exam-instructions-summary';head.append(h,desc);if(config.mockDifficulty!==undefined)head.append(mockDifficultyBadge(config.mockDifficulty));panel.append(head);return h};
  const button=(label,callback,cls)=>{const b=node('button',label,cls);b.type='button';b.addEventListener('click',callback);return b};
  function render(){
   panel.replaceChildren();current=config.modeOptions?.[chosen]||config;
   let h;
   if(page===1){
    h=heading('General instructions','Read these before you start. The timer has not started.');
    if(config.preview)panel.append(node('p',config.preview,'exam-instructions-preview'));
    const rules=node('section',undefined,'exam-instructions-rules');rules.append(node('h3','How to answer'));
    const list=node('ol');const steps=['Choose one option for each question. Your selection is saved automatically; use Clear answer if you change your mind.','Use Previous Question, Next Question or the question navigator to revisit questions permitted by your chosen mode.','Leave questions unanswered if you are unsure. You can review before submitting.',config.master?'Use Mark for Review to flag a question. You can remove the mark at any time while the question is available.':'Use the bookmark icon to save a question for later revision.'];
    for(const s of steps)list.append(node('li',s));rules.append(list);panel.append(rules);
    const palette=node('section',undefined,'exam-instructions-rules');palette.append(node('h3','Question navigator'));
    const legend=node('ul',undefined,'exam-instructions-legend');const examples=[['1','unanswered','Unanswered'],['2','answered','Answered'],...(config.master?[['3','review','Marked for review']]:[]),['4','current','Current question']];
    for(const [number,state,label] of examples){const item=node('li'),sample=node('span',number,'exam-instructions-sample '+state);sample.setAttribute('aria-hidden','true');item.append(sample,node('span',label));legend.append(item)}
    palette.append(legend);panel.append(palette);
    const foot=node('div',undefined,'exam-instructions-buttons');foot.append(button('Cancel',()=>dialog.close()),button('Next',()=>{page=2;render()},'exam-instructions-start'));panel.append(foot);
   }else{
    h=heading(config.title||'Timed test',current.stage||current.modeLabel);
    if(config.modeOptions){const modes=node('fieldset',undefined,'exam-instructions-modes');modes.append(node('legend','Test mode'));for(const [key,mode] of Object.entries(config.modeOptions)){const label=node('label'),input=node('input');input.type='radio';input.name='exam-instructions-mode';input.value=key;input.checked=key===chosen;input.addEventListener('change',()=>{chosen=key;render();panel.querySelector('input[name=exam-instructions-mode]:checked')?.focus()});label.append(input,node('span',mode.modeLabel));modes.append(label)}panel.append(modes)}
    let languageSelect;
    if(languages){const wrap=node('div',undefined,'exam-instructions-language'),label=node('label','Test language'),select=node('select');select.id='exam-instructions-language';label.htmlFor=select.id;select.required=true;
     for(const [value,display] of [['','Choose a language'],['en','English'],['hi','Hindi (हिन्दी)'],['bilingual_en_hi','English + Hindi']]){const option=node('option',display);option.value=value;option.disabled=value==='';select.append(option)}
     select.value=selectedLanguage;languageSelect=select;wrap.append(label,select,node('small','English Language questions always stay in English. You can change the display of translated questions during the test.','muted'));panel.append(wrap);
    }
    const facts=node('dl',undefined,'exam-instructions-facts');
    const fact=(label,value)=>{const cell=node('div');cell.append(node('dt',label),node('dd',value));facts.append(cell)};
    fact('Questions',String(current.questions));fact('Time limit',current.minutes+' min');fact('Maximum marks',current.maximumMarksLabel||String(current.questions*current.correctMarks));fact('Correct answer','+'+marks(current.correctMarks));fact('Incorrect answer',current.penaltyLabel||(current.penalty>0?'−'+marks(current.penalty):'0'));fact('Unanswered','0');
    panel.append(facts);
    if(current.sections)panel.append(node('p',current.sections+' sections × '+current.sectionQuestions+' questions'+(current.flexible?' · one overall timer':' · '+current.sectionMinutes+' minutes per section'),'exam-instructions-format'));
    if(current.officialRules?.length){const official=node('section',undefined,'exam-instructions-rules');official.append(node('h3','Official Exam Pattern'));const list=node('ul');for(const rule of current.officialRules)list.append(node('li',rule));official.append(list);if(current.notice){const ref=node('a',current.noticeLabel||'Official exam notice');ref.href=current.notice;ref.target='_blank';ref.rel='noopener noreferrer';official.append(ref)}panel.append(official)}
    const rules=node('section',undefined,'exam-instructions-rules');rules.append(node('h3','Practice Simulator Rules'));const list=node('ul');for(const rule of current.rules||[])list.append(node('li',rule));rules.append(list);panel.append(rules);
    if(current.notice&&!current.officialRules?.length){const ref=node('a',current.noticeLabel||'Official exam notice');ref.href=current.notice;ref.target='_blank';ref.rel='noopener noreferrer';panel.append(ref)}
    const saved=typeof config.savedNotice==='function'?config.savedNotice(chosen):config.savedNotice;
    if(saved)panel.append(node('p',saved,'exam-instructions-saved'));
    panel.append(node('p',current.disclaimer,'exam-instructions-disclaimer'));
    const controls=node('div',undefined,'exam-instructions-actions'),label=node('label',undefined,'exam-instructions-ack'),check=node('input'),ack=node('span','I have read and understood the instructions.');check.type='checkbox';label.append(check,ack);controls.append(label);
    const actionRow=node('div',undefined,'exam-instructions-buttons'),ready=()=>check.checked&&(!languages||languages.includes(selectedLanguage)),start=button('I am ready to begin',()=>{if(started||!ready())return;started=true;start.disabled=true;dialog.close();config.onStart(chosen,selectedLanguage)},'exam-instructions-start');
    const refreshStart=()=>{start.disabled=!ready()};refreshStart();check.addEventListener('change',refreshStart);languageSelect?.addEventListener('change',()=>{selectedLanguage=languageSelect.value;refreshStart()});
    actionRow.append(button('Previous',()=>{page=1;render()}),button('Cancel',()=>dialog.close()),start);controls.append(actionRow);panel.append(controls);
   }
   panel.scrollTop=0;dialog.scrollTop=0;h.focus({preventScroll:true});
  }
  dialog.append(panel);document.body.append(dialog);
  dialog.addEventListener('close',()=>{dialog.remove();if(!started&&trigger?.isConnected)trigger.focus({preventScroll:true})},{once:true});
  dialog.showModal();render();
 }
 // Shared centered action dialogue, native modal focus trap but no browser
 // confirm/alert. Each action belongs to the calling workspace; its timer
 // continues independently. Dismissing on expiry/navigation resolves false.
 let actionDialog=null;
 function dismissAction(owner){
  const pending=actionDialog;
  if(pending?.dialog.open&&pending.owner===owner)pending.dialog.close('cancel');
 }
 function actionPrompt({owner,title,message,confirmLabel='Confirm',cancelLabel='Cancel',completion=false}={}){
  if(!owner||!title||!message||actionDialog?.dialog.open||document.querySelector('dialog.exam-instructions[open]'))return Promise.resolve(false);
  return new Promise(resolve=>{
   const trigger=document.activeElement,dialog=node('dialog',undefined,'exam-action-dialog'),panel=node('div',undefined,'exam-action-panel');
   const state={owner,dialog};actionDialog=state;dialog.setAttribute('aria-labelledby','exam-action-title');dialog.setAttribute('aria-describedby','exam-action-message');
   if(completion){const mark=node('span','✓','exam-completion-symbol');mark.setAttribute('aria-hidden','true');panel.append(mark)}
   const heading=node('h2',title,'exam-action-title');heading.id='exam-action-title';heading.tabIndex=-1;
   const copy=node('p',message,'exam-action-message');copy.id='exam-action-message';panel.append(heading,copy);
   const actions=node('div',undefined,'exam-action-buttons');
   function makeButton(label,value,primary=false){const b=node('button',label,primary?'exam-action-primary':'exam-action-secondary');b.type='button';b.addEventListener('click',()=>dialog.close(value));return b}
   const no=completion?null:makeButton(cancelLabel,'cancel'),yes=makeButton(confirmLabel,'ok',true);
   if(no)actions.append(no);actions.append(yes);panel.append(actions);dialog.append(panel);document.body.append(dialog);
   dialog.addEventListener('cancel',event=>{event.preventDefault();dialog.close(completion?'ok':'cancel')});
   dialog.addEventListener('close',()=>{const accepted=dialog.returnValue==='ok';dialog.remove();if(actionDialog===state)actionDialog=null;if(!accepted&&trigger?.isConnected)trigger.focus({preventScroll:true});resolve(accepted)},{once:true});
   try{dialog.showModal();(no||yes).focus()}catch{dialog.remove();if(actionDialog===state)actionDialog=null;resolve(false)}
  });
 }
 function confirmAction(config){return actionPrompt(config)}
 function completedAction({owner,message='Your test has ended. View your results and answer explanations.'}={}){return actionPrompt({owner,title:'Test Completed',message,confirmLabel:'OK',completion:true})}
 // One session owns the preview. No audio, recording, upload, storage or recognition.
 let session=null;
 function stopCamera(){
  if(!session)return;
  const state=session;state.cameraVersion++;
  if(state.stream){state.stream.getTracks().forEach(track=>track.stop());state.stream=null}
  if(state.video){state.video.srcObject=null;state.video.hidden=true}
  if(state.cameraButton){state.cameraButton.disabled=false;state.cameraButton.textContent='Enable Camera Preview'}
  if(state.cameraStatus)state.cameraStatus.textContent='Camera preview off.';
 }
 function beginSession(){
  if(session)return;
  session={cameraVersion:0,stream:null,fullscreenOwned:false,fullscreenVersion:0,fullscreenPending:false};
  document.body.dataset.mockSession='active';document.body.dataset.mockFocus='true';
 }
 function syncControls(){
  if(!session)return;
  const active=document.body.dataset.mockFocus==='true';
  if(session.focusButton){session.focusButton.textContent=active?'Exit Focus':'Enter Focus';session.focusButton.setAttribute('aria-pressed',String(active))}
  if(session.fullButton){session.fullButton.textContent=document.fullscreenElement?'Exit Full Screen':'Full Screen';session.fullButton.disabled=session.fullscreenPending}
 }
 function exitFullscreen(){
  if(!session)return;session.fullscreenVersion++;const owned=session.fullscreenOwned;session.fullscreenOwned=false;if(owned&&document.fullscreenElement){try{Promise.resolve(document.exitFullscreen()).catch(()=>{})}catch{}}
 }
 function endSession(){
  if(!session)return;
  stopCamera();exitFullscreen();session=null;
  delete document.body.dataset.mockSession;delete document.body.dataset.mockFocus;
 }
 function toggleFocus(enabled){
  if(!session)return;document.body.dataset.mockFocus=String(enabled);
  if(!enabled){stopCamera();exitFullscreen()}
  syncControls();
 }
 function focusControls(){
  beginSession();
  const box=node('div',undefined,'exam-focus-controls');
  const focus=node('button',undefined,'exam-focus-toggle');focus.type='button';
  focus.addEventListener('click',()=>{
   if(!session)return;
   toggleFocus(document.body.dataset.mockFocus!=='true');
  });
  session.focusButton=focus;box.append(focus);
  if(document.fullscreenEnabled&&document.documentElement.requestFullscreen){
   const full=node('button','Full Screen','exam-fullscreen-toggle');full.type='button';
   full.addEventListener('click',async()=>{
    if(!session||session.fullscreenPending)return;const state=session,request=++state.fullscreenVersion;state.fullscreenPending=true;syncControls();
    try{
     if(document.fullscreenElement){await document.exitFullscreen();state.fullscreenOwned=false}
     else{state.fullscreenOwned=true;await document.documentElement.requestFullscreen();if(session!==state||request!==state.fullscreenVersion){if(document.fullscreenElement===document.documentElement)await document.exitFullscreen();return}}
    }catch{state.fullscreenOwned=false}
    finally{state.fullscreenPending=false;syncControls()}
   });session.fullButton=full;box.append(full);
  }
  syncControls();return box;
 }
 function guest(withCamera=false){
  // Preserve the same local preview while the question or section is re-rendered.
  if(withCamera&&session?.guestBox)return session.guestBox;
  const box=node('div',undefined,'exam-guest'),avatar=node('span',undefined,'exam-guest-avatar');
  avatar.setAttribute('aria-hidden','true');
  const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');
  svg.setAttribute('viewBox','0 0 24 24');svg.setAttribute('fill','none');svg.setAttribute('stroke','currentColor');svg.setAttribute('stroke-width','1.7');svg.setAttribute('stroke-linecap','round');svg.setAttribute('aria-hidden','true');
  for(const [tag,attrs] of [['circle',{cx:'12',cy:'8',r:'3.4'}],['path',{d:'M5.5 20v-1a6.5 6.5 0 0 1 13 0v1'}]]){
   const shape=document.createElementNS('http://www.w3.org/2000/svg',tag);for(const [k,v] of Object.entries(attrs))shape.setAttribute(k,v);svg.append(shape);
  }
  avatar.append(svg);const label=node('div');label.append(node('strong','Guest'),node('small','Practice session'));box.append(avatar,label);
  if(!withCamera||!session||!navigator.mediaDevices?.getUserMedia||!window.isSecureContext){
   if(session)box.append(node('small','Practice only. Optional camera preview is off or unavailable. Nothing is recorded or uploaded.','exam-camera-note exam-camera-static-note'));
   return box;
  }
  const state=session;state.guestBox=box;
  const video=node('video',undefined,'exam-camera-preview');video.autoplay=true;video.muted=true;video.playsInline=true;video.hidden=true;video.setAttribute('aria-label','Your local optional camera preview');state.video=video;
  const controls=node('div',undefined,'exam-camera-controls'),camera=node('button','Enable Camera Preview','exam-camera-toggle');camera.type='button';state.cameraButton=camera;
  const note=node('small','Practice only. Optional local preview; camera is off unless enabled. Nothing is recorded or uploaded.','exam-camera-note');
  const status=node('small',undefined,'exam-camera-status');status.setAttribute('role','status');state.cameraStatus=status;
  camera.addEventListener('click',async()=>{
   if(session!==state)return;
   if(state.stream){stopCamera();status.textContent='Camera preview off.';return}
   const request=++state.cameraVersion;camera.disabled=true;status.textContent='Waiting for camera permission.';
   let stream;
   try{
    stream=await navigator.mediaDevices.getUserMedia({video:true,audio:false});
    if(session!==state||request!==state.cameraVersion||!box.isConnected||document.hidden){stream.getTracks().forEach(track=>track.stop());return}
    state.stream=stream;video.srcObject=stream;video.hidden=false;camera.textContent='Disable Camera Preview';status.textContent='Camera preview on.';
   }catch{
    if(session===state&&request===state.cameraVersion){stopCamera();status.textContent='Camera unavailable or permission denied. You can continue the test.'}
   }finally{if(session===state&&request===state.cameraVersion)camera.disabled=false}
  });
  controls.append(camera,note,status);box.append(video,controls);
  return box;
 }
 document.addEventListener('keydown',event=>{
  if(event.key!=='Escape'||event.defaultPrevented||!session||document.body.dataset.mockFocus!=='true'||document.fullscreenElement||document.querySelector?.('dialog[open]'))return;
  event.preventDefault();toggleFocus(false);session.focusButton?.focus?.();
 });
 document.addEventListener('fullscreenchange',syncControls);
 document.addEventListener('visibilitychange',()=>{if(document.hidden)stopCamera()});
 window.addEventListener('pagehide',event=>{if(actionDialog?.dialog.open)dismissAction(actionDialog.owner);if(event?.persisted){stopCamera();exitFullscreen()}else endSession()});
 window.SarkariPeExamInstructions=Object.freeze({open,confirmAction,completedAction,dismissAction,masterRules,chapterRules,guest,beginSession,endSession,focusControls,stopCamera,seriesCard,seriesGrid,seriesTools,seriesSectionNav,examPageTemplate,manifestCard,linkCard,nursingMockTitle,sscMockTitle,rankNotice,paletteDisclosure,decorateSimulator,mockDifficultyLevel,mockDifficultyBadge,mockDifficultyForMasterResult,mockDifficultyForSSCResult,mockDifficultyMatches,mockDifficultyFilter,SSC_CGL_TIER1});
})();
