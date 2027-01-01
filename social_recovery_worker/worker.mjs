import {ACCOUNTS,CUTOVER,ROUTES,catchupSlots,slotFromKey,isDue,ownerWaiver} from "./registry.mjs";
import {Closed,approvalKey} from "./github.mjs";
import {slotStatus} from "./ledger.mjs";
import {AUDIT_MODE,AuditGitHub,AuditStorage,auditAccount} from "./audit.mjs";

const CRON="*/5 * * * *",INTERNAL="https://recovery.internal/run",SCAN="https://recovery.internal/scan";
const result=(slot,status,extra={})=>({route:slot.route.id,slot:slot.nominalKey,status,...extra});
const stopped=error=>error instanceof Closed?error.code:"internal-error";
const safeDetails=error=>error instanceof Closed&&error.diagnostic?{diagnostic:error.diagnostic}:{};
const MINUTE=60_000;
function previousIds(prior){return prior?.commentIds??(prior?.commentId?[prior.commentId]:[])}
function nextAttempt(prior,slot,now){
 if(prior===undefined)return 1;
 if(!prior||prior.key!==slot.recoveryKey||!["stopped-before-post","sent"].includes(prior.status))return 0;
 const at=Date.parse(prior.at),attempt=prior.attempt===undefined?1:prior.attempt;
 if(!Number.isFinite(at)||!Number.isSafeInteger(attempt)||attempt<1||attempt>=Number.MAX_SAFE_INTEGER)return 0;
 const ids=previousIds(prior);
 if(!Array.isArray(ids)||new Set(ids).size!==ids.length||ids.some(id=>!Number.isSafeInteger(id)||id<=0)||
    (prior.commentId&&!ids.includes(prior.commentId))||(prior.status==="sent"&&!prior.commentId))return 0;
 // Unbounded lifetime, bounded retry cadence. A proven terminal failed
 // comment can be retried no faster than 30m, growing to a daily maximum.
 // Explicit pre-POST failures get shorter backoff, also never expire.
 const delay=prior.status==="sent"?Math.min(1440,30*2**Math.min(6,ids.length-1))*MINUTE:
   Math.min(60,2**Math.min(6,attempt-1))*MINUTE;
 if(now-at<delay)return 0;
 return attempt+1;
}
async function snapshot(github,slot,clock,prior=null,retry=null){
 if(!isDue(slot,clock()))throw new Closed("not-yet-due");
 if(!prior)await github.identity();
 const [main,state]=await Promise.all([github.ref("main"),github.ref(slot.route.branch)]);
 if(prior&&(main!==prior.main||state!==prior.state))throw new Closed("state-changed");
 const ledger=await github.ledger(slot.route.branch,state),status=slotStatus(ledger,slot);
 if(status!=="missing")throw new Closed(status);
 const [,,ids]=await Promise.all([github.variables(slot.route),github.issue(slot.route.issue),
   github.assertNoPrimary(slot,main,clock(),prior?.ids??null)]);
 const proof=await github.comments(slot,retry,prior?.proof??null);
 if(proof&&(proof.workflowId!==ids[slot.route.id]||proof.head!==retry?.approvedMain))throw new Closed("retry-workflow-id-mismatch");
 return {main,state,ids,proof};
}
async function claim(storage,slot,clock,prior){
 const attempt=await storage.transaction(async txn=>{
  const now=clock(),actual=await txn.get("claim");
  if(!isDue(slot,now)||JSON.stringify(actual)!==JSON.stringify(prior))return 0;
  const number=nextAttempt(actual,slot,now);if(!number)return 0;
  await txn.put("claim",{key:slot.recoveryKey,status:"sending",attempt:number,
    commentId:prior?.commentId??null,commentIds:previousIds(prior),approvedMain:prior?.approvedMain??null,contractVersion:prior?.contractVersion??null,approvalKey:prior?.approvalKey??null,at:new Date(now).toISOString()});
  return number;
 });
 if(attempt)await storage.sync();return attempt;
}
export async function runRecovery({slot,github,storage,clock=Date.now,armed=false}){
 let attempt=0,postAttempted=false,prior;
 try{
  if(!isDue(slot,clock()))return result(slot,"not-yet-due");
  prior=await storage.get("claim");
  if(prior&&["sending","uncertain"].includes(prior.status))return result(slot,"comment-outcome-unknown");
  if(prior){
   const ids=previousIds(prior),n=prior.attempt??1;
   if(!["stopped-before-post","sent"].includes(prior.status)||prior.key!==slot.recoveryKey||
      !Number.isSafeInteger(n)||n<1||!Number.isFinite(Date.parse(prior.at))||!Array.isArray(ids)||
      new Set(ids).size!==ids.length||ids.some(id=>!Number.isSafeInteger(id)||id<=0)||
      (prior.commentId&&!ids.includes(prior.commentId))||(prior.status==="sent"&&!prior.commentId))
     return result(slot,"claim-invalid");
  }
  const waiver=ownerWaiver(slot);
  if(waiver){
   // Owner explicitly waived recovery, never create or retry any comment.
   // A previously started publication may finish: don't fabricate a ledger
   // result and don't bypass a genuine outstanding publishing uncertainty.
   await github.identity();
   const [main,state]=await Promise.all([github.ref("main"),github.ref(slot.route.branch)]);
   const status=slotStatus(await github.ledger(slot.route.branch,state),slot);
   if(status==="already-published")return result(slot,status);
   if(!["missing","slot-known-preintent-failure"].includes(status))return result(slot,status);
   const ids=await github.assertNoPrimary(slot,main,clock());
   if(previousIds(prior).length){
    if(!prior?.commentId)throw new Closed("claim-invalid");
    const proof=await github.comments(slot,prior,null);
    if(!proof||proof.workflowId!==ids[slot.route.id]||proof.head!==prior.approvedMain)throw new Closed("retry-run-unconfirmed");
   }
   const [latestMain,latestState]=await Promise.all([github.ref("main"),github.ref(slot.route.branch)]);
   if(main!==latestMain||state!==latestState)throw new Closed("state-changed");
   return result(slot,"owner-waived-no-recovery",{reason:waiver});
  }
  // A backoff can be parked only after clean live ledger, active-run and
  // exact prior-comment checks; never equate a confirmed POST with failure.
  const first=await snapshot(github,slot,clock,null,prior);
  if(!armed)return result(slot,"audit-would-recover");
  if(!nextAttempt(prior,slot,clock()))return result(slot,"retry-backoff");
  // Independent pre-claim immutable refs and exact ledger re-read; the
  // full mutable owner/active/workflow/issue/comment gates are repeated
  // immediately after the durable claim, within the 48-request budget.
  const [mainBefore,stateBefore]=await Promise.all([github.ref("main"),github.ref(slot.route.branch)]);
  if(first.main!==mainBefore||first.state!==stateBefore)throw new Closed("state-changed");
  const secondLedger=await github.ledger(slot.route.branch,stateBefore);
  const secondStatus=slotStatus(secondLedger,slot);
  if(secondStatus!=="missing")throw new Closed(secondStatus);
  const second=first;
  attempt=await claim(storage,slot,clock,prior);
  if(!attempt)return result(slot,"already-claimed-or-backoff");
  // Final mutable checks. A terminal proven failed linked run must still
  // have no ledger reservation/intent, no active sibling and exact comments.
  await github.identity();
  const [main,state,,,proof,ids]=await Promise.all([github.ref("main"),github.ref(slot.route.branch),
   github.variables(slot.route),github.issue(slot.route.issue),github.comments(slot,prior,second.proof),
   github.assertNoPrimary(slot,second.main,clock(),second.ids)]);
  if(main!==second.main||state!==second.state)throw new Closed("state-changed");
  if(proof&&proof.workflowId!==ids[slot.route.id])throw new Closed("retry-workflow-id-mismatch");
  if(!isDue(slot,clock()))throw new Closed("not-yet-due");
  // The request counter is stable after all awaited GETs. A budget failure
  // here is demonstrably pre-POST; only the subsequent actual request path
  // can create an ambiguous durable sending claim.
  github.ensurePostBudget();
  postAttempted=true;
  const commentId=await github.postRecovery(slot,clock);
  await storage.put("claim",{key:slot.recoveryKey,status:"sent",attempt,commentId,
    commentIds:[...previousIds(prior),commentId],approvedMain:second.main,contractVersion:3,approvalKey:approvalKey(slot.route),at:new Date(clock()).toISOString()});
  await storage.sync();
  return result(slot,"recovery-comment-confirmed",{commentId});
 }catch(error){
  const code=stopped(error);
  if(attempt){try{
   await storage.put("claim",{key:slot.recoveryKey,status:postAttempted?"uncertain":"stopped-before-post",
    reason:code,attempt,commentId:prior?.commentId??null,commentIds:previousIds(prior),approvedMain:prior?.approvedMain??null,contractVersion:prior?.contractVersion??null,approvalKey:prior?.approvalKey??null,at:new Date(clock()).toISOString()});
   await storage.sync();
  }catch{/* Sending claim remains; never infer absence. */}}
  return result(slot,postAttempted?"comment-outcome-unknown":code,safeDetails(error));
 }
}
// A frontier records which nominal slots were examined. A pending record
// is NEVER an expiry or a completed slot: only verified media removes it.
// Known no-publication blockers are parked so later independent work can
// proceed; actual publication uncertainty or active work is an account hold.
const PARKABLE=Object.freeze({"voice-attempt-pending":1440,"slot-known-preintent-failure":1440,"paired-parent-missing":15,
 "retry-backoff":30,"owner-recovery-already-requested":60,"comment-history-incomplete":1440,"owner-comment-edited":1440});
