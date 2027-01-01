/**
 * Held transport-neutral dispatch pilot. Not imported by Worker or any live publisher.
 * Existing comment recovery stays unchanged. No credential reads or network here.
 */
import {ACCOUNTS,CUTOVER,catchupSlots,slotFromKey,isDue,ownerWaiver,isSha} from "./registry.mjs";
import {slotStatus} from "./ledger.mjs";

export const ROUTER_WORKFLOW="publish-due-held.yml";
export const DISPATCH_FEATURE_ARMED=false;
const obj=x=>x!==null&&typeof x==="object"&&!Array.isArray(x);
const knownPark=new Set(["voice-attempt-pending","slot-known-preintent-failure","paired-parent-missing"]);

// One bounded chronological pass. Cursor is only the next nominal frontier,
// never a claim that older missing slots were published. Parked keys must be
// separately retained; do not advance for dispatch/unknown/active.
export function planDue({account,now,cursor=CUTOVER,ledger,pending=[],claims={},active=false,releaseReady=false}){
 if(!ACCOUNTS.includes(account)||!Number.isSafeInteger(now)||!Number.isSafeInteger(cursor)||cursor<CUTOVER||
    cursor>now+1||!Array.isArray(pending)||pending.length>4096||!obj(claims)||typeof active!=="boolean"||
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
  // A waiver is not proof of publication. Keep a separate audit record. The
  // caller must persist it and resolve only when the existing live gate
  // confirms no active or ambiguous attempt.
  if(ownerWaiver(slot))return {status:"owner-waiver-reconcile",slot:slot.recoveryKey,resolved,parked,next};
  if(prior!==undefined){ 
   if(!obj(prior)||!["sending","accepted","uncertain"].includes(prior.status)||prior.key!==slot.recoveryKey)
    return {status:"claim-invalid",slot:slot.recoveryKey,resolved,parked,next};
   return {status:"dispatch-outcome-unresolved",slot:slot.recoveryKey,resolved,parked,next};
  }
  if(knownPark.has(status)){parked.push({key:slot.recoveryKey,reason:status});next=Math.max(next,slot.nominal+1);continue;}
  if(status!=="missing")return {status,slot:slot.recoveryKey,resolved,parked,next};
  return {status:"due",slot:slot.recoveryKey,account,resolved,parked,next};
 }
 return {status:"no-due-slot",resolved,parked,next};
}

// Only an exact approved nominal key can populate a dispatch payload. Do not
// pass arbitrary user commands, account secrets, schedule timestamps or shells.
export function dispatchInput(slotKey,now,head,requestId){
 const slot=slotFromKey(slotKey);
 if(!slot||!isDue(slot,now)||ownerWaiver(slot)||!isSha(head)||typeof requestId!=="string"||
    !/^[0-9a-f]{32}$/.test(requestId))throw Error("dispatch-input-invalid");
 return {ref:"main",inputs:{slot_key:slot.recoveryKey,approved_head:head,request_id:requestId}};
}

// An HTTP 204 only confirms acceptance, not a run or publication.
// This injectable adapter is exercised using mocks only. No live entrypoint
// imports it. Durable write-ahead and exact immutable evidence are mandatory.
export async function attemptDispatch({proposal,head,requestId,clock=Date.now,storage,recheck,transport,reviewed=false}){
 if(!reviewed)return {status:"held"};
 if(proposal?.status!=="due")return {status:"not-due"};
 const key=proposal.slot;
 let payload;
 try{payload=dispatchInput(key,clock(),head,requestId)}catch{return {status:"invalid-dispatch"}}
 // recheck must validate repository owner, exact source contract/head,
 // all pause flags, no active workflows and fresh authoritative ledger.
 const safe=await recheck(key,head);
 if(safe!==true)return {status:"recheck-failed"};
 const claimed=await storage.transaction(async txn=>{
  if(await txn.get(key)!==undefined)return false;
  await txn.put(key,{key,status:"sending",requestId,head,at:clock()});
  return true;
 });
 if(!claimed)return {status:"already-claimed"};
 await storage.sync();
 // Recheck again immediately before external request. A failed recheck after
 // reservation is conservatively held; do not delete the durable claim.
 if(await recheck(key,head)!==true)return {status:"claim-held-before-dispatch"};
 try{
  const response=await transport(ROUTER_WORKFLOW,payload);
  if(response?.status!==204)throw Error("dispatch-unconfirmed");
  await storage.put(key,{key,status:"accepted",requestId,head,at:clock()});
  await storage.sync();
  return {status:"accepted-not-published",requestId};
 }catch{
  try{await storage.put(key,{key,status:"uncertain",requestId,head,at:clock()});await storage.sync()}catch{}
  return {status:"dispatch-outcome-unresolved"};
 }
}
