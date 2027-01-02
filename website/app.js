'use strict';
const index='Chapters/NORCET-Full-Chapter-Index.md';
const $=id=>document.getElementById(id),nativeLibraryParams=window.SarkariPeExams?.libraryParams?.(new URL(location.href)), nativeProgressParams=window.SarkariPeExams?.progressParams?.(new URL(location.href)), params=nativeProgressParams||nativeLibraryParams||new URLSearchParams(location.search), path=nativeProgressParams||nativeLibraryParams?null:window.SarkariPeStudyRoutes.sourceFromURL(new URL(location.href),document)||(window.SarkariPeStudyRoutes.nativeNamespace(location.pathname)||params.has('study')?'invalid':params.get('doc'));
// Preserve legacy Library bookmarks without scrolling the Home page.
if(!nativeProgressParams&&!nativeLibraryParams&&!path&&!params.has('progress')&&!params.has('metrics')&&location.hash==='#library'){params.set('library','1');const u=new URL(location.href);u.search=params.toString();u.hash='';history.replaceState(history.state,'',u.href)}
// Legacy bookmarked Home links now open the independent Saved workspace.
if(!path&&params.get('progress')!=='1'&&params.get('metrics')!=='1'&&!params.has('library')&&!params.has('resume')&&location.hash==='#bookmarks'){params.set('saved','1');const u=new URL(location.href);u.search=params.toString();u.hash='';history.replaceState(history.state,'',u.href)}
const standalone=!path&&params.get('progress')!=='1'&&params.get('metrics')!=='1';
const libraryPage=standalone&&params.get('library')==='1',savedPage=standalone&&!libraryPage&&params.get('saved')==='1',resumePage=standalone&&!libraryPage&&!savedPage&&params.get('resume')==='1';
function safe(p){return typeof p==='string'&&p.startsWith('Chapters/')&&!/[?#%\\\u0000-\u001f]/.test(p)&&!p.split('/').some(x=>x==='..'||x==='.')}
function route(p,hash=''){const known=learnerLinkCatalog?.directories;const clean=String(p).replace(/\/$/,'');const present=!known||(p.endsWith('/')?Array.isArray(known[clean]):(known[clean.slice(0,clean.lastIndexOf('/'))]||[]).some(f=>f.path===p));return present&&window.SarkariPeStudyRoutes.validSource(p)?window.SarkariPeStudyRoutes.nativeHref(p,hash):'./?library=1&unavailable=1';}
async function read(p){
 if(!safe(p)||!/\.md$/i.test(p))throw Error('Invalid study source path');
 const url='./source-cache/'+encodeRepoPath(p);let failure;
 for(let attempt=0;attempt<3;attempt++){
  let res;try{res=await fetch(url,{cache:'no-cache'});if(res.ok)return await res.text()}catch(e){failure=e}
  if(res&&!res.ok){failure=Error('Source unavailable ('+res.status+') for '+p);if(res.status!==429&&res.status<500)throw failure}
  if(attempt<2)await new Promise(resolve=>setTimeout(resolve,350*(attempt+1)));
 }
 throw failure||Error('Source unavailable for '+p);
}
// Typed question banks are fetched only for bank routes. Old/missing/stale caches
// fall back to the canonical source; saved question identities never change.
async function fetchStructuredBank(p,md,record){
 if(!safe(p)||!p.endsWith('.md'))return null;
 try{
  const response=await fetch('./question-bank-cache/'+encodeRepoPath(p)+'.json',{cache:'no-cache'});
  if(!response.ok)return null;
  const data=await response.json();
  if(!isCompiledBank(data,p,md))return null;
  if(record&&!pyqRecordVerified(record,data.bank))return null;
  if(md===undefined&&(!record||record.cacheFingerprint!==data.cacheFingerprint))return null;
  return data.bank;
 }catch{return null}
}
async function loadStructuredBank(p,md){
 const record=progressCatalog?.find(r=>r.path===p&&r.slots>0);
 if(record||getResourceMeta(p).slots>0||countSlots(md)>0){
  const compiled=await fetchStructuredBank(p,md,record);
  if(compiled)return compiled;
 }
 return parseBank(md);
}

// This deliberately bounded rollout is independent of learner history and
// cannot be enabled by query parameters, storage, or any remote input.
// Static source pins also allow an exact rollback if the generated bootstrap
// itself is missing or stale during a rolling deployment.
const canonicalPracticePins=Object.freeze({"Chapters/Anatomy-and-Physiology/MCQs/01-Body-Organization-and-Homeostasis-20-MCQs.md":{"sourceSha256":"a3735fa4e77bc5318dd419a1bc1aa866b748e48de65856d8f6cf90d7c5a93559","signature":"f02b9f47-20","slots":20},"Chapters/Endocrine-System/MCQs/12D-Medullary-and-Anaplastic-Thyroid-Cancer-20-MCQs.md":{"sourceSha256":"a8f7fc60d4d2256a8f4a8e88996209420c52ac4cf14af56d790e47abee8c1ee9","signature":"5c142aee-20","slots":20}});
async function readPracticeDocument(p,metrics){
 const pin=Object.hasOwn(canonicalPracticePins,p)?canonicalPracticePins[p]:null;
 if(!pin)return {md:await read(p)};
 const record=metrics?.chapters?.flatMap(c=>c.records||[]).find(r=>r.path===p);
 const completion=progressCatalog?.find(r=>r.path===p);
 if(!record||record.category!=='mcq'||record.slots!==pin.slots||record.scoreable!==pin.slots||record.signature!==pin.signature||!Array.isArray(record.questionKeys)||record.questionKeys.length!==pin.slots||
    !completion||completion.signature!==record.signature||JSON.stringify(completion.questionKeys)!==JSON.stringify(record.questionKeys))
  throw Error('Canonical practice catalog identity unavailable');
 const identity={parseBank,bankSignature,practiceKey,questionDifficulty,countSlots,sourceFingerprint};
 let canonical=null;
 try{
  if(window.JustMockNursingCanonicalIndex&&window.JustMockCanonicalBank&&window.JustMockNursingCanonicalReader){
   const candidate=window.JustMockNursingCanonicalReader.createReader(window.JustMockNursingCanonicalIndex,{adapter:window.JustMockCanonicalBank,identity,baseUrl:document.baseURI,fetcher:window.fetch.bind(window)});
   if(candidate.isSelected(p))canonical=candidate;
  }
 }catch{/* Missing/stale bootstrap may use only the exact static fallback below. */}
 if(canonical){
  const result=await canonical.load(p,record,metrics.sourceCommit);
  if(result?.status==='ready'){
   if(result.legacyPath!==p||bankSignature(result.bank.items)!==pin.signature||result.bank.items.length!==pin.slots||JSON.stringify(result.bank.items.map(practiceKey))!==JSON.stringify(record.questionKeys))
    throw Error('Canonical practice identity mismatch');
   return {md:null,bank:result.bank,presentation:result.presentation,mode:'json'};
  }
 }
 // Original source is never requested on a verified JSON-first normal read.
 // An imported, changed or corrupted fallback cannot create a scored bank.
 const md=await read(p);
 if(!window.crypto?.subtle)throw Error('Legacy source verification unavailable');
 const actual=Array.from(new Uint8Array(await window.crypto.subtle.digest('SHA-256',new TextEncoder().encode(md))),x=>x.toString(16).padStart(2,'0')).join('');
 if(actual!==pin.sourceSha256)throw Error('Legacy source digest mismatch');
 const bank=canonical?await canonical.verifyLegacyFallback(p,record,metrics.sourceCommit,md):parseBank(md);
 if(bank.total!==pin.slots||bank.items.length!==pin.slots||bank.rejected.length||countSlots(md)!==pin.slots||bankSignature(bank.items)!==pin.signature||JSON.stringify(bank.items.map(practiceKey))!==JSON.stringify(record.questionKeys))
  throw Error('Legacy source practice identity mismatch');
 return {md,bank,mode:'legacy-fallback'};
}
function storage(key,value){try{if(value!==undefined)localStorage.setItem(key,value);return localStorage.getItem(key)}catch{return null}}

function node(tag,text,cls){const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n}
function getList(key){try{const v=JSON.parse(storage(key)||'[]');return Array.isArray(v)?v:[]}catch{return []}}
function pretty(s){return s.replace(/\.md$/i,'').replace(/-/g,' ')}
function getMarks(){return getList('nursing-marks-v1').filter(m=>m&&typeof m.path==='string'&&safe(m.path)&&typeof m.stem==='string')}
// Preserve existing order and all future distinct recent paths. Older records
// discarded by previous versions cannot be reconstructed.
function readRecentRecords(){const seen=new Set();return getList('nursing-recent-v1').filter(m=>m&&typeof m.path==='string'&&safe(m.path)&&!seen.has(m.path)&&seen.add(m.path))}
function getRecent(){return readRecentRecords().filter(m=>!isLearnerHiddenDoc(m.path))}
function remember(p){storage('nursing-last',p);if(!safe(p))return;const recent=readRecentRecords();storage('nursing-recent-v1',JSON.stringify([recent.find(m=>m.path===p)||{path:p},...recent.filter(m=>m.path!==p)]))}
let recentStudyPage=0;
function themeUI(t){document.documentElement.dataset.theme=t;$('theme').textContent=t==='dark'?'☀ Light':'◐ Dark';$('theme').setAttribute('aria-label',t==='dark'?'Switch to light theme':'Switch to dark theme')}
const themePresets=window.SarkariPeThemes;
if(typeof themePresets?.mount==='function'){
 // The React shell mounts its own control. Use this fallback only if the original static button remains.
 const original=$('theme');
 if(original?.tagName==='BUTTON'){const host=node('span');host.id='theme';host.className='theme-picker-slot';original.replaceWith(host);themePresets.mount(host)}
}else{
 themeUI(storage('nursing-theme')==='dark'?'dark':'light');
 $('theme').onclick=()=>{const t=document.documentElement.dataset.theme==='dark'?'light':'dark';themeUI(t);storage('nursing-theme',t)};
}
function updateNavigation(){
 const active=params.get('progress')==='1'?'progress-link':params.get('metrics')==='1'?'metrics-link':path||libraryPage?'library-link':savedPage?'saved-link':resumePage?'resume':location.hash==='#bookmarks'?'saved-link':'home-link';
 for(const a of document.querySelectorAll('.topbar nav a')){if(a.id===active)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')}
}
updateNavigation();addEventListener('hashchange',updateNavigation);
function initReadingTools(){
 const focus=$('focus-study'),size=$('reading-size'),body=document.body;
 let returnScroll=0;
 const apply=value=>{
  if(value===body.classList.contains('focus-study'))return;
  if(value)returnScroll=window.scrollY;
  body.classList.toggle('focus-study',value);focus.setAttribute('aria-pressed',String(value));focus.textContent=value?'Exit focus mode':'Focus mode';focus.setAttribute('aria-label',focus.textContent);focus.title=focus.textContent;
  if(document.querySelector('#practice[data-view="practice"]'))requestAnimationFrame(()=>window.scrollTo({top:value?0:returnScroll,behavior:'instant'}));
 };
 apply(false);focus.onclick=()=>apply(focus.getAttribute('aria-pressed')!=='true');
 const saved=storage('nursing-reading-size');size.value=['normal','large','extra'].includes(saved)?saved:'normal';
 const resize=()=>{body.dataset.readingSize=size.value;storage('nursing-reading-size',size.value)};resize();size.onchange=resize;
 addEventListener('keydown',e=>{if(e.key==='Escape'&&body.classList.contains('focus-study')){apply(false);focus.focus()}});
}
initReadingTools();
window.addEventListener('storage',e=>{if(e.key===completionKey||e.key===routineKey||e.key===null||(typeof NursingStreak!=='undefined'&&e.key?.startsWith(NursingStreak.ANSWER_PREFIX)))document.dispatchEvent(new CustomEvent('study-progress-change'));if(e.key==='nursing-marks-v1'||e.key===null){if(!$('home').hidden||savedPage)drawMarks();document.dispatchEvent(new CustomEvent('study-bookmarks-change'))}if(!themePresets&&e.key==='nursing-theme'&&['light','dark'].includes(e.newValue))themeUI(e.newValue)});
window.addEventListener('pageshow',e=>{if(e.persisted){document.dispatchEvent(new CustomEvent('study-progress-change'));if(!$('home').hidden||savedPage)drawMarks();document.dispatchEvent(new CustomEvent('study-bookmarks-change'))}});
// Dedicated resume workspace retains existing last-path storage.
function drawMarks(){const box=$('marks'),marks=getMarks(),search=$('saved-search'),q=search.value.trim().toLowerCase(),matches=marks.filter(m=>(m.stem+' '+knownTitle(m.path)).toLowerCase().includes(q));$('mark-total').textContent=marks.length;$('saved-tools').hidden=!savedPage||!marks.length;const previewCount=$('saved-panel-count');if(previewCount)previewCount.textContent=marks.length?marks.length.toLocaleString('en-IN')+' saved':'';$('saved-count').textContent=matches.length+' of '+marks.length+' saved questions';box.replaceChildren();if(!matches.length){box.append(node('div',marks.length?'No saved questions match your search.':'No bookmarks yet. Save important questions during practice.','empty-state'));return}for(const m of (savedPage?matches:matches.slice(0,3))){const row=node('div',undefined,'mark-row'),wrap=node('div',undefined,'saved-question-copy'),a=node('a',m.stem),b=node('button','Remove');a.href=route(m.path,'&question='+encodeURIComponent(m.stem));const practice=node('a','Practise saved question →','saved-practice-link');practice.href=route(m.path,'&question='+encodeURIComponent(m.stem)+'&session=saved');const chapter=pretty(m.path.split('/')[1]||'Library'),meta=node('div',undefined,'saved-card-meta');meta.append(node('span',chapter,'saved-chapter'));if(savedPage)meta.append(node('small',knownTitle(m.path),'saved-resource'));a.classList.add('saved-stem');wrap.append(meta,a);if(savedPage)wrap.append(practice);b.type='button';b.setAttribute('aria-label','Remove saved question: '+m.stem);b.onclick=()=>{try{localStorage.setItem('nursing-marks-v1',JSON.stringify(marks.filter(x=>x.path!==m.path||x.stem!==m.stem)));drawMarks()}catch{b.textContent='Could not save'}};row.append(wrap);if(savedPage)row.append(b);box.append(row)}}
$('saved-search').oninput=drawMarks;
// Shared collapsed search control; retain original input and filter state.
function mountInlineSearch(input,container){
 const bar=node('div',undefined,'inline-search-bar'),button=node('button','Filter items','panel-icon inline-search-toggle');button.type='button';const field=container||input,iconOnly=Boolean(field.closest('.compact-index'));if(iconOnly)bar.classList.add('compact-index-filter-control');field.before(bar);bar.append(button);
 function set(open){field.hidden=!open;button.setAttribute('aria-expanded',String(open));button.setAttribute('aria-label',open?'Hide search':'Show search');button.textContent=iconOnly?(open?'×':'⌕'):(open?'Hide filter':'Filter items');if(open)input.focus()}
 set(false);button.onclick=()=>set(field.hidden);input.addEventListener('keydown',e=>{if(e.key==='Escape'){e.preventDefault();set(false);button.focus()}})
}
mountInlineSearch($('saved-search'),$('saved-search').closest('label'));
function mountResponsiveDisclosures(){
 const narrow=matchMedia('(max-width:700px)');
 const adapt=()=>{const more=$('nav-more');if(more)more.open=false};
 adapt();narrow.addEventListener('change',adapt);
 document.addEventListener('click',e=>{const more=$('nav-more');if(more&&e.target.closest('#nav-more a'))more.open=false});
 document.addEventListener('pointerdown',e=>{const more=$('nav-more');if(more?.open&&!more.contains(e.target))more.open=false});
 document.addEventListener('keydown',e=>{const more=$('nav-more');if(e.key==='Escape'&&more?.open){more.open=false;more.querySelector('summary').focus()}});
}
// Presentation-only disclosures preserve keyboard access and nested state.
function mountCompactPanels(){
 const mobile=matchMedia('(max-width:600px)'),searchButton=$('library-search-toggle'),libraryButton=$('library-panel-toggle'),filters=$('library-filters'),results=$('library-results');
 function setPanel(button,region,open,show,hide){region.hidden=!open;button.setAttribute('aria-expanded',String(open));button.setAttribute('aria-label',open?hide:show)}
 function setSearch(open,focus=false){setPanel(searchButton,filters,open,'Show chapter search and filters','Hide chapter search and filters');if(open){setLibrary(true);if(focus)$('search').focus()}}
 function setLibrary(open){setPanel(libraryButton,results,open,'Expand chapter library','Collapse chapter library');if(!open)setPanel(searchButton,filters,false,'Show chapter search and filters','Hide chapter search and filters')}
 function revealAnchor(){if(location.hash==='#bookmarks')$('saved-panel').open=true;if(location.hash==='#daily-study')$('daily-panel').open=true;if(libraryPage)setLibrary(true)}
 setSearch(false);
 if(libraryPage&&params.get('q')){$('search').value=params.get('q').slice(0,150);setSearch(true)}
 searchButton.addEventListener('click',()=>setSearch(filters.hidden,true));
 libraryButton.addEventListener('click',()=>setLibrary(results.hidden));
 filters.addEventListener('keydown',e=>{if(e.key==='Escape'){setSearch(false);searchButton.focus()}});
 addEventListener('hashchange',revealAnchor);document.addEventListener('click',e=>{const a=e.target.closest('a[href="#bookmarks"],a[href="#daily-study"]');if(a){if(a.hash==='#bookmarks')$('saved-panel').open=true;if(a.hash==='#daily-study')$('daily-panel').open=true}});
 revealAnchor();
}
// Keep progress filters out of the mobile reading flow until requested.
function mountProgressFilterIcon(){
 const mobile=matchMedia('(max-width:600px)'),button=$('progress-filter-toggle'),panel=$('progress-filter-panel');
 if(!button||!panel)return;
 const sync=()=>{button.setAttribute('aria-expanded',String(panel.open));button.setAttribute('aria-label',panel.open?'Hide progress filters':'Show progress filters')};
 const adapt=()=>{panel.open=false;sync()};
 adapt();mobile.addEventListener('change',adapt);panel.addEventListener('toggle',sync);
 button.addEventListener('click',()=>{panel.open=!panel.open;sync()});
 panel.addEventListener('keydown',e=>{if(e.key==='Escape'&&panel.open){e.preventDefault();panel.open=false;sync();button.focus()}});
 $('progress-page').addEventListener('click',e=>{if(e.target.closest('#clear-progress')&&!panel.open)button.focus()});
}
// The Metrics filter uses the same icon interaction as Progress at every width.
function mountMetricsFilterIcon(){
 const button=$('metrics-filter-toggle'),panel=$('metrics-filter-panel');if(!button||!panel)return;
 const sync=()=>{button.setAttribute('aria-expanded',String(panel.open));button.setAttribute('aria-label',panel.open?'Hide resource filters':'Show resource filters')};
 const set=open=>{panel.open=open;sync()};set(false);
 button.addEventListener('click',()=>set(!panel.open));panel.addEventListener('toggle',sync);
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&panel.open&&!$('metrics').hidden){e.preventDefault();set(false);button.focus()}});
 window.addEventListener('pageshow',e=>{if(e.persisted)set(false)});
}
 // Mobile reader chrome: move the existing controls, never clone stateful inputs.
