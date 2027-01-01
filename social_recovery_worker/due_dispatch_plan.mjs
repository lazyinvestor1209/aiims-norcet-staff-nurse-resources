/**
 * Held transport-neutral dispatch pilot. Not imported by Worker or any live publisher.
 * Existing comment recovery stays unchanged. No credential reads or network here.
 */
import {ACCOUNTS,CUTOVER,REPO,catchupSlots,slotFromKey,isDue,ownerWaiver,isSha} from "./registry.mjs";
import {slotStatus} from "./ledger.mjs";

export const ROUTER_WORKFLOW="publish-due-held.yml";
export const DISPATCH_API_VERSION="2026-03-10";
export const DISPATCH_FEATURE_ARMED=false;
const obj=x=>x!==null&&typeof x==="object"&&!Array.isArray(x);
const knownPark=new Set(["voice-attempt-pending","slot-known-preintent-failure","paired-parent-missing"]);
const unresolvedClaims=new Set(["sending","accepted","uncertain"]);
export const MAX_SUBREQUESTS=48;
export const PRE_SEND_RETRY_MS=5*60_000;
const requestValid=x=>typeof x==="string"&&/^[0-9a-f]{32}$/.test(x);
const idValid=x=>Number.isSafeInteger(x)&&x>0;

// A single shared per-invocation budget. The trusted production evidence
// retriever must call take() for every GitHub request, including pagination,
// regardless of outcomes. The POST is charged here exactly once.
export function requestBudget(){
 let count=0;
 return Object.freeze({take(){if(count>=MAX_SUBREQUESTS)throw Error("subrequest-budget");return ++count;},used(){return count;}});
}

function claimValid(prior,key){
 return obj(prior)&&prior.key===key&&[...unresolvedClaims,"stopped-before-dispatch"].includes(prior.status)&&
   requestValid(prior.requestId)&&isSha(prior.head)&&Number.isSafeInteger(prior.at)&&isDue(slotFromKey(key),prior.at)&&
   (prior.status==="accepted"?idValid(prior.runId):prior.runId===undefined);
}

// The caller must retrieve this proof through authenticated, untruncated
// GitHub API reads on the exact reviewed dedicated workflow. Never infer
// "no publication" from run cancellation, missing ledger, or a generic job
// failure alone. The source-reviewed publisher entry step is the only place
// that can execute Meta publishing.
export function provenNoPublisherEntry(prior,evidence){
 if(prior?.status!=="accepted"||!claimValid(prior,prior.key)||!obj(evidence)||evidence.contractReviewed!==true||
    !idValid(evidence.workflowId)||!obj(evidence.workflow)||evidence.workflow.id!==evidence.workflowId||
    evidence.workflow.path!==".github/workflows/"+ROUTER_WORKFLOW||!obj(evidence.run)||!obj(evidence.jobs))return false;
 const r=evidence.run,j=evidence.jobs;
 if(r.id!==prior.runId||r.workflow_id!==evidence.workflowId||r.head_sha!==prior.head||
    r.event!=="workflow_dispatch"||r.head_branch!=="main"||r.run_attempt!==1||
    r.display_title!=="Due dispatch "+prior.requestId||r.status!=="completed"||
    !["cancelled","failure","skipped","timed_out"].includes(r.conclusion)||
    j.complete!==true||!Array.isArray(j.jobs)||j.total_count!==j.jobs.length)return false;
 const p=j.jobs.filter(x=>obj(x)&&x.name==="publish");
 if(p.length!==1||p[0].run_id!==prior.runId||p[0].status!=="completed"||!Array.isArray(p[0].steps))return false;
 if(p[0].conclusion==="skipped"&&p[0].steps.length===0)return true;
 const entry=p[0].steps.filter(s=>obj(s)&&s.name==="Publish approved due slot");
 return ["cancelled","failure","timed_out"].includes(p[0].conclusion)&&entry.length===1&&
   entry[0].status==="completed"&&entry[0].conclusion==="skipped"&&entry[0].started_at===null;
}

