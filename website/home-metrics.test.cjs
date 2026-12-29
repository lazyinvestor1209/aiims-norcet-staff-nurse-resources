'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const source=fs.readFileSync(path.join(__dirname,'study-ui.js'),'utf8');
const base={schema:1,sourceCommit:'fixture',totals:{mcq:3},resources:{},chapters:[],masterSeries:{records:[]}};
const full={...base,chapters:[{id:'test',records:[{questionKeys:['a','b','c']}]}]};
const summary={...base,homeSummary:true,chapters:[{id:'test',records:[{}]}]};
function fixture({returning=false,failed=false,invalid=false,delay=false}={}){
 const requests=[];let hasActivity=returning,release;
 const ctx=vm.createContext({studyInventory:null,loadRoutine:()=>({banks:hasActivity?{test:{}}:{},days:{},outcomes:{}}),loadCompletion:()=>({}),
  fetch:async url=>{requests.push(url);if(url.includes('home')&&delay)await new Promise(r=>release=r);return {ok:!(failed&&url.includes('home')),json:async()=>url.includes('home')?(invalid?{}:summary):full}}});
 vm.runInContext(source,ctx);
 return {ctx,requests,call:name=>vm.runInContext(name+'()',ctx),activate:()=>{hasActivity=true},release:()=>release()};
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
})().catch(error=>{console.error(error);process.exitCode=1});
