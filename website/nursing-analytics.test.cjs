'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const source = fs.readFileSync(__dirname + '/nursing-analytics.js', 'utf8');
function run({id='', origin='https://sarkaripe.pages.dev', path='/', pref=null, gpc=false, dnt='0', broken=false,controls=false}={}) {
  const scripts=[], listeners={}, map=new Map(), key='sarkaripe-nursing-analytics-consent-v1';
  if(pref) map.set(key,pref);
  const window={location:{origin,pathname:path,search:'?question=private-stem&doc=private-file'},navigator:{globalPrivacyControl:gpc,doNotTrack:dnt},localStorage:{getItem:k=>{if(broken)throw Error('disabled');return map.get(k)},setItem:(k,v)=>{if(broken)throw Error('disabled');map.set(k,v)}},addEventListener:(name,fn)=>listeners[name]=fn};
  const elements={status:{},allow:{},decline:{}};
  const document={readyState:'complete',cookie:'other=1',querySelector:()=>controls?{querySelector:s=>elements[s.includes('status')?'status':s.includes('allow')?'allow':'decline']}:null,createElement:()=>({}),head:{appendChild:s=>scripts.push(s)}};
  vm.runInNewContext(source.replace("const MEASUREMENT_ID = ''", "const MEASUREMENT_ID = '"+id+"'"), {window,document,Date,Set,Object,encodeURIComponent});
  return {window,scripts,map,key,listeners,elements};
}
for(const opts of [{},{id:'G-TEST123'},{id:'G-TEST123',pref:'decline'},{id:'G-TEST123',pref:'allow',origin:'https://preview.sarkaripe.pages.dev'},{id:'G-TEST123',pref:'allow',gpc:true},{id:'G-TEST123',pref:'allow',dnt:'1'},{id:'G-TEST123',pref:'allow',broken:true},{id:'G-TEST123',pref:'allow',path:'/study-backup.html'},{id:'G-TEST123',pref:'allow',path:'/privacy.html'}]){
 const r=run(opts);r.window.NursingAnalytics.track('mock_start','chapter_timed');assert.equal(r.scripts.length,0);assert.equal(r.window.dataLayer,undefined);
}
const r=run({id:'G-TEST123',pref:'allow'});assert.equal(r.scripts.length,1);
let rows=()=>r.window.dataLayer.map(v=>Array.from(v));
assert.equal(rows().filter(a=>a[0]==='config').length,1);
assert.equal(rows().find(a=>a[0]==='config')[2].send_page_view,false);
assert.equal(rows().find(a=>a[0]==='config')[2].allow_google_signals,false);
assert.equal(rows().find(a=>a[0]==='config')[2].allow_ad_personalization_signals,false);
assert.equal(rows().find(a=>a[0]==='consent')[2].ad_storage,'denied');
r.window.NursingAnalytics.track('practice_question_checked','learning',{answer:'PRIVATE',score:4,question:'SECRET'});
const raw=JSON.stringify(rows());assert(!raw.includes('PRIVATE')&&!raw.includes('SECRET')&&!raw.includes('private-stem')&&!raw.includes('private-file'));
const event=rows().find(a=>a[1]==='practice_question_checked');assert.deepEqual(Object.keys(event[2]).sort(),['practice_mode','send_to']);
let count=rows().length;r.window.NursingAnalytics.track('private_event','learning');r.window.NursingAnalytics.track('mock_start','private-mode');assert.equal(rows().length,count);
r.map.set(r.key,'decline');r.listeners.storage({key:r.key});r.window.NursingAnalytics.track('mock_submit','chapter_timed');assert.equal(rows().length,count);assert.equal(r.window['ga-disable-G-TEST123'],true);
const settings=run({id:'G-TEST123',path:'/privacy.html',controls:true});assert.equal(settings.elements.allow.disabled,false);settings.elements.allow.onclick();assert.equal(settings.map.get(settings.key),'allow');assert.equal(settings.scripts.length,0);settings.elements.decline.onclick();assert.equal(settings.map.get(settings.key),'decline');assert.equal(settings.scripts.length,0);
const unavailable=run({path:'/privacy.html',controls:true});assert.equal(unavailable.elements.allow.disabled,true);
console.log('Nursing analytics consent, host gating, event allowlist, no private payload, privacy signals and withdrawal checks passed.');
