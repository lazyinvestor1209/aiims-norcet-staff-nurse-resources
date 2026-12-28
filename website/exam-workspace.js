/* Shared exam-family shell. Reuses the Nursing progress calculation read-only. */
(function(){
 'use strict';
 const E=window.SarkariPeExams,selection=E.resolve(new URL(location.href),E.getPreference()),id=selection.id,view=selection.view,selected=E.family(id);
 if(id==='nursing')return;
 const list=id==='all'?E.families:[selected];
 const main=document.getElementById('exam-main'),nav=document.getElementById('exam-navigation'),routeTitle=document.getElementById('exam-route-title');
 const labels={home:'Home',library:'Library',mocks:'Mock series',progress:'My Progress',metrics:'Metrics',saved:'Saved',resume:'Resume'};
 const glyphs={home:'M3 10 9-7 9 7v10a1 1 0 0 1-1 1h-5v-7H9v7H4a1 1 0 0 1-1-1z',library:'M12 7v14M3 4h5a4 4 0 0 1 4 4v13M21 4h-5a4 4 0 0 0-4 4',mocks:'M8 3h8v4H8zM5 6H3v15h18V6h-2M7 11h10M7 15h10',progress:'M3 6l2 2 4-4M3 13l2 2 4-4M3 20l2 2 4-4M12 6h9M12 13h9M12 20h9',metrics:'M3 3v18h18M7 16l4-5 4 3 5-8',saved:'M6 3h12a1 1 0 0 1 1 1v18l-7-5-7 5V4a1 1 0 0 1 1-1z',resume:'M3 12a9 9 0 1 1 3 6.7M3 3v9h9M12 7v5l3 2'};
 const n=(tag,text='',classes='')=>{const el=document.createElement(tag);if(text)el.textContent=text;if(classes)el.className=classes;return el};
 const number=x=>Number.isSafeInteger(x)&&x>=0?x.toLocaleString('en-IN'):'Unavailable';
 const count=x=>Number.isSafeInteger(x)&&x>=0?x:null;
 const read=(key,fallback)=>{try{const v=JSON.parse(localStorage.getItem(key)||'null');return v??fallback}catch{return fallback}};
 const nursingPath=p=>typeof p==='string'&&p.startsWith('Chapters/')&&!/[?#%\\\u0000-\u001f]/.test(p)&&!p.split('/').some(x=>x==='..'||x==='.');
 function icon(kind){const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');svg.setAttribute('viewBox','0 0 24 24');svg.setAttribute('width','19');svg.setAttribute('height','19');svg.setAttribute('fill','none');svg.setAttribute('stroke','currentColor');svg.setAttribute('stroke-width','1.8');svg.setAttribute('stroke-linecap','round');svg.setAttribute('stroke-linejoin','round');svg.setAttribute('aria-hidden','true');const path=document.createElementNS(svg.namespaceURI,'path');path.setAttribute('d',glyphs[kind]||glyphs.library);svg.append(path);return svg}
 function link(text,url,cls=''){const a=n('a',text,cls);a.href=url;return a}
 function label(value){const span=n('span',value,'study-tag');span.dataset.kind='theory';return span}
 function heading(title,detail){const h=n('div','','section-heading personal-heading'),copy=n('div');copy.append(n('p',selected?selected.name.toUpperCase():'SARKARIPE EXAMS','kicker'),n('h1',title));if(detail)copy.append(n('p',detail));h.append(copy);return h}
 function card(title,detail,url=null){const article=n('article','','chapter-card exam-family-card'),body=n(url?'a':'div','','chapter');if(url)body.href=url;const symbol=n('span','','chapter-icon');symbol.append(icon('library'));const copy=n('div');copy.append(n('strong',title),n('small',detail));body.append(symbol,copy);if(url)body.append(n('span','›','chapter-arrow'));article.append(body);return article}
 function stats(items){const box=n('div','','stats exam-overview-stats');for(const [title,value,sub] of items){const item=n('div','','stat');item.append(n('span',title),n('strong',value));if(sub)item.append(n('small',sub));box.append(item)}return box}
 function panel(title,body){const box=n('details','','workspace study-panel exam-shared-panel'),head=n('summary');box.open=true;head.append(n('h2',title));const wrap=n('div','','study-panel-body');wrap.append(body);box.append(head,wrap);return box}
 function empty(message){return n('p',message,'empty-state')}
 function frame(){
  document.getElementById('exam-brand-context').textContent=selected?selected.name.toUpperCase():'EXAMS';
  document.getElementById('exam-brand-home').href=E.href(id);
  document.title=(view==='home'?(selected?selected.name+' preparation':'SarkariPe Exams'):labels[view]+' · '+(selected?selected.name:'All exams'))+' | SarkariPe';
  routeTitle.textContent=labels[view]||'Home';
  const wide=matchMedia('(min-width:701px)'),navLink=key=>{const a=link('',E.href(id,key));a.title=labels[key];if(view===key)a.setAttribute('aria-current','page');a.append(icon(key),n('span',labels[key]));return a};
  const drawNav=()=>{
   nav.replaceChildren();
   const keys=id==='all'?['home','progress','metrics','saved','resume']:['home','library','mocks','progress','metrics'];
   if(id!=='all'&&wide.matches)keys.push('saved','resume');
   for(const key of keys)nav.append(navLink(key));
   if(id!=='all'&&!wide.matches){const menu=n('details','','nav-more'),summary=n('summary');summary.title='More';summary.append(icon('resume'),n('span','More'));const links=n('div','','nav-more-links');links.append(navLink('saved'),navLink('resume'));menu.append(summary,links);nav.append(menu)}
   nav.dataset.navCount=String(nav.children.length);
  };drawNav();wide.addEventListener('change',drawNav);
  E.mountSwitcher(id);
  const host=document.getElementById('theme');if(window.SarkariPeThemes?.mount)window.SarkariPeThemes.mount(host);
  const rail=document.getElementById('exam-rail-toggle');
  const update=collapsed=>{document.body.classList.toggle('studio-rail-collapsed',collapsed);rail.setAttribute('aria-pressed',String(collapsed));rail.setAttribute('aria-label',collapsed?'Expand navigation':'Collapse navigation')};
  let collapsed=false;try{collapsed=localStorage.getItem('nursing-studio-rail')==='1'}catch{}update(collapsed);
  rail.onclick=()=>{collapsed=!collapsed;update(collapsed);try{localStorage.setItem('nursing-studio-rail',collapsed?'1':'0')}catch{}};
 }
 async function inventory(f){
  if(f.adapter==='legacy-nursing'){
   const data=await getMetrics();if(!data)return {f,loaded:false,questions:null,chapters:null,mocks:null};
   const records=completionRecords(data),routine=loadRoutine(),completion=completionSummary(records,loadCompletion(),routine),performance=performanceStudyStats(routine);
   return {f,loaded:true,data,records,completion,performance,questions:count(data.missionGoal?.distinctParserKeys),chapters:count(data.chapters?.length),mocks:count((data.masterSeries?.records||[]).filter(r=>r.profile==='norcet-mains-practice'&&r.scoreable===160).length)};
  }
  // An absent manifest is deliberate. Never substitute another family's inventory.
  if(!f.manifest)return {f,loaded:true,upcoming:true,questions:0,chapters:0,mocks:0,catalog:{chapters:[],mocks:[]}};
  try{
   const response=await fetch(f.manifest,{cache:'no-cache'});if(!response.ok)throw Error('Catalog unavailable');
   const data=await response.json();if(data.schema!==1||data.exam!==f.id||!Array.isArray(data.chapters)||!Array.isArray(data.mocks)||count(data.questionCount)===null)throw Error('Invalid exam catalog');
   return {f,loaded:true,catalog:data,questions:data.questionCount,chapters:data.chapters.length,mocks:data.mocks.length};
  }catch{return {f,loaded:false,questions:null,chapters:null,mocks:null}}
 }
 function total(rows,field){const values=rows.map(r=>count(r[field]));return values.some(v=>v===null)?null:values.reduce((a,b)=>a+b,0)}
 function familyCards(rows){const grid=n('div','','chapter-grid exam-family-grid');
  for(const row of rows){
   const {f}=row,article=card(f.name,f.subtitle,E.href(f.id)),body=n('div','','chapter-links');
   body.append(label(row.upcoming?'Coming soon':row.loaded?'Available':'Counts unavailable'));
   if(!row.upcoming&&row.loaded)body.append(n('span',number(row.questions)+' practice questions'));
   body.append(link(row.upcoming?'View exam workspace ›':'Open '+f.name+' ›',E.href(f.id)));
   article.append(body);grid.append(article);
  }return grid
 }
 function nursingHistory(kind,row){
  const out=[],raw=read(kind==='saved'?'nursing-marks-v1':'nursing-recent-v1',[]);
  if(!Array.isArray(raw))return out;
  const seen=new Set();
  for(const entry of (kind==='saved'?[...raw].reverse():raw)){if(!entry||!nursingPath(entry.path)||kind==='saved'&&typeof entry.stem!=='string')continue;
   if(kind==='resume'&&isLearnerHiddenDoc(entry.path))continue;
   const key=kind==='saved'?entry.path+'\n'+entry.stem:entry.path;if(seen.has(key))continue;seen.add(key);
   const q={doc:entry.path};if(kind==='saved')q.question=entry.stem;
   const practice=kind==='saved'?E.href('nursing','home',{...q,session:'saved',...(typeof entry.questionKey==='string'?{questionKey:entry.questionKey}:{})}):null;
   out.push({family:row.f.name,title:kind==='saved'?entry.stem:knownTitle(entry.path),detail:entry.path.split('/')[1].replace(/-/g,' '),href:E.href('nursing','home',q),practice});
  }
  if(kind==='resume'){try{const p=localStorage.getItem('nursing-last');if(nursingPath(p)&&!seen.has(p)&&!isLearnerHiddenDoc(p))out.unshift({family:row.f.name,title:knownTitle(p),detail:p.split('/')[1].replace(/-/g,' '),href:E.href('nursing','home',{doc:p})})}catch{}}
  return out
 }
 function historyList(rows,kind,limit=10){
  const grid=n('div','','recent-grid exam-history-grid');let entries=[];
  for(const row of rows)if(row.f.adapter==='legacy-nursing')entries.push(...nursingHistory(kind,row));
  if(!entries.length)return empty(kind==='saved'?'No saved questions yet.':'No recent study resources yet.');
  for(const item of entries.slice(0,limit)){const a=link('',item.href,'recent-card');a.append(label(item.family),n('strong',item.title),n('small',item.detail));if(item.practice){const card=n('article','','recent-entry');card.append(a,link('Practise saved question ›',item.practice,'panel-text-link saved-practice-link'));grid.append(card)}else grid.append(a)}
  if(entries.length>limit)grid.append(n('small','Showing the latest '+limit+' of '+entries.length+' records. Open the exam workspace for the complete history.','muted'));
  for(const row of rows)if(row.f.adapter==='legacy-nursing')grid.append(link('Open Nursing '+(kind==='saved'?'saved questions':'resume study')+' ›',E.href(row.f.id,kind),'panel-text-link'));
  return grid
 }
 function progress(rows){
  const grid=n('div','','chapter-grid exam-family-grid');for(const row of rows){
   const c=row.completion,article=card(row.f.name,row.upcoming?'No published study resources yet.':c?number(c.checked)+' answerable questions checked in chapter banks':row.loaded?'Progress will appear when study records are available.':'Progress unavailable');
   if(c){const body=n('div','','study-panel-body');const total=row.records.reduce((sum,r)=>sum+Math.max(0,Math.min(Number(r.scoreable)||0,Number(r.slots)||0)),0),percent=total?Math.min(100,Math.round(c.checked*1000/total)/10):0;const meter=n('progress');meter.max=100;meter.value=percent;meter.setAttribute('aria-label',row.f.name+' answerable chapter question progress');body.append(n('strong',percent+'% of answerable chapter questions checked'),meter,n('small',number(row.performance?.daily?.solved)+' answers recorded today','muted'),link('Open Nursing progress ›',E.href(row.f.id,'progress'),'panel-text-link'));article.append(body)}
   grid.append(article)
  }return grid
 }
 function manifestList(row,kind){if(!row.loaded)return empty('This exam catalog is unavailable. Try again later.');const values=row.catalog?.[kind]||[];if(!values.length)return empty(kind==='chapters'?'No published topics yet. '+row.f.name+' study resources are coming soon.':'No published mock tests yet.');const grid=n('div','','chapter-grid exam-family-grid');for(const entry of values){if(!entry||typeof entry.id!=='string'||typeof entry.title!=='string')continue;grid.append(card(entry.title,entry.description||'Study resource'))}return grid}
 async function render(){
  main.replaceChildren(heading(view==='home'?(selected?selected.name+' preparation':'Your exam study hub'):labels[view],view==='home'?(selected?'Prepare for your selected exam.':'Choose an exam to open its study workspace.'):'Your '+(selected?selected.name:'cross-exam')+' study activity.'));
  const loading=n('p','Loading study resources…','muted');loading.setAttribute('role','status');main.append(loading);
  const rows=await Promise.all(list.map(inventory));loading.remove();
  if(view==='home'){
   main.append(stats([['PRACTICE QUESTIONS',number(total(rows,'questions'))],['CHAPTERS',number(total(rows,'chapters'))],['FULL MOCK TESTS',number(total(rows,'mocks'))]]));
   if(id==='all')main.append(panel('Choose your exam',familyCards(rows)));
   else{const grid=n('div','','chapter-grid exam-family-grid');for(const key of ['library','mocks','progress','metrics'])grid.append(card(labels[key],rows[0].upcoming?'Coming soon':'Study workspace',E.href(id,key)));main.append(panel('Your workspace',grid))}
   main.append(panel('Recent study',historyList(rows,'resume',3)),panel('Saved questions',historyList(rows,'saved',3)));
  }else if(view==='progress')main.append(panel('Progress by exam',progress(rows)));
  else if(view==='metrics')main.append(stats([['PRACTICE QUESTIONS',number(total(rows,'questions'))],['CHAPTERS',number(total(rows,'chapters'))],['FULL MOCK TESTS',number(total(rows,'mocks'))]]),panel('Exam resources',familyCards(rows)));
  else if(view==='saved'||view==='resume')main.append(panel(labels[view],historyList(rows,view)));
  else if(view==='library'||view==='mocks')main.append(panel(labels[view],manifestList(rows[0],view==='library'?'chapters':'mocks')));
 }
 frame();render().catch(()=>main.append(empty('Study resources could not load. Your saved progress is safe.')));
 window.addEventListener('pageshow',event=>{if(event.persisted)render()});
})();
