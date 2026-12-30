'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const source=fs.readFileSync(path.join(__dirname,'study-ui.js'),'utf8');
const registry=fs.readFileSync(path.join(__dirname,'exam-registry.js'),'utf8');
const base={schema:1,sourceCommit:'fixture',totals:{mcq:3},resources:{},chapters:[],masterSeries:{records:[]}};
const record={path:'Chapters/Test/MCQs/Test.md',slots:3,scoreable:3};
const full={...base,chapters:[{id:'test',records:[{...record,questionKeys:['a','b','c']}]}]};
const summary={...base,homeSummary:true,chapters:[{id:'test',records:[record]}]};
function fixture({returning=false,failed=false,invalid=false,delay=false,delayFull=false,failedFull=false,invalidFull=false,failedHomeOnce=false,url=null,entry='nursing',saved={},storageDenied=false,ready='loading'}={}){
 const requests=[],redirects=[];let hasActivity=returning,release,releaseFull,fullAttempts=0,homeAttempts=0;
 const store=new Map(Object.entries(saved));
 const ctx=vm.createContext({studyInventory:null,loadRoutine:()=>({banks:hasActivity?{test:{}}:{},days:{},outcomes:{}}),loadCompletion:()=>({}),
  fetch:async url=>{requests.push(url);if(url.includes('home')&&delay)await new Promise(r=>release=r);if(!url.includes('home')&&delayFull)await new Promise(r=>releaseFull=r);const home=url.includes('home'),attempt=home?++homeAttempts:++fullAttempts;return {ok:!(home&&(failed||failedHomeOnce&&attempt===1))&&!(!home&&failedFull&&attempt===1),json:async()=>home?(invalid?{}:summary):invalidFull&&attempt===1?{...full,chapters:[{id:'test',records:[null]}]}:full}}});
 if(url){
  Object.assign(ctx,{URL,URLSearchParams,document:{head:null,readyState:ready,documentElement:{dataset:{}}},location:{href:'https://example.com'+url,replace:value=>redirects.push(value)},
   localStorage:{getItem:key=>{if(storageDenied)throw Error('Storage denied');return store.get(key)??null},setItem:(key,value)=>store.set(key,value),key:i=>[...store.keys()][i],get length(){return store.size}}});
  vm.runInContext(registry,ctx);
  vm.runInContext('SarkariPeExams.boot('+JSON.stringify(entry)+')',ctx);
 }
 vm.runInContext(source,ctx);
 return {ctx,requests,redirects,call:name=>vm.runInContext(name+'()',ctx),activate:()=>{hasActivity=true},release:()=>release(),releaseFull:()=>releaseFull()};
}
(async()=>{
 const normal=fixture();
 const [one,two]=await Promise.all([normal.call('getHomeMetrics'),normal.call('getHomeMetrics')]);
 assert.equal(one,summary);assert.equal(two,summary);assert.deepEqual(normal.requests,['./study-home-metrics.json']);
 assert.equal(await normal.call('getMetrics'),full);assert.equal(await normal.call('getHomeMetrics'),full);
 assert.deepEqual(normal.requests,['./study-home-metrics.json','./study-metrics.json']);assert.equal(normal.ctx.studyInventory,full);
 for(const option of [{failed:true},{invalid:true}]){
  const f=fixture(option);assert.equal(await f.call('getHomeMetrics'),full);assert.deepEqual(f.requests,['./study-home-metrics.json','./study-metrics.json']);
 }
 const returning=fixture({returning:true});assert.equal(await returning.call('getHomeMetrics'),full);assert.deepEqual(returning.requests,['./study-metrics.json']);
 const concurrent=fixture({delay:true});const pending=concurrent.call('getHomeMetrics');concurrent.activate();concurrent.release();assert.equal(await pending,full);
 assert.deepEqual(concurrent.requests,['./study-home-metrics.json','./study-metrics.json']);
 console.log('Home metrics: coalescing, full upgrade, missing/invalid summary, existing and concurrent learner activity all passed.');
 // Both final Home shells discover the same request before deferred work.
 for(const [url,entry] of [['/?exam=nursing','nursing'],['/exams?exam=all','shared'],['/?exam=nursing#daily-study','nursing']]){
  const f=fixture({url,entry});
  assert.deepEqual(f.requests,['./study-home-metrics.json']);
  assert.equal(await f.call('getHomeMetrics'),summary);
  assert.deepEqual(f.requests,['./study-home-metrics.json']);
 }
 // Never prefetch on wrong entry, dedicated/detail screens, or if even a
 // legacy answer-ledger key exists. Runtime on-demand semantics are unchanged.
 for(const o of [
  {url:'/?exam=all'}, {url:'/exams?exam=nursing',entry:'shared'},
  {url:'/exams?exam=ssc',entry:'shared'}, {url:'/?exam=nursing&library=1'},
  {url:'/?exam=nursing&metrics=1'}, {url:'/?exam=nursing&progress=1'},
  {url:'/?exam=nursing&saved=1'}, {url:'/?exam=nursing&resume=1'},
  {url:'/?exam=nursing&mocks=1'}, {url:'/?doc=Chapters%2FTest%2FREADME.md'},
  {url:'/?exam=nursing#library'}, {url:'/master-series',entry:'master'},
  {url:'/?exam=nursing',saved:{'nursing-routine-v1':'{}'}},
  {url:'/?exam=nursing',saved:{'nursing-completion-v1':'{}'}},
  {url:'/?exam=nursing',saved:{'nursing-study-answer-v1:old':'{}'}},
  {url:'/?exam=nursing',storageDenied:true}, {url:'/?exam=nursing',ready:'interactive'},
 ])assert.deepEqual(fixture(o).requests,[],JSON.stringify(o));
 const earlyReturning=fixture({url:'/?exam=nursing',returning:true,saved:{'nursing-routine-v1':'{}'}});
 assert.equal(await earlyReturning.call('getHomeMetrics'),full);
 assert.deepEqual(earlyReturning.requests,['./study-metrics.json']);
 for(const option of [{failed:true},{invalid:true}]){
  const f=fixture({url:'/?exam=nursing',...option});
  assert.equal(await f.call('getHomeMetrics'),full);
  assert.deepEqual(f.requests,['./study-home-metrics.json','./study-metrics.json']);
 }
 const earlyConcurrent=fixture({url:'/?exam=nursing',delay:true});
 earlyConcurrent.activate();
 assert.equal(await earlyConcurrent.call('getHomeMetrics'),full);
 earlyConcurrent.release();
 assert.deepEqual(earlyConcurrent.requests,['./study-home-metrics.json','./study-metrics.json']);
 const slowReturning=fixture({returning:true,delayFull:true});
 const overview=await slowReturning.call('getHomeDisplayMetrics');assert.equal(overview,summary);assert.deepEqual(slowReturning.requests,['./study-home-metrics.json']);
 const personal=slowReturning.call('getMetrics');assert.deepEqual(slowReturning.requests,['./study-home-metrics.json','./study-metrics.json']);
 assert.equal(await slowReturning.call('getHomeDisplayMetrics'),summary,'pending full load cannot block Home');slowReturning.releaseFull();assert.equal(await personal,full);assert.equal(await slowReturning.call('getHomeDisplayMetrics'),full);
 const recover=fixture({returning:true,failedFull:true});assert.equal(await recover.call('getMetrics'),null);assert.equal(await recover.call('getMetrics'),full,'failed full request can be retried');
 const malformed=fixture({returning:true,invalidFull:true});assert.equal(await malformed.call('getMetrics'),null);assert.equal(malformed.ctx.studyInventory,null,'malformed HTTP200 is not installed');assert.equal(await malformed.call('getMetrics'),full,'invalid HTTP200 is retryable');
 const earlyRetry=fixture({url:'/?exam=nursing',failedHomeOnce:true});assert.equal(await earlyRetry.call('getHomeDisplayMetrics'),summary);assert.deepEqual(earlyRetry.requests,['./study-home-metrics.json','./study-home-metrics.json']);
 const deadline=fixture();Object.assign(deadline.ctx,{setTimeout,clearTimeout});await assert.rejects(vm.runInContext('inventoryDeadline(new Promise(()=>{}),10)',deadline.ctx),/timed out/);
 const unavailable=fixture({returning:true,failed:true});assert.equal(await unavailable.call('getHomeDisplayMetrics'),null);assert.deepEqual(unavailable.requests,['./study-home-metrics.json']);
 const later=fixture({url:'/?exam=nursing',saved:{'nursing-routine-v1':'{}'}});
 assert.equal(await later.call('getHomeMetrics'),summary);
 assert.deepEqual(later.requests,['./study-home-metrics.json']);
 console.log('Early Home inventory: final Home only, no duplicate, returning/ledger/no-storage opt-out, fallback and concurrent activity all passed.');

})().catch(error=>{console.error(error);process.exitCode=1});
