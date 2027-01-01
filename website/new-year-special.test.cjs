'use strict';
const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const C=require('./practice-schedule.js'),H=C.makeTestCalendar(null);
const start=Date.parse('2027-01-01T11:00:00+05:30'),end=start+5*86400000;
const fixture=()=>({eventId:'new-year-special-2027',start:'2027-01-01T11:00:00+05:30',end:'2027-01-06T11:00:00+05:30',
 approvedAt:'2027-01-01T03:00:00Z',verifiedAt:'2027-01-01T04:00:00Z',integrationCommit:'a'.repeat(40),
 admissions:C.specialCandidates.map(r=>({group:r.group,id:r.id,route:C.nativeSpecialRoute(r),resultRoute:C.nativeSpecialRoute(r,true),questions:r.questions,minutes:r.minutes,marks:r.marks,manifestSha256:'b'.repeat(64),paperSha256:'c'.repeat(64),reviewCommit:'d'.repeat(40),reviewed:true,nativeVerified:true,languageVerified:true,scoringVerified:true,releaseVerified:true}))});
const records=r=>[...(C.groups[r.group]||[]).map(id=>({id,group:r.group})),{...r}];
const identify=r=>[r.group,r.id];
test('held configuration excludes every reserved special and does not mint a timer or fake card',()=>{
 for(const r of C.specialCandidates){
  assert.equal(H.state(r.group,r.id,start).phase,'held');
  assert.equal(H.canStart(r.group,r.id,start),false);
  assert.equal(H.canStart('wrong',r.id,start),false);
  const p=H.partition(records(r),identify,start);
  assert.ok([...p.live,...p.upcoming,...p.past].every(x=>x.id!==r.id));
 }
});
test('all five exact admitted fixtures have five-day IST boundaries and normal regular slots remain pinned',()=>{
 const active=C.makeTestCalendar(fixture());
 assert.equal(active.anchor,C.anchor);assert.deepEqual(active.groups,C.groups);
 for(const r of C.specialCandidates){
  assert.equal(active.state(r.group,r.id,start-1).phase,'upcoming');
  assert.equal(active.canStart(r.group,r.id,start-1),false);
  assert.equal(active.state(r.group,r.id,start).phase,'live');
  assert.equal(active.state(r.group,r.id,end-1).phase,'live');
  assert.equal(active.state(r.group,r.id,end).phase,'past');
  assert.equal(active.canStart(r.group,r.id,end),true);
  assert.equal(active.canStart(r.group,r.id,NaN),false);
  // Existing current paper remains current; CPO does not invent a scheduled regular paper.
  const activeLive=active.partition(records(r),identify,start).live.map(x=>x.id);
  const regularLive=H.partition(records(r),identify,start).live.map(x=>x.id);
  assert.deepEqual(activeLive,[...regularLive,r.id]);
  for(const id of C.groups[r.group]||[])for(const now of [start-1,start,end-1,end]){
   assert.deepEqual(active.state(r.group,id,now),H.state(r.group,id,now));
  }
  assert.equal(active.partition(records(r),identify,end).past.filter(x=>x.id===r.id).length,1);
 }
});
test('partial, malformed, stale-approved or wrong-paper release closes all five',()=>{
 const faults=[
  x=>x.admissions.pop(),x=>x.admissions[0].languageVerified=false,x=>x.admissions[4].reviewed=false,
  x=>x.admissions[2].questions=99,x=>x.admissions[0].scoringVerified=false,
  x=>x.admissions[3].nativeVerified=false,x=>x.admissions[4].releaseVerified=false,
  x=>x.admissions[1].manifestSha256='none',x=>x.admissions[1].paperSha256='none',
  x=>x.admissions[1].route='/ssc/mock-tests/wrong/',x=>x.admissions[2].resultRoute='/wrong/',
  x=>x.admissions[1].id=x.admissions[0].id,x=>x.integrationCommit='f',
  x=>x.approvedAt='2027-01-01T05:30:00Z',x=>x.verifiedAt='2027-01-01T05:30:00Z',
  x=>x.end='2027-01-05T11:00:00+05:30',x=>x.start='2027-01-01T05:30:00Z',
  x=>x.admissions[0].group='wrong',x=>x.eventId='arbitrary'
 ];
 for(const fault of faults){
  const release=fixture();fault(release);const closed=C.makeTestCalendar(release);
  for(const row of C.specialCandidates)assert.equal(closed.state(row.group,row.id,start).phase,'held');
 }
});
test('duplicate special record omitted, wrong series remains held, normal unrelated papers unchanged',()=>{
 const active=C.makeTestCalendar(fixture()),r=C.specialCandidates[0];
 assert.equal(active.state('wrong',r.id,start).phase,'held');
 const duplicate=active.partition([...records(r),{...r}],identify,start);
 assert.ok([...duplicate.live,...duplicate.upcoming,...duplicate.past].every(x=>x.id!==r.id));
 assert.deepEqual(active.state('other','ordinary-mock',start),C.state('other','ordinary-mock',start));
});
test('registry recognizes only exact special canonical paper/result paths and preserves regular routes',()=>{
 const ctx={URL,URLSearchParams,Intl,Date};vm.createContext(ctx);vm.runInContext(fs.readFileSync(require.resolve('./exam-registry.js'),'utf8'),ctx);
 const E=ctx.SarkariPeExams;
 for(const r of C.specialCandidates){
  assert.equal(E.isReservedSpecialMock(r.id),true);
  if(r.family==='ssc'){
   for(const result of [false,true]){
    const canonical=C.nativeSpecialRoute(r,result);
    assert.equal(E.sscMockHref(r.group,r.id,result),'.'+canonical);
    const params=E.routeParams(new URL('https://www.justmockai.com'+canonical));
    assert.equal(params.get('series'),r.group);assert.equal(params.get('mock'),r.id);
    assert.equal(params.has('result'),result);
   }
   assert.equal(E.sscMockHref('wrong',r.id),null);
  }
 }
 assert.equal(E.sscMockHref('mts-2025-cbe','mts-2025-cbe-new-year-2028'),null);
 assert.equal(E.sscMockHref('cgl-2026-tier1','cgl-2026-tier1-mock-05'),'./ssc/mock-tests/cgl-2026-tier1-mock-05/');
});