function mountMobileReader(){
 if(!path)return;
 const mobile=matchMedia('(max-width:600px)'),head=document.querySelector('.reader-head'),aside=$('reader-aside'),sections=$('reader-sections-panel'),outline=aside.querySelector('.outline-card'),tools=$('reading-tools-panel'),focus=$('focus-study'),locationBar=document.querySelector('.reading-location'),toolbar=document.querySelector('#reader > .toolbar');
 outline.id='reader-outline-panel';
 const controls=node('div',undefined,'mobile-reader-controls');controls.setAttribute('role','group');controls.setAttribute('aria-label','Reader controls');head.insertBefore(controls,$('reader-title'));
 const panels=[sections,outline,tools],icons=['M3 5h18v14H3zM3 10h18M10 10v9','M4 6h2m3 0h11M4 12h2m3 0h11M4 18h2m3 0h11','M4 6h16M7 12h10M10 18h4'],names=['Chapter sections','On this page','Reading tools'];
 const buttons=panels.map((panel,i)=>{
  const b=node('button',undefined,'panel-icon reader-panel-toggle');b.type='button';b.id='reader-panel-toggle-'+i;b.setAttribute('aria-controls',panel.id);b.title=names[i];
  const svg=document.createElementNS('http://www.w3.org/2000/svg','svg'),line=document.createElementNS(svg.namespaceURI,'path');svg.setAttribute('viewBox','0 0 24 24');svg.setAttribute('aria-hidden','true');svg.setAttribute('fill','none');svg.setAttribute('stroke','currentColor');svg.setAttribute('stroke-width','2');svg.setAttribute('stroke-linecap','round');svg.setAttribute('stroke-linejoin','round');line.setAttribute('d',icons[i]);svg.append(line);b.append(svg);controls.append(b);return b;
 });
 const originals=new Map();for(const n of [focus,locationBar,toolbar,outline,tools]){const marker=document.createComment('desktop reader position');n.before(marker);originals.set(n,marker)}
 const sync=()=>panels.forEach((p,i)=>{buttons[i].setAttribute('aria-expanded',String(p.open));buttons[i].setAttribute('aria-label',(p.open?'Hide ':'Show ')+names[i].toLowerCase())});
 const close=()=>{panels.forEach(p=>p.open=false);sync()};
 function adapt(){
  if(mobile.matches){
   controls.prepend(focus);focus.classList.add('panel-icon');head.append(outline,tools);sections.querySelector('.study-panel-body').prepend(toolbar,locationBar);close();
  }else{
   for(const [n,marker] of originals)marker.after(n);
   focus.classList.remove('panel-icon');sections.open=true;tools.open=true;outline.open=false;sync();
  }
 }
 buttons.forEach((b,i)=>{b.addEventListener('click',()=>{const open=!panels[i].open;close();panels[i].open=open;sync()});panels[i].addEventListener('toggle',sync)});
 focus.addEventListener('click',()=>{if(mobile.matches)close()});
 document.addEventListener('pointerdown',e=>{if(mobile.matches&&!controls.contains(e.target)&&!panels.some(p=>p.contains(e.target)))close()});
 document.addEventListener('keydown',e=>{if(e.key!=='Escape'||!mobile.matches)return;const i=panels.findIndex(p=>p.open);if(i!==-1){close();buttons[i].focus()}});
 mobile.addEventListener('change',adapt);adapt();
 window.addEventListener('pageshow',e=>{if(e.persisted&&mobile.matches)close()});
}
// Collapse only the original pre-question material, retaining its exact nodes and anchors.
function compactMobileBank(content,p){
 if(p.endsWith('/')||/\/README\.md$/i.test(p)||(!/\/(MCQs|Mock-Tests|Previous-Year-Questions|External-Practice-MCQs)\//.test(p)&&!progressCatalog?.some(r=>r.path===p&&r.slots>0)))return;
 const children=[...content.children],first=children.find(e=>e.matches('.pyq-card')||(/^H[2-6]$/.test(e.tagName)&&/^(?:Q(?:uestion)?\s*)?\d+[.):]\s+/i.test(e.textContent.trim())));
 const prefix=first?children.slice(0,children.indexOf(first)):[],details=node('details',undefined,'mobile-bank-context'),footer=node('details',undefined,'bank-supporting-references');
 details.append(node('summary','Exam sources, concept videos and MCQ practice'));footer.append(node('summary','Books, PDFs and supporting references'));
 const records=new Map(),priority={'Exam evidence':0,'Past paper / reported source':1,'Answer key':2,'Concept video':3,'MCQ practice video':4,'Video':5,'Practice questions':6,'Exam information':7,'Textbook / reference':8,'PDF / reference':9,'Original study material':10};
 const clean=t=>String(t||'').replace(/\s+/g,' ').trim();
 function register(href,label,type,note='',question=''){
  let url;try{url=new URL(href,document.baseURI);if(!['https:','http:'].includes(url.protocol))return}catch{return}
  const local=url.origin===location.origin;if(local&&!safe(window.SarkariPeStudyRoutes.sourceFromURL(url)))return;
  const key=url.href,existing=records.get(key);if(existing){if(priority[type]<priority[existing.type]){existing.type=type;existing.label=label||existing.label}if(note)existing.notes.add(note);if(question)existing.questions.add(question);return}
  records.set(key,{url,label:label||url.hostname,type,notes:new Set(note?[note]:[]),questions:new Set(question?[question]:[])});
 }
 function classify(url,label,declared,context){
  const d=clean(declared+' '+label),v=clean(context);
  if(/(^|\.)youtube\.com$|^youtu\.be$|(^|\.)youtube-nocookie\.com$/i.test(url.hostname)){
   if(/mcq|quiz|question.{0,15}(?:practice|answer)|practice.{0,15}question/i.test(d))return 'MCQ practice video';
   if(/concept|lecture|lesson|tutorial|explanation/i.test(d)||/^concept video\s*:/i.test(v))return 'Concept video';
   if(/\bMCQ practice\b/i.test(v)&&!/concept.{0,10}video/i.test(v))return 'MCQ practice video';
   return 'Video';
  }
  if(/answer[ -]?key|final.key/i.test(d+' '+url.pathname))return 'Answer key';
  if(/official (?:recruitment |exam )?booklet|retrieved (?:source|memory.based|question)|question report|reported question|historical source|exam evidence/i.test(d))return 'Exam evidence';
  if(/previous.year|\bpyq\b|memory.based|paper (?:listing|archive)|(?:omr|question|exam) paper|staff nurse exam archive/i.test(d+' '+(window.SarkariPeStudyRoutes.sourceFromURL(url)||'')+' '+url.pathname))return 'Past paper / reported source';
  if(/review questions|practice questions|publisher practice|practice quiz/i.test(d))return 'Practice questions';
  if(/norcet|hprca|staff nurse|exam (?:portal|information|advertisement)/i.test(d))return 'Exam information';
  return /\.pdf$/i.test(url.pathname)?'PDF / reference':'Textbook / reference';
 }
 register(route(p,'&source=1'),'Open study source in the reader','Original study material');
 const structured=new Set(),movedNotes=[];
 // Consume only simple, explicitly labelled reference tables; retain all original notes and question-level evidence.
 for(const t of content.querySelectorAll(':scope > table')){
  const headers=[...t.querySelectorAll('thead th')].map(x=>clean(x.textContent).toLowerCase()),rows=[...t.querySelectorAll('tbody tr')];
  if(headers.length!==3||!['resource type','reference type'].includes(headers[0])||headers[1]!=='source'||headers[2]!=='how to use'||!rows.length||!rows.every(row=>row.cells.length===3&&row.querySelectorAll('a[href]').length===1&&row.cells[1].querySelector('a[href]')&&!row.querySelector('[id],img,details')))continue;
  let heading=t.previousElementSibling;const notes=[];while(heading&&heading.tagName==='P'){notes.unshift(heading);heading=heading.previousElementSibling}
  if(!heading||!/^H[2-6]$/.test(heading.tagName)||!/^notes and references$/i.test(clean(heading.textContent)))continue;
  for(const row of rows){const link=row.cells[1].querySelector('a'),url=new URL(link.href,location.href),type=classify(url,link.textContent,row.cells[0].textContent,'');register(url.href,clean(link.textContent),type,clean(row.cells[2].textContent));structured.add(link)}
  movedNotes.push(heading,...notes);t.remove();
 }
 let current='';
 for(const child of children){
  if(!content.contains(child))continue;
  if(/^H[2-6]$/.test(child.tagName)){const q=clean(child.textContent).match(/^(?:Q(?:uestion)?\s*)?(\d+)[.):]\s+/i);if(q)current='Bank Q'+q[1]}
  for(const link of child.querySelectorAll('a[href]')){
   if(structured.has(link)||link.closest('.pyq-source-links,.pyq-exam-source'))continue;
   const raw=link.getAttribute('href');if(!raw||raw.startsWith('#'))continue;let url;try{url=new URL(link.href,location.href)}catch{continue}
   if(url.origin===location.origin&&!/Previous-Year-Questions\//i.test(window.SarkariPeStudyRoutes.sourceFromURL(url)||''))continue;
   const label=clean(link.textContent),context=clean(link.closest('p,li,td')?.textContent||''),type=classify(url,label,'',context);
   // Only carry explicit evidence annotations; never invent original paper numbers or infer a PYQ match.
   const evidence=/^(?:exam evidence|published exam source)\s*:/i.test(context),note=evidence?context:'';
   const card=link.closest('.pyq-card'),cardLabel=clean(card?.querySelector('.pyq-number')?.textContent||'');
   register(url.href,label,type,note,type==='Exam evidence'||evidence?(cardLabel||current):'');
  }
 }
 // Replace plain reference-only bibliography lines with the consolidated footer table, preserving the heading anchor.
 for(const h of children.filter(e=>content.contains(e)&&/^H[2-6]$/.test(e.tagName)&&/^references$/i.test(clean(e.textContent)))){const para=h.nextElementSibling;if(!para||para.tagName!=='P'||para.id)continue;const links=[...para.querySelectorAll('a[href]')];if(!links.length||!links.every(l=>records.has(l.href)))continue;const clone=para.cloneNode(true);clone.querySelectorAll('a').forEach(l=>l.remove());if(/^[\s·|,;–—-]*$/.test(clone.textContent)){movedNotes.push(h);para.remove()}}
 const table=(items,cls)=>{const t=node('table',undefined,'bank-reference-table '+cls),head=node('thead'),hr=node('tr');for(const label of ['Reference type','Source / link','How to use']){const th=node('th',label);th.scope='col';hr.append(th)}head.append(hr);t.append(head);const body=node('tbody');for(const item of items){const row=node('tr');row.dataset.referenceKind=item.type;const link=node('a',item.label);link.href=item.url.href;if(item.url.origin!==location.origin){link.target='_blank';link.rel='noopener noreferrer'}const cell=node('td');cell.append(link);const description=[...item.questions].length?[...item.questions].join(', ')+' · ':'';row.append(node('td',item.type),cell,node('td',description+([...item.notes].join(' · ')||(item.type==='Past paper / reported source'?'Related exam practice; exact match not established.':item.type==='Exam evidence'?'See original question evidence; not necessarily an official PYQ.':'Supplementary resource.'))));body.append(row)}t.append(body);return t};
 const all=[...records.values()].sort((x,y)=>priority[x.type]-priority[y.type]),top=all.filter(x=>priority[x.type]<8),bottom=all.filter(x=>priority[x.type]>=8);
 details.append(node('p','Exam references and videos are supplementary unless the original question evidence identifies a verified paper and question number.','muted'));
 if(top.length)details.append(table(top,'bank-practice-table'));else details.append(node('p','No exam or video links are documented for this bank yet.','muted'));
 const kept=prefix.filter(e=>content.contains(e)&&!movedNotes.includes(e));details.append(...kept);
 footer.append(...movedNotes,table(bottom,'bank-support-table'));
 if(first)first.before(details);else content.prepend(details);content.append(footer);content.classList.add('compact-mobile-bank');
}
function mountPageWelcome(){
 const header=document.querySelector('.topbar'),locationBar=$('reading-position')?.closest('.reading-location');
 const measure=()=>{document.documentElement.style.setProperty('--header-offset',Math.ceil(header?.getBoundingClientRect().height||0)+'px');document.documentElement.style.setProperty('--location-offset',Math.ceil(locationBar?.closest('.reader-head')?0:(locationBar?.getBoundingClientRect().height||0))+'px')};
 measure();if(typeof ResizeObserver!=='undefined'){const observer=new ResizeObserver(measure);if(header)observer.observe(header);if(locationBar)observer.observe(locationBar)}
 function welcome(){const now=new Date(),hour=now.getHours(),greeting=hour<12?'Good morning':hour<17?'Good afternoon':'Good evening';const date=now.toLocaleDateString('en-IN',{weekday:'long',day:'numeric',month:'long',year:'numeric'});if($('welcome-greeting'))$('welcome-greeting').textContent=greeting+'! Ready to learn?';if($('welcome-date')){$('welcome-date').textContent=date;$('welcome-date').dateTime=localDay(now)}}
 welcome();window.addEventListener('focus',welcome);document.addEventListener('visibilitychange',()=>{if(!document.hidden)welcome()});
}
function drawRecent(){const box=$('recent'),recent=getRecent();if(resumePage){const last=storage('nursing-last');if(last&&safe(last)&&!isLearnerHiddenDoc(last)&&!recent.some(x=>x.path===last))recent.unshift({path:last})}$('recent-total').textContent=recent.length;box.replaceChildren();if(!recent.length){box.append(node('div','Your recently opened study resources will appear here. Start by exploring a chapter.','empty-state'));return}const info=historyPageInfo(recent.length,recentStudyPage);recentStudyPage=info.page;for(const m of recent.slice(info.start,info.end)){const parts=m.path.split('/').filter(Boolean),a=node('a',undefined,'recent-card');a.href=route(m.path);a.append(node('small',pretty(parts[1]||'Library'),'recent-chapter'),node('strong',knownTitle(m.path),'recent-title'));if(!resumePage){const card=node('div',undefined,'recent-entry');a.append(node('span','Resume study →','recent-continue'));card.append(a);box.append(card);continue}const card=resourceCardWithProgress(a,m.path,{count:false});card.classList.add('recent-entry');a.querySelector('[data-role=priority]')?.remove();const type=a.querySelector('[data-role=type]');if(type){if(type.textContent==='Study collection')type.remove();else type.classList.add('resume-resource-type')}if(knownTitle(m.path)===pretty(parts[1]||'Library'))a.querySelector('.recent-chapter')?.remove();
 const scoped=scopedProgressRecords(m.path);if(scoped.length&&!progressCatalog?.some(r=>r.path===m.path)){const status=node('small',undefined,'resume-scope-meta');a.append(status);liveProgressRefresh(()=>{const x=aggregateProgress(scoped,loadCompletion(),loadRoutine());status.hidden=x.percent===0;status.textContent=x.percent?x.label+' · '+x.percent+'%':'';status.dataset.studyStatus=x.kind},status)}
 const arrow=node('span','→','recent-continue');arrow.setAttribute('aria-hidden','true');a.append(arrow);box.append(card)}const nav=historyPager(info,'recent study',(next,control)=>{recentStudyPage=next;drawRecent();focusHistoryPage(box,control)});if(nav)box.append(nav)}
// Keep the curated ordering; surface every additional published chapter by its original ID.
function completeLibrary(md,metrics){
 const chapters=parseLibrary(md),seen=new Set(chapters.map(c=>c.id));
 const neuroGroup=chapters.find(c=>c.id==='Neurological-System')?.group||'Other study areas';
 for(const c of metrics?.chapters||[]){
  if(!/^[A-Za-z0-9-]+$/.test(c.id)||seen.has(c.id))continue;
  chapters.push({id:c.id,name:c.id==='Nervous-System'?'Nervous System (legacy)':c.name||pretty(c.id),group:c.id==='Nervous-System'?neuroGroup:'Additional study resources'});
  seen.add(c.id);
 }
 return chapters;
}
function parseLibrary(md){const out=[],seen=new Set();let group='Other study areas';for(const line of md.split('\n')){const heading=line.match(/^## Workstream\s+\d+\s+[—–-]\s+(.+)$/);if(heading){group=heading[1].trim();continue}const m=line.match(/^\| \[([^\]]+)\]\(([A-Za-z0-9-]+)\/README\.md\)/);if(m&&!seen.has(m[2])){seen.add(m[2]);out.push({id:m[2],name:m[1],group})}}return out}
const groupIcons=['✚','♡','⚕','✳','♧','◎','◇','▤'];
const sectionLinks=[['Overview','README.md'],['Theory','Concepts/'],['MCQs','MCQs/'],['Mock tests','Mock-Tests/'],['PYQs','Previous-Year-Questions/'],['External Practice Tests','External-Practice-MCQs/'],['Revision','Revision/']];
const primaryStudyFolders=['MCQs/','Concepts/','Mock-Tests/','Previous-Year-Questions/'];
function chapterStudyLink(chapterId,chapterName,label,folder,{inventory=false,snapshot}={}){const display=folder==='Concepts/'?'Concepts':folder==='Mock-Tests/'?'Chapter mocks':label,l=node('a',display),target='Chapters/'+chapterId+'/'+folder;const kind={'MCQs/':'mcq','Mock-Tests/':'mock','Previous-Year-Questions/':'pyq','Concepts/':'theory','External-Practice-MCQs/':'external','Revision/':'revision'}[folder];l.href=window.SarkariPeStudyRoutes.chapterCategoryHref(chapterId,kind,learnerLinkCatalog)||route(target);l.setAttribute('aria-label',chapterName+' '+(folder==='Mock-Tests/'?'Chapter-wise mock tests':display));l.dataset.studySection=folder.split('/')[0];if(inventory)addInventoryCount(l,target,{compact:true,snapshot});return l}
function availableSections(catalog,id){return sectionLinks.filter(([label,folder])=>!catalog||!folder.endsWith('/')||Object.hasOwn(catalog.directories||{},'Chapters/'+id+'/'+folder.slice(0,-1)))}
async function showPersonalPage(){
 $('home').hidden=true;const isSaved=savedPage,page=$(isSaved?'saved-page':'resume-page'),host=$(isSaved?'saved-page-content':'resume-page-content'),panel=$(isSaved?'saved-panel':'recent-panel');page.hidden=false;host.append(panel);panel.open=true;panel.querySelector('.personal-preview-link')?.remove();document.body.classList.add('personal-workspace');
 document.title=(isSaved?'Saved questions':'Resume study')+' | JustMockAI Nursing';
 if(isSaved){drawMarks();return}
 const metrics=await getMetrics();progressCatalog=completionRecords(metrics);drawRecent();
 window.addEventListener('pageshow',e=>{if(e.persisted)drawRecent()});
}
async function home(){if(libraryPage){$('home').hidden=true;$('library').hidden=false;if(!nativeLibraryParams)document.title='Library | JustMockAI Nursing';if(params.get('unavailable')==='1'){$('library').prepend(node('p','This study resource is currently unavailable. Your saved study history remains intact.','study-panel'));}}else{drawMarks();mountHomePerformance();drawVideoResume()}const [md,catalog,metrics]=libraryPage?await Promise.all([read(index),getCatalog(),getMetrics()]):[null,null,await getHomeDisplayMetrics()];learnerLinkCatalog=catalog||learnerLinkCatalog;progressCatalog=completionRecords(metrics);if(!libraryPage){drawRecent();drawRoutine(metrics,(!metrics||metrics.homeSummary&&hasHomeStudyActivity())?'loading':'ready');drawMarks()}const drawInventoryCounts=metrics=>{if(metrics){const totals=metrics.totals,questionKinds=['mcq','mock','pyq','imported','embedded'];$('mcq-total').textContent=questionKinds.reduce((sum,k)=>sum+Number(totals[k]||0),0).toLocaleString('en-IN');for(const k of questionKinds){const label=Number(totals[k]||0).toLocaleString('en-IN');$('question-count-'+k).textContent=label};const allMocks=metrics.chapters.flatMap(c=>c.records),mock=mockSummary(metrics,allMocks.filter(r=>r.path.includes('/Mock-Tests/'))),mini=mockSummary(metrics,allMocks.filter(r=>!r.path.includes('/Mock-Tests/')));$('mock-total').textContent=mock.tests.toLocaleString('en-IN');$('mock-total-questions').textContent=countPhrase(mock.questions,'question')+(mini.tests?' · '+countPhrase(mini.tests,'mini mock')+' ('+countPhrase(mini.questions,'question')+')':'')}};drawInventoryCounts(metrics);if(!libraryPage){
 let current=metrics,hydrating=null;
 const refresh=()=>{
  if(!current||current.homeSummary&&hasHomeStudyActivity()){
   if(hydrating)return hydrating;
   drawRoutine(current,'loading');
   hydrating=getMetrics().then(full=>{
    if(!full)throw Error('Personal inventory unavailable');
    const records=completionRecords(full);drawInventoryCounts(full);$('theory-total').textContent=theoryRecords(full).length.toLocaleString('en-IN');$('theory-done').textContent=completionSummary(records.filter(r=>r.kind==='theory'),loadCompletion(),loadRoutine()).done+' completed';drawRoutine(full);
    current=full;progressCatalog=records;
   }).catch(()=>{drawRoutine(current,'unavailable',refresh)}).finally(()=>{hydrating=null});
   return hydrating
  }
  drawRoutine(current)
 };
 document.addEventListener('study-progress-change',refresh);
 window.addEventListener('storage',e=>{if(e.key===null||e.key===routineKey||e.key===completionKey)refresh()});
 document.addEventListener('visibilitychange',()=>{if(!document.hidden)refresh()});
 // Release the workspace's Home startup claim before detailed data starts.
 if(!current||current.homeSummary&&hasHomeStudyActivity()){
  if(window.SarkariPeExams?.afterStartup)window.SarkariPeExams.afterStartup(refresh);else requestAnimationFrame(refresh)
 }
}const chapterIndex=md??(typeof metrics?.homeLibraryIndex==='string'&&metrics.homeLibraryIndex?metrics.homeLibraryIndex:await read(index));const chapters=completeLibrary(chapterIndex,metrics),groups=[...new Set(chapters.map(c=>c.group))];$('chapter-total').textContent=chapters.length;const theory=theoryRecords(metrics);$('theory-total').textContent=metrics?theory.length.toLocaleString('en-IN'):'—';const theoryDone=$('theory-done');liveProgressRefresh(()=>{const s=completionSummary((progressCatalog||[]).filter(r=>r.kind==='theory'),loadCompletion(),loadRoutine());theoryDone.textContent=s.done+' completed'},theoryDone);$('group-total').textContent=groups.length;$('mark-total').textContent=getMarks().length;$('recent-total').textContent=getRecent().length;if(!libraryPage)return;for(const g of groups){const o=node('option',g);o.value=g;$('group-filter').append(o)}
 const groupStates=new Map(),cardStates=new Map();
 function draw(){const q=$('search').value.trim().toLowerCase(),g=$('group-filter').value;const filtered=chapters.filter(c=>(!g||c.group===g)&&(c.id+' '+c.name+' '+c.group).toLowerCase().includes(q));$('chapters').replaceChildren();$('count').textContent=filtered.length+' of '+chapters.length+' chapters';$('clear-library').hidden=!q&&!g;if(!filtered.length){$('chapters').append(node('div','No matching chapters. Try a different search or study area.','empty-state'));return}
 const snapshot=readProgressSnapshot(); // One fresh read-only snapshot per synchronous Library draw/search/filter.
 for(const group of groups){const list=filtered.filter(c=>c.group===group);if(!list.length)continue;const area=node('details',undefined,'chapter-group study-panel study-area-panel'),h=node('summary');area.open=Boolean(q||g)||(groupStates.get(group)??true);area.addEventListener('toggle',()=>{if(!q&&!g)groupStates.set(group,area.open)});h.append(node('span',String(groups.indexOf(group)+1).padStart(2,'0'),'group-number'),node('span',group),node('span',countPhrase(list.length,'chapter'),'group-count'));area.append(h);const grid=node('div',undefined,'chapter-grid');for(const c of list){const card=node('div',undefined,'chapter-card'),a=node('a',undefined,'chapter');a.href=route('Chapters/'+c.id+'/README.md');const icon=node('span',groupIcons[groups.indexOf(group)%groupIcons.length],'chapter-icon');icon.setAttribute('aria-hidden','true');const title=node('div');title.append(node('strong',c.name));const priority=chapterPriorityTag(c.id);if(priority)title.append(priority);if(c.id==='Nervous-System')title.append(node('small','Separate legacy study resources','chapter-legacy-note'));a.append(icon,title,node('span','↗','chapter-arrow'));const primary=node('div',undefined,'chapter-links primary-chapter-links'),links=node('div',undefined,'chapter-links');for(const [label,folder] of availableSections(catalog,c.id).slice(1)){const l=chapterStudyLink(c.id,c.name,label,folder,{inventory:true,snapshot});(primaryStudyFolders.includes(folder)?primary:links).append(l)}for(const folder of primaryStudyFolders){const l=[...primary.children].find(a=>a.dataset.studySection===folder.slice(0,-1));if(l)primary.append(l)}const videoHref=window.SarkariPeStudyRoutes.chapterCategoryHref(c.id,'videos',catalog),videoCount=new Set((metrics?.videoCatalog?.[c.id]||[]).filter(v=>validVideoId(v.id)).map(v=>v.id)).size;if(videoHref&&videoCount){const v=node('a','YouTube videos · '+countPhrase(videoCount,'video'));v.href=videoHref;v.dataset.studySection='videos';links.append(v)}const extras=node('details',undefined,'chapter-card-details study-panel');extras.open=cardStates.get(c.id)??false;extras.addEventListener('toggle',()=>{cardStates.set(c.id,extras.open)});const extraSummary=node('summary','More resources & progress');extraSummary.setAttribute('aria-label','Study resources for '+c.name);extras.append(extraSummary);if(links.children.length)extras.append(links);const tracker=chapterCardProgress(c.id,snapshot);if(tracker)extras.append(tracker);card.append(a);if(primary.children.length)card.append(primary);card.append(extras);grid.append(card)}area.append(grid);$('chapters').append(area)}}
 $('search').oninput=draw;$('group-filter').onchange=draw;$('clear-library').onclick=()=>{$('search').value='';$('group-filter').value='';draw();if(!$('library-filters').hidden)$('search').focus();else $('library-search-toggle').focus()};draw()}
// Style explicit difficulty metadata only; preserve clinical content and question identity.
function decorateQuestionDifficulty(target){
 for(const p of target.querySelectorAll('p')){
  if(p.closest('details,.explanation-body,pre,code')||!/^Difficulty\s*:/i.test(p.textContent.trim()))continue;
  const walker=document.createTreeWalker(p,NodeFilter.SHOW_TEXT);
  let text;
  while((text=walker.nextNode())){
   if(text.parentElement.closest('a,code,.difficulty-label'))continue;
   const match=/(?:[🟢🟡🔴]\s*)?\b(Easy|Medium|Difficult|Hard)\b/iu.exec(text.nodeValue);
   if(!match)continue;
   const level=match[1].toLowerCase(),badge=node('span',undefined,'difficulty-label');
   badge.dataset.level=level==='hard'?'difficult':level;
   const icon=node('span',undefined,'difficulty-icon');icon.setAttribute('aria-hidden','true');
   for(let i=0;i<3;i++)icon.append(node('i'));
   badge.append(icon,document.createTextNode(match[1]));
   text.replaceWith(document.createTextNode(text.nodeValue.slice(0,match.index)),badge,document.createTextNode(text.nodeValue.slice(match.index+match[0].length)));break;
  }
 }
}
function decorateQuestionPriority(target){
 for(const p of target.querySelectorAll('p,li')){
  if(p.closest('details,.explanation-body,pre,code')||p.querySelector('[data-role=priority]')||!/(?:^|[·|\n])\s*(?:Editorial\s+)?(?:Priority|Importance)\s*:/i.test(p.textContent.trim()))continue;
  const walker=document.createTreeWalker(p,NodeFilter.SHOW_TEXT);let text,seen=false;
  while((text=walker.nextNode())){
   if(text.parentElement.closest('a,code,.study-tag,.difficulty-label'))continue;
   const raw=text.nodeValue,marker=/(?:Priority|Importance)\s*:/i.exec(raw);
   if(marker)seen=true;if(!seen)continue;
   const offset=marker?marker.index+marker[0].length:0;
   const match=/^\s*(?:[🔴🟠🟡🟢🔵⚪]\s*)?(Most\s+important|Very\s+important|High\s+yield|High|Important|Medium|Foundation|Basic|Low)\b/iu.exec(raw.slice(offset));
   if(!match){if(raw.slice(offset).trim())break;continue}
   const v=match[1].toLowerCase(),level=/^most/.test(v)?'most':/^(?:high|very)/.test(v)?'high':/important|medium/.test(v)?'important':'foundation';const badge=priorityTag(level);
   text.replaceWith(document.createTextNode(raw.slice(0,offset)),badge,document.createTextNode(raw.slice(offset+match[0].length)));break
  }
 }
}
// Display-only cleanup for standalone question-bank readers. Canonical Markdown
// remains untouched for parsing, signatures, attempts, citations and source readback.
function compactRawQuestionMetadata(md){
 let inQuestion=false,beforeOptions=false;
 return String(md).split('\n').map(line=>{
  if(/^#{2,6}\s+(?:Q(?:uestion)?\s*)?\d+[.):]\s+/i.test(line)){inQuestion=true;beforeOptions=true;return line}
  if(/^#{1,6}\s+/.test(line)){inQuestion=false;beforeOptions=false;return line}
  if(!inQuestion||!beforeOptions)return line;
  if(/^\s*(?:[-*]\s+)?(?:\*\*|__)?[A-D][.):](?:\*\*|__)?\s|^\s*<details\b/i.test(line)){beforeOptions=false;return line}
  // Only drop explicitly labelled internal fields in the front-of-question
  // metadata. Keep all difficulty, priority, exam evidence, and source clauses.
  const fields=line.split(/\s+(?:\||·)\s+/),hidden=/^\s*(?:[-*]\s+)?(?:\*\*|__)?(?:Question ID|Topic)(?:\*\*|__)?\s*:\s*(?:\*\*|__)?/i;
  if(!fields.some(value=>hidden.test(value)))return line;
  const kept=fields.flatMap(value=>hidden.test(value)?(value.match(/\[[^\]]+\]\([^)]+\)/g)||[]):[value]);
  return kept.join(' · ');
 }).join('\n');
}
// Keep editorial allocation bookkeeping and repeated identical references out of
// the learner view, while retaining the original source and all actual theory.
function compactTheoryReferences(target,p){
 if(target.id!=='content'||params.get('source')==='1'||!/^Chapters\/[^/]+\/Concepts\/[^/]+\.md$/i.test(p)||getResourceMeta(p).type!=='Theory')return;
 const seen=new Set();
 for(const para of target.querySelectorAll(':scope > p')){
  const label=para.textContent.replace(/\s+/g,' ').trim();
  const priority=label.match(/^Topic priority:\s*(.+?)(?:\s*·|$)/i);
  if(priority&&/\b(?:allocated|earlier group|allocation does not duplicate authorship)\b/i.test(label)){
   const links=[...para.querySelectorAll('a[href]')];
   const strong=node('strong','Priority:');para.replaceChildren(strong,document.createTextNode(' '+priority[1].trim()));
   if(links.length){para.append(document.createTextNode(' · '));for(const [i,link] of links.entries()){if(i)para.append(document.createTextNode(' · '));if(/^\d+ new questions$/i.test(link.textContent.trim()))link.textContent='Practice questions';para.append(link)}}
   continue;
  }
  if(!/^(?:🎬|▶️|Learning reference:)/u.test(label)||!para.querySelector('a[href]'))continue;
  const key=JSON.stringify([label,[...para.querySelectorAll('a[href]')].map(a=>a.getAttribute('href'))]);
  if(seen.has(key))para.remove();else seen.add(key);
 }
}
// Marked collapses a soft line break inside a paragraph. Make complete,
 // consecutively labelled A–D choice groups a semantic list for display only.
 // Leave canonical Markdown, scoring and all pre-existing lists untouched.
function standaloneOptionLists(md){
 const lines=String(md).split('\n'),output=[];let fence=null;
 const choice=/^[ \t]{0,3}(?:\*\*|__)?([A-D])(?:\*\*|__)?[.)](?:\*\*|__)?[ \t]+\S/;
 for(let i=0;i<lines.length;i++){
  const line=lines[i],marker=line.match(/^ {0,3}(`{3,}|~{3,})/);
  if(marker){if(!fence)fence=marker[1];else if(marker[1][0]===fence[0]&&marker[1].length>=fence.length)fence=null;output.push(line);continue}
  if(!fence&&i+3<lines.length&&['A','B','C','D'].every((letter,j)=>lines[i+j].match(choice)?.[1]===letter)){
   if(output.length&&output.at(-1).trim())output.push('');
   for(let j=0;j<4;j++)output.push('- '+lines[i+j].trimStart());
   if(lines[i+4]?.trim())output.push('');
   i+=3;continue;
  }
  output.push(line);
 }
 return output.join('\n');
}
function decorateStandaloneOptions(target){
 for(const list of target.querySelectorAll('ul,ol')){
  const items=[...list.children];
  if(items.length===4&&items.every((item,i)=>item.tagName==='LI'&&new RegExp('^'+'ABCD'[i]+'[.)]\\s').test(item.textContent.trim())))list.classList.add('raw-choice-options');
 }
}
let learnerLinkCatalog=null;
function renderQuiz(target,md,p){renderQuizMarkup(target,marked.parse(standaloneOptionLists(md),{gfm:true}),p)}
function renderQuizMarkup(target,markup,p){
 target.innerHTML=DOMPurify.sanitize(markup,{ADD_TAGS:['details','summary'],FORBID_TAGS:['style','iframe','form'],FORBID_ATTR:['style','srcset']});
 // Repository-backed references are linked only to known, published same-origin resources.
 const catalog=learnerLinkCatalog;
 const hideRepoLink=(a)=>{a.removeAttribute('href');a.removeAttribute('target');a.removeAttribute('rel');a.title='Study reference is not available in this resource';if(/(?:github\.com|githubusercontent\.com)/i.test(a.textContent)||MEDIA_REPO_ALIASES.some(repo=>a.textContent.toLowerCase().includes(repo.split('/')[0].toLowerCase())))a.textContent='Study reference';};
 const localDocument=(c,destination)=>{const clean=destination.replace(/\/$/,'');if(destination.endsWith('/'))return Array.isArray(c?.directories?.[clean]);const parent=clean.slice(0,clean.lastIndexOf('/'));return (c?.directories?.[parent]||[]).some(f=>f.type==='file'&&f.path===clean)};
 const ownRepoLink=url=>{try{const u=new URL(url);return /^(?:www\.)?(?:github\.com|raw\.githubusercontent\.com)$/i.test(u.hostname)&&MEDIA_REPO_ALIASES.some(repo=>u.pathname.toLowerCase()===('/'+repo.toLowerCase())||u.pathname.toLowerCase().startsWith('/'+repo.toLowerCase()+'/'))}catch{return false}};
 for(const a of target.querySelectorAll('a[href]')){
  const href=a.getAttribute('href');if(href.startsWith('#')){if(window.SarkariPeStudyRoutes.nativeNamespace(location.pathname))a.href=location.href.split('#')[0]+href;continue}const r=resolveResource(href,p);
  if(!r){a.removeAttribute('href');continue}
  if(r.external){if(ownRepoLink(r.url)){hideRepoLink(a);continue}if(typeof isNonofficialProviderHref==='function'&&isNonofficialProviderHref(r.url)){const label=node('span');label.append(...a.childNodes);a.replaceWith(label);continue}a.href=r.url;a.target='_blank';a.rel='noopener noreferrer';continue}
  hideRepoLink(a);
  const t=r.path,destination=studyDocumentPath(r);
  if(destination&&safe(destination)&&localDocument(catalog,destination))a.href=route(destination,r.hash);
  else if(typeof t==='string'&&!/[?#%\\\u0000-\u001f]/.test(t)&&!t.split('/').some(x=>!x||x==='..'||x==='.')&&catalog?.assets?.includes(t))a.href='./media-cache/'+encodeRepoPath(t)+r.hash;
  if(a.hasAttribute('href'))a.removeAttribute('title');
 }
 decorateStandaloneOptions(target);compactTheoryReferences(target,p);decorateQuestionDifficulty(target);decorateQuestionPriority(target);decorateImages(target,p);decorateDiagrams(target,p);
}
function makeBreadcrumb(p){
 const parts=p.split('/').filter(Boolean),nav=$('breadcrumbs');nav.replaceChildren();const list=node('ol');nav.append(list);
 function crumb(label,url){const li=node('li');if(url){const a=node('a',label);a.href=url;li.append(a)}else{const current=node('span',label);current.setAttribute('aria-current','page');li.append(current)}list.append(li)}
 crumb('Library','./nursing/');if(parts.length<3){crumb(pretty(parts.at(-1)),null);return}
 const chapter='Chapters/'+parts[1]+'/';const overview=parts.length===3&&parts[2]==='README.md';
 crumb(pretty(parts[1]),overview?null:route(chapter+'README.md'));
 if(!overview&&getResourceMeta(p).type==='Mixed theory and MCQ practice'){crumb('MCQ practice',route(chapter+'MCQs/'));crumb(knownTitle(p),null);return}
 if(!overview){for(let i=2;i<parts.length;i++){const last=i===parts.length-1;const label=last&&!p.endsWith('/')?knownTitle(p):parts[i]==='README.md'?'Overview':(sectionLinks.find(x=>x[1]===parts[i]+'/')?.[0]||pretty(parts[i]));crumb(label,last?null:route(parts.slice(0,i+1).join('/')+'/'))}}
}
function siblingNavigation(p,catalog){if(getResourceMeta(p).type==='Mixed theory and MCQ practice'){const bar=$('sibling-nav'),link=node('a','← Back to MCQ practice');link.href=route('Chapters/'+p.split('/')[1]+'/MCQs/');bar.replaceChildren(link);bar.hidden=false;return}const parts=p.split('/');if(parts.length<4||p.endsWith('/')||!catalog)return;const parent=parts.slice(0,-1).join('/'),files=(catalog.directories?.[parent]||[]).filter(f=>f.type==='file'&&/\.md$/i.test(f.name)&&f.name!=='README.md'&&!successorBankPath(f.path)&&!isLearnerHiddenDoc(f.path)).sort((a,b)=>a.name.localeCompare(b.name,undefined,{numeric:true}));const i=files.findIndex(f=>f.path===p);if(i<0)return;const bar=$('sibling-nav');bar.replaceChildren();const parentLink=node('a','← Back to '+pretty(parts.at(-2)));parentLink.href=route(parent+'/');bar.append(parentLink);for(const [label,file] of [['Previous',files[i-1]],['Next',files[i+1]]])if(file){const link=node('a',label+' · '+knownTitle(file.path));link.href=route(file.path);bar.append(link)}bar.hidden=false}
function initOutline(){
 const links=[...$('outline').querySelectorAll('a[href^="#"]')];if(!links.length)return;
 const headings=links.map(a=>{try{return document.getElementById(decodeURIComponent(a.hash.slice(1)))}catch{return null}});
 let queued=false;function update(){queued=false;let active=-1;const content=$('content'),isPractice=content.hidden;const threshold=(matchMedia('(max-width:600px)').matches?document.querySelector('.topbar')?.getBoundingClientRect().bottom||0:document.querySelector('.reading-location')?.getBoundingClientRect().bottom||120)+24;if(!isPractice)for(let i=0;i<headings.length;i++)if(headings[i]&&headings[i].getClientRects().length&&headings[i].getBoundingClientRect().top<=threshold)active=i;links.forEach((a,i)=>{if(i===active)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current')});$('reading-position').textContent=isPractice?(document.querySelector('.quiz-panel')?.dataset.view==='results'?'Test results & answer review':document.querySelector('.quiz-panel')?.dataset.learning==='true'?'Learning mode':'Interactive practice'):(links[active]?.textContent||'Document introduction')}
 addEventListener('scroll',()=>{if(!queued){queued=true;requestAnimationFrame(update)}},{passive:true});new MutationObserver(update).observe($('content'),{attributes:true,attributeFilter:['hidden']});update();
}
async function listResources(p){
 const clean=p.replace(/\/$/,'');const catalog=await getCatalog();
 if(catalog&&Array.isArray(catalog.directories?.[clean])){
  const parts=clean.split('/'),files=catalog.directories[clean].filter(f=>!successorBankPath(f.path)&&!isEditorialCoverageMap(f.path)&&(parts[2]==='Previous-Year-Questions'||!isArchivalEvidenceDoc(f.path)));
  if(parts.length===3&&parts[2]==='Concepts')return files.filter(f=>logicalResourceFolder(f.path,getResourceMeta(f.path))!=='MCQs');
  if(parts.length===3&&parts[2]==='MCQs'){
   const mixed=Object.entries(studyInventory?.resources||{}).filter(([p,m])=>p.startsWith('Chapters/'+parts[1]+'/Concepts/')&&m.type==='Mixed theory and MCQ practice').map(([path])=>({path,name:path.split('/').at(-1),type:'file'}));
   return [...files,...mixed.filter(m=>!files.some(f=>f.path===m.path))];
  }
  return files;
 }
 throw Error('This resource folder is unavailable. Open its chapter overview or try again later.');
}
async function directory(p){const files=await listResources(p);const content=$('content');content.classList.add('resource-directory');if(await unifiedMcqDirectory(p,content,files)||await unifiedPyqDirectory(p,content,files))return;content.setAttribute('aria-labelledby','reader-title');const search=node('input');search.type='search';search.placeholder='Filter resources in this folder…';search.setAttribute('aria-label','Filter resources');search.style.width='100%';content.append(search);mountInlineSearch(search);const summary=node('p',undefined,'folder-summary muted');summary.setAttribute('role','status');content.append(summary);const list=node('div');content.append(list);const resources=files.filter(f=>!isLearnerHiddenDoc(f.path)&&(f.type==='dir'||f.name.endsWith('.md'))).sort((a,b)=>Number(b.type==='dir')-Number(a.type==='dir')||a.name.localeCompare(b.name,undefined,{numeric:true}));const difficultyUI=window.SarkariPeExamInstructions,resourcePaths=new Set(resources.filter(f=>f.type!=='dir').map(f=>f.path)),mockRows=(progressCatalog||[]).filter(r=>r.kind==='mock'&&resourcePaths.has(r.path)),mockByPath=new Map(mockRows.map(r=>[r.path,r]));let difficulty='all';
 if(mockRows.length&&difficultyUI?.mockDifficultyFilter){const control=difficultyUI.mockDifficultyFilter(mockRows,level=>{difficulty=level;draw();enrichDirectory(p,content)});content.insertBefore(control,summary)}
 function draw(){list.replaceChildren();const matches=resources.filter(f=>(f.name+' '+knownTitle(f.path+(f.type==='dir'?'/':''))).toLowerCase().includes(search.value.trim().toLowerCase())&&(difficulty==='all'||(mockByPath.has(f.path)&&difficultyUI.mockDifficultyMatches(mockByPath.get(f.path),difficulty))));summary.textContent=matches.length+' of '+resources.length+' study items';for(const f of matches){const a=node('a',undefined,'file-card');a.href=route(f.path+(f.type==='dir'?'/':''));const label=node('div');const meta=getResourceMeta(f.path+(f.type==='dir'?'/':''));const tag=resourceTypeTag(f.path+(f.type==='dir'?'/':''));tag.dataset.role='type';label.append(node('strong',meta.title),tag);a.append(node('span',f.type==='dir'?'▱':'▤','file-icon'),label);list.append(resourceCardWithProgress(a,f.path+(f.type==='dir'?'/':''),{count:false}))}if(!matches.length)list.append(node('p','No matching resources.','muted'))}search.oninput=draw;draw();await enrichDirectory(p,content);search.addEventListener('input',()=>enrichDirectory(p,content))}
function publicationHeld(p,metrics){const h=metrics?.publicationHolds;return Boolean(h&&(h.paths?.includes(p)||h.folderAliases?.some(x=>x.replace(/\/$/,'')===p.replace(/\/$/,''))))}
function renderPublicationHold(p){
 $('reader').dataset.publicationHeld='true';$('reader-title').textContent='Study resource unavailable';$('reader-kind').textContent='SOURCE UNDER REVIEW';$('resource-subtitle').textContent='';$('status').textContent='Temporarily unavailable';
 $('source').removeAttribute('href');$('reader-sections-panel').hidden=true;$('reader-aside').hidden=true;$('focus-study').hidden=true;$('chapter-metrics').href='./?metrics=1&chapter='+encodeURIComponent(p.split('/')[1]);document.title='Study resource unavailable | JustMockAI Nursing';
 $('reading-chapter').textContent=pretty(p.split('/')[1]);$('reading-position').textContent='Source review';const panel=node('section',undefined,'reader-completion publication-hold-notice');panel.dataset.publicationHold='true';
 panel.append(node('p','This resource is temporarily unavailable while its source or answers are reviewed. New practice is not available. Your previous local study records and bookmarks remain saved.'));
 const rows=typeof readHistoryRows==='function'?readHistoryRows().filter(row=>row.path===p):[];
 if(rows.length){panel.append(node('h2','Saved attempt summaries'));const list=node('ul');for(const row of rows.slice(0,10)){const summary=row.correct+' correct · '+row.wrong+' incorrect · '+row.skipped+' skipped · '+row.total+' questions';const when=row.completedAt!==null?new Date(row.completedAt).toLocaleDateString():'Date unavailable';list.append(node('li',when+': '+summary))}panel.append(list);if(rows.length>10)panel.append(node('p','Showing the latest 10 of '+rows.length+' saved summaries. All records remain saved.'));}
 try{const saved=JSON.parse(localStorage.getItem('nursing-attempt-v1:'+p)||'null');if(saved&&typeof saved.signature==='string'&&saved.selected&&typeof saved.selected==='object'&&!saved.finished)panel.append(node('p','An unfinished attempt is still saved on this device. It cannot be resumed while the source is under review.'));}catch{}
 const back=node('a','Open chapter practice MCQs');back.href=route('Chapters/'+p.split('/')[1]+'/MCQs/');panel.append(back);$('resource-subtitle').after(panel);$('reader').querySelector('.reader-layout').hidden=true;document.body.classList.add('reader-ready');
}
let studyNavigationReplacing=false;
function replaceVerifiedStudyNavigation(destination){
 const current=new URL(location.href);
 if(destination.origin!==current.origin||destination.href===current.href||!window.SarkariPeStudyRoutes.nativeRoute(destination.pathname))return false;
 // The caller already checked the exact source against the published catalog
 // or generated manifest. Retain the startup claim until this document leaves.
 // A stalled navigation keeps the existing 20-second retry affordance.
 location.replace(destination.href);studyNavigationReplacing=true;return true;
}
async function openStudyRoute(p){
 const routes=window.SarkariPeStudyRoutes,original=new URL(location.href);
 if(!routes.nativeNamespace(original.pathname)&&routes.validSource(p)&&routes.isReaderRoute(original.searchParams)){
  // Keep old bookmarks reversible immediately, even if a manifest is missing
  // or the source is held. This changes the address only, not learner storage.
  const clean=routes.normalizedLegacyURL(original);
  if(clean)try{history.replaceState(history.state,'',clean.href)}catch{}
  const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),2000);
  try{
   const response=await fetch('./native-nursing-study-routes.json',{cache:'no-cache',credentials:'omit',redirect:'error',signal:controller.signal});
   if(response.ok){
    const body=await response.text();if(body.length>2*1024*1024)throw Error('Native route manifest too large');
    const manifest=JSON.parse(body);
    const destination=routes.publishedLegacyDestination(original,manifest,document.baseURI);
    if(destination&&replaceVerifiedStudyNavigation(destination))return
   }
  }catch{/* The exact clean shared alias still renders the same source/error. */}
  finally{clearTimeout(timer)}
 }
 return reader(p)
}
function catalogReaderSource(catalog,p){
 if(!window.SarkariPeStudyRoutes.validSource(p)||!catalog?.directories)return false;
 const directories=catalog.directories,clean=p.replace(/\/$/,'');
 if(p.endsWith('/'))return Object.hasOwn(directories,clean)&&Array.isArray(directories[clean]);
 const parent=clean.slice(0,clean.lastIndexOf('/'));
 return Object.hasOwn(directories,parent)&&Array.isArray(directories[parent])&&directories[parent].some(f=>f.type==='file'&&f.path===p);
}
async function normalizePublishedChapterMock(p,metrics,catalog,initialURL){
 const routes=window.SarkariPeStudyRoutes,old=routes.nativePath(p),preferred=routes.preferredPath(p);
 if(preferred===old||routes.nativeRoute(initialURL.pathname)!==old||routes.nativeSourceFromDocument(initialURL,document)!==p||!catalogReaderSource(catalog,p))return false;
 const record=metrics?.chapters?.find(c=>c.id==='Anatomy-and-Physiology')?.records?.find(r=>r.path===p);
 const meta=metrics?.resources?.[p];
 if(record?.category!=='mock'||record.slots!==120||meta?.type!=='Mock test'||meta.historical||meta.draft)return false;
 const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),2000);
 try{
  const response=await fetch('./native-nursing-study-routes.json',{cache:'no-cache',credentials:'omit',redirect:'error',signal:controller.signal});
  if(!response.ok)return false;
  const body=await response.text();if(body.length>2*1024*1024)return false;
  const target=routes.publishedNativeMockDestination(initialURL,p,JSON.parse(body),document.baseURI);
  return Boolean(target&&replaceVerifiedStudyNavigation(target));
 }catch{return false}
 finally{clearTimeout(timer)}
}
async function reader(p){$('home').hidden=true;$('reader').hidden=false;if(!safe(p))throw Error('Invalid chapter path');document.body.classList.add('reader-page');const initialRoutes=window.SarkariPeStudyRoutes,initialURL=new URL(location.href),overviewRoute=initialRoutes.overviewPath?.(p);if(overviewRoute&&initialRoutes.nativeSourceFromDocument(initialURL,document)===p&&(initialRoutes.nativeRoute(initialURL.pathname)!==overviewRoute||initialURL.pathname.endsWith('/index.html'))){const destination=new URL('.'+overviewRoute,document.baseURI);destination.search=initialURL.search;destination.hash=initialURL.hash;if(replaceVerifiedStudyNavigation(destination))return;}$('reader').dataset.surface=p.endsWith('/')?'folder':/^Chapters\/[^/]+\/README\.md$/.test(p)?'overview':'document';$('source').href=route(p,'&source=1');const [metrics,catalog]=await Promise.all([getMetrics(),getCatalog()]);learnerLinkCatalog=catalog;progressCatalog=completionRecords(metrics);if(publicationHeld(p,metrics)){renderPublicationHold(p);return}const routes=window.SarkariPeStudyRoutes,known=catalogReaderSource(catalog,p),nativeBound=routes.nativeSourceFromDocument(new URL(location.href),document)===p,canonicalOverview=nativeBound&&routes.isOverviewRoute?.(location.pathname)===true;if(catalog&&!known)throw Error('Study source unavailable');if(nativeBound&&routes.preferredPath(p)!==routes.nativePath(p)&&routes.nativeRoute(initialURL.pathname)===routes.nativePath(p)&&await normalizePublishedChapterMock(p,metrics,catalog,initialURL))return;const sourcePromise=p.endsWith('/')?null:readPracticeDocument(p,metrics).then(result=>({result}),error=>({error}));const editorial=isEditorialCoverageMap(p),editorialTarget=editorial?coverageMapDestination(p):'',editorialFolder=editorialTarget.endsWith('/')?editorialTarget.slice(0,-1):editorialTarget.slice(0,editorialTarget.lastIndexOf('/'));if(editorial&&!location.hash&&!params.get('question')&&params.get('source')!=='1'&&catalog?.directories?.[editorialFolder]){const destination=new URL(route(editorialTarget),document.baseURI);for(const [key,value] of params)if(key!=='doc'&&key!=='study')destination.searchParams.append(key,value);if(replaceVerifiedStudyNavigation(destination))return}makeBreadcrumb(p);const parts=p.split('/').filter(Boolean),chapter=pretty(parts[1]||'Library');$('reader-title').textContent=chapter;if(parts.length>2&&parts[0]==='Chapters'&&parts[2]!=='README.md'){const label=node('p',chapter,'reader-chapter-context');$('reader-title').before(label)}$('reader-context').textContent=getResourceMeta(p).type==='Mixed theory and MCQ practice'?'MCQ practice / '+knownTitle(p):parts.length>2?parts.slice(2).map(pretty).join(' / '):'Curriculum index';$('reader-kind').textContent=parts.length>2&&parts[2]!=='README.md'?pretty(parts[2]).toUpperCase():'CHAPTER WORKSPACE';if(!canonicalOverview)document.title=knownTitle(p)+' | JustMockAI Nursing';$('reader-title').textContent=knownTitle(p);$('reader-kind').textContent=getResourceMeta(p).type.toUpperCase();$('resource-subtitle').textContent=getResourceMeta(p).subtitle;$('chapter-metrics').href='./?metrics=1&chapter='+encodeURIComponent(parts[1]||'');$('reading-chapter').textContent=chapter;$('reading-position').textContent=parts.length>2&&parts[2]!=='README.md'?(sectionLinks.find(x=>x[1]===parts[2]+'/')?.[0]||pretty(parts[2])):'Chapter overview';if(parts.length>2){for(const [label,folder] of availableSections(catalog,parts[1])){const a=node('a');a.append(node('span',label,'section-name'));a.href=route('Chapters/'+parts[1]+'/'+folder);a.dataset.studySection=folder.split('/')[0];if(folder.endsWith('/')&&metrics)addInventoryCount(a,'Chapters/'+parts[1]+'/'+folder,{compact:true});if(p==='Chapters/'+parts[1]+'/'+folder||folder.endsWith('/')&&logicalResourceFolder(p,getResourceMeta(p))===folder.split('/')[0])a.setAttribute('aria-current','page');$('sections').append(a)}}$('status').textContent='Loading source…';if(p.endsWith('/')){await directory(p);$('outline').append(node('p','Browse the resource list.','muted'));mobileOutline();}else{const {result:loaded,error}=await sourcePromise;if(error)throw error;const {md,presentation,mode}=loaded,bank=loaded.bank||await loadStructuredBank(p,md),slots=presentation?bank.total:countSlots(md);if(!window.marked||!window.DOMPurify)throw Error('Study reader unavailable. Try again later or reopen the chapter.');const content=$('content');if(mode)$('reader').dataset.canonicalBankSource=mode;if(presentation)renderQuizMarkup(content,presentation.markup,p);else renderQuiz(content,bank.items.length||slots>0?compactRawQuestionMetadata(md):md,p);if(editorial){content.classList.add('coverage-source');const actions=node('nav',undefined,'coverage-actions');actions.setAttribute('aria-label','Coverage map navigation');const link=node('a','Browse chapter study resources');link.href=route(coverageMapDestination(p));actions.append(link);content.before(actions)}if(getResourceMeta(p).type==='Mixed theory and MCQ practice'){const notice=node('section',undefined,'study-panel version-notice');notice.append(node('p','MCQ practice with accompanying theory notes. The full original guide and saved practice history are preserved below.'));const link=node('a','Browse chapter MCQ practice');link.href=route('Chapters/'+parts[1]+'/MCQs/');notice.append(link);content.before(notice)}const otherVersion=successorBankPath(p)||previousBankPath(p);if(otherVersion){const historical=Boolean(successorBankPath(p)),panel=node('section',undefined,'study-panel version-notice'),message=node('p',historical?'Historical bank: original attempts, bookmarks and revision remain available. This bank is excluded from current question totals.':(historicalBankExpectedOverlap[otherVersion]===0?'Current version: entirely new questions. Your previous version and saved history remain available. This version has its own practice record.':'Current version: three updated questions. Your previous version and saved history remain available. This version has its own practice record.'));const link=node('a',historical?'Open current practice bank':'Open original bank and saved history');link.href=route(otherVersion);panel.append(message,link);if(historical){const record=metrics?.historicalRecords?.find(r=>r.path===p);if(record){const state=completionState(record,loadCompletion(),loadRoutine());panel.append(node('p','Historical progress: '+state.checked+' / '+record.slots+' checked'+(state.done?' · Completed':'')))}}content.before(panel)}const ids=new Map(),outline=$('outline');for(const h of content.querySelectorAll('h1,h2,h3,h4,h5,h6')){const label=h.textContent.trim();const base=label.toLowerCase().replace(/[^\p{L}\p{N}_ -]/gu,'').replace(/ /g,'-');const n=ids.get(base)||0;ids.set(base,n+1);h.id=base+(n?'-'+n:'');if(label.startsWith('🟢'))h.classList.add('exam-exact');if(label.startsWith('🔵'))h.classList.add('exam-reported');if(label.startsWith('🟣'))h.classList.add('exam-related');if(!h.closest('details')&&['H2','H3'].includes(h.tagName)&&!/^Q\d+[.):]/i.test(label)&&outline.children.length<160){const a=node('a',label);a.href=location.href.split('#')[0]+'#'+encodeURIComponent(h.id);outline.append(a)}}const sourceHeading=content.querySelector('h1');if(sourceHeading){const actual=getResourceMeta(p,sourceHeading.textContent);if(!sourceHeading.querySelector('a'))sourceHeading.textContent=actual.title;sourceHeading.title=actual.sourceTitle;$('reader-title').textContent=actual.title;resourceCatalog[p]={...resourceCatalog[p],...actual};invalidateTheoryScopeEntries();$('reader-kind').textContent=actual.type.toUpperCase();if(!canonicalOverview)document.title=actual.title+' | JustMockAI Nursing';$('resource-subtitle').textContent=actual.subtitle;const crumb=$('breadcrumbs').querySelector('[aria-current=page]');if(crumb&&p.split('/').length>3)crumb.textContent=actual.title;}if(!outline.children.length)outline.append(node('p','Read or practise below.','muted'));for(const d of content.querySelectorAll('details'))d.open=false;if(p.includes('/Previous-Year-Questions/'))decoratePyq(content,p);if(!editorial&&isIndexDocument(p)&&!bank.items.length&&!content.querySelector('.pyq-card'))compactIndex(content,p,catalog);mobileOutline();initOutline();if(!presentation)registerLiveBank(p,md,bank.items);if(typeof mountQuiz==='function'&&(bank.items.length||slots>0)&&!(p.includes('/External-Practice-MCQs/')&&/Answer-Companion\.md$/i.test(p)))mountQuiz(md??'',p,content,renderQuiz,route,bank,presentation);compactMobileBank(content,p);unifiedPyqDocumentLink(content,p);const bookmarked=params.get('question');if(bookmarked&&!content.hidden){const normalize=s=>s.replace(/\s+/g,' ').trim().toLowerCase(),needle=normalize(bookmarked),target=[...content.querySelectorAll('h2,h3,h4,h5,h6,p')].find(h=>normalize(h.textContent).includes(needle));if(target){for(let n=target.parentElement;n&&n!==content;n=n.parentElement)if(n.tagName==='DETAILS')n.open=true;target.classList.add('saved-question-target');requestAnimationFrame(()=>{target.scrollIntoView({block:'center',behavior:'instant'})})}}}const conceptVideos=readerConceptVideoPanel(p);if(conceptVideos)$('content').before(conceptVideos);const kindLabel=$('reader-kind'),[kindText,kindStyle]=typeTagInfo(p);kindLabel.textContent=kindText;kindLabel.classList.add('study-tag');kindLabel.dataset.kind=kindStyle;const subtitle=$('resource-subtitle'),prefix=kindText+' · ';if(subtitle.textContent===kindText)subtitle.textContent='';else if(subtitle.textContent.startsWith(prefix))subtitle.textContent=subtitle.textContent.slice(prefix.length);const practiceCount=$('practice')?.querySelector('.practice-question-count');if(practiceCount&&practiceCount.dataset.readOnly==='false'&&subtitle.textContent===countPhrase(Number(practiceCount.dataset.count),'question'))subtitle.dataset.practiceCountDuplicate='true';readerCompletion(p);if(getResourceMeta(p).type==='Theory')addInventoryCount($('resource-subtitle'),p);if(p.endsWith('/'))$('resource-subtitle').textContent='';siblingNavigation(p,catalog);$('status').textContent='Live source';$('status').title=p;document.body.classList.add('reader-ready');if(!editorial&&(known||nativeBound))remember(p);if(location.hash&&!params.get('question')&&!$('content').hidden)openAnchor(location.hash);}
$('toggle').onclick=()=>document.querySelectorAll('#content details:not(.original-index):not(.index-resource-group):not(.mobile-bank-context)').forEach(d=>d.open=false);
// Keep the floating action clear of the initial reader controls.
function updateReaderTopButton(){
 const visible=window.scrollY>window.innerHeight*0.65;
 const button=$('back-top');
 if(button.hidden===visible)button.hidden=!visible;
}
window.addEventListener('scroll',updateReaderTopButton,{passive:true});
window.addEventListener('pageshow',updateReaderTopButton);
updateReaderTopButton();
$('back-top').onclick=()=>window.scrollTo({top:0,behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth'});
mountResponsiveDisclosures();
mountCompactPanels();
mountProgressFilterIcon();
mountMetricsFilterIcon();
mountMobileReader();
mountPageWelcome();
// Cloudflare emits one static heading. Promote the active workspace heading
// whenever a personal or study panel opens, preserving accessible semantics.
function syncWorkspacePageHeading(){
 const headings=[...document.querySelectorAll('[data-workspace-page-heading]')];
 const active=headings.find(h=>!h.closest('[hidden]'));
 if(!active)return;
 for(const heading of headings){
  const tag=heading===active?'H1':'H2';
  if(heading.tagName===tag)continue;
  const replacement=document.createElement(tag.toLowerCase());
  for(const attr of heading.attributes)replacement.setAttribute(attr.name,attr.value);
  replacement.append(...heading.childNodes);heading.replaceWith(replacement);
 }
}
const headingObserver=new MutationObserver(syncWorkspacePageHeading);
for(const heading of document.querySelectorAll('[data-workspace-page-heading]')){
 const panel=heading.closest('section[id]');
 if(panel)headingObserver.observe(panel,{attributes:true,attributeFilter:['hidden']});
}
syncWorkspacePageHeading();
const releaseWorkspaceStartup=window.SarkariPeExams?.beginStartupWork?.();
(window.SarkariPeStudyRoutes.nativeNamespace(location.pathname)?reader(path):params.get('progress')==='1'?showProgress():params.get('metrics')==='1'?showMetrics():path?openStudyRoute(path):savedPage||resumePage?showPersonalPage():home()).catch(e=>{console.error('Study page load failed:',e);const target=params.get('progress')==='1'?$('progress-status'):params.get('metrics')==='1'?$('metrics-status'):path?$('status'):libraryPage?$('count'):savedPage?$('saved-page-content'):resumePage?$('resume-page-content'):$('daily-study');target.textContent='This study page could not load. Your saved progress is safe.';target.classList.add('load-error');const actions=node('div',undefined,'load-recovery'),retry=node('button','Try again'),library=node('a','Back to Library');retry.type='button';retry.onclick=()=>location.reload();library.href='./nursing/';actions.append(retry,library);target.after(actions)}).finally(()=>{if(!studyNavigationReplacing)releaseWorkspaceStartup?.()});