// One bounded chronological pass. Cursor is only the next nominal frontier,
// never a claim that older missing slots were published. Parked keys must be
// separately retained durably; unknown claims may advance the frontier only
// when the same transaction parks them, never because they are deemed posted.
export function planDue({account,now,cursor=CUTOVER,ledger,pending=[],claims={},runEvidence={},active=false,releaseReady=false}){
 if(!ACCOUNTS.includes(account)||!Number.isSafeInteger(now)||!Number.isSafeInteger(cursor)||cursor<CUTOVER||
    cursor>now+1||!Array.isArray(pending)||pending.length>4096||!obj(claims)||!obj(runEvidence)||typeof active!=="boolean"||
    pending.some(x=>typeof x!=="string"||slotFromKey(x)?.route.account!==account||slotFromKey(x).nominal>=cursor)||
    new Set(pending).size!==pending.length) return {status:"invalid-input"};
 if(active)return {status:"publisher-active"};
 if(!releaseReady)return {status:"release-not-approved"};
 const frontier=catchupSlots(account,cursor,now,32);
 const backlog=pending.map(slotFromKey).filter(s=>isDue(s,now));
 const slots=[...new Map([...backlog,...frontier].map(s=>[s.recoveryKey,s])).values()].sort((a,b)=>a.nominal-b.nominal);
 const resolved=[],parked=[];
 let next=cursor;
 for(const slot of slots){
  const status=slotStatus(ledger,slot),prior=claims[slot.recoveryKey];
  if(status==="already-published"){resolved.push(slot.recoveryKey);next=Math.max(next,slot.nominal+1);continue;}
  // Any occupied/ambiguous durable publication holds the entire account.
  // A later slot must independently have status missing; no dispatch takes
  // place on a ledger with an unresolved Meta reservation/intent.
  if(status!=="missing"&&!knownPark.has(status))return {status,slot:slot.recoveryKey,resolved,parked,next};
  const park=reason=>{parked.push({key:slot.recoveryKey,reason});next=Math.max(next,slot.nominal+1);};
  if(ownerWaiver(slot)){park("owner-waiver-reconcile");continue;}
  if(prior!==undefined){
   if(!claimValid(prior,slot.recoveryKey)||prior.at>now)return {status:"claim-invalid",slot:slot.recoveryKey,resolved,parked,next};
   if(prior.status==="stopped-before-dispatch"){
    if(status==="missing"&&now-prior.at>=PRE_SEND_RETRY_MS)
      return {status:"due",slot:slot.recoveryKey,account,resolved,parked,next,priorClaim:prior};
    park("pre-send-backoff");continue;
   }
   // Do NOT replay any accepted/sending/uncertain dispatch—even if its exact
   // run demonstrably never entered publishing. Park for reconciliation; a
   // different clean slot may proceed only with idle publisher proof.
   park(provenNoPublisherEntry(prior,runEvidence[slot.recoveryKey])?"dispatch-proven-no-publisher-entry":"dispatch-outcome-unresolved");
   continue;
  }
  if(knownPark.has(status)){park(status);continue;}
  return {status:"due",slot:slot.recoveryKey,account,resolved,parked,next};
 }
 return {status:parked.length?"pending-reconciliation":"no-due-slot",resolved,parked,next};
}

// Only an exact approved nominal key can populate a dispatch payload. Do not
// pass arbitrary user commands, account secrets, schedule timestamps or shells.
export function dispatchInput(slotKey,now,head,requestId){
 const slot=slotFromKey(slotKey);
 if(!slot||!isDue(slot,now)||ownerWaiver(slot)||!isSha(head)||!requestValid(requestId))throw Error("dispatch-input-invalid");
 return {ref:"main",inputs:{slot_key:slot.recoveryKey,approved_head:head,request_id:requestId}};
}