async function scanAccount({account,github,storage,runSlot,clock=Date.now,armed=false}){
 if(!ACCOUNTS.includes(account))throw new Closed("account-invalid");
 const now=clock(),cursor=await storage.get("cursor")??CUTOVER,pending=await storage.get("pending")??[];
 if(!Number.isSafeInteger(cursor)||cursor<CUTOVER||cursor>now+1||!Array.isArray(pending)||
    pending.some(p=>!p||typeof p.key!=="string"||slotFromKey(p.key)?.route.account!==account||!Number.isSafeInteger(p.next)||!Object.hasOwn(PARKABLE,p.reason)))throw new Closed("cursor-invalid");
 const slots=catchupSlots(account,cursor,now),pendingRows=pending.filter(p=>p.next<=now).sort((a,b)=>a.next-b.next||slotFromKey(a.key).nominal-slotFromKey(b.key).nominal);
 if(!slots.length&&!pendingRows.length)return {account,status:"no-due-slot",pending:pending.length};
 await github.identity();
 const route=ROUTES.find(r=>r.account===account),state=await github.ref(route.branch),ledger=await github.ledger(route.branch,state);
 async function advance(slot,reason=null,waiver=null){
  await storage.transaction(async txn=>{
   const current=await txn.get("cursor")??CUTOVER,old=await txn.get("pending")??[];
   const updated=old.filter(p=>p.key!==slot.recoveryKey);
   if(reason)updated.push({key:slot.recoveryKey,next:now+PARKABLE[reason]*MINUTE,reason});
   if(waiver){
    if(waiver!==ownerWaiver(slot))throw new Closed("waiver-invalid");
    const waived=await txn.get("waived")??{};
    if(!waived||typeof waived!=="object"||Array.isArray(waived)||Object.keys(waived).some(k=>ownerWaiver(slotFromKey(k))!==waived[k]?.reason))throw new Closed("waiver-audit-invalid");
    await txn.put("waived",{...waived,[slot.recoveryKey]:waived[slot.recoveryKey]??{reason:waiver,recordedAt:new Date(now).toISOString()}});
   }
   // Bound stored backlog for operator visibility, not eviction.
   if(updated.length>4096)throw new Closed("pending-capacity-reconcile");
   await txn.put("pending",updated);
   if(current<=slot.nominal)await txn.put("cursor",slot.nominal+1);
  });
 }
 async function examine(slot){
  const status=slotStatus(ledger,slot);
  if(status==="already-published"){await advance(slot);return null}
  const waiver=ownerWaiver(slot);
  if(Object.hasOwn(PARKABLE,status)&&!waiver){await advance(slot,status);return result(slot,status,{pending:true})}
  if(status!=="missing"&&!(waiver&&status==="slot-known-preintent-failure"))return result(slot,status);
  const outcome=await runSlot(slot);
  const reason=outcome?.status;
  if(reason==="owner-waived-no-recovery"){
   if(!waiver||outcome?.slot!==slot.nominalKey||outcome?.reason!==waiver)throw new Closed("waiver-invalid");
   await advance(slot,null,waiver);return outcome;
  }
  if(Object.hasOwn(PARKABLE,reason)){await advance(slot,reason);return {...outcome,pending:true}}
  // Fresh ledger proof will be needed on the following tick. No advance
  // on successful comment, uncertain outcome, active workflow or unknown.
  return outcome;
 }
 // At most one pending recheck, then one frontier dispatch if that
 // predecessor is safely parked/verified. Never send two comments per wake.
 let parked=null;
 if(pendingRows.length){
  const p=pendingRows[0],slot=slotFromKey(p.key);
  const outcome=await examine(slot);
  if(outcome&&!outcome.pending)return outcome;
  if(outcome)parked=outcome;
 }
 for(const slot of slots){
  if(pendingRows[0]?.key===slot.recoveryKey)continue;
  const outcome=await examine(slot);
  if(outcome)return parked?{...outcome,parkedSlot:parked.slot,parkedStatus:parked.status}:outcome;
 }
 return parked??{account,status:"verified-cursor-advanced"};
}
export class RecoveryCoordinator {
 constructor(ctx,env){this.ctx=ctx;this.env=env;this.scanning=false;}
 async fetch(request){
  if(![INTERNAL,SCAN].includes(request.url)||request.method!=="POST")return new Response("Not found",{status:404});
  try{
   const raw=await request.text();if(raw.length>256)return new Response("Bad request",{status:400});
   const body=JSON.parse(raw);if(!body||Object.keys(body).length!==1)return new Response("Bad request",{status:400});
   // Never use RECOVERY_ARMED on this held audit release. The independent
   // HTTP client also denies all non-GET; even accidental arm cannot send.
   const armed=false;const storage=new AuditStorage(this.ctx.storage);
   let outcome;
   if(request.url===SCAN){
    if(!ACCOUNTS.includes(body.account))return new Response("Bad request",{status:400});
    if(this.scanning)return Response.json({account:body.account,status:"account-scan-active",mode:AUDIT_MODE,githubWrites:false,durableWrites:false});
    this.scanning=true;let audit=null,github=null;
    try{
     github=new AuditGitHub(this.env.GH_RECOVERY_TOKEN);
     audit=await auditAccount(body.account,github);
     outcome=await scanAccount({account:body.account,github,storage,armed,
      runSlot:async slot=>{
       const id=this.env.RECOVERY_COORDINATOR.idFromName(slot.recoveryKey);
       const response=await this.env.RECOVERY_COORDINATOR.get(id).fetch(INTERNAL,{method:"POST",
          headers:{"content-type":"application/json"},body:JSON.stringify({key:slot.recoveryKey})});
       if(!response.ok)throw new Closed("coordinator-unavailable");
       return response.json();
      }});
     const previewStatus=outcome.status==="verified-cursor-advanced"?"audit-verified-frontier-preview":outcome.status==="owner-waived-no-recovery"?"audit-owner-waiver-preview":outcome.status;
     outcome={...outcome,status:previewStatus,audit,githubReadsTotal:github.calls,scanPreview:true};
    }catch(error){outcome={account:body.account,status:stopped(error),...safeDetails(error),audit:audit??{status:"audit-read-failed"},githubReadsTotal:github?.calls??0}}finally{this.scanning=false}
   }else{
    const slot=slotFromKey(body.key);
    if(!slot||!isDue(slot,Date.now()))return Response.json({status:"not-yet-due",mode:AUDIT_MODE,githubWrites:false,durableWrites:false});
    try{outcome=await runRecovery({slot,github:new AuditGitHub(this.env.GH_RECOVERY_TOKEN),storage,armed})}
    catch(error){outcome=result(slot,stopped(error),safeDetails(error))}
   }
   outcome={...outcome,mode:AUDIT_MODE,githubWrites:false,durableWrites:false};
   console.log(JSON.stringify(outcome));return Response.json(outcome);
  }catch{return new Response("Bad request",{status:400})}
 }
}
export {scanAccount};
export default {
 async fetch(){return new Response("Not found",{status:404})},
 async scheduled(controller,env){
  if(controller.cron!==CRON||!Number.isFinite(controller.scheduledTime)||controller.scheduledTime>Date.now()+2000)return [];
  // Preserve existing account/slot Durable Object names. Simulate the
  // original oldest-slot scan against read-only durable storage.
  return Promise.all(ACCOUNTS.map(async account=>{
   try{const id=env.RECOVERY_COORDINATOR.idFromName("catchup-v3:"+account);
    const response=await env.RECOVERY_COORDINATOR.get(id).fetch(SCAN,{method:"POST",
      headers:{"content-type":"application/json"},body:JSON.stringify({account})});
    if(!response.ok)throw Error("coordinator-unavailable");return response.json();
   }catch{const fallback={account,status:"coordinator-unavailable",mode:AUDIT_MODE,githubWrites:false,durableWrites:false};console.log(JSON.stringify(fallback));return fallback}
  }));
 }
};
