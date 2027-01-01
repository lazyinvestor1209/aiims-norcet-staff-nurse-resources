import test from "node:test";
import assert from "node:assert/strict";
import {planDue,dispatchInput,attemptDispatch,DISPATCH_FEATURE_ARMED,DISPATCH_API_VERSION,MAX_SUBREQUESTS,PRE_SEND_RETRY_MS,requestBudget,provenNoPublisherEntry,ROUTER_WORKFLOW} from "./due_dispatch_plan.mjs";
import {REPO_ID,REPO} from "./registry.mjs";
const day="2027-01-01",stamp=h=>Date.parse(day+"T"+h+":00:00+05:30");
const first=REPO_ID+":exams:"+day+"-0600", second=REPO_ID+":exams:"+day+"-1000";
const ledger=()=>({version:1,account:"sarkaripe.exams",slots:{},used_ids:[],used_stems:[]});
const options=(extra={})=>({account:"exams",now:stamp("11"),cursor:stamp("06"),ledger:ledger(),releaseReady:true,...extra});
const proof={status:"published",media_id:"123",kind:"mcq_reel",permalink_verified:true,permalink:"https://www.instagram.com/reel/example/"};
const head="a".repeat(40),requestId="b".repeat(32),newId="c".repeat(32);
const claim=(status,extra={})=>({key:first,status,requestId,head,at:stamp("07"),...extra});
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
 const accepted=claim("accepted",{runId:99});
 const next=planDue(options({claims:{[first]:accepted}}));
 assert.equal(next.slot,second);assert.deepEqual(next.parked,[{key:first,reason:"dispatch-outcome-unresolved"}]);
 assert.equal(next.next,stamp("06")+1);
 const retained=planDue(options({now:stamp("11")+86400000*3,cursor:stamp("11")+86400000*3,pending:[first],claims:{[first]:accepted}}));
 assert.equal(retained.status,"pending-reconciliation");assert.equal(retained.parked[0].key,first);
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
 assert.equal((await attemptDispatch(args)).status,"stopped-before-dispatch");
 const stopped=await state.get(first);assert.equal(stopped.status,"stopped-before-dispatch");
 assert.equal(await state.get("account-flight:exams"),null);
 const backoff=planDue(options({claims:{[first]:stopped}}));
 assert.equal(backoff.slot,second);assert.equal(backoff.parked[0].reason,"pre-send-backoff");
 const later=stamp("11")+PRE_SEND_RETRY_MS, retry=planDue(options({now:later,claims:{[first]:stopped}}));
 assert.equal(retry.slot,first);assert.equal(retry.priorClaim.requestId,requestId);
 let sends=0;
 const result=await attemptDispatch({...args,proposal:retry,requestId:newId,clock:()=>later,recheck:async()=>true,
    transport:async()=>{sends++;return {status:204};}});
 assert.equal(result.status,"dispatch-outcome-unresolved");assert.equal(sends,1);
 assert.equal((await state.get(first)).status,"uncertain");
});

test("old 204 or mismatched run receipt is ambiguous under the pinned 200 API",async()=>{
 for(const response of [{status:204},{status:200,body:{workflow_run_id:99,run_url:"https://bad.invalid",html_url:"https://bad.invalid"}}]){
  const state=storage();
  const result=await attemptDispatch({proposal:planDue(options()),head,requestId,clock:()=>stamp("11"),storage:state,
   recheck:async()=>true,reviewed:true,transport:async()=>response});
  assert.equal(result.status,"dispatch-outcome-unresolved");assert.equal((await state.get(first)).status,"uncertain");
 }
});

