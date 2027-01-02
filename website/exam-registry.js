/* Central exam-family configuration and route policy. No learner records are migrated. */
(function(global){
 'use strict';
 const preferenceKey='sarkaripe-exam-v1';
 // Preparation labels only; no changes to exam profiles, IDs, question data or history.
 const cycleConfig=Object.freeze({"year":2027,"norcet":{"name":"NORCET 12","prelims":"2027-04-10","mains":"2027-04-30","calendar":"https://www.aiimsexams.ac.in/landingpage/key-dates","pattern":"NORCET-11 Stage II (2026)"},"ssc":{"names":{"cgl":"SSC CGL","chsl":"SSC CHSL","gd":"SSC GD","mts":"SSC MTS","cpo":"SSC CPO"},"calendar":"https://ssc.gov.in/for-candidates/examination-calendar"},"railway":{"name":"RRB Group D","availability":"published-previous-pattern"},"reviewed":"2026-12-31"});
 function preparationLabel(family,series=''){
  if(family==='nursing')return cycleConfig.norcet.name+' '+cycleConfig.year+' preparation';
  if(family==='railway')return cycleConfig.railway.name+' '+cycleConfig.year+' preparation';
  if(family==='ssc'){const prefix=String(series).toLowerCase().split('-')[0];return (cycleConfig.ssc.names[prefix]||'SSC')+' '+cycleConfig.year+' preparation'}
  return 'Independent exam preparation';
 }
 function norcetPrelimsDays(now=new Date()){
  if(!Number.isFinite(now.getTime()))return null;
  const p=Object.fromEntries(new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Kolkata',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(now).map(x=>[x.type,x.value]));
  const days=(Date.parse(cycleConfig.norcet.prelims)-Date.parse(p.year+'-'+p.month+'-'+p.day))/86400000;
  return Number.isInteger(days)&&days>=0?days:null;
 }
 const families=Object.freeze([
  Object.freeze({id:'nursing',name:'Nursing',subtitle:'NORCET · Staff Nurse',adapter:'legacy-nursing',available:true,metrics:'./study-metrics.json',storagePrefix:'nursing-',chapterPrefix:'Chapters/'}),
  Object.freeze({id:'ssc',name:'SSC',subtitle:'Staff Selection Commission',adapter:'manifest',available:true,manifest:'./ssc-data/v2/manifest.json',storagePrefix:'sarkaripe-exam:ssc:'}),
  Object.freeze({id:'railway',name:'Railway',workspaceLinks:Object.freeze(['mocks','progress','metrics']),subtitle:'RRB · Group D (Level 1)',adapter:'manifest',available:true,manifest:'./railway-manifest.json',storagePrefix:'justmockai-exam:railway:'})
 ]);
 // Presentation order is independent of learner history and default selection.
 const familyPriority=Object.freeze({ssc:0,railway:1,nursing:2});
 const displayOrder=(items,idOf=item=>item.id)=>[...items].sort((a,b)=>(familyPriority[idOf(a)]??99)-(familyPriority[idOf(b)]??99));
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
 function readerLandingCanonical(path){
  const chapter=/^Chapters\/([^/]+)\//.exec(path||'')?.[1];
  return publicChapters.has(chapter)?'/nursing/'+chapter.toLowerCase()+'/':'/nursing/';
 }
 function viewOf(params,hash=''){
  if(params.get('doc')||params.has('study'))return 'reader';
  for(const key of ['progress','metrics','library','saved','resume','mocks'])if(params.get(key)==='1')return key;
  if(hash==='#library')return 'library';
  if(hash==='#bookmarks')return 'saved';
  return 'home';
 }
 // Exact reserved identities, not a wildcard new-year suffix route.
 const reservedSpecialMocks=Object.freeze({
  'norcet-mains-new-year-2027-special':'norcet-mains-practice',
  'cgl-2026-tier1-mock-14':'cgl-2026-tier1',
  'chsl-2026-tier1-mock-08':'chsl-2026-tier1',
  'mts-2025-cbe-new-year-2027':'mts-2025-cbe',
  'cpo-2026-paper1-new-year-2027':'cpo-2026-paper1'
 });
 const isReservedSpecialMock=id=>typeof id==='string'&&Object.hasOwn(reservedSpecialMocks,id);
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
  if(canonical==='/ssc/mock-tests/saved/')return {view:'mocks',path:canonical,saved:true};
  const special=/^\/ssc\/mock-tests\/(mts-2025-cbe-new-year-2027|cpo-2026-paper1-new-year-2027)\/(result\/)?$/.exec(canonical);
  if(special)return {view:'mocks',path:canonical,paperId:special[1],series:reservedSpecialMocks[special[1]],result:Boolean(special[2])};
  const paper=/^\/ssc\/mock-tests\/(([a-z0-9]+(?:-[a-z0-9]+)*)-mock-[0-9]{2,3})\/(result\/)?$/.exec(canonical);
  if(paper)return {view:'mocks',path:canonical,paperId:paper[1],series:paper[2],result:Boolean(paper[3])};
  const series=/^\/ssc\/mock-tests\/([a-z0-9]+(?:-[a-z0-9]+)*)\/$/.exec(canonical);
  if(series)return {view:'mocks',path:canonical,series:series[1]};
  const match=/^\/ssc\/chapters\/([a-z0-9]+(?:-[a-z0-9]+)*)\/$/.exec(canonical);
  return match?{view:'library',path:canonical,chapter:match[1]}:null;
 }
 function routeParams(url){
  const native=nativeSSC(url.pathname);if(!native)return new URLSearchParams(url.search);
  const p=new URLSearchParams({exam:'ssc'});if(native.view!=='home')p.set(native.view,'1');
  if(native.saved){p.set('saved-paper','1');for(const key of ['series','mock','result'])for(const value of url.searchParams.getAll(key))p.append(key,value);}
  if(native.series)p.set('series',native.series);if(native.paperId)p.set('mock',native.paperId);if(native.result)p.set('result','1');
  if(native.chapter){p.set('chapter',native.chapter);const topic=url.searchParams.get('topic');if(url.searchParams.getAll('topic').length===1&&/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(topic||''))p.set('topic',topic);}
  return p;
 }
 function chapterStudyInventory(data){
  if(!Array.isArray(data?.chapters)||!data.resources||Array.isArray(data.resources)||data.chapters.length!==36||data.chapters.some(c=>!c||!Array.isArray(c.records)))return null;
  const mocks=new Set(),practice=new Set();let practiceVerified=true;
  for(const c of data.chapters)for(const r of c.records){
   if(!r||typeof r.path!=='string')return null;const m=data.resources[r.path];if(!m)return null;if(m.draft||m.historical||m.type==='Draft question set')continue;
   if(r.category==='mock'&&m.type==='Mock test'&&typeof r.path==='string'&&/^Chapters\/[^/]+\/Mock-Tests\//.test(r.path)&&Number.isSafeInteger(r.slots)&&r.slots>0)mocks.add(r.path);
   if(['mcq','imported','embedded'].includes(r.category)&&Number.isSafeInteger(r.scoreable)&&r.scoreable>0){
    if(!Array.isArray(r.questionKeys)||!r.questionKeys.length||r.questionKeys.some(key=>typeof key!=='string'||!key)){practiceVerified=false;continue}
    for(const key of r.questionKeys)practice.add(key);
   }
  }
  return {chapterMockPaths:[...mocks],practiceCount:practiceVerified?practice.size:null};
 }
 function progressHref(id,kind='',extra={}){
  const routes={mock:'mocks',mcq:'practice',pyq:'previous-year',theory:'theory',videos:'videos',other:'other',all:'all-resources'};
  if(!['nursing','ssc'].includes(id)||kind&&!Object.hasOwn(routes,kind)||id==='ssc'&&kind&&!['mock','mcq','pyq'].includes(kind))return null;
  const chapter=typeof extra.chapter==='string'&&validProgressChapter(id,extra.chapter)?extra.chapter:'';
  const chapterPath=!kind&&chapter?'chapters/'+chapter.toLowerCase()+'/':'';
  const u=new URL('https://www.justmockai.com/'+id+'-progress/'+(kind?routes[kind]+'/':chapterPath));
  for(const key of ['chapter','q','status','videoStatus'])if(typeof extra[key]==='string'&&extra[key]&&!(key==='chapter'&&chapterPath))u.searchParams.set(key,extra[key]);
  const safe=progressParams(u);safe.delete('progress');safe.delete('kind');if(chapterPath)safe.delete('chapter');return '.'+u.pathname+(safe.size?'?'+safe:'');
 }
 function validProgressChapter(id,chapter){return id==='nursing'?publicChapters.has(chapter):id==='ssc'&&/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(chapter)&&chapter.length<=80;}
 function progressView(url){
  const project='/aiims-norcet-staff-nurse-resources/',path=url.pathname,relative=path.startsWith(project)?'/'+path.slice(project.length):path;
  const chapterMatch=/^\/(nursing|ssc)-progress\/chapters\/([a-z0-9]+(?:-[a-z0-9]+)*)(?:\/index\.html|\/)?$/.exec(relative);
  if(chapterMatch){const family=chapterMatch[1],slug=chapterMatch[2],chapter=family==='nursing'?[...publicChapters].find(id=>id.toLowerCase()===slug):slug;if(!chapter||!validProgressChapter(family,chapter))return null;return {view:'progress',family,path:'/'+family+'-progress/chapters/'+slug+'/',kind:'',chapter};}
  const match=/^\/(nursing|ssc)-progress(?:\/(mocks|practice|previous-year|theory|videos|other|all-resources))?(?:\/index\.html|\/)?$/.exec(relative);
  if(!match)return null;
  const kinds={mocks:'mock',practice:'mcq','previous-year':'pyq',theory:'theory',videos:'videos',other:'other','all-resources':'all'};
  if(match[1]==='ssc'&&match[2]&&!['mocks','practice','previous-year'].includes(match[2]))return null;
  return {view:'progress',family:match[1],path:'/'+match[1]+'-progress/'+(match[2]?match[2]+'/':''),kind:kinds[match[2]]||''};
 }
 function progressParams(url){
  const view=progressView(url);if(!view)return null;
  const p=new URLSearchParams({progress:'1'});if(view.kind&&view.kind!=='all')p.set('kind',view.kind);
  if(view.chapter)p.set('chapter',view.chapter);
  for(const name of ['chapter','q','status','videoStatus'])if(url.searchParams.getAll(name).length===1&&!(name==='chapter'&&view.chapter)){const v=url.searchParams.get(name);if(name==='chapter'&&validProgressChapter(view.family,v)||name==='q'&&v.length<=150||name==='status'&&['not-started','active','done'].includes(v)||name==='videoStatus'&&['all','pending','done'].includes(v))p.set(name,v);}
  return p;
 }
 function nativeNursingLibrary(path){
  const project='/aiims-norcet-staff-nurse-resources/';
  const relative=path.startsWith(project)?'/'+path.slice(project.length):path;
  return (/^\/nursing(?:\/index\.html|\/)?$/.test(relative)||/^\/study-directory(?:\.html)?\/?$/.test(relative))?{view:'library',path:'/nursing/'}:null;
 }
 function libraryParams(url){
  if(!nativeNursingLibrary(url.pathname))return null;
  const p=new URLSearchParams({library:'1'});
  if(url.searchParams.getAll('q').length===1)p.set('q',url.searchParams.get('q').slice(0,150));
  return p;
 }
 function nativeNorcetMock(path){
  const project='/aiims-norcet-staff-nurse-resources/';
  const relative=path.startsWith(project)?'/'+path.slice(project.length):path;
  const canonical=relative.endsWith('/index.html')?relative.slice(0,-'index.html'.length):relative;
  if(canonical==='/norcet/mock-tests/')return {view:'mocks',path:canonical};
  const special=/^\/norcet\/mock-tests\/(norcet-mains-new-year-2027-special)\/(result\/)?$/.exec(canonical);
  if(special)return {view:'mocks',path:canonical,paperId:special[1],result:Boolean(special[2])};
  const match=/^\/norcet\/mock-tests\/((?:prelims-)?mock-(?:0[0-9][0-9]|100))\/(result\/)?$/.exec(canonical);
  return match&&Number(match[1].slice(-3))>0?{view:'mocks',path:canonical,paperId:match[1],result:Boolean(match[2])}:null;
 }
 function masterPublicId(record){
  if(record?.format==='nursing-json-v1'&&record.profile==='norcet-mains-practice'&&record.paperId==='norcet-mains-new-year-2027-special'&&record.path==='Mock-Tests/norcet-mains-new-year-2027-special-v1.json'&&record.number===null&&record.archived!==true)return record.paperId;
  if(!record||record.archived===true||!Number.isSafeInteger(record.number)||record.number<1||record.number>100||typeof record.path!=='string')return null;
  const mains=record.profile==='norcet-mains-practice',prelims=record.profile==='norcet-prelims-practice';
  const json=record.format==='nursing-json-v1'&&mains?/^Mock-Tests\/norcet-mains-(\d{3})-v1\.json$/.exec(record.path):null;
  if(record.format==='nursing-json-v1')return json&&Number(json[1])===record.number?'mock-'+json[1]:null;
  const match=mains?/^Mock-Tests\/NORCET-Mains-Test-Series-(\d{3})-160(?:-v(?:[2-9]|[1-9]\d))?\.md$/.exec(record.path):prelims?/^Mock-Tests\/NORCET-12-Staff-Nurse-Test-Series-(\d{3})-100\.md$/.exec(record.path):null;
  return match&&Number(match[1])===record.number?(mains?'mock-':'prelims-mock-')+String(record.number).padStart(3,'0'):null;
 }
 function masterPublicHref(record,result=false){const id=masterPublicId(record);return id?'./norcet/mock-tests/'+id+'/'+(result?'result/':''):'./norcet/mock-tests/';}
 function sscMockHref(series,mock=null,result=false){
  if(typeof series!=='string'||!/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(series)||series.length>80)return null;
  if(mock===null)return './ssc/mock-tests/'+series+'/';
  if(isReservedSpecialMock(mock)){
   if(reservedSpecialMocks[mock]!==series||series==='norcet-mains-practice')return null;
   return './ssc/mock-tests/'+mock+'/'+(result?'result/':'');
  }
  if(typeof mock!=='string'||!mock.startsWith(series+'-mock-')||!/^[0-9]{2,3}$/.test(mock.slice((series+'-mock-').length)))return null;
  return './ssc/mock-tests/'+mock+'/'+(result?'result/':'');
 }
 // Native shells use depth-relative bases before JS. Freeze that validated
 // root before a same-document history URL changes depth, preserving assets
 // and GitHub Pages project-prefix behavior.
 function writeRoute(relative,state,push=false){
  try{
   const d=global.document,target=new URL(relative,d.baseURI);
   if(target.origin!==global.location.origin)return false;
   if(target.pathname!==global.location.pathname){const root=d.baseURI,existing=d.querySelector('base');
    if(existing)existing.href=root;else{const base=d.createElement('base');base.href=root;d.head.prepend(base)}}
   global.history[push?'pushState':'replaceState'](state,'',target.href);return true;
  }catch{return false}
 }
 const sscAttemptKey='justmockSSCSelection';
 function sscAttemptSelection(){const s=global.history?.state?.[sscAttemptKey];return s&&typeof s==='object'?s:null}
 function sscAttemptState(a){return {profileId:a.profileId,mockId:a.mockId,attemptId:a.id,mockVersion:a.mockVersion,completed:a.completedAt!==null}}
 function writeSSCUnavailable(relative,series,mock,explicit){const state=global.history?.state;return writeRoute(relative,explicit?{...(state&&typeof state==='object'?state:{}),[sscAttemptKey]:{profileId:series,mockId:mock,unavailable:true}}:null)}
 function sscSavedHref(series,mock,result=false){return './ssc/mock-tests/saved/?'+new URLSearchParams({series,mock,...(result?{result:'1'}:{})}).toString()}
 function sscAttemptHref(a,known=false){const native=nativeSSC(new URL(global.location.href).pathname);const current=native?.paperId===a.mockId&&native?.series===a.profileId;return (known||current)&&sscMockHref(a.profileId,a.mockId,a.completedAt!==null)||sscSavedHref(a.profileId,a.mockId,a.completedAt!==null)}
 function writeSSCAttempt(a,push=false,known=false){return writeRoute(sscAttemptHref(a,known),{[sscAttemptKey]:sscAttemptState(a)},push)}
 function bindSSCAttemptLink(anchor,a,known=false){anchor.href=sscAttemptHref(a,known);anchor.addEventListener('click',event=>{if(event.defaultPrevented||event.button!==0||event.metaKey||event.ctrlKey||event.shiftKey||event.altKey)return;if(writeSSCAttempt(a,true,known)){event.preventDefault();global.location.reload()}});return anchor}

 // Version-specific, reversible public aliases. Unlike masterPublicId,
 // these preserve historical source identity even after another revision.
 function masterPathAlias(path){
  if(typeof path!=='string')return null;
  if(path==='Mock-Tests/norcet-mains-new-year-2027-special-v1.json')return 'json-mains-new-year-2027-special-v1';
  const json=/^Mock-Tests\/norcet-mains-(\d{3})-v(1)\.json$/.exec(path);
  if(json&&Number(json[1])>=1&&Number(json[1])<=100)return 'json-mains-'+json[1]+'-v'+json[2];
  const mains=/^Mock-Tests\/NORCET-Mains-Test-Series-(\d{3})-160(?:-v([2-9]|[1-9]\d))?\.md$/.exec(path);
  if(mains)return 'mains-'+mains[1]+'-v'+(mains[2]||'1');
  const prelims=/^Mock-Tests\/NORCET-12-Staff-Nurse-Test-Series-(\d{3})-100\.md$/.exec(path);
  return prelims?'prelims-'+prelims[1]+'-v1':null;
 }
 function masterAliasSource(alias){
  if(typeof alias!=='string')return null;
  if(alias==='json-mains-new-year-2027-special-v1')return 'Mock-Tests/norcet-mains-new-year-2027-special-v1.json';
  const json=/^json-mains-(\d{3})-v(1)$/.exec(alias);
  if(json){const path='Mock-Tests/norcet-mains-'+json[1]+'-v'+json[2]+'.json';return masterPathAlias(path)===alias?path:null}
  const mains=/^mains-(\d{3})-v(1|[2-9]|[1-9]\d)$/.exec(alias),prelims=/^prelims-(\d{3})-v1$/.exec(alias);
  const path=mains?'Mock-Tests/NORCET-Mains-Test-Series-'+mains[1]+'-160'+(mains[2]==='1'?'':'-v'+mains[2])+'.md':prelims?'Mock-Tests/NORCET-12-Staff-Nurse-Test-Series-'+prelims[1]+'-100.md':null;
  return path&&masterPathAlias(path)===alias?path:null;
 }
 function resolve(url,preference='all'){
  const progress=progressView(url);if(progress)return {id:progress.family,view:'progress',explicit:null,legacy:false,native:progress};
  const library=nativeNursingLibrary(url.pathname);
  if(library)return {id:'nursing',view:'library',explicit:null,legacy:false,native:library};
  const study=global.SarkariPeStudyRoutes;if(study?.nativeNamespace(url.pathname))return {id:'nursing',view:'reader',explicit:null,legacy:false,native:{view:'reader',path:study.nativeRoute(url.pathname),chapterOverview:study.isOverviewRoute?.(url.pathname)===true}};
  const nursingMock=nativeNorcetMock(url.pathname);
  if(nursingMock)return {id:'nursing',view:'mocks',explicit:null,legacy:false,native:nursingMock};
  const railway=global.JustMockAIRailwayRoutes?.native(url.pathname);if(railway)return {id:'railway',view:railway.view,explicit:null,legacy:false,native:railway};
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
  if(id==='nursing'&&view==='library'&&Object.keys(extra).every(k=>k==='q')){const q=typeof extra.q==='string'?extra.q.slice(0,150):'';return './nursing/'+(q?'?q='+encodeURIComponent(q):'')}
  if(id==='railway'&&Object.keys(extra).length===0&&['home','mocks'].includes(view))return view==='home'?'./railway/':'./railway/mock-tests/';
  if(id==='railway'&&view==='mocks'&&Object.keys(extra).every(k=>['series','mock','result'].includes(k))&&extra.series&&extra.mock){const path=global.JustMockAIRailwayRoutes?.paper(extra.series,extra.mock,extra.result===true);if(path)return path;}
  if(id==='ssc'&&view==='home'&&Object.keys(extra).length===0)return './ssc/';
  if(id==='ssc'&&view==='mocks'&&Object.keys(extra).length===0)return './ssc/mock-tests/';
  if(id==='ssc'&&view==='mocks'&&Object.keys(extra).every(k=>['series','mock','result'].includes(k))&&extra.series){const route=sscMockHref(extra.series,extra.mock??null,extra.result===true);if(route)return route;}
  if(id==='ssc'&&view==='library'&&Object.keys(extra).every(key=>key==='chapter'||key==='topic')&&/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(extra.chapter||'')&&(!extra.topic||/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(extra.topic))){
   const p=new URLSearchParams();if(/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(extra.topic||''))p.set('topic',extra.topic);
   return './ssc/chapters/'+extra.chapter+'/'+(p.size?'?'+p.toString():'');
  }
  const q=new URLSearchParams({exam:id});
  if(id==='all'&&view==='library')view='home';
  if(id==='nursing'&&view==='mocks')return './norcet/mock-tests/';
  if(['nursing','ssc'].includes(id)&&view==='progress'&&Object.keys(extra).length===0)return progressHref(id);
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
   if(selection.native.view==='progress'||(selection.native.view==='reader'&&!selection.native.chapterOverview)||selection.native.paperId||selection.native.series||url.search||url.pathname!==selection.native.path){let robots=head.querySelector('meta[name="robots"]');if(!robots){robots=d.createElement('meta');robots.name='robots';head.append(robots);}robots.content='noindex, follow';}
   return;
  }
  const p=url.searchParams,origin='https://www.justmockai.com',privateViews=['progress','metrics','saved','resume'];
  const pending=Boolean(family(selection.id)&&!family(selection.id).available);
  const privateView=privateViews.includes(selection.view);
  let canonical=new URL(selection.id==='nursing'?'/':'/exams',origin);
  const chapterLanding=selection.view==='reader'?overviewCanonical(global.SarkariPeStudyRoutes?.sourceFromParams(p)||p.get('doc')):null;
  const privateReader=selection.view==='reader'&&!chapterLanding;
  if(chapterLanding)canonical=new URL(chapterLanding,origin);
  else if(selection.view==='reader'){canonical=new URL(readerLandingCanonical(global.SarkariPeStudyRoutes?.sourceFromParams(p)||p.get('doc')),origin);}
  else{
   if(selection.id==='nursing'&&selection.view==='library')canonical=new URL('/nursing/',origin);
   else if(selection.id==='railway'&&selection.view==='home')canonical=new URL('/railway/',origin);
   else if(selection.id==='railway'&&selection.view==='mocks')canonical=new URL('/railway/mock-tests/',origin);
   else if(selection.id==='ssc'&&selection.view==='home')canonical=new URL('/ssc/',origin);
   else if(selection.id==='ssc'&&selection.view==='mocks'&&!['series','mock','attempt'].some(key=>p.has(key)))canonical=new URL('/ssc/mock-tests/',origin);
   else {canonical.searchParams.set('exam',selection.id);if(selection.view!=='home'&&pages.includes(selection.view)&&!privateView)canonical.searchParams.set(selection.view,'1');}
  }
  // An unpublished family is a filter/workspace, not a distinct search landing.
  if(pending)canonical=new URL('/exams?exam=all',origin);
  let link=head.querySelector('link[rel="canonical"]');if(!link){link=d.createElement('link');link.rel='canonical';head.append(link);}link.href=canonical.href;
  let robots=head.querySelector('meta[name="robots"]');
  if(selection.id==='railway'||selection.id==='ssc'||pending||privateView||privateReader||selection.view==='library'||selection.view==='mocks'){if(!robots){robots=d.createElement('meta');robots.name='robots';head.append(robots);}robots.content='noindex, follow';}
  const socialUrl=head.querySelector('meta[property="og:url"]');if(socialUrl)socialUrl.content=canonical.href;
  // The static public hub JSON-LD describes only that hub, not personal,
  // reader, test-session or provisional SSC routes sharing the HTML shell.
  if(selection.view!=='home'||selection.id==='ssc'||selection.id==='railway'||pending){
   for(const tag of head.querySelectorAll('script[type="application/ld+json"]'))tag.remove();
  }
  const desc=head.querySelector('meta[name="description"]');
  if(desc&&selection.id==='ssc')desc.content=pending?'Explore upcoming SSC exam preparation on JustMockAI. SSC study resources are being prepared.':'Prepare for SSC exams on JustMockAI. Browse reviewed practice questions and currently published mock tests.';
  else if(desc&&selection.id==='railway')desc.content='Free Railway RRB Group D 2027 preparation using the prior CEN 09/2025 CBT pattern; check each paper for availability.';
  else if(desc&&selection.id==='all')desc.content='Free SSC, NORCET, Staff Nurse and Railway Group D preparation. Explore exam-pattern mock tests, detailed answer explanations and independent study tools.';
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
  if(entry==='shared'&&selection.id==='railway'&&!selection.native&&selection.explicit==='railway'&&p.getAll('exam').length===1&&p.getAll('mocks').length<2&&[...p.keys()].every(k=>['exam','mocks'].includes(k))&&(!p.has('mocks')||p.get('mocks')==='1')&&['home','mocks'].includes(selection.view)){const target=new URL(href('railway',selection.view),global.document.baseURI);target.hash=url.hash;global.location.replace(target.href);return selection;}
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
    if(selection.id==='ssc'){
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
 global.SarkariPeExams=Object.freeze({families,displayOrder,cycleConfig,preparationLabel,norcetPrelimsDays,preferenceKey,family,valid,getPreference,setPreference,resolve,viewOf,href,libraryParams,chapterStudyInventory,progressHref,progressView,progressParams,masterPublicId,masterPublicHref,isReservedSpecialMock,sscMockHref,sscSavedHref,writeRoute,writeSSCUnavailable,sscAttemptSelection,sscAttemptHref,writeSSCAttempt,bindSSCAttemptLink,masterPathAlias,masterAliasSource,routeParams,boot,earlyHomeInventory:()=>earlyHomeInventory,mountStartup,beginStartupWork,afterStartup,finishStartup,mountSwitcher,bindNursingHome});
})(typeof window==='undefined'?globalThis:window);
