/* Date-based local practice contest calendar. No shared ranking or secure exam claims. */
(function(global){
'use strict';
const MS=48*60*60*1000, IST=330*60*1000, AUDIENCES=Object.freeze({norcet:'NORCET','staff-nurse':'Staff Nurse'});
const PATTERN=/^Mock-Tests\/NORCET-Mains-Test-Series-(\d{3})-160(?:-v(?:[2-9]|[1-9]\d))?\.md$/;
const DIGEST=/^[a-f0-9]{64}$/;
const own=(obj,key)=>Object.prototype.hasOwnProperty.call(obj,key);
function parseAnchor(value){
 if(typeof value!=='string'||!/^\d{4}-\d\d-\d\dT\d\d:00:00\+05:30$/.test(value))throw Error('Invalid IST contest anchor');
 const ms=Date.parse(value);if(!Number.isFinite(ms)||new Date(ms+IST).toISOString().slice(0,19)!==value.slice(0,19))throw Error('Invalid IST contest anchor');
 return ms;
}
function validatePlan(raw){
 if(!raw||raw.schema!==1||typeof raw.enabled!=='boolean'||raw.windowHours!==48||!Array.isArray(raw.assignments)||raw.assignments.length>512)throw Error('Invalid contest plan');
 const anchor=parseAnchor(raw.anchor),cycles=new Map(),paths=new Set();
 for(const row of raw.assignments){
  const m=typeof row?.path==='string'?PATTERN.exec(row.path):null;
  if(!m||Number(m[1])<1||Number(m[1])>100||!DIGEST.test(row.digest||'')||row.profileId!=='norcet-mains-practice'||
     !Number.isSafeInteger(row.cycle)||row.cycle<0||row.cycle>10000||cycles.has(row.cycle)||paths.has(row.path)||
     !Array.isArray(row.audiences)||row.audiences.length!==2||new Set(row.audiences).size!==2||!row.audiences.every(v=>own(AUDIENCES,v)))throw Error('Invalid reviewed practice assignment');
  // No mutable current bank position or implicit modulo rotation.
  const exact={cycle:row.cycle,path:row.path,digest:row.digest,profileId:row.profileId,audiences:[...row.audiences]};
  cycles.set(row.cycle,Object.freeze(exact));paths.add(row.path);
 }
 return {enabled:raw.enabled,anchor,cycles};
}
function paperFor(assignment,catalog,releases){
 if(!assignment||!catalog||!releases||!Array.isArray(catalog.records)||!own(releases,assignment.path)||releases[assignment.path]!==assignment.digest)return null;
 const matches=catalog.records.filter(r=>r.path===assignment.path);
 if(matches.length!==1)return null;
 const r=matches[0],m=PATTERN.exec(r.path),p=catalog.profiles?.[assignment.profileId];
 if(!m||r.archived===true||r.profile!==assignment.profileId||r.number!==Number(m[1])||r.scoreable!==160||r.slots!==160||
    !/^([a-f0-9]+)-160$/.test(r.signature||'')||!p||p.questions!==160||p.minutes!==180||p.sections!==4||p.sectionMinutes!==45||
    p.sectionQuestions!==40||!Number.isFinite(p.penalty)||Math.abs(p.penalty-1/3)>1e-9)return null;
 return {title:'NORCET Mains — Full Mock '+m[1],href:'./norcet/mock-tests/mock-'+m[1]+'/',questions:160,minutes:180};
}
function windowId(plan,cycle){return 'nursing-practice-'+new Date(plan.anchor+cycle*MS+IST).toISOString().slice(0,13).replace(/[-T]/g,'')+'-ist';}
function windows(plan,catalog,releases,now,audience='norcet'){
 if(!Number.isFinite(now)||!own(AUDIENCES,audience))throw Error('Invalid practice calendar request');
 const current=Math.floor((now-plan.anchor)/MS);
 const make=(cycle,phase)=>{
  const opensAt=plan.anchor+cycle*MS,closesAt=opensAt+MS;
  // Upcoming windows are schedule metadata only; no links until opened.
  const assignment=plan.cycles.get(cycle);
  const paper=plan.enabled&&phase!=='upcoming'&&assignment?.audiences.includes(audience)?paperFor(assignment,catalog,releases):null;
  const reason=phase==='upcoming'?(plan.enabled?'upcoming':'planned'):!plan.enabled?'planned':paper?'ready':assignment?'version-unavailable':'unannounced';
  return {id:windowId(plan,cycle),cycle,opensAt,closesAt,phase,paper,reason};
 };
 let live=null,past=[];
 if(plan.enabled&&current>=0){
  live=make(current,'live');
  // Show every explicitly assigned past cycle; never claim unannounced windows had a test.
  past=[...plan.cycles.keys()].filter(c=>c<current).sort((a,b)=>b-a).map(c=>make(c,'past'));
 }
 const first=Math.max(0,current+1);
 const upcoming=[0,1,2].map(n=>make(first+n,'upcoming'));
 return {live,past,upcoming,enabled:plan.enabled};
}
function countdown(ms){const sec=Math.max(0,Math.ceil(ms/1000)),d=Math.floor(sec/86400),h=Math.floor(sec%86400/3600),m=Math.floor(sec%3600/60),s=sec%60;return (d?d+'d ':'')+String(h).padStart(2,'0')+'h '+String(m).padStart(2,'0')+'m '+String(s).padStart(2,'0')+'s';}
function formatIST(ms){return new Intl.DateTimeFormat('en-IN',{dateStyle:'medium',timeStyle:'short',timeZone:'Asia/Kolkata'}).format(ms)+' IST';}
function element(tag,text,cls){const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n}
function link(text,href,cls){const a=element('a',text,cls);a.href=href;return a}
function render(host,plan,catalog,releases,audience,now=Date.now(),embedded=false){
 const state=windows(plan,catalog,releases,now,audience);host.replaceChildren();
 const info=element('p','These are independent, unranked practice windows. The featured papers are already published for open practice; a window controls highlighting, not secure exam access. Your own scores and saved results stay in Mock series on this browser.','contest-note');
 host.append(info);
 if(audience==='staff-nurse')host.append(element('p','Staff Nurse preparation uses the same reviewed nursing Mains-style papers, not a separate official Staff Nurse exam pattern.','contest-note'));
 const makeCard=(row)=>{
  const card=element('article',undefined,'contest-card contest-'+row.phase);
  const title=element('h3',row.paper?.title||'Test to be announced');
  const badge=element('span',row.phase==='live'?(row.paper?'Live practice':'Current window'):row.phase==='past'?'Past practice':state.enabled?'Upcoming':'Planned','contest-chip');
  const header=element('div',undefined,'contest-card-heading');header.append(badge,title);card.append(header);
  const range=element('p',formatIST(row.opensAt)+' – '+formatIST(row.closesAt),'contest-range');range.title='Start: '+formatIST(row.opensAt)+'; end: '+formatIST(row.closesAt);card.append(range);
  if(row.phase==='live'&&row.paper){
   const timer=element('p','Featured window ends in '+countdown(row.closesAt-now),'contest-timer');timer.dataset.endsAt=String(row.closesAt);timer.setAttribute('role','timer');timer.setAttribute('aria-live','off');card.append(timer);
  }
  if(row.paper){
   card.append(element('p',row.paper.questions+' questions · '+row.paper.minutes+' minutes · Existing reviewed practice','contest-note'),link(row.phase==='past'?'Replay practice':'Open live practice test',row.paper.href,'contest-primary'));
  }else{
   const message=row.reason==='version-unavailable'?'This exact earlier paper version is no longer open for new attempts. Existing history is retained in Mock series.':row.phase==='upcoming'?'The practice window is not open yet. The on-demand practice catalogue remains available.':'A reviewed practice paper has not yet been announced.';
   card.append(element('p',message,'contest-note'));
   const disabled=element('button',row.phase==='upcoming'?'Not open yet':'Not available','contest-secondary');disabled.type='button';disabled.disabled=true;disabled.title=row.phase==='upcoming'?'Scheduled window starts '+formatIST(row.opensAt):message;card.append(disabled);
  }
  return card;
 };
 const section=(heading,items,empty)=>{
  const s=element('section',undefined,'contest-section');s.append(element('h2',heading));
  if(!items.length)s.append(element('p',empty,'contest-note'));else for(const row of items)s.append(makeCard(row));
  host.append(s);
 };
 section('Current practice contest',state.live?[state.live]:[],state.enabled?'No practice window is open yet.':'Calendar prepared; activation is pending review.');
 section('Upcoming contests',state.upcoming,'No announced window.');
 section('Past practice contests',state.past,'Past practice will appear after the first reviewed window ends.');
 if(!embedded){const rank=element('aside','All India Rank · Coming soon. No shared leaderboard is available.','contest-rank');host.append(rank);}
 return state;
}
async function readJSON(path){
 const url=new URL(path,document.baseURI);if(url.origin!==location.origin)throw Error('Contest data origin mismatch');
 const res=await fetch(url.href,{cache:'no-cache',credentials:'omit'});if(!res.ok)throw Error('Contest data unavailable');return res.json();
}
async function mount(host,{embedded=false}={}){
 const controls=document.createElement('div');controls.className='contest-audiences';controls.setAttribute('role','group');controls.setAttribute('aria-label','Choose practice exam preparation');
 const panel=element('div',undefined,'contest-panel'),status=element('p','Loading reviewed practice calendar…','contest-note');status.setAttribute('role','status');panel.append(status);host.replaceChildren(controls,panel);
 let audience='norcet',tick=null,state=null,plan=null,catalog=null,releases=null,lastCycle=null;
 const paint=()=>{if(plan){const now=Date.now();lastCycle=Math.floor((now-plan.anchor)/MS);state=render(panel,plan,catalog,releases,audience,now,embedded);}};
 for(const [id,label] of Object.entries(AUDIENCES)){
  const b=element('button',label,'contest-filter');b.type='button';b.dataset.audience=id;b.setAttribute('aria-pressed',String(id===audience));b.onclick=()=>{audience=id;for(const button of controls.querySelectorAll('button'))button.setAttribute('aria-pressed',String(button.dataset.audience===id));paint()};controls.append(b);
 }
 try{
  const [raw,metrics,releaseMap]=await Promise.all([readJSON('./practice-contests.json'),readJSON('./study-home-metrics.json'),readJSON('./master-mock-releases.json')]);
  plan=validatePlan(raw);catalog=metrics.masterSeries;releases=releaseMap;
  if(metrics.homeSummary!==true||!catalog||!releases||typeof releases!=='object'||Array.isArray(releases))throw Error('Reviewed practice inventory unavailable');
  if(!host.isConnected)return ()=>{};
  if(embedded&&!plan.enabled){host.replaceChildren(element('p','The next reviewed 48-hour practice calendar is being prepared. All published mocks remain available below.','contest-note'));return ()=>{};}
  paint();
  tick=setInterval(()=>{
   if(!host.isConnected){clearInterval(tick);return}
   const now=Date.now();
   if(Math.floor((now-plan.anchor)/MS)!==lastCycle)paint();
   else for(const timer of panel.querySelectorAll('[data-ends-at]'))timer.textContent='Featured window ends in '+countdown(Number(timer.dataset.endsAt)-now);
  },1000);
 }catch{panel.replaceChildren(element('p','The practice calendar is unavailable. Your saved results remain intact.','contest-note'),link('Open Mock series','./norcet/mock-tests/','contest-primary'));}
 return ()=>{if(tick)clearInterval(tick)};
}
const api=Object.freeze({validatePlan,paperFor,windows,countdown,formatIST,render,mount});
if(typeof module!=='undefined'&&module.exports)module.exports=api;else{global.JustMockAIPracticeContests=api;document.addEventListener('DOMContentLoaded',()=>{const host=document.getElementById('practice-contest-host');if(host)mount(host);const theme=document.getElementById('contest-theme');if(theme)global.SarkariPeThemes?.mount?.(theme)},{once:true})}
})(typeof window==='undefined'?globalThis:window);
