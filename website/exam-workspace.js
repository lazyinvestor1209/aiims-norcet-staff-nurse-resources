/* Shared exam-family shell. Reuses the Nursing progress calculation read-only. */
(function(){
 'use strict';
 const E=window.SarkariPeExams,selection=E.resolve(new URL(location.href),E.getPreference()),id=selection.id,view=selection.view,selected=E.family(id);
 if(id==='nursing')return;
 const list=id==='all'?E.families:[selected];
 const main=document.getElementById('exam-main'),nav=document.getElementById('exam-navigation'),routeTitle=document.getElementById('exam-route-title');
 const labels={home:'Home',library:'Library',mocks:'Mock series',progress:'My Progress',metrics:'Metrics',saved:'Saved',resume:'Resume'};
 const checks=['m3 17 2 2 4-4','m3 7 2 2 4-4','M13 6h8','M13 12h8','M13 18h8'];
 const glyphs={home:['M15 21v-8a1 1 0 0 0-1-1h-4a1 1 0 0 0-1 1v8','M3 10a2 2 0 0 1 .709-1.528l7-5.999a2 2 0 0 1 2.582 0l7 5.999A2 2 0 0 1 21 10v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z'],library:['M12 7v14','M3 18a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h5a4 4 0 0 1 4 4 4 4 0 0 1 4-4h5a1 1 0 0 1 1 1v13a1 1 0 0 1-1 1h-6a3 3 0 0 0-3 3 3 3 0 0 0-3-3z'],mocks:checks,progress:checks,metrics:['M12 16v5','M16 14v7','M20 10v11','m22 3-8.646 8.646a.5.5 0 0 1-.708 0L9.354 8.354a.5.5 0 0 0-.707 0L2 15','M4 18v3','M8 14v7'],saved:['m19 21-7-4-7 4V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2v16z'],resume:['M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8','M3 3v5h5','M12 7v5l4 2']};
 const n=(tag,text='',classes='')=>{const el=document.createElement(tag);if(text)el.textContent=text;if(classes)el.className=classes;return el};
 const number=x=>Number.isSafeInteger(x)&&x>=0?x.toLocaleString('en-IN'):'Unavailable';
 const count=x=>Number.isSafeInteger(x)&&x>=0?x:null;
 const read=(key,fallback)=>{try{const v=JSON.parse(localStorage.getItem(key)||'null');return v??fallback}catch{return fallback}};
 const nursingPath=p=>typeof p==='string'&&p.startsWith('Chapters/')&&!/[?#%\\\u0000-\u001f]/.test(p)&&!p.split('/').some(x=>x==='..'||x==='.');
 function icon(kind){const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');svg.setAttribute('viewBox','0 0 24 24');svg.setAttribute('width','19');svg.setAttribute('height','19');svg.setAttribute('fill','none');svg.setAttribute('stroke','currentColor');svg.setAttribute('stroke-width','1.8');svg.setAttribute('stroke-linecap','round');svg.setAttribute('stroke-linejoin','round');svg.setAttribute('aria-hidden','true');if(kind==='more'){for(const cx of [12,19,5]){const circle=document.createElementNS(svg.namespaceURI,'circle');circle.setAttribute('cx',cx);circle.setAttribute('cy','12');circle.setAttribute('r','1');svg.append(circle)}return svg}for(const d of glyphs[kind]||glyphs.library){const path=document.createElementNS(svg.namespaceURI,'path');path.setAttribute('d',d);svg.append(path)}return svg}
 function link(text,url,cls=''){const a=n('a',text,cls);a.href=url;return a}
 function label(value){const span=n('span',value,'study-tag');span.dataset.kind='theory';return span}
 function heading(title,detail){const h=n('div','','section-heading personal-heading'),copy=n('div');copy.append(n('p',selected?selected.name.toUpperCase():'SARKARIPE EXAMS','kicker'),n('h1',title));if(detail)copy.append(n('p',detail));h.append(copy);return h}
 function card(title,detail,url=null,kind='library'){const article=n('article','','chapter-card exam-family-card'),body=n(url?'a':'div','','chapter');if(url)body.href=url;const symbol=n('span','','chapter-icon');symbol.append(icon(kind));const copy=n('div');copy.append(n('strong',title),n('small',detail));body.append(symbol,copy);if(url)body.append(n('span','›','chapter-arrow'));article.append(body);return article}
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
   if(id!=='all'&&!wide.matches){const menu=n('details','','nav-more'),summary=n('summary');summary.title='More';summary.append(icon('more'),n('span','More'));const links=n('div','','nav-more-links');links.append(navLink('saved'),navLink('resume'));menu.append(summary,links);nav.append(menu)}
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
   return {f,loaded:true,data,records,completion,performance,routine,questions:count(data.missionGoal?.distinctParserKeys),chapters:count(data.chapters?.length),mocks:count((data.masterSeries?.records||[]).filter(r=>r.profile==='norcet-mains-practice'&&r.scoreable===160).length)};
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
   if(!row.upcoming&&row.loaded){const facts=n('span',number(row.questions)+' total questions','exam-family-count');facts.dataset.family=f.id;body.append(facts,n('span',number(row.chapters)+' chapters · '+number(row.mocks)+' full mocks','muted'))}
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
 function resultPeriods(performance){
  const grid=n('div','','performance-periods');for(const [key,name] of [['daily','Today'],['weekly','This week'],['monthly','This month']]){
   const row=performance[key],item=n('div','','performance-period');item.dataset.period=key;
   item.append(n('span',name,'period-title'),n('strong',number(row.solved)),n('small','Questions solved','period-solved-label'));
   const badges=n('span','','period-badges');
   for(const [kind,title,value] of [['correct','Correct',row.correct],['wrong','Incorrect',row.incorrect],['accuracy','Accuracy',row.graded?Math.round(row.accuracy)+'%':'—']]){
    const badge=n('span','','period-badge period-'+kind);badge.append(n('span',title,'period-badge-label'),n('b',typeof value==='number'?number(value):value,'period-badge-value'));badges.append(badge)
   }item.append(badges);grid.append(item)
  }return grid
 }
 function studyActivity(rows){
  const active=rows.find(r=>r.f.adapter==='legacy-nursing'&&r.routine&&r.performance);
  const box=n('div','','exam-personal-activity');
  if(!active&&!rows.every(r=>r.upcoming)){box.append(empty('Study activity is unavailable.'));return box}
  const zero={solved:0,correct:0,incorrect:0,graded:0,accuracy:null};const performance=active?active.performance:{daily:zero,weekly:zero,monthly:zero};
  const today=performance.daily.solved,allTime=active?Object.entries(active.routine.days||{}).filter(([d])=>/^\d{4}-\d{2}-\d{2}$/.test(d)&&d<=localDay()&&localDay(new Date(d+'T12:00:00'))===d).reduce((sum,[,banks])=>sum+Object.values(banks||{}).reduce((n,ids)=>n+(Array.isArray(ids)?new Set(ids).size:0),0),0):0;
  const daily=n('div','','daily-progress'),total=n('div','','exam-daily-total');total.append(n('span','Questions solved today'),n('strong',number(today)));daily.append(total);
  const meter=n('progress');meter.max=50;meter.value=Math.min(today,50);meter.setAttribute('aria-label','Daily 50-question goal');
  const progressLabel=n('div','','daily-progress-label');progressLabel.append(n('strong',number(today)+' / 50'),n('span',today>=50?'Goal reached':number(50-today)+' remaining'));daily.append(progressLabel,meter,n('p',number(allTime)+' answers recorded across all study days','muted'));
  box.append(daily);
  if(active&&typeof NursingStreak!=='undefined'){const streak=NursingStreak.renderStudyStreak({routine:active.routine,readOnly:true});if(streak)box.append(streak)}else if(!active)box.append(empty('Study resources are coming soon. Your results will appear here.'));
  box.append(resultPeriods(performance));
  return box
 }
 function homeHeading(){
  const hero=n('div','','hero exam-family-hero'),copy=n('div','','hero-copy');
  copy.append(n('p',id==='all'?'SARKARIPE EXAMS':selected.name.toUpperCase(),'eyebrow'),n('h1',id==='all'?'Choose your exam':selected.name+' preparation'),n('p',id==='all'?'Choose a workspace and pick up where you left off.':selected.subtitle+' · Study resources coming soon.'));
  hero.append(copy);return hero
 }
 async function render(){
  const home=view==='home',surface=n('section');if(home)surface.id='home';
  main.replaceChildren(surface);surface.append(home?homeHeading():heading(labels[view],'Your '+(selected?selected.name:'cross-exam')+' study activity.'));
  const loading=n('p','Loading study resources…','muted');loading.setAttribute('role','status');surface.append(loading);
  const rows=await Promise.all(list.map(inventory));loading.remove();
  if(home){
   if(id==='all')surface.append(familyCards(rows));
   else{const grid=n('div','','chapter-grid exam-family-grid');for(const key of ['library','mocks','progress','metrics'])grid.append(card(labels[key],rows[0].upcoming?'Coming soon':'Study workspace',E.href(id,key),key));surface.append(panel('Your workspace',grid))}
   surface.append(panel('Your study activity',studyActivity(rows)),panel('Recent study',historyList(rows,'resume',3)),panel('Saved questions',historyList(rows,'saved',3)));
  }else if(view==='progress')surface.append(panel('Progress by exam',progress(rows)));
  else if(view==='metrics')surface.append(panel('Exam resources',familyCards(rows)),panel('Your study activity',studyActivity(rows)));
  else if(view==='saved'||view==='resume')surface.append(panel(labels[view],historyList(rows,view)));
  else if(view==='library'||view==='mocks')surface.append(panel(labels[view],manifestList(rows[0],view==='library'?'chapters':'mocks')));
 }
 frame();render().catch(()=>main.append(empty('Study resources could not load. Your saved progress is safe.')));
 window.addEventListener('pageshow',event=>{if(event.persisted)render()});
})();