// The pinned current API returns HTTP 200 and a run ID; neither is publication.
// This injectable adapter is exercised using mocks only. No live entrypoint
// imports it. Durable write-ahead and exact immutable evidence are mandatory.
export async function attemptDispatch({proposal,head,requestId,clock=Date.now,storage,recheck,transport,budget=requestBudget(),reviewed=false}){
 if(!reviewed)return {status:"held"};
 if(proposal?.status!=="due")return {status:"not-due"};
 const key=proposal.slot;
 const slot=slotFromKey(key);
 if(!slot)return {status:"invalid-dispatch"};
 const flightKey="account-flight:"+slot.route.account;
 let payload;
 try{payload=dispatchInput(key,clock(),head,requestId)}catch{return {status:"invalid-dispatch"}}
 // recheck must validate repository owner, exact source contract/head,
 // all pause flags, no active workflows and fresh authoritative ledger.
 let safe=false;
 try{safe=await recheck(key,head,budget)}catch{}
 if(safe!==true)return {status:"recheck-failed"};
 const claimed=await storage.transaction(async txn=>{
  const prior=await txn.get(key),now=clock();
  if(prior!==undefined){
   const selected=proposal.priorClaim;
   if(!claimValid(prior,key)||prior.status!=="stopped-before-dispatch"||
      !obj(selected)||selected.status!==prior.status||selected.key!==prior.key||selected.requestId!==prior.requestId||
      selected.head!==prior.head||selected.at!==prior.at||now-prior.at<PRE_SEND_RETRY_MS||requestId===prior.requestId)return "already-claimed";
  }else if(proposal.priorClaim!==undefined)return "already-claimed";
  const flight=await txn.get(flightKey);
  if(flight!==undefined&&flight!==null)return "account-dispatch-active";
  await txn.put(key,{key,status:"sending",requestId,head,at:now});
  await txn.put(flightKey,{key,requestId,head,at:now});
  return "claimed";
 });
 if(claimed!=="claimed")return {status:claimed};
 try{await storage.sync()}catch{return {status:"dispatch-outcome-unresolved"}}
 // Commit slot receipt and release the shared account lease together. If the
 // process crashes, the durable flight blocks the account until reconciliation;
 // a normal uncertain transport outcome releases it only after recording the
 // uncertain slot, so the next distinct slot can later recheck idle + ledger.
 async function finishClaim(status,runId){
  await storage.transaction(async txn=>{
   const current=await txn.get(key),flight=await txn.get(flightKey);
   if(current?.status!=="sending"||current.requestId!==requestId||current.head!==head||
      flight?.key!==key||flight.requestId!==requestId||flight.head!==head)throw Error("claim-changed");
   await txn.put(key,{key,status,requestId,head,at:clock(),...(runId===undefined?{}:{runId})});
   await txn.put(flightKey,null);
  });
  await storage.sync();
 }
 // No transport call has occurred yet. Distinguish a proven no-send stop
 // from an ambiguous dispatch, including evidence-read exceptions or the
 // budget running out before POST. If persistence fails retain sending.
 async function stopBeforeDispatch(){
  try{
   await finishClaim("stopped-before-dispatch");
   return {status:"stopped-before-dispatch"};
  }catch{return {status:"dispatch-outcome-unresolved"}}
 }
 try{
  if(await recheck(key,head,budget)!==true)return await stopBeforeDispatch();
  budget.take(); // irrevocable external POST gets the final reserved request
 }catch{return await stopBeforeDispatch()}
 try{
  const response=await transport(ROUTER_WORKFLOW,payload,{apiVersion:DISPATCH_API_VERSION});
  const receipt=response?.body,id=receipt?.workflow_run_id;
  if(response?.status!==200||!Number.isSafeInteger(id)||id<=0||
     receipt.run_url!=="https://api.github.com/repos/"+REPO+"/actions/runs/"+id||
     receipt.html_url!=="https://github.com/"+REPO+"/actions/runs/"+id)throw Error("dispatch-unconfirmed");
  await finishClaim("accepted",id);
  return {status:"accepted-not-published",requestId,runId:id};
 }catch{
  try{await finishClaim("uncertain")}catch{}
  return {status:"dispatch-outcome-unresolved"};
 }
}
