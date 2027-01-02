/* Shared exam-family shell. Reuses the Nursing progress calculation read-only. */
(function(){
 'use strict';
 const E=window.SarkariPeExams,selection=E.resolve(new URL(location.href),E.getPreference()),id=selection.id,view=selection.view,selected=E.family(id);
 if(id==='nursing')return;
 const list=id==='all'?E.families:[selected];
 const main=document.getElementById('exam-main'),nav=document.getElementById('exam-navigation'),routeTitle=document.getElementById('exam-route-title');
 const allExamGuide=id==='all'&&view==='home'?document.getElementById('all-exam-preparation-guide'):null;
 const nativeGuide=selection.native?document.getElementById(id==='railway'?'railway-native-guide':'ssc-native-guide'):null;
 const nativeGuideTitle=nativeGuide?.querySelector('h1')?.textContent||'';
 function attachNativeGuide(surface){
  if(!nativeGuide){main.replaceChildren(surface);return;}
  const old=nativeGuide.querySelector('h1,.ssc-native-guide-title');if(old)old.remove();
  nativeGuide.prepend(n('h2',nativeGuideTitle,'ssc-native-guide-title'));
  nativeGuide.querySelectorAll('[data-ssc-fallback]').forEach(node=>node.hidden=false);
  main.replaceChildren(surface,nativeGuide);
 }
 function compactNativeGuide(surface){
  if(!['ssc','railway'].includes(id)||!nativeGuide||!surface.isConnected||nativeGuide.parentElement!==main)return;
  nativeGuide.querySelector('.ssc-native-guide-title')?.remove();
  // Equivalent topic/mock navigation has now mounted. Leave the same useful
  // editorial text and official links available, without a second visible page.
  nativeGuide.querySelectorAll('[data-ssc-fallback]').forEach(node=>node.hidden=true);
  const details=n('details','','ssc-native-guide-disclosure');
  details.append(n('summary',selection.native?.chapter?'Revision guide and official references':'Study guide and official references'),nativeGuide);
  surface.append(details);
 }
 const labels={home:'Home',library:'Library',mocks:id==='all'?'Test series':'Mock series',progress:'My Progress',metrics:'Metrics',saved:'Saved',resume:'Resume'};
 const checks=['m3 17 2 2 4-4','m3 7 2 2 4-4','M13 6h8','M13 12h8','M13 18h8'];
 const glyphs={home:['M15 21v-8a1 1 0 0 0-1-1h-4a1 1 0 0 0-1 1v8','M3 10a2 2 0 0 1 .709-1.528l7-5.999a2 2 0 0 1 2.582 0l7 5.999A2 2 0 0 1 21 10v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z'],library:['M12 7v14','M3 18a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h5a4 4 0 0 1 4 4 4 4 0 0 1 4-4h5a1 1 0 0 1 1 1v13a1 1 0 0 1-1 1h-6a3 3 0 0 0-3 3 3 3 0 0 0-3-3z'],mocks:['M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2','M9 2h6a1 1 0 0 1 1 1v2a1 1 0 0 1-1 1H9a1 1 0 0 1-1-1V3a1 1 0 0 1 1-1z','M9 12h6','M9 16h6'],progress:checks,metrics:['M12 16v5','M16 14v7','M20 10v11','m22 3-8.646 8.646a.5.5 0 0 1-.708 0L9.354 8.354a.5.5 0 0 0-.707 0L2 15','M4 18v3','M8 14v7'],saved:['m19 21-7-4-7 4V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2v16z'],resume:['M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8','M3 3v5h5','M12 7v5l4 2']};
 const n=(tag,text='',classes='')=>{const el=document.createElement(tag);if(text)el.textContent=text;if(classes)el.className=classes;return el};
 const number=x=>Number.isSafeInteger(x)&&x>=0?x.toLocaleString('en-IN'):'Unavailable';
 const count=x=>Number.isSafeInteger(x)&&x>=0?x:null;
 const read=(key,fallback)=>{try{const v=JSON.parse(localStorage.getItem(key)||'null');return v??fallback}catch{return fallback}};
 const nursingPath=p=>typeof p==='string'&&p.startsWith('Chapters/')&&!/[?#%\\\u0000-\u001f]/.test(p)&&!p.split('/').some(x=>x==='..'||x==='.');
 function icon(kind){const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');svg.setAttribute('viewBox','0 0 24 24');svg.setAttribute('width','19');svg.setAttribute('height','19');svg.setAttribute('fill','none');svg.setAttribute('stroke','currentColor');svg.setAttribute('stroke-width','1.8');svg.setAttribute('stroke-linecap','round');svg.setAttribute('stroke-linejoin','round');svg.setAttribute('aria-hidden','true');if(kind==='more'){for(const cx of [12,19,5]){const circle=document.createElementNS(svg.namespaceURI,'circle');circle.setAttribute('cx',cx);circle.setAttribute('cy','12');circle.setAttribute('r','1');svg.append(circle)}return svg}for(const d of glyphs[kind]||glyphs.library){const path=document.createElementNS(svg.namespaceURI,'path');path.setAttribute('d',d);svg.append(path)}return svg}
 function link(text,url,cls=''){const a=n('a',text,cls);a.href=url;return a}
 function label(value){const span=n('span',value,'study-tag');span.dataset.kind='theory';return span}
 function heading(title,detail,{kicker=selected?selected.name.toUpperCase():'JUSTMOCKAI EXAMS',action=null}={}){const h=n('div','','section-heading personal-heading'),copy=n('div');copy.append(n('p',kicker,'kicker'),n('h1',title));if(detail)copy.append(n('p',detail));h.append(copy);if(action)h.append(action);return h}
 function card(title,detail,url=null,kind='library',{familyCard=true}={}){const article=n('article','',familyCard?'chapter-card exam-family-card':'chapter-card'),body=n(url?'a':'div','','chapter');if(url)body.href=url;const symbol=n('span','','chapter-icon');symbol.append(icon(kind));const copy=n('div');copy.append(n('strong',title),n('small',detail));body.append(symbol,copy);if(url)body.append(n('span','›','chapter-arrow'));article.append(body);return article}
 // Shared collapsible chapter deck; callers supply reviewed chapter links/counts only.
 function studyArea(title,chapters,{gridClass='',open=true}={}){
  const area=n('details','','chapter-group study-panel study-area-panel');area.open=open;
  const summary=n('summary');summary.append(n('span',title),n('span',chapters.length+' '+(chapters.length===1?'chapter':'chapters'),'group-count'));
  const grid=n('div','','chapter-grid exam-library-grid'+(gridClass?' '+gridClass:''));
  for(const c of chapters)grid.append(card(c.title,c.detail,c.url,c.kind||'library',{familyCard:false}));
  area.append(summary,grid);return area;
 }
 function stats(items){const box=n('div','','stats exam-overview-stats');for(const [title,value,sub] of items){const item=n('div','','stat');item.append(n('span',title),n('strong',value));if(sub)item.append(n('small',sub));box.append(item)}return box}
 function panel(title,body,{open=true,count,variant='exam-shared-panel',titleTag='h2'}={}){const box=n('details','','study-panel '+variant),head=n('summary');box.open=open;head.append(n(titleTag,title));if(count!==undefined)head.append(n('small',count,'panel-count'));const wrap=n('div','','study-panel-body');wrap.append(body);box.append(head,wrap);return box}
 function empty(message){return n('p',message,'empty-state')}
 function frame(){
  document.getElementById('exam-brand-context').textContent=selected?selected.name.toUpperCase():'EXAMS';
  document.getElementById('exam-brand-home').href=E.href(id);
  if(!selection.native)document.title=id==='all'&&view==='home'?'Free SSC, NORCET & Railway Mock Tests | JustMockAI':(view==='home'?(selected?selected.name+' preparation':'JustMockAI Exams'):labels[view]+' · '+(selected?selected.name:'All exams'))+' | JustMockAI';
  routeTitle.textContent=labels[view]||'Home';
  const wide=matchMedia('(min-width:701px)'),navLink=key=>{const a=link('',E.href(id,key));a.title=labels[key];if(view===key)a.setAttribute('aria-current','page');a.append(icon(key),n('span',labels[key]));return a};
  const drawNav=()=>{
   nav.replaceChildren();
   const pending=selected&&!selected.available;
   const keys=pending?['home','mocks']:id==='railway'?['home','mocks','progress','metrics']:id==='all'?['home','mocks','progress','metrics','saved','resume']:['home','library','mocks','progress','metrics'];
   if(!pending&&id!=='all'&&wide.matches)keys.push('saved','resume');
   for(const key of keys)nav.append(navLink(key));
   if(!pending&&id!=='all'&&!wide.matches){const menu=n('details','','nav-more'),summary=n('summary');summary.title='More';summary.append(icon('more'),n('span','More'));const links=n('div','','nav-more-links');links.append(navLink('saved'),navLink('resume'));menu.append(summary,links);nav.append(menu)}
   nav.dataset.navCount=String(nav.children.length);
  };drawNav();wide.addEventListener('change',drawNav);
  E.mountSwitcher(id);
  const host=document.getElementById('theme');if(window.SarkariPeThemes?.mount)window.SarkariPeThemes.mount(host);
  const rail=document.getElementById('exam-rail-toggle');
  const update=collapsed=>{document.body.classList.toggle('studio-rail-collapsed',collapsed);rail.setAttribute('aria-pressed',String(collapsed));rail.setAttribute('aria-label',collapsed?'Expand navigation':'Collapse navigation')};
  let collapsed=false;try{collapsed=localStorage.getItem('nursing-studio-rail')==='1'}catch{}update(collapsed);
  rail.onclick=()=>{collapsed=!collapsed;update(collapsed);try{localStorage.setItem('nursing-studio-rail',collapsed?'1':'0')}catch{}};
 }
 // Cross-family history consumes exact browser records, not current question
 // bodies, progress totals or SSC catalog inventory. Only Nursing Resume needs
 // public resource metadata for the existing editorial-hide/title rules.
 async function historyInventory(f){
  if(f.id==='railway'&&view==='resume'&&window.JustMockAIRailwaySource)try{return {f,catalog:await window.JustMockAIRailwaySource.manifest()}}catch{return {f}}
  if(f.adapter!=='legacy-nursing'||view==='saved')return {f};
  const recent=read('nursing-recent-v1',[]);
  let last=null;try{last=localStorage.getItem('nursing-last')}catch{}
  if(!(Array.isArray(recent)&&recent.some(entry=>nursingPath(entry?.path)))&&!nursingPath(last))return {f};
  // If the small projection is unavailable, preserve the previous exact
  // metadata request as a recovery path. Never synthesize an inventory.
  const data=await getHomeDisplayMetrics()||await getMetrics();
  return {f,historyDetailsUnavailable:!data};
 }
 async function inventory(f){
  if(f.adapter==='legacy-nursing'){
   const homeOnly=id==='all'&&view==='home',data=await(homeOnly?getHomeDisplayMetrics():getMetrics());if(!data)return {f,loaded:false,questions:null,chapters:null,mocks:null};
   const records=homeOnly?[]:completionRecords(data),routine=loadRoutine(),completion=homeOnly?null:completionSummary(records,loadCompletion(),routine),performance=performanceStudyStats(routine);
   return {f,loaded:true,data,records,completion,performance,routine,questions:count(data.missionGoal?.distinctParserKeys),chapters:count(data.chapters?.length),mocks:count((data.masterSeries?.records||[]).filter(r=>r.profile==='norcet-mains-practice'&&r.scoreable===160).length)};
  }
  // An absent manifest is deliberate. Never substitute another family's inventory.
  if(!f.manifest)return {f,loaded:true,upcoming:true,questions:0,chapters:0,mocks:0,catalog:{chapters:[],mocks:[]}};
  try{
   if(f.id==='railway'){const D=window.JustMockAIRailwayData,V=window.JustMockAIRailwaySource;if(!D||!V)throw Error('Railway source loader unavailable');const data=await V.manifest(),totals=D.catalogCounts(data);return {f,loaded:true,catalog:data,questions:totals.total,chapters:0,mocks:totals.mocks};}
   if(f.id==='ssc'){const D=window.SarkariPeSSCData,V=window.SarkariPeSSCSourceV2;if(!D||!V)throw Error('SSC source loader unavailable');const loader=V.browserLoader(),data=await loader.manifest(f.manifest);if(data.questionCount===0)throw Error('No reviewed SSC bank');const totals=D.catalogCounts(data);return {f,loaded:true,catalog:data,loader,questions:totals.total,chapters:totals.chapters,mocks:totals.mocks};}
   const response=await fetch(f.manifest,{cache:'no-cache'});if(!response.ok)throw Error('Catalog unavailable');
   const data=await response.json();if(data.schema!==1||data.exam!==f.id||!Array.isArray(data.chapters)||!Array.isArray(data.mocks)||count(data.questionCount)===null)throw Error('Invalid exam catalog');
   return {f,loaded:true,catalog:data,questions:data.questionCount,chapters:data.chapters.length,mocks:data.mocks.length};
  }catch{return {f,loaded:false,questions:null,chapters:null,mocks:null}}
 }
 function total(rows,field){const values=rows.map(r=>count(r[field]));return values.some(v=>v===null)?null:values.reduce((a,b)=>a+b,0)}
 function familyCards(rows){const grid=n('div','','chapter-grid exam-family-grid exam-chooser-grid');
  for(const row of E.displayOrder(rows,row=>row.f.id)){
   const {f}=row,article=card(f.name,f.subtitle,null,f.id==='nursing'?'library':'mocks'),body=n('div','','exam-family-body'),state=n('span',row.upcoming?'Coming soon':row.loaded?'Available':'Counts unavailable','study-tag exam-family-state');
   const illustration=window.SarkariPeTestCatalog?.familyIcon(document,f.id),symbol=article.querySelector('.chapter-icon');if(illustration&&symbol){symbol.classList.add('ts-chooser-illustration');symbol.replaceChildren(illustration);}
   state.dataset.examStatus=row.upcoming?'upcoming':row.loaded?'available':'unavailable';
   const facts=n('div','','exam-family-facts');facts.append(state);
   if(!row.upcoming&&row.loaded){const countLine=n('strong',number(row.questions)+' questions','exam-family-count');countLine.dataset.family=f.id;facts.append(countLine,n('span',(f.id==='railway'?'':number(row.chapters)+' chapters · ')+number(row.mocks)+(row.mocks===1?' full mock':' full mocks'),'muted exam-family-detail'))}
   else if(row.upcoming)facts.append(n('span','Study resources are being prepared.','muted exam-family-detail'));
   else facts.append(n('span','Resource totals are temporarily unavailable.','muted exam-family-detail'));
   const action=link(row.upcoming?'Explore '+f.name:'Open '+f.name,E.href(f.id),'panel-text-link personal-preview-link exam-family-action');action.append(n('span',' ›','exam-action-arrow'));
   body.append(facts,action);article.append(body);
   grid.append(article);
  }return grid
 }
 function nursingHistory(kind,row){
  const out=[],raw=read(kind==='saved'?'nursing-marks-v1':'nursing-recent-v1',[]),routes=window.SarkariPeStudyRoutes;
  if(!routes)return out;
  if(!Array.isArray(raw))return out;
  const seen=new Set();
  for(const entry of (kind==='saved'?[...raw].reverse():raw)){if(!entry||!nursingPath(entry.path)||kind==='saved'&&typeof entry.stem!=='string')continue;
   if(kind==='resume'&&isLearnerHiddenDoc(entry.path))continue;
   const key=kind==='saved'?entry.path+'\n'+entry.stem:entry.path;if(seen.has(key))continue;seen.add(key);
   // Use an exact reversible study alias. The reader resolves the native
   // route only from the published manifest; local history remains unchanged.
   const alias=routes.aliasFor(entry.path);if(alias===null)continue;
   const q={study:alias};if(kind==='saved')q.question=entry.stem;
   const practice=kind==='saved'?E.href('nursing','home',{...q,session:'saved',...(typeof entry.questionKey==='string'?{questionKey:entry.questionKey}:{})}):null;
   out.push({family:row.f.name,title:kind==='saved'?entry.stem:knownTitle(entry.path),detail:entry.path.split('/')[1].replace(/-/g,' '),href:E.href('nursing','home',q),practice});
  }
  if(kind==='resume'){try{const p=localStorage.getItem('nursing-last');const alias=routes.aliasFor(p);if(alias!==null&&nursingPath(p)&&!seen.has(p)&&!isLearnerHiddenDoc(p))out.unshift({family:row.f.name,title:knownTitle(p),detail:p.split('/')[1].replace(/-/g,' '),href:E.href('nursing','home',{study:alias})})}catch{}}
  return out
 }
 function historyEntries(rows,kind){
  const entries=[];for(const row of rows){
   if(row.f.adapter==='legacy-nursing')entries.push(...nursingHistory(kind,row));
   else if(row.f.id==='railway'&&kind==='resume'&&window.JustMockAIRailwayData&&window.JustMockAIRailwayRoutes)try{
    const R=window.JustMockAIRailwayRoutes,D=window.JustMockAIRailwayData,attempts=D.load(localStorage).sort((a,b)=>(b.completedAt||b.startedAt)-(a.completedAt||a.startedAt));
    for(const a of attempts){const known=Boolean(row.catalog?.mocks?.some(m=>m.id===a.mockId));entries.push({family:'Railway',title:a.mockTitle,detail:a.completedAt===null?'Saved mock attempt':'Completed mock result',href:known?R.paper(a.profileId,a.mockId,a.completedAt!==null):R.savedHref(a.mockId,a.completedAt!==null),railAttempt:a,railKnown:known})}
   }catch{}
   else if(row.f.id==='ssc'&&kind==='resume'&&window.SarkariPeSSCData)try{
    const attempts=window.SarkariPeSSCData.load(localStorage).filter(a=>a&&typeof a.id==='string'&&typeof a.mockId==='string'&&window.SarkariPeSSCData.profiles.some(p=>p.id===a.profileId)).sort((a,b)=>(b.completedAt||b.startedAt||0)-(a.completedAt||a.startedAt||0));
    for(const a of attempts)entries.push({family:'SSC',title:a.mockTitle||a.title||a.mockId,detail:a.completedAt===null?'Saved mock attempt':'Completed mock result',href:E.sscAttemptHref(a),sscAttempt:a})
   }catch{}
  }
  return entries
 }
 function historyCard(item,kind,preview=false){
  if(kind==='saved'){
   const row=n('article','','mark-row exam-saved-card'),copy=n('div','','saved-question-copy'),meta=n('div','','saved-card-meta');
   meta.append(n('span',item.family+' · '+item.detail,'saved-chapter'));
   const stem=link(item.title,item.href,'saved-stem');copy.append(meta,stem);
   if(item.practice)copy.append(link('Practise saved question ›',item.practice,'saved-practice-link'));
   row.append(copy);return row
  }
  const wrapper=n('article','','recent-entry'),a=link('',item.href,'recent-card');
  if(item.sscAttempt)E.bindSSCAttemptLink(a,item.sscAttempt);
  if(item.railAttempt)window.JustMockAIRailwayRoutes.adapter(E).bindAttempt(a,item.railAttempt,item.railKnown===true);
  a.append(n('small',item.family+' · '+item.detail,'recent-chapter'),n('strong',item.title,'recent-title'),n('span','Resume study →','recent-continue'));wrapper.append(a);return wrapper
 }
 function historyList(rows,kind,limit=3){
  const entries=historyEntries(rows,kind),box=n('div','','exam-history-preview'),grid=n('div','','recent-grid exam-history-grid');
  if(entries.length)for(const item of entries.slice(0,limit))grid.append(historyCard(item,kind,true));
  else grid.append(empty(kind==='saved'?'No saved questions yet.':'No recent study resources yet.'));
  box.append(grid);
  if(entries.length)box.append(link(kind==='saved'?'Open saved questions ›':'Open resume study ›',E.href(id,kind),'studio-action personal-preview-link'));
  return box
 }
 function historyWorkspace(rows,kind){
  const host=n('div','','exam-history-workspace'),grid=n('div','','recent-grid exam-history-grid'),controls=n('div','','saved-tools exam-history-tools');
  const field=n('label',kind==='saved'?'Find a saved question':'Find recent study'),search=n('input');search.type='search';search.placeholder=kind==='saved'?'Search saved questions':'Search recent study';search.autocomplete='off';field.append(search);
  const status=n('p','','muted');status.setAttribute('role','status');const pager=n('div','','history-pager exam-history-pager');
  const prev=n('button','Previous','quiet-action'),next=n('button','Next','quiet-action'),pageLabel=n('span','','muted');for(const b of [prev,next])b.type='button';
  pager.append(prev,pageLabel,next);controls.append(field,status);host.append(controls,grid,pager);
  let page=0;const pageSize=10;
  function draw(){
   const entries=historyEntries(rows,kind),query=search.value.trim().toLowerCase(),filtered=entries.filter(x=>[x.family,x.detail,x.title].join(' ').toLowerCase().includes(query));
   const pageCount=Math.max(1,Math.ceil(filtered.length/pageSize));page=Math.max(0,Math.min(page,pageCount-1));
   field.hidden=!entries.length;status.textContent=filtered.length+' of '+entries.length+(kind==='saved'?' saved questions':' recent resources');
   grid.replaceChildren();if(!filtered.length)grid.append(empty(entries.length?'No records match your search.':kind==='saved'?'No saved questions yet.':'No recent study resources yet.'));
   else for(const item of filtered.slice(page*pageSize,(page+1)*pageSize))grid.append(historyCard(item,kind));
   pager.hidden=pageCount<=1;prev.disabled=page===0;next.disabled=page>=pageCount-1;pageLabel.textContent='Page '+(page+1)+' of '+pageCount;
  }
  search.oninput=()=>{page=0;draw()};prev.onclick=()=>{page--;draw();if(prev.disabled)next.focus()};next.onclick=()=>{page++;draw();if(next.disabled)prev.focus()};
  const nursing=rows.find(row=>row.f.adapter==='legacy-nursing');
  if(nursing?.historyDetailsUnavailable){const notice=n('p','Study resource details could not be checked. Your saved history is unchanged.','muted');notice.setAttribute('role','status');host.append(notice)}
  if(nursing)host.append(link(kind==='saved'?'Manage Nursing saved questions ›':'Open Nursing resume study ›',E.href(nursing.f.id,kind),'panel-text-link'));
  draw();return host
 }
 function progress(rows){
  const grid=n('div','','chapter-grid exam-family-grid exam-progress-grid');
  for(const row of E.displayOrder(rows,row=>row.f.id)){
   const article=card(row.f.name,row.f.subtitle,null,'progress'),body=n('div','','exam-progress-card-body');
   if(row.f.adapter==='legacy-nursing'&&row.loaded){
    const summary=progressLearningSummary(row.records,loadCompletion(),loadRoutine()),percent=completionPercent(summary.checked,summary.scoreable);
    const item=n('div','','exam-progress-count');item.append(n('span','Answerable chapter questions checked'),n('strong',number(summary.checked)+' / '+number(summary.scoreable)));
    const meter=n('progress','','completion-meter');meter.max=100;meter.value=percent;meter.setAttribute('aria-label',row.f.name+' answerable chapter questions checked');
    body.append(item,meter,n('small',percent+'% checked','muted'));
    if(summary.mockTotal)body.append(n('small',number(summary.mockComplete)+' / '+number(summary.mockTotal)+' chapter mock banks complete','muted'));
    body.append(link('Open Nursing progress ›',E.href(row.f.id,'progress'),'studio-action'));
   }else if(row.f.id==='railway'&&row.loaded&&window.JustMockAIRailwayData){const D=window.JustMockAIRailwayData,attempts=D.load(localStorage),completed=new Set(attempts.filter(a=>a.completedAt!==null&&row.catalog.mocks.some(m=>m.id===a.mockId)).map(a=>a.mockId));const bar=n('progress','','completion-meter');bar.max=Math.max(1,row.mocks);bar.value=completed.size;bar.setAttribute('aria-label','Railway mocks completed');body.append(bar,n('strong',number(completed.size)+' / '+number(row.mocks)+(row.mocks===1?' full mock completed':' full mocks completed')),link('Open Railway mock series ›',E.href('railway','mocks'),'studio-action'));
   }else if(row.upcoming){body.append(label('Coming soon'),empty('No published study resources yet.'))}
   else body.append(empty(row.loaded?'Progress will appear when study records are available.':'Progress unavailable. Your saved activity is unchanged.'));
   article.append(body);grid.append(article)
  }
  return grid
 }
 function manifestList(row,kind){if(!row.loaded)return empty('This exam catalog is unavailable. Try again later.');const values=row.catalog?.[kind]||[];if(!values.length)return empty(kind==='chapters'?'No published topics yet. '+row.f.name+' study resources are coming soon.':'No published mock tests yet.');const grid=n('div','','chapter-grid exam-family-grid');for(const entry of values){if(!entry||typeof entry.id!=='string'||typeof entry.title!=='string')continue;grid.append(card(entry.title,entry.description||'Study resource'))}return grid}
 function resultPeriods(performance){
  const grid=n('div','','performance-periods');for(const [key,name] of [['daily','Today'],['weekly','This week'],['monthly','This month']]){
   const row=performance[key],item=n('div','','performance-period');item.dataset.period=key;
   item.append(n('span',name,'period-title'),n('strong',number(row.solved)),n('small','MCQs solved','period-solved-label'));
   const badges=n('span','','period-badges'),gradeNote=row.unknown?'Not recorded':'No results';
   const values=[['accuracy','Accuracy',outcomePercent(row.correct,row.graded),row.graded?number(row.graded)+' checked':gradeNote],
    ['correct','Correct',row.graded?number(row.correct)+' / '+number(row.graded):row.unknown?'—':'0',row.graded?outcomePercent(row.correct,row.graded):gradeNote],
    ['wrong','Incorrect',row.graded?number(row.incorrect):row.unknown?'—':'0',row.graded?outcomePercent(row.incorrect,row.graded):gradeNote],
    ['skips','Unanswered',number(row.unanswered),row.solved+row.unanswered?outcomePercent(row.unanswered,row.solved+row.unanswered)+' skipped':'No tests yet']];
   for(const [kind,title,value,sub] of values){const badge=n('span','','period-badge period-'+kind);badge.append(n('span',title,'period-badge-label'),n('b',value,'period-badge-value'),n('small',sub,'period-badge-sub'));badges.append(badge)}
   item.append(badges);grid.append(item)
  }return grid
 }
 function nursingActivityRow(rows){return rows.find(r=>r.f.adapter==='legacy-nursing')}
 function studyPerformance(rows){
  const row=nursingActivityRow(rows),box=n('div','','exam-performance-body'),ssc=rows.find(r=>r.f.id==='ssc'&&r.loaded&&!r.upcoming&&r.questions>0);
  const rail=rows.find(r=>r.f.id==='railway'&&r.loaded);if(rail&&window.JustMockAIRailwayData)box.append(n('p','Railway mock activity on this device.','muted exam-scope-note'),resultPeriods(window.JustMockAIRailwayData.activitySummary(localStorage,rail.catalog)));
  if(!row&&!ssc&&!rail){box.append(empty('Your results will appear here after study resources are published.'));return box}
  if(row)box.append(n('p','Nursing study activity on this device.','muted exam-scope-note'),resultPeriods(performanceStudyStats(loadRoutine())));if(ssc&&window.SarkariPeSSCData){const D=window.SarkariPeSSCData;box.append(n('p','SSC practice and mock activity on this device.','muted exam-scope-note'),resultPeriods((D.activitySummary||D.practiceSummary)(localStorage,ssc.catalog)))}return box
 }
 const allPrefix='justmockai-exam:all:study-day-v1:';
 // Show the union of family activity. Only the independent All exams check-in is writable.
 function allActivityStore(rows){
  const S=window.NursingStreak,hasNursing=rows.some(r=>r.f.adapter==='legacy-nursing'),hasSSC=rows.some(r=>r.f.id==='ssc'),sscPrefix=window.SarkariPeSSC?.STREAK_PREFIX,hasRail=rows.some(r=>r.f.id==='railway'),railPrefix=window.JustMockAIRailwayData?.dayKey;
  let storage=null;try{storage=window.localStorage}catch{}
  const prefixes=[hasNursing&&S.DAY_PREFIX,hasSSC&&sscPrefix,hasRail&&railPrefix].filter(Boolean);
  const own=S.streakStore(storage,allPrefix);
  let keys=[];
  function refresh(){
   const set=new Set();
   try{for(let i=0;i<storage.length;i++){
    const key=storage.key(i);
    if(hasNursing&&key.startsWith(S.ANSWER_PREFIX))set.add(key);
    for(const prefix of prefixes)if(key.startsWith(prefix)&&storage.getItem(key)==='1'){
     const day=key.slice(prefix.length).replace(/^manual:/,'');
     if(S.dayOrdinal(day)!==null)set.add(S.DAY_PREFIX+day);
    }
    if(key.startsWith(allPrefix+'manual:'))set.add(S.DAY_PREFIX+key.slice(allPrefix.length));
   }}catch{}
   keys=[...set];
  }
  refresh();
  return Object.freeze({refresh,get length(){return keys.length},key(i){return keys[i]??null},
   getItem(key){
    if(key.startsWith(S.ANSWER_PREFIX))return hasNursing?storage?.getItem(key):null;
    if(key.startsWith(S.DAY_PREFIX+'manual:'))return own.getItem(key);
    return keys.includes(key)?'1':null;
   },
   setItem(key,value){own.setItem(key,value);refresh()},
   removeItem(key){own.removeItem(key);refresh()}
  });
 }
 function additionalStudyDayKey(key){const prefix=window.SarkariPeSSC?.STREAK_PREFIX;return typeof key==='string'&&Boolean(key.startsWith(allPrefix)||prefix&&key.startsWith(prefix)||window.JustMockAIRailwayData?.dayKey&&key.startsWith(window.JustMockAIRailwayData.dayKey))}
 function allStudyDates(rows,routine,today){
  const S=window.NursingStreak;if(!S)return [];
  const store=allActivityStore(rows),merged=S.mergeRecordedAnswers(routine,store),upper=S.dayOrdinal(today);
  const dates=new Set(S.readRecordedDays(store));
  for(const day of Object.keys(merged.days||{}))if(S.answerCount(merged,day,true)>0)dates.add(day);
  return [...dates].filter(day=>S.dayOrdinal(day)!==null&&S.dayOrdinal(day)<=upper).sort();
 }
 function allHistoryStats(rows){
  const routine=loadRoutine(),data=calendarStudyStats(routine,currentStudyMarks());if(!window.NursingStreak)return data;const days=allStudyDates(rows,routine,data.today);
  const blank=()=>({answered:0,extra:0,total:0,activeDays:0,correct:0,incorrect:0,unanswered:0,unknown:0,graded:0,accuracy:null});
  // Keep all Nursing answer/outcome/marked-done totals. Only the active-day
  // metric uses the same union as the streak; manual SSC days add zero answers.
  for(const month of Object.values(data.months))month.activeDays=0;
  data.daily.activeDays=0;data.weekly.activeDays=0;data.monthly.activeDays=0;
  for(const day of days){const month=day.slice(0,7);(data.months[month]||=(blank())).activeDays++;
   if(day===data.today)data.daily.activeDays++;if(day>=data.monday)data.weekly.activeDays++;if(month===data.today.slice(0,7))data.monthly.activeDays++}
  return data
 }
 function renderAllStreak(rows,{annual=false}={}){
  const S=window.NursingStreak;if(!S)return null;
  const rail=rows.length===1&&rows[0].f.id==='railway',D=window.JustMockAIRailwayData;
  let storage=null;try{storage=window.localStorage}catch{}
  const store=rail?S.streakStore(storage,D.dayKey):allActivityStore(rows);
  const getRoutine=rail?()=>{
   const days={};
   for(const [day,ids] of Object.entries(D.activitySummary(storage,rows[0].catalog).days))days[day]={railway:ids};
   return {days};
  }:loadRoutine;
  const section=S.renderStudyStreak({getRoutine,store,readOnly:annual,annual});if(!section)return null;
  const original=section.refreshStudyStreak,refresh=()=>{if(section.isConnected)section.refreshStudyStreak()};
  section.refreshStudyStreak=()=>{store.refresh?.();original()};
  liveProgressRefresh(refresh,section);
  window.addEventListener('focus',refresh);
  window.addEventListener('storage',event=>{const key=event.key;if(key===null||key===routineKey||additionalStudyDayKey(key)||typeof key==='string'&&(key.startsWith(S.DAY_PREFIX)||key.startsWith(S.ANSWER_PREFIX)))refresh()});
  document.addEventListener('visibilitychange',()=>{if(!document.hidden)refresh()});
  return section
 }
 function studyActivity(rows){
  const active=nursingActivityRow(rows),box=n('div','','exam-personal-activity');
  if(!active){const rail=rows.find(r=>r.f.id==='railway'&&r.loaded),D=window.JustMockAIRailwayData;if(rail&&D){
   const today=D.activitySummary(localStorage,rail.catalog).daily.solved,goal=DAILY_MCQ_GOAL;
   const daily=n('div','','daily-progress'),label=n('div','','daily-progress-label'),meter=n('progress');
   label.append(n('strong',number(today)+' / '+goal+' MCQs'),n('span',today>=goal?'Goal reached':number(goal-today)+' remaining'));
   meter.max=goal;meter.value=Math.min(today,goal);meter.setAttribute('aria-label','Railway daily study goal');
   daily.dataset.goalHome='Railway';daily.dataset.goalCount=String(today);
   daily.append(n('h2','Daily question goal'),label,meter,link('View study metrics',E.href('railway','metrics'),'panel-text-link'));
   box.append(daily);
   const streak=renderAllStreak(rows);if(streak)box.append(streak)
  }else box.append(empty('Study resources are coming soon. Your daily study activity will appear here.'));return box}
  const routine=loadRoutine(),marks=loadCompletion(),daily=dailyStudyStats(routine,marks),performance=performanceStudyStats(routine),today=performance.daily.solved,goal=DAILY_MCQ_GOAL;
  const allTime=Object.keys(routine.days||{}).filter(d=>/^\d{4}-\d{2}-\d{2}$/.test(d)&&d<=localDay()&&localDay(new Date(d+'T12:00:00'))===d).reduce((sum,d)=>sum+datedOutcomeStats(routine,d).solved,0);
  const dailyBox=n('div','','daily-progress'),total=n('div','','exam-daily-total');
  total.append(n('span','Questions solved today'),n('strong',number(today)));dailyBox.append(total);
  const meter=n('progress');meter.max=goal;meter.value=Math.min(daily.total,goal);meter.setAttribute('aria-label','Daily 50-question study goal');
  const progressLabel=n('div','','daily-progress-label');progressLabel.append(n('strong','Daily goal · '+goal+' MCQs'),n('span',daily.total>=goal?'Goal reached':number(goal-daily.total)+' remaining'));dailyBox.append(progressLabel,meter);
  if(daily.extra)dailyBox.append(n('small','+'+number(daily.extra)+' marked done (not answers)','muted'));
  dailyBox.append(n('p',number(allTime)+' answers recorded across all study days','muted'),n('small','Answer totals are from Nursing; the streak includes SSC, Railway and Nursing study days.','muted'));box.append(dailyBox);
  const ssc=rows.find(r=>r.f.id==='ssc'&&r.loaded&&!r.upcoming&&r.questions>0);if(ssc&&window.SarkariPeSSCData){const D=window.SarkariPeSSCData,stats=(D.activitySummary||D.practiceSummary)(localStorage,ssc.catalog),hasMocks=ssc.catalog.mocks.length>0;box.append(n('p',number(stats.daily.solved)+' SSC questions '+(hasMocks?'studied':'practised')+' today · '+number(stats.unique)+' distinct SSC questions '+(hasMocks?'studied':'practised'),'muted exam-scope-note'))}
  const streak=renderAllStreak(rows);if(streak)box.append(streak)
  return box
 }
 function metricsActivity(surface,rows){
  const active=nursingActivityRow(rows);
  if(!active){surface.append(panel('Personal study activity',studyPerformance(rows)));const streak=renderAllStreak(rows,{annual:true});if(streak)surface.append(streak);return}
  // Exact Nursing read-only history/streak components; no second ledger or fabricated totals.
  window.$=window.$||((key)=>document.getElementById(key));window.node=window.node||((tag,text,cls)=>n(tag,text,cls));
  const history=n('section','','history-panel');history.id='metrics-personal';history.setAttribute('aria-label','Personal study activity');
  const panelNode=panel('Personal study activity',history);panelNode.id='history-panel-toggle';
  const note=n('p','Study days include SSC, Railway and Nursing. Answer totals currently come from Nursing.','exam-scope-note muted');
  surface.append(note,panelNode);
  const streak=renderAllStreak(rows,{annual:true});if(streak){streak.classList.add('metrics-streak');panelNode.before(streak)}
  mountStudyHistory({getStats:()=>allHistoryStats(rows),additionalStorageKey:additionalStudyDayKey,studyDayNote:'Active days count distinct SSC, Railway and Nursing study dates. Manual check-ins do not add answered questions.'});
  const ssc=rows.find(r=>r.f.id==='ssc'&&r.loaded&&!r.upcoming&&r.questions>0);if(ssc)surface.append(panel('SSC study performance',studyPerformance([ssc])))
 }
 function homeHeading(){
  const hero=n('div','','hero exam-family-hero'),copy=n('div','','hero-copy');
  copy.append(n('p',id==='all'?'JUSTMOCKAI EXAMS':selected.name.toUpperCase(),'eyebrow'),n('h1',id==='all'?'Choose your exam':selected.name+' preparation'),n('p',id==='all'?'Explore practice questions, mock tests and your saved progress.':selected.subtitle+(selected.id==='railway'?' · Free 2027 preparation using the prior CEN 09/2025 pattern.':' · Study resources coming soon.')));
  hero.append(copy);
  if(id==='railway'&&selected.available){
   hero.classList.add('rail-home');
   copy.replaceChildren(n('p','RAILWAY · RRB GROUP D','eyebrow'),n('p','Welcome to your study space!','welcome-greeting'),n('time',new Date().toLocaleDateString('en-IN',{weekday:'long',day:'numeric',month:'long'}),'welcome-date'),n('h1','Railway preparation'));
   const side=n('div','','studio-hero-side'),mock=link('',E.href(id,'mocks'),'hero-mock-series'),label=n('span');
   label.append(n('strong','RRB Group D mock series'),n('small','Free 2027 practice · CEN 09/2025 pattern'));
   mock.append(label,n('span','→'));
   side.append(mock,link('My Progress',E.href(id,'progress'),'hero-library'),link('Resume study',E.href(id,'resume'),'studio-resume'));
   hero.append(side);
  }
  if(id==='all'){
   hero.classList.add('exam-chooser-hero');
   const entry=n('div','','ts-home-entry');
   entry.append(link('Browse test series ›',E.href('all','mocks'),'chooser-browse'));
   hero.append(entry);
  }
  return hero
 }
 function railwayMockSeries(surface,row,R,D){
  const shared=window.SarkariPeExamInstructions,tests=row.catalog.mocks,p=D.profile;
  const host=n('section','','ssc-mock-series mock-series-premium railway-mock-series');host.dataset.railwaySeries=p.id;
  const top=heading('RRB Group D · Level 1',p.questions+' questions · '+p.minutes+' min · +1 correct / −⅓ incorrect',{kicker:'Railway · 2027 preparation · Free mock tests',action:link('← All exam test series',E.href('all','mocks'),'panel-text-link ssc-mock-back')});
  top.classList.add('exam-page-heading','ssc-mock-series-heading','series-premium-hero');
  const context=n('div','','practice-series-context compact-series-context'),notice=link('Official notice ↗','https://www.rrbcdg.gov.in/uploads/2025/09-LVL1/092025-CEN.pdf#page=28','series-calendar-link');
  notice.target='_blank';notice.rel='noopener noreferrer';context.append(notice);
  const rank=shared.rankNotice();rank.querySelector('.exam-rank-copy')?.remove();context.append(rank);top.append(context);host.append(top);
  const saved=D.load(localStorage),readable=D.historyStatus(localStorage);
  shared.examPageTemplate({host,groups:{available:tests.map(record=>({record}))},gridClass:'ssc-mock-series-grid',render(mock){
   const href=R.paper(mock.profileId,mock.id);if(!href)return null;
   const serial=mock.id.match(/-mock-([0-9]{2})$/)?.[1];
   return shared.manifestCard({family:'railway',mock,href,
    title:serial?'RRB Group D · 2027 Full Mock '+serial:mock.title,
    state:saved.some(a=>a.mockId===mock.id&&a.completedAt!==null)?'Completed':'Available'});
  }});
  const study=n('nav','','master-chapter-actions');study.setAttribute('aria-label','Your Railway study tools');
  const progress=link('',E.href('railway','progress'),'master-chapter-action series-tool-practice'),resume=link('',E.href('railway','resume'),'master-chapter-action');
  const complete=new Set(saved.filter(a=>a.completedAt!==null&&tests.some(m=>m.id===a.mockId)).map(a=>a.mockId)).size;
  progress.append(n('strong','My Progress'),n('small',readable.parseError?'History unavailable':complete+' of '+tests.length+(tests.length===1?' full mock completed':' full mocks completed')));resume.append(n('strong','Resume study'),n('small','Your saved attempts'));study.append(progress,resume);
  const rules=n('details','','series-rules compact-series-rules');rules.append(n('summary','Exam rules & your progress'),n('p','Practice follows the earlier CEN 09/2025 CBT pattern, not a confirmed 2027 exam notice. 100 questions in 90 minutes; +1 correct, −⅓ incorrect, zero for unanswered. One overall timer. The published subject distribution is indicative. English and Hindi practice; check the official notice for accommodations and the latest rules.','muted'),stats([['Published full mocks',number(tests.length)],[readable.unreadable>0?'Readable attempts':'Tests attempted',readable.parseError?'Unavailable':number(saved.length)],['Completed mocks',readable.parseError?'Unavailable':number(complete)]]));
  host.append(shared.seriesTools(rules,study),panel('Mock test history',historyList([row],'resume',10)));
  surface.replaceChildren(host);
 }
 async function render(){
  const home=view==='home',surface=n('section');
  surface.id=home?'home':view==='progress'?'progress-page':view==='metrics'?'metrics':view==='saved'?'saved-page':view==='resume'?'resume-page':view==='library'&&id==='railway'?'library':'';
  if(view==='saved'||view==='resume')surface.classList.add('personal-page');
  attachNativeGuide(surface);surface.append(home?homeHeading():heading(labels[view],'Your '+(selected?selected.name:'cross-exam')+' study activity.'));
  if(id==='railway'&&!selected.available&&view!=='mocks'){
   const content=n('div');content.append(n('p','Coming soon · We are preparing free RRB Group D (Level 1) mock tests for 2027 study. No Railway test has been published yet.','muted'),n('p','Our first preparation paper uses the previously verified CEN 09/2025 pattern. The latest 2027 exam rules are not confirmed here.','muted'),link('View Railway mock series ›',E.href(id,'mocks'),'studio-action'));surface.append(panel('Railway Group D (Level 1)',content));return;
  }
  if(view==='mocks'&&id==='railway'&&window.JustMockAIRailwayRoutes&&window.JustMockAIRailwayData){
   const R=window.JustMockAIRailwayRoutes,D=window.JustMockAIRailwayData,url=new URL(location.href),native=R.native(url.pathname);
   const known=new Set;const pin=document.querySelector('meta[name="railway-native-paper"]')?.content;
   if(pin&&pin===native?.paperId&&R.validId(pin))known.add(pin);
   const route=R.resolve(url,history.state,D.load(localStorage),known);
   if(route?.attemptId||route?.resultUnavailable){
    const host=n('div','','railway-mock-reader');surface.append(host);
    window.SarkariPeSSCReader.mountMock(host,null,route.mockId,localStorage,{...route,family:'railway',seriesHref:E.href('railway','mocks'),routes:R.adapter(E)});return
   }
  }
  // An exact saved SSC attempt is opened from its existing local snapshot. No catalog fetch can block resume.
  if(view==='mocks'&&id==='ssc'&&window.SarkariPeSSC){const params=E.routeParams(new URL(location.href));if(params.has('attempt')||params.has('result')||params.has('saved-paper')||E.sscAttemptSelection?.()){let backing=null;try{backing=window.localStorage}catch{}const row={f:selected,loaded:false,questions:null,chapters:null,mocks:null},route=window.SarkariPeSSC.mockRoute?.(row,params,backing);if(route&&!route.invalid&&(route.attemptId||route.resultUnavailable)&&window.SarkariPeSSC.render(surface,row,view,{E,n,link,card,heading,panel,studyArea,stats,empty,manifestList,number,labels,resultPeriods,mockRoute:route}))return;}}
  const loading=n('p','Loading study resources…','muted series-loading');loading.setAttribute('role','status');surface.append(loading);
  const crossHistory=id==='all'&&(view==='saved'||view==='resume');
  const rows=await Promise.all(list.map(crossHistory?historyInventory:inventory));if(!surface.isConnected)return;loading.remove();
  if(view==='mocks'&&id==='railway'&&window.JustMockAIRailwayRoutes&&window.JustMockAIRailwayData){
   const R=window.JustMockAIRailwayRoutes,D=window.JustMockAIRailwayData,manifest=rows[0]?.catalog,known=new Set(manifest?.mocks?.map(m=>m.id)||[]),url=new URL(location.href),native=R.native(url.pathname),route=R.resolve(url,history.state,D.load(localStorage),known);
   if(native&&route?.mockId&&!route.invalid&&known.has(route.mockId)){
    const host=n('div','','railway-mock-reader');surface.append(host);
    try{const data=await window.JustMockAIRailwaySource.catalog(manifest);if(!host.isConnected)return;window.SarkariPeSSCReader.mountMock(host,data,route.mockId,localStorage,{...route,family:'railway',seriesHref:E.href('railway','mocks'),routes:R.adapter(E)});}catch{host.append(empty('This reviewed mock could not load. Your saved progress is unchanged.'))}
    return;
   }
   if(native&&!route?.series){surface.append(empty('This test or saved attempt is unavailable.'),link('Back to Railway mock series',E.href('railway','mocks')));return;}
   if(rows[0]?.loaded&&rows[0]?.catalog?.mocks?.length&&window.SarkariPeExamInstructions?.seriesTools){railwayMockSeries(surface,rows[0],R,D);compactNativeGuide(surface);return;}
   if(window.SarkariPeTestCatalog?.render(surface,rows)){if(rows[0]?.loaded&&route?.series)compactNativeGuide(surface);return;}
  }
  if(view==='mocks'&&id==='ssc'&&window.SarkariPeSSC){
   let backing=null;try{backing=window.localStorage}catch{}
   const route=window.SarkariPeSSC.mockRoute?.(rows[0],E.routeParams(new URL(location.href)),backing);
   if(route&&!route.invalid&&window.SarkariPeSSC.render(surface,rows[0],view,{E,n,link,card,heading,panel,studyArea,stats,empty,manifestList,number,labels,resultPeriods,mockRoute:route})){if(rows[0]?.loaded&&!route.mockId)compactNativeGuide(surface);return;}
   if(window.SarkariPeTestCatalog?.render(surface,rows)){
    if(route?.invalid){const message=empty('This test or saved attempt is unavailable. Choose an available series or open Resume study.');message.setAttribute('role','status');surface.prepend(message,link('Resume study',E.href('ssc','resume'),'panel-text-link'))}
    else if(rows[0]?.loaded)compactNativeGuide(surface);
    return;
   }
  }
  if(view==='mocks'&&window.SarkariPeTestCatalog?.render(surface,rows))return;
  if(id==='ssc'&&window.SarkariPeSSC?.render(surface,rows[0],view,{E,n,link,card,heading,panel,studyArea,stats,empty,manifestList,number,labels,resultPeriods,onPracticeReady:()=>compactNativeGuide(surface)})){if(rows[0]?.loaded&&!selection.native?.chapter)compactNativeGuide(surface);return;}
  if(home){
   if(id==='all'){
    surface.append(familyCards(rows));
    if(rows.some(row=>row.f.id==='railway'&&row.upcoming)||!rows.some(row=>row.f.id==='railway')){
     surface.append(link('Railway · Group D coming soon ›',E.href('all','mocks')+'#railway','panel-text-link ts-railway-teaser'));
    }
   }else if(id!=='railway'){
    const grid=n('div','','chapter-grid exam-family-grid');
    const descriptions={library:'Browse chapters and practice questions',mocks:'View full tests and exam rules',
     progress:'Review your attempts and results',metrics:'See your study activity'};
    for(const key of selected.workspaceLinks||Object.keys(descriptions)){
     grid.append(card(labels[key],rows[0].upcoming?'Coming soon':descriptions[key],E.href(id,key),key));
    }
    surface.append(panel('Your workspace',grid));
   }
   surface.append(panel('Daily study',studyActivity(rows)),panel('My performance',studyPerformance(rows)),panel('Recent study',historyList(rows,'resume',3)),panel('Saved questions',historyList(rows,'saved',3)));
   if(allExamGuide)surface.append(allExamGuide);
   if(id==='railway'&&rows[0]?.loaded)compactNativeGuide(surface);
  }else if(view==='progress'){
   surface.append(panel(id==='railway'?'Mock completion':'Progress by exam',progress(rows)),panel(id==='railway'?'Study activity':'Cross-exam activity',studyPerformance(rows)));
   if(id==='railway'&&rows[0]?.loaded){
    const streak=renderAllStreak(rows);
    if(streak)surface.append(panel('Daily study streak',streak));
   }
  }
  else if(view==='metrics'){metricsActivity(surface,rows);surface.append(panel('Exam resources',familyCards(rows)))}
  else if(view==='saved'||view==='resume')surface.append(panel(view==='saved'?'Saved questions':'Recent study',historyWorkspace(rows,view)));
  else if(view==='library'||view==='mocks')surface.append(panel(labels[view],manifestList(rows[0],view==='library'?'chapters':'mocks')));
 }
 function renderReady(restart=false){
  const release=E.beginStartupWork?.(restart);
  return render().catch(()=>main.append(empty('Study resources could not load. Your saved progress is safe.'))).finally(()=>release?.());
 }
 frame();renderReady();
 window.addEventListener('pageshow',event=>{if(event.persisted){if(id==='all'&&view==='metrics'&&document.getElementById('metrics-personal'))document.dispatchEvent(new CustomEvent('study-progress-change'));else renderReady(true)}});
})();
