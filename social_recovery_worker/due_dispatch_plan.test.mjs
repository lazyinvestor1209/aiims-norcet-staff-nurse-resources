import test from "node:test";
import assert from "node:assert/strict";
import {planDue,dispatchInput,attemptDispatch,DISPATCH_FEATURE_ARMED,DISPATCH_API_VERSION} from "./due_dispatch_plan.mjs";
import {REPO_ID,REPO} from "./registry.mjs";
const day="2027-01-01",stamp=h=>Date.parse(day+"T"+h+":00:00+05:30");
const first=REPO_ID+":exams:"+day+"-0600", second=REPO_ID+":exams:"+day+"-1000";
const ledger=()=>({version:1,account:"sarkaripe.exams",slots:{},used_ids:[],used_stems:[]});
const options=(extra={})=>({account:"exams",now:stamp("11"),cursor:stamp("06"),ledger:ledger(),releaseReady:true,...extra});
const proof={status:"published",media_id:"123",kind:"mcq_reel",permalink_verified:true,permalink:"https://www.instagram.com/reel/example/"};
const head="a".repeat(40),requestId="b".repeat(32);
test("held by default and active publisher blocks",()=>{
 assert.equal(DISPATCH_FEATURE_ARMED,false);
 assert.equal(planDue(options({releaseReady:false})).status,"release-not-approved");
 assert.equal(planDue(options({active:true})).status,"publisher-active");
});
test("no due before +10 and selects oldest overdue, not wall-clock slot",()=>{
 assert.equal(planDue(options({now:stamp("06")+9*60000})).status,"no-due-slot");
 assert.equal(planDue(options()).slot,first);
 assert.equal(planDue(options({now:stamp("06")+10*60000})).slot,first);
});
test("verified old slot advances; dispatch does not advance next",()=>{
 const data=ledger();data.slots[day+"-0600"]=proof;
 const plan=planDue(options({ledger:data}));
 assert.equal(plan.slot,second);
 assert.equal(plan.next,stamp("06")+1);
 assert.deepEqual(plan.resolved,[first]);
});
test("old pending stays eligible across midnight",()=>{
 const plan=planDue(options({now:stamp("11")+86400000,cursor:stamp("11")+86400000,pending:[first]}));
 assert.equal(plan.slot,first);
});
test("legacy alias, unknown intent and accepted dispatch never re-post",()=>{
 const data=ledger();data.slots[day+"-0630"]=proof;
 assert.equal(planDue(options({ledger:data})).slot,second);
 data.slots[day+"-0630"]={status:"publishing",creation_id:"99"};
 assert.equal(planDue(options({ledger:data})).status,"slot-occupied");
 assert.equal(planDue(options({claims:{[first]:{key:first,status:"accepted"}}})).status,"dispatch-outcome-unresolved");
});
test("reject malformed or future input and owner waived historical slot",()=>{
 assert.throws(()=>dispatchInput(first,stamp("06"),head,requestId));
 assert.throws(()=>dispatchInput(first,stamp("11"),"bad",requestId));
 assert.throws(()=>dispatchInput(REPO_ID+":exams:2026-12-30-0600",stamp("11"),head,requestId));
 assert.deepEqual(dispatchInput(first,stamp("11"),head,requestId),{ref:"main",inputs:{slot_key:first,approved_head:head,request_id:requestId}});
});
function storage(){
 const data=new Map();let chain=Promise.resolve();
 const api={get:async k=>data.get(k),put:async(k,v)=>data.set(k,v),sync:async()=>{},
   transaction(fn){const job=chain.then(()=>fn(api));chain=job.catch(()=>{});return job;}};
 return api;
}
test("durable claim precedes dispatch and parallel ticks cannot send twice",async()=>{
 const state=storage();let calls=0;
 const args={proposal:planDue(options()),head,requestId,clock:()=>stamp("11"),storage:state,
  recheck:async()=>true,transport:async(workflow,payload,options)=>{
    calls++;assert.equal((await state.get(first)).status,"sending");
    assert.equal(payload.inputs.slot_key,first);assert.equal(options.apiVersion,DISPATCH_API_VERSION);return {status:200,body:{workflow_run_id:99,run_url:"https://api.github.com/repos/"+REPO+"/actions/runs/99",html_url:"https://github.com/"+REPO+"/actions/runs/99"}};}};
 assert.equal((await attemptDispatch(args)).status,"held");
 const results=await Promise.all([attemptDispatch({...args,reviewed:true}),attemptDispatch({...args,reviewed:true})]);
 assert.equal(calls,1);assert.deepEqual(results.map(x=>x.status).sort(),["accepted-not-published","already-claimed"]);
 assert.equal((await state.get(first)).status,"accepted");assert.equal((await state.get(first)).runId,99);
});
test("uncertain POST remains held and never retried",async()=>{
 const state=storage();let calls=0;
 const args={proposal:planDue(options()),head,requestId,clock:()=>stamp("11"),storage:state,
  recheck:async()=>true,reviewed:true,transport:async()=>{calls++;throw Error("timeout");}};
 assert.equal((await attemptDispatch(args)).status,"dispatch-outcome-unresolved");
 assert.equal((await attemptDispatch(args)).status,"already-claimed");
 assert.equal(calls,1);assert.equal((await state.get(first)).status,"uncertain");
});
test("fresh safety check before claim and again immediately before dispatch",async()=>{
 const state=storage();let n=0;
 const args={proposal:planDue(options()),head,requestId,clock:()=>stamp("11"),storage:state,
  reviewed:true,recheck:async()=>++n===1,transport:async()=>{throw Error("must not call");}};
 assert.equal((await attemptDispatch(args)).status,"claim-held-before-dispatch");
 assert.equal((await state.get(first)).status,"sending");
});

test("old 204 or mismatched run receipt is ambiguous under the pinned 200 API",async()=>{
 for(const response of [{status:204},{status:200,body:{workflow_run_id:99,run_url:"https://bad.invalid",html_url:"https://bad.invalid"}}]){
  const state=storage();
  const result=await attemptDispatch({proposal:planDue(options()),head,requestId,clock:()=>stamp("11"),storage:state,
   recheck:async()=>true,reviewed:true,transport:async()=>response});
  assert.equal(result.status,"dispatch-outcome-unresolved");assert.equal((await state.get(first)).status,"uncertain");
 }
});
