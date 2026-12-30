/* Central exam-family configuration and route policy. No learner records are migrated. */
(function(global){
 'use strict';
 const preferenceKey='sarkaripe-exam-v1';
 const families=Object.freeze([
  Object.freeze({id:'nursing',name:'Nursing',subtitle:'NORCET · Staff Nurse',adapter:'legacy-nursing',available:true,metrics:'./study-metrics.json',storagePrefix:'nursing-',chapterPrefix:'Chapters/'}),
  Object.freeze({id:'ssc',name:'SSC',subtitle:'Staff Selection Commission',adapter:'manifest',available:true,manifest:'./ssc-data/v2/manifest.json',storagePrefix:'sarkaripe-exam:ssc:'}),
  Object.freeze({id:'railway',name:'Railway',subtitle:'RRB · Group D (Level 1)',adapter:'manifest',available:true,manifest:'./railway-manifest.json',storagePrefix:'justmockai-exam:railway:'})
 ]);
 // Presentation order is independent of learner history and default selection.
 const priority=Object.freeze({ssc:0,railway:1,nursing:2});
 const displayOrder=(items,idOf=item=>item.id)=>[...items].sort((a,b)=>(priority[idOf(a)]??99)-(priority[idOf(b)]??99));
 const family=id=>families.find(f=>f.id===id)||null;
 const valid=id=>id==='all'||Boolean(family(id));
 const getPreference=()=>{try{const id=global.localStorage.getItem(preferenceKey);return valid(id)?id:'all'}catch{return 'all'}};
 function setPreference(id){if(!valid(id))return false;try{global.localStorage.setItem(preferenceKey,id)}catch{}return true}
 const pages=['home','library','mocks','progress','metrics','saved','resume'];
 // Only known chapter overviews consolidate to the real public HTML pages.
 const publicChapters=new Set(["Anatomy-and-Physiology","Biochemistry-and-Pathology","Cardiovascular-System","Child-Health-Nursing","Communicable-and-Tropical-Diseases","Community-Health-Nursing","Emergency-and-Critical-Care-Nursing","Endocrine-System","Eye-and-ENT-Nursing","Fluids-Electrolytes-and-Acid-Base","Gastrointestinal-System","General-Knowledge-and-Aptitude","Geriatric-Nursing","Gynecological-and-Reproductive-Nursing","Hematology-and-Blood-Disorders","Hepatobiliary-and-Pancreatic-System","Immunology-Allergy-and-Rheumatology","Infection-Control-and-Microbiology","Integumentary-System-and-Burns","Mental-Health-Nursing","Musculoskeletal-System","Neonatal-Nursing","Nervous-System","Neurological-System","Nursing-Foundations","Nursing-Management-and-Education","Nursing-Research-and-Statistics","Nutrition-and-Dietetics","Obstetric-and-Midwifery-Nursing","Oncology-and-Palliative-Care","Perioperative-Nursing","Pharmacology","Professional-Ethics-Law-and-Informatics","Psychology-and-Sociology","Renal-and-Urinary-System","Respiratory-System"]);
 function overviewCanonical(path){
  const m=/^Chapters\/([^/]+)\/README\.md$/.exec(path||'');
  return m&&publicChapters.has(m[1])?'/nursing/'+m[1].toLowerCase()+'/':null;
 }
 function viewOf(params,hash=''){
  if(params.get('doc')||params.has('study'))return 'reader';
  for(const key of ['progress','metrics','library','saved','resume','mocks'])if(params.get(key)==='1')return key;
  if(hash==='#library')return 'library';
  if(hash==='#bookmarks')return 'saved';
  return 'home';
 }
 function nativeSSC(path){
  // Recognize directory and historical index.html spellings, retaining the
  // clean canonical path rather than creating a second public route.
  // The retained GitHub Pages project deployment uses this exact prefix;
  // its generated base points there, but canonical identity is still at root.
  const project='/aiims-norcet-staff-nurse-resources/';
  const relative=path.startsWith(project)?'/'+path.slice(project.length):path;
  const canonical=relative.endsWith('/index.html')?relative.slice(0,-'index.html'.length):relative;
  if(canonical==='/ssc/')return {view:'home',path:canonical};
  if(canonical==='/ssc/mock-tests/')return {view:'mocks',path:canonical};
  const match=/^\/ssc\/chapters\/([a-z0-9]+(?:-[a-z0-9]+)*)\/$/.exec(canonical);
  return match?{view:'library',path:canonical,chapter:match[1]}:null;
 }
 function nativeRailway(path){
  const project='/aiims-norcet-staff-nurse-resources/',relative=path.startsWith(project)?'/'+path.slice(project.length):path,canonical=relative.endsWith('/index.html')?relative.slice(0,-'index.html'.length):relative;
  if(canonical==='/railway/')return {view:'home',path:canonical};
  if(canonical==='/railway/mock-tests/')return {view:'mocks',path:canonical};
  const match=/^\/railway\/mock-tests\/mock-(0[1-9]|[1-9][0-9])\/$/.exec(canonical);
  return match?{view:'mocks',path:canonical,railwayMock:'rrb-level1-cen09-2025-cbt-mock-'+match[1]}:null;
 }
 function routeParams(url){
  const railway=nativeRailway(url.pathname);if(railway){const p=new URLSearchParams({exam:'railway'});if(railway.view!=='home')p.set(railway.view,'1');if(railway.railwayMock){p.set('series','rrb-level1-cen09-2025-cbt');p.set('mock',railway.railwayMock);const keys=[...url.searchParams.keys()];if(keys.some(k=>k!=='attempt')||url.searchParams.getAll('attempt').length>1)p.set('invalid','1');else if(keys.length===1){const attempt=url.searchParams.get('attempt');if(/^[a-z0-9][a-z0-9-]{0,199}$/.test(attempt||''))p.set('attempt',attempt);else p.set('invalid','1')}}return p}
  const native=nativeSSC(url.pathname);if(!native)return new URLSearchParams(url.search);
  const p=new URLSearchParams({exam:'ssc'});if(native.view!=='home')p.set(native.view,'1');
  if(native.chapter){p.set('chapter',native.chapter);const topic=url.searchParams.get('topic');if(url.searchParams.getAll('topic').length===1&&/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(topic||''))p.set('topic',topic);}
  return p;
 }
 function nativeNorcetMock(path){
  const project='/aiims-norcet-staff-nurse-resources/';
  const relative=path.startsWith(project)?'/'+path.slice(project.length):path;
  const canonical=relative.endsWith('/index.html')?relative.slice(0,-'index.html'.length):relative;
  if(canonical==='/norcet/mock-tests/')return {view:'mocks',path:canonical};
  const match=/^\/norcet\/mock-tests\/((?:prelims-)?mock-(?:0[0-9][0-9]|100))\/$/.exec(canonical);
  return match&&Number(match[1].slice(-3))>0?{view:'mocks',path:canonical,paperId:match[1]}:null;
 }
 function masterPublicId(record){
  if(!record||record.archived===true||!Number.isSafeInteger(record.number)||record.number<1||record.number>100||typeof record.path!=='string')return null;
  const mains=record.profile==='norcet-mains-practice',prelims=record.profile==='norcet-prelims-practice';
  const match=mains?/^Mock-Tests\/NORCET-Mains-Test-Series-(\d{3})-160(?:-v(?:[2-9]|[1-9]\d))?\.md$/.exec(record.path):prelims?/^Mock-Tests\/NORCET-12-Staff-Nurse-Test-Series-(\d{3})-100\.md$/.exec(record.path):null;
  return match&&Number(match[1])===record.number?(mains?'mock-':'prelims-mock-')+String(record.number).padStart(3,'0'):null;
 }
 function masterPublicHref(record){const id=masterPublicId(record);return id?'./norcet/mock-tests/'+id+'/':'./norcet/mock-tests/';}
 function resolve(url,preference='all'){
  const study=global.SarkariPeStudyRoutes;if(study?.nativeNamespace(url.pathname))return {id:'nursing',view:'reader',explicit:null,legacy:false,native:{view:'reader',path:study.nativeRoute(url.pathname)}};
  const nursingMock=nativeNorcetMock(url.pathname);
  if(nursingMock)return {id:'nursing',view:'mocks',explicit:null,legacy:false,native:nursingMock};
  const railway=nativeRailway(url.pathname);if(railway)return {id:'railway',view:railway.view,explicit:null,legacy:false,native:railway};
  const native=nativeSSC(url.pathname);if(native)return {id:'ssc',view:native.view,explicit:null,legacy:false,native};
  const p=url.searchParams,path=url.pathname,doc=global.SarkariPeStudyRoutes?.sourceFromParams(p)||p.get('doc'),explicit=valid(p.get('exam'))?p.get('exam'):null;
  const master=/\/master-series(?:\.html)?\/?$/.test(path);
  const view=master?'mocks':doc?'reader':viewOf(p,url.hash);
  // Legacy resource URLs identify their owner, even if a different family is selected.
  if(master||doc)return {id:'nursing',view,explicit:null,legacy:true};
  if(explicit)return {id:explicit,view:explicit==='all'&&view==='library'?'home':view,explicit,legacy:false};
  if(view!=='home'||url.hash==='#daily-study')return {id:'nursing',view,explicit:null,legacy:true};
  if(/\/exams\.html$/.test(path))return {id:'all',view:'home',explicit:null,legacy:false};
  return {id:valid(preference)?preference:'all',view:'home',explicit:null,legacy:false};
 }
 function href(id,view='home',extra={}){
  if(!valid(id))id='all';
  if(!pages.includes(view))view='home';
  if(id==='railway'&&view==='home'&&Object.keys(extra).length===0)return './railway/';
  if(id==='railway'&&view==='mocks'){const m=/^rrb-level1-cen09-2025-cbt-mock-(0[1-9]|[1-9][0-9])$/.exec(extra.mock||'');
   if(m&&extra.series==='rrb-level1-cen09-2025-cbt'&&Object.keys(extra).every(k=>['series','mock','attempt'].includes(k))&&(!extra.attempt||/^[a-z0-9][a-z0-9-]{0,199}$/.test(extra.attempt)))return './railway/mock-tests/mock-'+m[1]+'/'+(extra.attempt?'?'+new URLSearchParams({attempt:extra.attempt}):'');
   return './railway/mock-tests/';
  }
  if(id==='ssc'&&view==='home'&&Object.keys(extra).length===0)return './ssc/';
  if(id==='ssc'&&view==='mocks'&&Object.keys(extra).length===0)return './ssc/mock-tests/';
  if(id==='ssc'&&view==='library'&&Object.keys(extra).every(key=>key==='chapter'||key==='topic')&&/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(extra.chapter||'')&&(!extra.topic||/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(extra.topic))){
   const p=new URLSearchParams();if(/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(extra.topic||''))p.set('topic',extra.topic);
   return './ssc/chapters/'+extra.chapter+'/'+(p.size?'?'+p.toString():'');
  }
  const q=new URLSearchParams({exam:id});
  if(id==='all'&&view==='library')view='home';
  if(id==='nursing'&&view==='mocks')return './norcet/mock-tests/';
  if(view!=='home')q.set(view,'1');
  for(const [key,value] of Object.entries(extra))if(key!=='exam'&&value!==null&&value!==undefined)q.set(key,String(value));
  return (id==='nursing'?'./?':'./exams.html?')+q.toString();
 }
 // Query-based exam and reader URLs share static HTML. Set one route-specific
 // canonical after resolving the route; never modify the HTTP preview protection.
 function applyRouteMetadata(selection,url){
  const d=global.document,head=d.head;if(!head)return;
  if(selection.native){
   // The generated native SSC/NORCET document owns its exact title, description and canonical.
   // Query variants are not separately indexable; never change preview HTTP guards.
   if(selection.native.view==='reader'||selection.native.paperId||selection.native.railwayMock||url.search||url.pathname!==selection.native.path){let robots=head.querySelector('meta[name="robots"]');if(!robots){robots=d.createElement('meta');robots.name='robots';head.append(robots);}robots.content='noindex, follow';}
   return;
  }
  const p=url.searchParams,origin='https://www.justmockai.com',privateViews=['progress','metrics','saved','resume'];
  const pending=selection.id==='ssc'&&!family('ssc')?.available;
  const privateView=privateViews.includes(selection.view);
  let canonical=new URL(selection.id==='nursing'?'/':'/exams',origin);
  const chapterLanding=selection.view==='reader'?overviewCanonical(global.SarkariPeStudyRoutes?.sourceFromParams(p)||p.get('doc')):null;
  const privateReader=selection.view==='reader'&&!chapterLanding;
  if(chapterLanding)canonical=new URL(chapterLanding,origin);
  else if(selection.view==='reader'){canonical.searchParams.set('doc',global.SarkariPeStudyRoutes?.sourceFromParams(p)||p.get('doc'));}
  else{
   if(selection.id==='railway'&&selection.view==='home')canonical=new URL('/railway/',origin);
   else if(selection.id==='railway'&&selection.view==='mocks')canonical=new URL('/railway/mock-tests/',origin);
   else if(selection.id==='ssc'&&selection.view==='home')canonical=new URL('/ssc/',origin);
   else if(selection.id==='ssc'&&selection.view==='mocks'&&!['series','mock','attempt'].some(key=>p.has(key)))canonical=new URL('/ssc/mock-tests/',origin);
   else {canonical.searchParams.set('exam',selection.id);if(selection.view!=='home'&&pages.includes(selection.view)&&!privateView)canonical.searchParams.set(selection.view,'1');}
  }
  let link=head.querySelector('link[rel="canonical"]');if(!link){link=d.createElement('link');link.rel='canonical';head.append(link);}link.href=canonical.href;
  let robots=head.querySelector('meta[name="robots"]');
  if(selection.id==='ssc'||selection.id==='railway'||pending||privateView||privateReader||selection.view==='library'||selection.view==='mocks'){if(!robots){robots=d.createElement('meta');robots.name='robots';head.append(robots);}robots.content='noindex, follow';}
  const socialUrl=head.querySelector('meta[property="og:url"]');if(socialUrl)socialUrl.content=canonical.href;
  // The static public hub JSON-LD describes only that hub, not personal,
  // reader, test-session or provisional SSC routes sharing the HTML shell.
  if(selection.view!=='home'||selection.id==='ssc'||selection.id==='railway'){
   for(const tag of head.querySelectorAll('script[type="application/ld+json"]'))tag.remove();
  }
  const desc=head.querySelector('meta[name="description"]');
  if(desc&&selection.id==='ssc')desc.content=pending?'Explore upcoming SSC exam preparation on JustMockAI. SSC study resources are being prepared.':'Prepare for SSC exams on JustMockAI. Browse reviewed practice questions and currently published mock tests.';
  else if(desc&&selection.id==='railway')desc.content='Prepare for Railway Group D with reviewed free bilingual English and Hindi CBT practice, based on prior official CEN 09/2025.';
  else if(desc&&selection.id==='all')desc.content='Prepare for SSC, NORCET and Staff Nurse with JustMockAI. Find free chapter-wise practice, mock tests, answer explanations and independent study resources.';
 }
 // Hold the real workspace until its initial asynchronous render is settled.
 // One centered icon irrespective of route. Missing scripts/no-JS retain the
 // existing crawlable/static fallback.
 let startupTimer=null,startupActive=false,startupScriptsReady=false,startupGeneration=0,startupPending=0,startupAfter=[];
 function finishStartup(){
  const d=global.document;
  if(!startupActive||!startupScriptsReady||startupPending!==0)return;
  startupActive=false;
  if(startupTimer!==null){global.clearTimeout(startupTimer);startupTimer=null;}
  if(d?.documentElement)delete d.documentElement.dataset.workspaceBoot;
  d?.getElementById?.('workspace-startup')?.remove();
  const callbacks=startupAfter;startupAfter=[];
  for(const callback of callbacks)global.requestAnimationFrame(callback);
 }
 function holdStartup(ready=false){
  const d=global.document;
  if(!d?.documentElement||typeof d.addEventListener!=='function'||startupActive)return;
  if(!ready&&d.readyState!=='loading')return;
  startupActive=true;startupScriptsReady=ready;startupPending=0;startupGeneration++;
  d.documentElement.dataset.workspaceBoot='pending';
  const generation=startupGeneration;
  if(!ready)d.addEventListener('DOMContentLoaded',()=>{if(startupGeneration===generation){startupScriptsReady=true;finishStartup()}},{once:true});
  startupTimer=global.setTimeout(()=>{if(startupActive&&startupGeneration===generation)showStartupDelay()},20000);
  if(ready)mountStartup();
 }
 // Register a route's initialization promise before its first await. Nested
 // readers may add another claim; cached-page refresh may restart the loader.
 // One release cannot reveal a sibling still loading.
 function beginStartupWork(restart=false){
  if(!startupActive&&restart)holdStartup(true);
  if(!startupActive)return ()=>{};
  startupPending++;
  const generation=startupGeneration;
  let released=false;
  return ()=>{
   if(released)return;released=true;
   if(startupActive&&startupGeneration===generation){startupPending=Math.max(0,startupPending-1);finishStartup()}
  };
 }
 function afterStartup(callback){if(typeof callback!=='function')return;if(startupActive)startupAfter.push(callback);else callback()}
 // Called directly after the body opens, before deferred app scripts.
 function mountStartup(){
  const d=global.document;
  if(!startupActive||!d?.body||d.getElementById('workspace-startup'))return;
  const shell=d.createElement('div');shell.id='workspace-startup';shell.className='workspace-startup';
  const panel=d.createElement('div');panel.className='workspace-startup-panel';panel.setAttribute('role','status');
  const indicator=d.createElement('span');indicator.className='workspace-startup-indicator';indicator.setAttribute('aria-hidden','true');
  const status=d.createElement('span');status.className='workspace-startup-message';status.textContent='Loading study resources…';
  panel.append(indicator,status);shell.append(panel);d.body.prepend(shell);
 }
 // A genuinely stalled request receives an actionable message, never an
 // endless spinner or unfinished route. Late successful settlement still
 // releases its original claim, without changing timers or learner records.
 function showStartupDelay(){
  const d=global.document;mountStartup();
  const panel=d?.querySelector?.('#workspace-startup .workspace-startup-panel');if(!panel)return;
  panel.setAttribute('role','alert');panel.dataset.error='true';
  const message=d.createElement('p');message.textContent='This page is taking longer to load. Your saved progress is safe.';
  const retry=d.createElement('button');retry.type='button';retry.className='studio-action';retry.textContent='Try again';retry.onclick=()=>global.location.reload();
  panel.replaceChildren(message,retry);
 }
 // Discover the small public inventory while the parser proceeds to styles
 // and deferred scripts, only on the final Home shell. The presence of any
 // saved answer ledger, routine or completion record conservatively opts out.
 // The real loader still rechecks exact learner state before installing data.
 let earlyHomeInventory=null;
 function startHomeInventory(entry,selection){
  if(earlyHomeInventory||selection.view!=='home'||global.document.readyState!=='loading'||typeof global.fetch!=='function')return;
  if(!((entry==='nursing'&&selection.id==='nursing')||(entry==='shared'&&selection.id==='all')))return;
  try{
   const store=global.localStorage;
   if(store.getItem('nursing-routine-v1')!==null||store.getItem('nursing-completion-v1')!==null)return;
   for(let i=0;i<store.length;i++)if(store.key(i)?.startsWith('nursing-study-answer-v1:'))return;
   // Attach the failure handler now, before deferred consumers are installed.
   earlyHomeInventory=global.fetch('./study-home-metrics.json',{cache:'no-cache'}).then(r=>r.ok?r.json():null).catch(()=>null);
  }catch{} // Storage unavailable: leave the existing on-demand path untouched.
 }
 function boot(entry){
  const url=new URL(global.location.href),selection=resolve(url,getPreference()),p=url.searchParams;
  holdStartup();
  global.document.documentElement.dataset.exam=selection.id;
  // Persist only explicit valid choices, never legacy deep links or conflict URLs.
  if(selection.explicit)setPreference(selection.explicit);
  if(entry==='master'){if(selection.native&&selection.id==='nursing')applyRouteMetadata(selection,url);return selection;}
  applyRouteMetadata(selection,url);
  if(entry==='nursing'&&selection.id==='nursing'&&selection.view==='mocks'&&!selection.legacy){global.location.replace(new URL('./norcet/mock-tests/',url).href);return selection;}
  const nursing=selection.id==='nursing';
  if((entry==='nursing'&&!nursing)||(entry==='shared'&&nursing)){
   let destination=new URL(nursing?'./':'./exams.html',url);
   if(selection.legacy){
    destination.search=url.search;destination.hash=url.hash;
   }else{
    // Resolve guarded detail identifiers before building the destination.
    // Mock attempts and series must stay on the legacy private-route shell;
    // a native catalog intentionally ignores private attempt query parameters.
    const extra={};
    if(selection.id==='ssc'||selection.id==='railway'){
     const keys=selection.view==='mocks'?['series','mock','attempt']:selection.view==='library'?['chapter','topic']:[];
     for(const key of keys){const value=p.get(key);if(p.getAll(key).length===1&&typeof value==='string'&&/^[a-z0-9][a-z0-9-]{0,199}$/i.test(value))extra[key]=value}
    }
    destination=new URL(href(selection.id,selection.view,extra),url);
    if(p.has('build'))destination.searchParams.set('build',p.get('build'));
   }
   global.location.replace(destination.href);
  }else startHomeInventory(entry,selection);
  return selection;
 }
 function mountSwitcher(id){
  const host=global.document.querySelector('.topbar-inner');
  if(!host||host.querySelector('.exam-switcher'))return;
  const select=global.document.createElement('select');
  select.className='exam-switcher';select.setAttribute('aria-label','Switch exam');select.title='Switch exam';
  for(const item of [{id:'all',name:'All exams'},...displayOrder(families)]){
   const option=global.document.createElement('option');option.value=item.id;option.textContent=item.name;select.append(option);
  }
  select.value=id;
  select.addEventListener('change',()=>{const next=select.value;if(!valid(next)||next===id)return;setPreference(next);global.location.assign(href(next))});
  const theme=host.querySelector('#theme-slot,#theme,.theme-picker-slot,.theme-button');
  if(theme)theme.before(select);else host.append(select);
 }
 function bindNursingHome(){
  // Legacy entry may be viewed while a different preference is saved.
  // Keep the Nursing workspace's own Home navigation inside Nursing.
  const fix=()=>{
   for(const link of global.document.querySelectorAll('.topbar a.brand,.topbar #home-link,.topbar nav a[title="Home"],.topbar .studio-search-results a[href="./"]'))if(link.getAttribute('href')==='./')link.setAttribute('href',href('nursing'));
   mountSwitcher('nursing');
  };
  fix();
  const header=global.document.querySelector('.topbar');
  if(header&&typeof global.MutationObserver==='function')new global.MutationObserver(fix).observe(header,{childList:true,subtree:true});
 }
 global.SarkariPeExams=Object.freeze({families,displayOrder,preferenceKey,family,valid,getPreference,setPreference,resolve,viewOf,href,masterPublicId,masterPublicHref,routeParams,boot,earlyHomeInventory:()=>earlyHomeInventory,mountStartup,beginStartupWork,afterStartup,finishStartup,mountSwitcher,bindNursingHome});
})(typeof window==='undefined'?globalThis:window);