function cancelledProof(prior){
 return {contractReviewed:true,workflowId:42,workflow:{id:42,path:".github/workflows/"+ROUTER_WORKFLOW},
   run:{id:prior.runId,workflow_id:42,head_sha:prior.head,event:"workflow_dispatch",head_branch:"main",run_attempt:1,
      display_title:"Due dispatch "+prior.requestId,status:"completed",conclusion:"cancelled"},
   jobs:{complete:true,total_count:1,jobs:[{name:"publish",run_id:prior.runId,status:"completed",conclusion:"cancelled",
      steps:[{name:"Publish approved due slot",status:"completed",conclusion:"skipped",started_at:null}]}]}};
}
test("exact accepted run cancelled before publisher entry is not replayed; distinct later due slot proceeds",()=>{
 const prior=claim("accepted",{runId:99}),evidence=cancelledProof(prior);
 assert.equal(provenNoPublisherEntry(prior,evidence),true);
 const result=planDue(options({claims:{[first]:prior},runEvidence:{[first]:evidence}}));
 assert.equal(result.slot,second);
 assert.deepEqual(result.parked,[{key:first,reason:"dispatch-proven-no-publisher-entry"}]);
 assert.equal(planDue(options({active:true,claims:{[first]:prior},runEvidence:{[first]:evidence}})).status,"publisher-active");
});
test("cancellation after publisher was entered or wrong run is not proof; unknown Meta intent blocks every slot",()=>{
 const prior=claim("accepted",{runId:99}),wrong=cancelledProof(prior);
 wrong.run.id=98;
 assert.equal(provenNoPublisherEntry(prior,wrong),false);
 const entered=cancelledProof(prior);entered.jobs.jobs[0].steps[0].started_at="2027-01-01T05:55:00Z";
 assert.equal(provenNoPublisherEntry(prior,entered),false);
 const pending=planDue(options({claims:{[first]:prior},runEvidence:{[first]:entered}}));
 assert.equal(pending.slot,second);assert.equal(pending.parked[0].reason,"dispatch-outcome-unresolved");
 const data=ledger();data.slots[day+"-0600"]={status:"publishing",creation_id:"123"};
 const blocked=planDue(options({ledger:data,claims:{[first]:prior},runEvidence:{[first]:cancelledProof(prior)}}));
 assert.equal(blocked.status,"slot-occupied");assert.equal(blocked.slot,first);
 const unknownOther=ledger();unknownOther.slots["2026-12-31-manual-exams-100"]={status:"publishing",creation_id:"123"};
 assert.equal(planDue(options({ledger:unknownOther,claims:{[first]:prior}})).status,"unresolved-ledger");
});
test("uncertain and sending claims stay parked across later dates; no automatic replay or expiry",()=>{
 for(const status of ["uncertain","sending"]){
  const prior=claim(status),result=planDue(options({claims:{[first]:prior}}));
  assert.equal(result.slot,second);assert.equal(result.parked[0].reason,"dispatch-outcome-unresolved");
  const parked=planDue(options({now:stamp("11")+90*86400000,cursor:stamp("11")+90*86400000,pending:[first],claims:{[first]:prior}}));
  assert.equal(parked.status,"pending-reconciliation");assert.equal(parked.parked[0].key,first);
 }
});
test("single account flight suppresses simultaneous different-slot dispatches before receipt",async()=>{
 const state=storage();let unblock,entered;
 const ready=new Promise(r=>{entered=r;}),hold=new Promise(r=>{unblock=r;});let calls=0;
 const common={head,requestId,clock:()=>stamp("11"),storage:state,recheck:async()=>true,reviewed:true};
 const pending=attemptDispatch({...common,proposal:planDue(options()),transport:async()=>{calls++;entered();await hold;return {status:204};}});
 await ready;
 const later=planDue(options({claims:{[first]:claim("uncertain")}}));
 assert.equal(later.slot,second);
 const rejected=await attemptDispatch({...common,proposal:later,requestId:newId,transport:async()=>{calls++;return {status:204};}});
 assert.equal(rejected.status,"account-dispatch-active");assert.equal(calls,1);
 unblock();assert.equal((await pending).status,"dispatch-outcome-unresolved");
 assert.equal(await state.get("account-flight:exams"),null);
 const result=await attemptDispatch({...common,proposal:later,requestId:newId,transport:async()=>{calls++;return {status:204};}});
 assert.equal(result.status,"dispatch-outcome-unresolved");assert.equal(calls,2);
});
test("48-subrequest bound includes both checks and one POST; exhaustion before POST is proven no-send",async()=>{
 const budget=requestBudget(),state=storage();let calls=0,n=0;
 const args={proposal:planDue(options()),head,requestId,clock:()=>stamp("11"),storage:state,reviewed:true,budget,
  recheck:async(key,head,b)=>{assert.equal(b,budget);n++;for(let i=0;i<24;i++)b.take();return true;},
  transport:async()=>{calls++;return {status:204};}};
 assert.equal((await attemptDispatch(args)).status,"stopped-before-dispatch");assert.equal(n,2);assert.equal(calls,0);
 assert.equal(budget.used(),MAX_SUBREQUESTS);assert.throws(()=>budget.take());
 assert.equal((await state.get(first)).status,"stopped-before-dispatch");
});
test("second evidence read throws before transport and is not falsely marked ambiguous",async()=>{
 let n=0,calls=0;const state=storage();
 const result=await attemptDispatch({proposal:planDue(options()),head,requestId,clock:()=>stamp("11"),storage:state,reviewed:true,
  recheck:async()=>{if(++n===1)return true;throw Error("read unavailable");},transport:async()=>{calls++;return {status:204};}});
 assert.equal(result.status,"stopped-before-dispatch");assert.equal((await state.get(first)).status,"stopped-before-dispatch");assert.equal(calls,0);
});

test("Nursing earlier uncertain Reel does not starve a later clean carousel",()=>{
 const reel=REPO_ID+":nursing-reel:reel-"+day+"-06",carousel=REPO_ID+":nursing-carousel:"+day+"-10";
 const data={version:1,test_slot:"bootstrap",slots:{
  bootstrap:{status:"published",media_id:"123",permalink_verified:true,permalink:"https://www.instagram.com/p/bootstrap/",test_verified:true},
  "reel-test-2026-12-28":{status:"published",media_id:"456",permalink_verified:true,permalink:"https://www.instagram.com/reel/bootstrap/",content_mode:"reel_test"}
 },used_ids:[],used_stems:[]};
 const prior={...claim("uncertain"),key:reel};
 const result=planDue({account:"nursing",now:stamp("11"),cursor:stamp("06"),ledger:data,releaseReady:true,claims:{[reel]:prior}});
 assert.equal(result.slot,carousel);
 assert.deepEqual(result.parked,[{key:reel,reason:"dispatch-outcome-unresolved"}]);
 data.slots["reel-"+day+"-06"]={status:"publishing",creation_id:"99"};
 const blocked=planDue({account:"nursing",now:stamp("11"),cursor:stamp("06"),ledger:data,releaseReady:true,claims:{[reel]:prior}});
 assert.equal(blocked.status,"slot-occupied");
});
test("exact skipped publish job is proof of no publisher entry, incomplete lists are not",()=>{
 const prior=claim("accepted",{runId:99}),evidence=cancelledProof(prior);
 evidence.jobs.jobs[0].conclusion="skipped";evidence.jobs.jobs[0].steps=[];
 assert.equal(provenNoPublisherEntry(prior,evidence),true);
 evidence.jobs.complete=false;
 assert.equal(provenNoPublisherEntry(prior,evidence),false);
});