test('real badge renderer transitions special label and lock/event date without an active publishing config',()=>{
 class El{
  constructor(doc,tag){this.ownerDocument=doc;this.tag=tag;this.dataset={};this.children=[];this.textContent='';this.hidden=false;this.className='';this.attrs={};this.classList={add:()=>{},toggle:()=>{}}}
  append(...x){this.children.push(...x)}
  replaceChildren(...x){this.children=[...x];this.textContent=''}
  setAttribute(k,v){this.attrs[k]=v}
  querySelector(selector){for(const ch of this.children){if(typeof ch==='object'){if(selector==='[data-practice-countdown]'&&ch.dataset.practiceCountdown)return ch;const x=ch.querySelector(selector);if(x)return x}}return null}
 }
 const doc={createElement:tag=>new El(doc,tag),createElementNS:(_,tag)=>new El(doc,tag)};
 function flatten(e){return typeof e==='string'?e:e.textContent+e.children.map(flatten).join('')}
 const r=C.specialCandidates[0],active=C.makeTestCalendar(fixture());
 const held=H.badge(doc,r.group,r.id);assert.equal(held.hidden,true);assert.equal(flatten(held),'');
 const b=active.badge(doc,r.group,r.id);
 active.refreshBadge(b,start-1);assert.match(flatten(b),/New Year Special 2027.*Locked.*Starts in.*1 Jan 2027.*IST/);
 active.refreshBadge(b,start);assert.match(flatten(b),/New Year Special 2027.*LIVE.*Ends in 5d.*6 Jan 2027.*IST/);
 active.refreshBadge(b,start+1000);assert.match(flatten(b),/Ends in 4d 23h 59m 59s/);
 active.refreshBadge(b,end);assert.match(flatten(b),/New Year Special 2027.*Ended.*6 Jan 2027.*IST/);
 assert.equal(b.querySelector('[data-practice-countdown]'),null);
});

test('real configured admission remains exact, or is a truly held null pointer',()=>{
 const proof=require('../deployment/holiday-special/release-proof.cjs'),release=proof.releaseFromSource(fs.readFileSync(require.resolve('./practice-schedule.js')));
 if(release===null){for(const r of C.specialCandidates)assert.equal(C.state(r.group,r.id,start).phase,'held');return}
 const verified=C.validateSpecialRelease(release);assert.ok(verified);assert.equal(verified.end-verified.start,5*86400000);
 const plan=require('../deployment/holiday-special/admission-plan.json');
 assert.equal(release.admissions.length,5);
 for(const r of C.specialCandidates){const item=release.admissions.find(x=>x.id===r.id),pin=plan.papers.find(x=>x.id===r.id);
  for(const k of ['id','group','route','resultRoute','questions','minutes','marks','manifestSha256','paperSha256','reviewCommit'])assert.deepEqual(item[k],pin[k]);
  assert.equal(C.state(r.group,r.id,verified.start-1).phase,'upcoming');assert.equal(C.canStart(r.group,r.id,verified.start-1),false);
  assert.equal(C.state(r.group,r.id,verified.start).phase,'live');assert.equal(C.state(r.group,r.id,verified.end).phase,'past');
  assert.equal(C.canStart(r.group,r.id,verified.end),true);
  for(const id of C.groups[r.group]||[])for(const now of [verified.start-1,verified.start,verified.end])assert.deepEqual(C.state(r.group,id,now),H.state(r.group,id,now));
 }
});
