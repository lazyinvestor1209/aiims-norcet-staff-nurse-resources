/* Cross-exam discovery only. The exam engines, storage and scoring remain untouched. */
(function(root){
 'use strict';
 const AIIMS='https://aiimsnagpur.edu.in/upload/recruitment/Advertisement_Norcet_11_24072026.pdf#page=11';
 const SSC='https://ssc.gov.in/api/attachment/uploads/masterData/NoticeBoards/Notice_of_adv_cgl_2026.pdf#page=25';
 const nursingPatterns=Object.freeze([
  {id:'norcet-mains-practice',title:'NORCET Mains',stage:'Stage II',questions:160,minutes:180,correctMarks:1,penalty:1/3,source:AIIMS},
  {id:'norcet-prelims-practice',title:'NORCET Prelims',stage:'Stage I',questions:100,minutes:90,correctMarks:1,penalty:1/3,source:AIIMS}
 ]);
 const finite=value=>Number.isFinite(value)&&value>0?value:null;
 // Grouped profiles have no single penalty. Keep their validated window metadata
 // together and suppress the label if manifests in one series disagree.
 const groupedMarking=test=>Array.isArray(test.timedWindows)&&Array.isArray(test.subjectPenalties)?JSON.stringify([test.timedWindows,test.subjectPenalties]):null;
 function groupedLabel(marking){
  if(!marking)return null;
  const [windows,penalties]=JSON.parse(marking);let offset=0;const labels=[];
  for(const w of windows){
   if(typeof w.label!=='string'||!Array.isArray(w.subjects)||!w.subjects.length)return null;
   const values=penalties.slice(offset,offset+w.subjects.length);offset+=w.subjects.length;
   if(values.length!==w.subjects.length||values.some(v=>!Number.isFinite(v)||v<0)||!values.every(v=>v===values[0]))return null;
   labels.push(w.label+': '+(values[0]===0?'no penalty':'−'+formatPenalty(values[0])+' wrong'));
  }
  return offset===penalties.length&&labels.length?labels.join(' · '):null;
 }
 function nursingRows(row){
  const series=row.data?.masterSeries,records=Array.isArray(series?.records)&&row.loaded?series.records:null;
  return nursingPatterns.map(pattern=>{
   // Active, scoreable records only. Historical/held versions are never counted.
   const active=records?new Set(records.filter(r=>r.profile===pattern.id&&r.scoreable===pattern.questions&&typeof r.path==='string').map(r=>r.path)).size:null;
   return {...pattern,family:row.f.id,familyName:row.f.name,count:active,status:active===null?'unavailable':active?'available':'upcoming',href:active?'./norcet/mock-tests/':null};
  });
 }
 function publishedRows(row){
  const groups=new Map();
  // Future manifests may group tests by stable seriesId. The current SSC
  // manifest is deliberately absent, so nothing is promoted as published.
  for(const test of row.catalog?.mocks||[]){
   if(!test||typeof test.id!=='string'||typeof test.title!=='string')continue;
   const key=row.f.id==='railway'&&test.profileId==='rrb-level1-cen09-2025-cbt'?test.profileId:typeof test.seriesId==='string'&&test.seriesId?test.seriesId:test.id;
   if(!groups.has(key))groups.set(key,{id:key,family:row.f.id,familyName:row.f.name,title:row.f.id==='railway'?'RRB Group D (Level 1)':typeof test.seriesTitle==='string'?test.seriesTitle:test.title,stage:typeof test.stage==='string'?test.stage:'Full mock',items:new Set(),questions:finite(test.questions),minutes:finite(test.minutes),correctMarks:finite(test.correctMarks),penalty:typeof test.penalty==='number'&&test.penalty>=0?test.penalty:null,groupedMarking:groupedMarking(test),...(row.f.id==='railway'?{description:'Earlier CEN 09/2025 pattern · English, Hindi or bilingual practice'}:{}),href:null});
   const g=groups.get(key);g.items.add(test.id);
   // Only an explicitly provided local relative path can open a published series.
   // Never accept external, protocol-relative, javascript: or traversal URLs.
   const href=test.seriesHref;
   if(typeof href==='string'&&/^\.\/[a-z0-9][a-z0-9_./?=&%-]*$/i.test(href)&&!href.includes('..')&&!href.includes('%2e')&&!href.includes('%2E'))g.href=row.f.id==='railway'&&test.profileId==='rrb-level1-cen09-2025-cbt'?'./railway/mock-tests/':row.f.id==='ssc'&&test.profileId===key&&root.SarkariPeExams?.sscMockHref?root.SarkariPeExams.sscMockHref(key)||href:href;
   for(const field of ['questions','minutes','correctMarks'])if(g[field]!==finite(test[field]))g[field]=null;
   if(g.penalty!==test.penalty)g.penalty=null;
   if(g.groupedMarking!==groupedMarking(test))g.groupedMarking=null;
  }
  return [...groups.values()].map(({items,groupedMarking,...g})=>({...g,...(groupedLabel(groupedMarking)?{groupedMarking:groupedLabel(groupedMarking)}:{}),count:items.size,status:'available'}));
 }
 function plannedRows(row,tracks){
  const status=row.loaded?'upcoming':'unavailable',count=row.loaded?0:null;
  const common={family:row.f.id,familyName:row.f.name,count,status,href:null};
  if(row.f.id!=='ssc')return [{...common,id:row.f.id+'-planned',title:row.f.name+' mock series',stage:'Planned'}];
  const list=[];
  for(const [short,full] of tracks){
   if(short==='SSC CGL'){
    list.push({...common,id:'ssc-cgl-tier1',title:'SSC CGL',stage:'Tier I',description:full,questions:100,minutes:60,correctMarks:2,penalty:.5,source:SSC});
    list.push({...common,id:'ssc-cgl-tier2',title:'SSC CGL',stage:'Tier II',description:full});
   }else list.push({...common,id:short.toLowerCase().replace(/[^a-z0-9]+/g,'-'),title:short,stage:'Exam series',description:full});
  }
  return list.length?list:[{...common,id:'ssc-planned',title:'SSC mock series',stage:'Planned'}];
 }
 function model(rows,tracks=[]){
  const list=[];
  for(const row of rows){
   if(!row?.f)continue;
   if(row.f.adapter==='legacy-nursing')list.push(...nursingRows(row));
   else if(row.loaded&&Array.isArray(row.catalog?.mocks)&&row.catalog.mocks.length)list.push(...publishedRows(row));
   else list.push(...plannedRows(row,tracks));
  }
  const weight={available:0,upcoming:1,unavailable:2},priority={ssc:0,railway:1,nursing:2};return list.sort((a,b)=>weight[a.status]-weight[b.status]||(priority[a.family]??99)-(priority[b.family]??99));
 }
 function familyIcon(doc,id){
  if(!['nursing','ssc','railway'].includes(id))return null;
  const img=doc.createElement('img');img.className='ts-family-image';img.src='./exam-icon-'+id+'.svg'+(id==='ssc'?'?v=2-violet-book-check':'');img.alt='';img.width=44;img.height=44;img.decoding='async';return img;
 }
 // Chapter mock counts use only published Nursing mock documents, never MCQ banks or full papers.
 function chapterMockCount(row){
  const data=row?.data;if(row?.f?.id!=='nursing'||!row.loaded||!Array.isArray(data?.chapters)||!data.resources)return null;
  if(data.chapters.some(c=>!Array.isArray(c.records)))return null;
  const active=new Set();for(const chapter of data.chapters)for(const r of chapter.records){const m=data.resources[r.path];if(typeof r.path==='string'&&/^Chapters\/[^/]+\/Mock-Tests\//.test(r.path)&&r.category==='mock'&&Number.isSafeInteger(r.slots)&&r.slots>0&&m?.type==='Mock test'&&!m.draft)active.add(r.path)}
  return active.size;
 }
 const formatPenalty=value=>Math.abs(value-1/3)<1e-9?'⅓':String(value);
 function render(surface,rows){
  const tracks=root.SarkariPeSSC?.EXAM_TYPES||[],modeled=model(rows,tracks),entries=modeled.filter(item=>item.status==='available'&&item.href),doc=surface.ownerDocument;
  function n(tag,text='',cls=''){const el=doc.createElement(tag);if(text)el.textContent=text;if(cls)el.className=cls;return el;}
  function link(text,href,cls=''){const a=n('a',text,cls);a.href=href;return a;}
  const section=n('section','','ts-catalog'),hero=n('header','','ts-heading');
  hero.append(n('p','FREE MOCK TESTS · 2027 PREPARATION','kicker'),n('h1',rows.length===1&&rows[0].f.id==='ssc'?'SSC test series':rows.length===1&&rows[0].f.id==='railway'?'Railway test series':'Test series'),n('p','Prepare for your 2027 exams with free, published full mock tests based on the cited exam patterns. New releases are added after review.','muted'));
  section.append(hero);
  if(rows.length===1&&rows[0].f.id==='ssc'){
   const row=rows[0],nav=n('nav','','master-chapter-actions');nav.setAttribute('aria-label','Chapter-wise study');
   const practiceCount=row.loaded?root.SarkariPeSSCData?.catalogCounts?.(row.catalog)?.practice:null,a=link('',root.SarkariPeExams.progressHref('ssc','mcq'),'master-chapter-action chapter-action-link');
   a.append(n('strong','Practice Questions by Chapter'),n('small',Number.isSafeInteger(practiceCount)?practiceCount.toLocaleString('en-IN')+' reviewed practice questions':'Count temporarily unavailable'));nav.append(a);
   const pending=n('div','','master-chapter-action chapter-action-unavailable');pending.append(n('strong','Chapter-wise Mock Tests'),n('small',row.loaded?'Coming soon · no separately published chapter mocks':'Availability temporarily unavailable','muted'));nav.append(pending);section.append(nav);
  }
  const rank=root.SarkariPeExamInstructions?.rankNotice?.();if(rank)section.append(rank);
  const controls=n('div','','ts-controls'),searchLabel=n('label','Search test series','ts-search-label'),search=n('input','','ts-search');
  search.type='search';search.placeholder='Search exam, stage or subject';search.autocomplete='off';searchLabel.append(search);controls.append(searchLabel);
  const tabs=n('div','','ts-filters');tabs.setAttribute('role','group');tabs.setAttribute('aria-label','Filter by exam');
  function filterIcon(id){
   const paths={railway:['M5 16V6a3 3 0 0 1 3-3h8a3 3 0 0 1 3 3v10a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2z','M5 11h14','M12 3v8','m8 18-3 4m11-4 3 4','M8 15h.01m8 0h.01'],all:['M3 3h7v7H3z','M14 3h7v7h-7z','M3 14h7v7H3z','M14 14h7v7h-7z'],ssc:['M12 6c-3-2-6-2-9-1v14c3-1 6-1 9 1 3-2 6-2 9-1V5c-3-1-6-1-9 1z','M12 6v14','M15 10h3','M6 10h3','m15 14 1.5 1.5 2.5-3'],nursing:['M7 3v5a5 5 0 0 0 10 0V3','M5 3h4m6 0h4','M12 13v3a4 4 0 0 0 8 0v-1','M20 11a2 2 0 1 1 0 4a2 2 0 1 1 0-4']};
   const icon=doc.createElementNS('http://www.w3.org/2000/svg','svg');icon.setAttribute('viewBox','0 0 24 24');icon.setAttribute('width','16');icon.setAttribute('height','16');icon.setAttribute('fill','none');icon.setAttribute('stroke','currentColor');icon.setAttribute('stroke-width','1.8');icon.setAttribute('stroke-linecap','round');icon.setAttribute('stroke-linejoin','round');icon.setAttribute('aria-hidden','true');icon.setAttribute('focusable','false');
   for(const d of (paths[id]||paths.all)){const path=doc.createElementNS('http://www.w3.org/2000/svg','path');path.setAttribute('d',d);icon.append(path)}
   return icon;
  }
  const railwayTeaser=rows.some(x=>x.f.id==='ssc')&&rows.some(x=>x.f.id==='nursing')&&!rows.some(x=>x.f.id==='railway');
  const railwayPending=railwayTeaser||rows.some(x=>x.f.id==='railway'&&x.upcoming);
  let selected=(railwayPending||rows.some(x=>x.f.id==='railway'))&&(doc.defaultView?.location.hash==='#railway'||rows.length===1&&rows[0].f.id==='railway')?'railway':'all';const families=[...new Map(rows.map(x=>[x.f.id,x.f.name])).entries()];if(railwayTeaser)families.push(['railway','Railway']);const priority={ssc:0,railway:1,nursing:2};families.sort((a,b)=>(priority[a[0]]??99)-(priority[b[0]]??99));
  if(families.length>1){
   const group=n('div','','ts-filter-group'),caption=n('span','Filter by exam','ts-filter-label');caption.setAttribute('aria-hidden','true');group.append(caption,tabs);
   for(const [id,name] of [['all','All exams'],...families]){const b=n('button','','ts-filter');b.type='button';b.append(filterIcon(id),n('span',name));b.dataset.family=id;b.setAttribute('aria-pressed',String(id===selected));b.onclick=()=>{selected=id;for(const item of tabs.children)item.setAttribute('aria-pressed',String(item.dataset.family===selected));draw()};tabs.append(b)}
   controls.append(group)
  }
  section.append(controls);
  const result=n('p','','ts-result muted');result.setAttribute('role','status');const grid=n('div','','ts-grid');section.append(result,grid);
  const upcoming=n('section','','ts-secondary-section');upcoming.dataset.contentStatus='';section.append(upcoming);
  function drawUpcoming(term){
   upcoming.replaceChildren();const plans=[];
   if(rows.some(x=>x.f.id==='ssc')){const sscReady=rows.some(x=>x.f.id==='ssc'&&x.loaded),gdPublished=entries.some(x=>x.family==='ssc'&&/^gd-/.test(x.id));plans.push(['ssc',gdPublished?'SSC 2027 preparation':'SSC GD 2027 preparation',!sscReady?'Published SSC inventory is temporarily unavailable. Try again later.':gdPublished?'More SSC full mock tests in preparation.':'More SSC full mock tests in preparation, including GD. No GD tests have been published yet.']);}
   if(rows.some(x=>x.f.id==='nursing'))plans.push(['nursing',root.SarkariPeExams?.preparationLabel?.('nursing')||'Nursing','More NORCET and Staff Nurse preparation mocks in progress.']);
   if(!railwayPending&&rows.some(x=>x.f.id==='railway'))plans.push(['railway','Railway · RRB Group D (Level 1)','More free full mocks are in preparation. Available reviewed mock tests are listed above.']);
   if(railwayPending)plans.push(['railway','Railway · RRB Group D (Level 1)','RRB Group D 2027 preparation. Free mocks are in preparation; no tests have been published yet. Prior CEN 09/2025 preparation pattern: 100 questions, 90 minutes, +1 correct and −⅓ wrong; indicative split 25 science, 25 mathematics, 30 reasoning, 20 general awareness and current affairs. Check the latest official notice for changes.']);
   const visible=plans.filter(([id,title,description])=>(selected==='all'||selected===id)&&[title,description,'coming soon 2027 mock tests'].join(' ').toLowerCase().includes(term));upcoming.hidden=!visible.length;if(!visible.length)return;
   upcoming.append(n('h2','Upcoming mock tests'));const cards=n('div','','ts-secondary-grid');
   for(const [id,title,description] of visible){const box=n('article','','ts-secondary-card');box.dataset.upcomingFamily=id;const inventoryUnavailable=rows.some(x=>x.f.id===id&&!x.loaded);const tags=n('div','','ts-card-top');
    tags.append(n('span',inventoryUnavailable?'Inventory unavailable':'Coming soon','ts-state'));
    if(!inventoryUnavailable)tags.append(n('span','Free','exam-free'));
    box.append(tags,n('h3',title),n('p',description,'muted'));cards.append(box)}upcoming.append(cards);
  }
  const chapterMocks=n('section','','ts-secondary-section');chapterMocks.dataset.chapterMocks='';section.append(chapterMocks);
  function drawChapterMocks(term){
   chapterMocks.replaceChildren();const shown=rows.filter(row=>row?.f&&row.f.id!=='railway'&&(selected==='all'||row.f.id===selected)&&[row.f.name,'chapter-wise mock tests free 2027 practice'].join(' ').toLowerCase().includes(term));chapterMocks.hidden=!shown.length;if(!shown.length)return;
   chapterMocks.append(n('h2','Chapter-wise mock tests'));const cards=n('div','','ts-secondary-grid');
   for(const row of shown){const box=n('article','','ts-secondary-card'),count=chapterMockCount(row);box.dataset.chapterMockFamily=row.f.id;box.append(n('h3',row.f.name));
    if(count!==null&&count>0){box.append(n('p',count+' published chapter-wise mock '+(count===1?'test':'tests')+'. Focus on one chapter rather than a full exam.','muted'),link('Explore Nursing chapters ›','./nursing/','ts-open'));}
    else if(row.f.id==='ssc'&&row.loaded){box.append(n('p','Separate chapter-wise mock tests are not published yet. The chapter library has practice MCQs, not timed chapter mocks.','muted'));if(row.questions>0)box.append(link('Practise SSC chapters ›','./exams?exam=ssc&library=1','ts-open'));}
    else if(count===0||row.upcoming)box.append(n('p','No separate chapter-wise mock tests are published yet.','muted'));
    else box.append(n('p','Verified chapter-wise mock inventory is not available.','muted'));
    cards.append(box);
   }chapterMocks.append(cards);
  }
  function card(item){
   const a=n('article','','ts-card');a.dataset.seriesId=item.id;a.dataset.status=item.status;
   const top=n('div','','ts-card-top'),identity=n('div','','ts-family-identity'),illustration=familyIcon(doc,item.family),badge=n('span',item.familyName,'ts-family'),state=n('span',item.status==='available'?'Free':item.status==='upcoming'?'Coming soon':'Counts unavailable','ts-state');if(illustration)identity.append(illustration);identity.append(badge);top.append(identity);if(item.status==='upcoming')top.append(n('span','Free','exam-free'));top.append(state);
   const title=n('h2',item.title),stage=n('span',item.stage,'ts-stage');title.id='ts-series-title-'+item.id;a.append(top,title);if(item.stage&&!item.title.toLowerCase().includes(item.stage.toLowerCase()))a.append(stage);
   if(item.status==='available')a.append(n('p',(root.SarkariPeExams?.preparationLabel?.(item.family,item.id)||'Independent preparation'),'ts-description muted'));
    if(item.description&&item.description!==item.title)a.append(n('p',item.description,'ts-description muted'));
   const facts=n('div','','ts-facts'),metric=(value,label)=>{const box=n('div','','ts-fact');box.append(n('strong',value),n('span',label));return box};
   facts.append(metric(item.count===null?'—':String(item.count),item.count===1?'Published Test':'Published Tests'));
   if(finite(item.questions)!==null)facts.append(metric(String(item.questions),'Questions / Test'));
   if(finite(item.minutes)!==null)facts.append(metric(String(item.minutes)+' min','Time'));
   if(finite(item.questions)!==null&&finite(item.correctMarks)!==null)facts.append(metric(String(item.questions*item.correctMarks),'Max Marks'));
   a.append(facts);
   if(finite(item.correctMarks)!==null&&item.groupedMarking)a.append(n('p','+'+item.correctMarks+' correct · '+item.groupedMarking,'ts-marking muted'));else if(finite(item.correctMarks)!==null&&typeof item.penalty==='number')a.append(n('p','+'+item.correctMarks+' correct · '+(item.penalty===0?'No negative marking':'−'+formatPenalty(item.penalty)+' wrong'),'ts-marking muted'));
   const actions=n('div','','ts-actions');
   let open=null;if(item.status==='available'&&item.href){open=link('Open Series ›',item.href,'ts-open');open.setAttribute('aria-describedby',title.id);actions.append(open)}
   else if(item.status==='available')actions.append(n('span','Details will be available here.','muted'));
   else if(item.status==='upcoming')actions.append(n('span','Tests not published yet.','muted'));
   else actions.append(n('span','Try again later.','muted'));
   if(item.source){const source=link('Official pattern',item.source,'ts-source');source.target='_blank';source.rel='noopener noreferrer';actions.append(source)}
   a.append(actions);if(open)root.SarkariPeExamInstructions?.linkCard?.(a,open);return a;
  }
  function draw(){
   const term=search.value.trim().toLowerCase();
   const shown=entries.filter(x=>(selected==='all'||x.family===selected)&&[x.title,x.stage,x.familyName,x.description||'',root.SarkariPeExams?.preparationLabel?.(x.family,x.id)||'','free 2027 mock test practice'].join(' ').toLowerCase().includes(term));
   const scopedRows=rows.filter(x=>selected==='all'||x.f.id===selected);
   const unavailable=scopedRows.filter(x=>!x.loaded||modeled.some(item=>item.family===x.f.id&&item.status==='unavailable'));
   const partial=unavailable.length>0&&scopedRows.length>unavailable.length;
   const count=shown.length===1?'1 available series':shown.length+' available series';
   result.textContent=unavailable.length?(partial?count+' from loaded exams · Some exam inventory is temporarily unavailable':'Mock test inventory temporarily unavailable'):count;grid.replaceChildren();
   if(!shown.length){const hasPublished=entries.some(x=>selected==='all'||x.family===selected);grid.append(n('p',unavailable.length?(partial?'No matching series in loaded exams. Some exam inventory is temporarily unavailable.':'Mock test inventory is temporarily unavailable. Try again later.'):hasPublished?'No published series match this search.':'No full mock tests are published for this exam yet.','empty-state'));if(!unavailable.length&&!hasPublished&&rows.some(x=>x.f.id==='ssc'&&x.loaded&&x.questions>0)&&(selected==='ssc'||rows.length===1))grid.append(link('Practise SSC questions','./exams?exam=ssc&library=1','ts-open'));}
   else for(const item of shown)grid.append(card(item));
   drawUpcoming(term);drawChapterMocks(term);
  }
  search.addEventListener('input',draw);surface.replaceChildren(section);draw();return true;
 }
 const api=Object.freeze({model,render,familyIcon,chapterMockCount});
 if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.SarkariPeTestCatalog=api;
})(typeof window==='undefined'?globalThis:window);
