/**
 * Offline dispatch-state contract only. Deliberately not imported by a Worker
 * or publisher. No actual command string, HTTP client, secrets, live adapter or
 * production admission exists. The provider/publisher owns internal stages.
 */
import {ACCOUNTS,ROUTES,CUTOVER,REPO_ID,OWNER_ID,SCHEDULE_CUTOVER_DAY,THREE_REELS_CUTOVER_DAY,catchupSlots,slotFromKey,isDue,isSha,ownerWaiver,qualityHeld} from "../registry.mjs";
import {slotStatus,verified} from "../ledger.mjs";
export const LIVE_ROUTER_ENABLED=false,MAX_ATTEMPTS=4,MAX_SUBREQUESTS=48;
const MINS=60_000,MAX_RECORDS=4096;
const obj=x=>x!==null&&typeof x==="object"&&!Array.isArray(x);
const sha256=x=>typeof x==="string"&&/^[a-f0-9]{64}$/.test(x);
const requestId=x=>typeof x==="string"&&/^[a-f0-9]{32}$/.test(x);
const integer=x=>Number.isSafeInteger(x)&&x>0;
const phases=new Set(["pending","retry-wait","sending","accepted","uncertain","held","complete","waived"]);
const highStates=new Set(["pending","retry","running","held","complete"]);
const transient=new Set(["rate-limit","temporary-transport","server-unavailable","queue-active","read-timeout"]);
const neverSend=new Set(["authorization","contract-drift","configuration","route-drift","quality-hold","ambiguous-publish","unknown-history","provider-unverified"]);
const permanent=new Set(["authorization","contract-drift","configuration","route-drift","owner-or-contract-held","read-retry-exhausted"]);
const coordinators=new WeakMap();
// One actual account-DO instance must own this coordinator. Offline fixture
// binds to a single storage identity; this is not a distributed lock.
export function createAccountCoordinator(storage,account){
 let byAccount=coordinators.get(storage);if(!byAccount){byAccount=new Map();coordinators.set(storage,byAccount)}
 if(byAccount.has(account))return byAccount.get(account);
 let tail=Promise.resolve();const owners=new Map(),signals=new Map();
 const c=Object.freeze({account,storage,serial(fn){const run=tail.then(fn);tail=run.catch(()=>{});return run},begin(intent){if(owners.size||owners.has(intent.requestId))return false;owners.set(intent.requestId,intent.slotKey);return true},owns(id,key){return owners.get(id)===key},active(id){return owners.has(id)},finish(id){owners.delete(id);signals.delete(id)},signal(key,reason){for(const [id,k] of owners){if(key!==null&&k!==key)continue;if(signals.get(id)!=="verified-ledger")signals.set(id,reason);}},cancellation(id){return signals.get(id)??null}});
 byAccount.set(account,c);return c;
}
function routeIdentity(c){return Object.fromEntries(ROUTES.map(r=>[r.id,{account:r.account,issueNumber:r.issue,issueId:c.issueIds[r.id]}]).sort(([a],[b])=>a.localeCompare(b)))}
export async function routeIdentityDigest(c){const bytes=new TextEncoder().encode(JSON.stringify(routeIdentity(c)));return [...new Uint8Array(await crypto.subtle.digest("SHA-256",bytes))].map(x=>x.toString(16).padStart(2,"0")).join("");}
const frozenReason=r=>permanent.has(r);
const keyOf=account=>"held-router-v1:"+account;
const copy=x=>structuredClone(x);
const noSend=(status,extra={})=>({status,dispatched:false,...extra});
export function budget(){
 let n=0;return Object.freeze({take(){if(n>=MAX_SUBREQUESTS)throw Error("request-budget");return ++n},used(){return n}});
}
function contractOk(c){
 return obj(c)&&c.mode==="offline-fixture"&&c.releaseReviewed===true&&c.generativeEntryReviewed===true&&c.downstreamIdempotencyReviewed===true&&c.idempotencyScope==="account-slot-contract"&&
  isSha(c.head)&&sha256(c.contractDigest)&&sha256(c.scheduleDigest)&&sha256(c.routeMapDigest)&&integer(c.releaseAt)&&c.releaseAt>=CUTOVER&&
  obj(c.issueIds)&&Object.keys(c.issueIds).length===ROUTES.length&&ROUTES.every(r=>integer(c.issueIds[r.id]))&&new Set(Object.values(c.issueIds)).size===ROUTES.length&&c.transport==="owner-comment";
}
function slotOk(key,account,contract){
 const s=slotFromKey(key);return s&&s.route.account===account&&s.nominal>=contract.releaseAt?s:null;
}
export function initState(account,contract){
 if(!ACCOUNTS.includes(account)||!contractOk(contract))throw Error("unadmitted-fixture");
 return {schema:1,account,releaseAt:contract.releaseAt,head:contract.head,contractDigest:contract.contractDigest,scheduleDigest:contract.scheduleDigest,routeMapDigest:contract.routeMapDigest,cursor:contract.releaseAt,routeIdentity:routeIdentity(contract),flight:null,blocked:null,readBackoff:null,records:{}};
}
function boundState(s,account,c){
 if(!obj(s)||s.schema!==1||!(s.blocked===null||obj(s.blocked)&&frozenReason(s.blocked.reason)&&integer(s.blocked.at))||!(s.readBackoff===null||obj(s.readBackoff)&&transient.has(s.readBackoff.reason)&&integer(s.readBackoff.retryAt)&&integer(s.readBackoff.attempts)&&s.readBackoff.attempts<MAX_ATTEMPTS)||s.routeMapDigest!==c.routeMapDigest||JSON.stringify(s.routeIdentity)!==JSON.stringify(routeIdentity(c))||s.account!==account||s.releaseAt!==c.releaseAt||s.head!==c.head||s.contractDigest!==c.contractDigest||s.scheduleDigest!==c.scheduleDigest||!integer(s.cursor)||s.cursor<s.releaseAt||!obj(s.records)||Object.keys(s.records).length>MAX_RECORDS)return false;
 for(const [key,r] of Object.entries(s.records)){
  const slot=slotOk(key,account,c);
  if(!slot||slot.nominal>=s.cursor||!obj(r)||r.key!==key||!phases.has(r.phase)||!Number.isSafeInteger(r.attempts)||r.attempts<0||r.attempts>MAX_ATTEMPTS||!Array.isArray(r.history)||r.history.length!==Math.max(0,r.attempts-1)||r.history.some((x,i)=>!obj(x)||x.attempt!==i+1||!requestId(x.requestId)||x.provenNoSend!==true))return false;
  if(r.attempts>0&&(!obj(r.intent)||r.intent.slotKey!==key||r.intent.account!==account||r.intent.routeId!==slot.route.id||r.intent.issueNumber!==slot.route.issue||r.intent.issueId!==c.issueIds[slot.route.id]||r.intent.attempt!==r.attempts||!requestId(r.intent.requestId)||r.intent.head!==c.head||r.intent.contractDigest!==c.contractDigest||r.intent.scheduleDigest!==c.scheduleDigest||r.intent.routeMapDigest!==c.routeMapDigest||r.intent.idempotencyKey!==stableKey(slot,c)))return false;
  if(r.attempts===0&&r.intent!==undefined)return false;
  if(["sending","accepted","uncertain","retry-wait"].includes(r.phase)&&r.attempts===0)return false;
  if(r.phase==="accepted"&&!receiptOk(r.receipt,r.intent,c))return false;
  if(r.phase==="retry-wait"&&(!integer(r.retryAt)||r.provenNoSend!==true))return false;
 }
 const ids=Object.values(s.records).flatMap(r=>[...r.history.map(x=>x.requestId),...(r.intent?[r.intent.requestId]:[])]);if(new Set(ids).size!==ids.length)return false;
 if(s.flight!==null){
  const f=s.flight, r=obj(f)&&s.records[f.key];
  if(!r||r.phase!=="sending"||r.intent.requestId!==f.requestId||!(f.cancel===undefined||["verified-ledger","occupancy-or-unsafe"].includes(f.cancel))||!(f.sendReady===undefined||f.sendReady===true))return false;
 }else if(Object.values(s.records).some(r=>r.phase==="sending"))return false;
 return true;
}
function receiptOk(receipt,intent,c){
 return obj(receipt)&&receipt.status==="accepted"&&receipt.repoId===REPO_ID&&receipt.ownerId===OWNER_ID&&receipt.issueId===c.issueIds[intent.routeId]&&receipt.issueId===intent.issueId&&receipt.routeId===intent.routeId&&receipt.issueNumber===intent.issueNumber&&receipt.slotKey===intent.slotKey&&receipt.account===intent.account&&receipt.head===c.head&&receipt.contractDigest===c.contractDigest&&receipt.scheduleDigest===c.scheduleDigest&&receipt.routeMapDigest===c.routeMapDigest&&receipt.idempotencyKey===intent.idempotencyKey&&receipt.requestId===intent.requestId&&integer(receipt.commentId)&&(!Object.hasOwn(receipt,"runId")||integer(receipt.runId));
}
function evidenceOk(e,slot,c){
 return obj(e)&&e.complete===true&&e.authoritativeLedger===true&&e.repoId===REPO_ID&&e.ownerId===OWNER_ID&&e.issueId===c.issueIds[slot.route.id]&&e.routeId===slot.route.id&&e.issueNumber===slot.route.issue&&e.account===slot.route.account&&e.slotKey===slot.recoveryKey&&e.head===c.head&&e.contractDigest===c.contractDigest&&e.scheduleDigest===c.scheduleDigest&&typeof e.queueIdle==="boolean"&&typeof e.accountClean==="boolean"&&obj(e.ledger)&&Number.isSafeInteger(e.exactCommandCount)&&e.exactCommandCount>=0;
}
function stableKey(slot,c){return [slot.route.account,slot.recoveryKey,c.contractDigest,c.routeMapDigest].join("|")}
function intentFor(slot,contract,attempt,id){
 if(!requestId(id)||!integer(attempt)||attempt>MAX_ATTEMPTS)throw Error("fixture-intent-invalid");
 return {slotKey:slot.recoveryKey,account:slot.route.account,routeId:slot.route.id,issueNumber:slot.route.issue,issueId:contract.issueIds[slot.route.id],head:contract.head,contractDigest:contract.contractDigest,scheduleDigest:contract.scheduleDigest,routeMapDigest:contract.routeMapDigest,idempotencyKey:stableKey(slot,contract),attempt,requestId:id};
}
function terminalRetry(now,attempt,hint,jitter){
 // Retry only a definitely pre-send transient failure. A server Retry-After
 // timestamp is a minimum; if not sane, hold rather than silently retry early.
 if(hint!==undefined&&(!integer(hint)||hint<now||hint>now+7*86400000))return null;
 if(attempt>=MAX_ATTEMPTS)return null;
 const delay=Math.min(30*MINS,5*MINS*2**Math.max(0,attempt-1));
 const r=jitter();if(!Number.isFinite(r)||r<0||r>1)return null;
 return Math.max(now+delay+Math.floor(delay*r/4),hint??0);
}
async function mutate(storage,account,c,fn){
 const out=await storage.transaction(async tx=>{
  let s=await tx.get(keyOf(account));
  if(s===undefined)s=initState(account,c);
  if(!boundState(s,account,c))throw Error("durable-state-drift");
  const result=fn(copy(s));
  if(!obj(result)||!boundState(result.state,account,c))throw Error("invalid-state-transition");
  await tx.put(keyOf(account),result.state);return result.value;
 });
 await storage.sync();return out;
}
async function stateRead(storage,account,c){
 const x=await storage.get(keyOf(account));if(!boundState(x,account,c))throw Error("durable-state-drift");return x;
}
async function discover(storage,account,c,now){
 return mutate(storage,account,c,s=>{
  if(s.blocked)return {state:s,value:false};
  const found=catchupSlots(account,s.cursor,now,32);
  for(const slot of found){
   if(!Object.hasOwn(s.records,slot.recoveryKey))s.records[slot.recoveryKey]={key:slot.recoveryKey,phase:"pending",attempts:0,history:[]};
   s.cursor=Math.max(s.cursor,slot.nominal+1);
  }
  if(Object.keys(s.records).length>MAX_RECORDS)throw Error("pending-capacity-hold");
  return {state:s,value:true};
 });
}
async function finishFlight(storage,account,c,intent,phase,add={},block=null,throttle=null){
 return mutate(storage,account,c,s=>{
  const r=s.records[intent.slotKey];
  if(r?.phase!=="sending"||r.intent.requestId!==intent.requestId||s.flight?.key!==intent.slotKey||s.flight.requestId!==intent.requestId)throw Error("flight-cas-failed");
  s.records[intent.slotKey]={...r,phase,...add};s.flight=null;if(block){if(!s.blocked)s.blocked=block;}if(throttle&&(!s.readBackoff||s.readBackoff.retryAt<throttle.retryAt))s.readBackoff=throttle;
  return {state:s,value:true};
 });
}
async function updateRecord(storage,account,c,key,old,update,releaseFlight=false){
 return mutate(storage,account,c,s=>{
  const cur=s.records[key];
  if(JSON.stringify(cur)!==JSON.stringify(old))throw Error("record-cas-failed");
  s.records[key]=update;
  if(releaseFlight){if(createAccountCoordinator(storage,account).active(old.intent?.requestId)||s.flight?.key!==key||s.flight?.requestId!==old.intent?.requestId)throw Error("flight-cas-failed");s.flight=null;}
  return {state:s,value:true};
 });
}
async function recordReadBackoff(storage,account,c,reason,now,hint,jitter){
 return mutate(storage,account,c,s=>{if(s.blocked)return {state:s,value:false};if(s.readBackoff&&now<s.readBackoff.retryAt)return {state:s,value:true};const attempts=(s.readBackoff?.attempts??0)+1;const retryAt=terminalRetry(now,attempts,hint,jitter);if(retryAt===null){s.blocked={reason:"read-retry-exhausted",at:now};s.readBackoff=null;return {state:s,value:false}}s.readBackoff={reason,retryAt,attempts};return {state:s,value:true};});
}
async function clearReadBackoff(storage,account,c,expected){return mutate(storage,account,c,s=>{if(JSON.stringify(s.readBackoff)!==JSON.stringify(expected))throw Error("read-backoff-cas");s.readBackoff=null;return {state:s,value:true}})}
async function freeze(storage,account,c,reason,now){
 return mutate(storage,account,c,s=>{if(!s.blocked)s.blocked={reason,at:now};return {state:s,value:true};});
}
function safePreflight(e,slot,c){
 if(!evidenceOk(e,slot,c))return "contract-drift";
 if(e.checked!==true)return transient.has(e.reason)||neverSend.has(e.reason)?e.reason:"unknown-history";
 if(!e.queueIdle)return "queue-active";
 if(!e.accountClean)return "ambiguous-publish";
 if(e.exactCommandCount!==0)return "unknown-history";
 const ledger=slotStatus(e.ledger,slot);
 return ledger==="missing"?null:ledger==="already-published"?"already-published":ledger==="slot-known-preintent-failure"||ledger==="voice-attempt-pending"?"provider-unverified":"ambiguous-publish";
}
function expectedFormat(slot){if(slot.route.kind!=="mixed")return slot.route.kind;return (slot.day<SCHEDULE_CUTOVER_DAY?[6,14]:slot.day<THREE_REELS_CUTOVER_DAY?[10,14]:[10]).includes(slot.hour)?"carousel":"reel"}
function exactPublished(e,slot,c){
 const p=e.publicationProof,row=e.ledger.slots?.[slot.nominalKey],format=expectedFormat(slot),actual=slot.route.account==="exams"?(row?.kind==="carousel"?"carousel":["mcq_reel","concept_reel"].includes(row?.kind)?"reel":null):slot.nominalKey.startsWith("reel-")?"reel":"carousel";
 return obj(p)&&p.slotKey===slot.recoveryKey&&p.nominalKey===slot.nominalKey&&p.routeId===slot.route.id&&p.account===slot.route.account&&p.format===format&&actual===format&&p.contractDigest===c.contractDigest&&p.actualArtifactVerified===true&&p.mediaId===row?.media_id&&p.permalink===row?.permalink&&verified(slot.nominalKey,row,slot.route.account);
}
function exactRuntimeProof(e,record,c){
 const r=e.runtime;
 return obj(r)&&highStates.has(r.state)&&receiptOk(r.receipt,record.intent,c)&&
  (!record.receipt||record.receipt.commentId===r.receipt.commentId&&(!Object.hasOwn(record.receipt,"runId")||r.receipt.runId===record.receipt.runId))&&e.exactCommandCount===1?r:null;
}
export async function tick({account,contract,storage,adapter,coordinator,clock=Date.now,makeId,jitter=()=>0}){
 // This prototype intentionally runs only the test adapter contract.
 // No enabling setting or production default can authorize live transport.
 if(!contractOk(contract)||!ACCOUNTS.includes(account)||!obj(storage)||coordinator!==createAccountCoordinator(storage,account)||!obj(adapter)||typeof adapter.read!=="function"||typeof adapter.sendFixture!=="function"||typeof makeId!=="function")return noSend("held-no-production-admission");
 try{if(await routeIdentityDigest(contract)!==contract.routeMapDigest)return noSend("held-no-production-admission")}catch{return noSend("held-no-production-admission")}
 const now=clock();if(!integer(now)||now<contract.releaseAt)return noSend("not-due");
 const shared=budget();
 try{if(await discover(storage,account,contract,now)===false)return noSend("account-permanent-held");}catch{return noSend("durable-state-held")}
 let s;try{s=await stateRead(storage,account,contract)}catch{return noSend("durable-state-held")}
 if(s.readBackoff&&clock()<s.readBackoff.retryAt)return noSend("account-read-backoff");
 const ordered=Object.keys(s.records).map(k=>slotOk(k,account,contract)).filter(Boolean).sort((a,b)=>a.nominal-b.nominal);
 let parked=false;
 for(const slot of ordered){
  const key=slot.recoveryKey,r=s.records[key];
  if(["complete","waived"].includes(r.phase))continue;
  // A recovered flight must be read-only reconciled first; a different slot
  // cannot dispatch while a crashed sending lease is unresolved.
  if(s.flight&&s.flight.key!==key){parked=true;continue;}
  if(!isDue(slot,clock()))continue;
  let e;
  try{shared.take();e=await adapter.read({slotKey:key,account,head:contract.head,contractDigest:contract.contractDigest,requestId:r.intent?.requestId??null},shared)}
  catch{coordinator.signal(null,"occupancy-or-unsafe");try{const retry=await recordReadBackoff(storage,account,contract,"temporary-transport",clock(),undefined,jitter);return noSend(retry?"account-read-backoff":"account-permanent-held",{slot:key});}catch{return noSend("durable-state-held")}}
  if(!evidenceOk(e,slot,contract)){coordinator.signal(null,"occupancy-or-unsafe");try{await coordinator.serial(()=>freeze(storage,account,contract,"owner-or-contract-held",clock()));}catch{return noSend("durable-state-held")}return noSend("owner-or-contract-held",{slot:key});}
  if(e.checked!==true){const why=transient.has(e.reason)||neverSend.has(e.reason)?e.reason:"contract-drift";if(permanent.has(why)){coordinator.signal(null,"occupancy-or-unsafe");try{await coordinator.serial(()=>freeze(storage,account,contract,why,clock()));}catch{return noSend("durable-state-held")}return noSend("account-permanent-held",{slot:key});}if(transient.has(why)){coordinator.signal(null,"occupancy-or-unsafe");try{const retry=await recordReadBackoff(storage,account,contract,why,clock(),e.retryAfter,jitter);return noSend(retry?"account-read-backoff":"account-permanent-held",{slot:key});}catch{return noSend("durable-state-held")}}return noSend("account-reconciliation-held",{slot:key});}
  if(s.readBackoff){try{await clearReadBackoff(storage,account,contract,s.readBackoff);s=await stateRead(storage,account,contract);}catch{return noSend("durable-state-held")}}
  const ledger=slotStatus(e.ledger,slot);
  // Synchronously signal the active local owner before any awaited state
  // read, including while that owner waits for send-ready durable sync.
  const exactProof=ledger==="already-published"&&exactPublished(e,slot,contract);
  const unsafeAccount=!e.queueIdle||!e.accountClean||["slot-occupied","unresolved-ledger","ledger-invalid","bootstrap-missing"].includes(ledger)||(ledger==="already-published"&&!exactProof)||e.exactCommandCount>1;
  const observedCancel=unsafeAccount?"occupancy-or-unsafe":exactProof?"verified-ledger":ledger!=="missing"||e.exactCommandCount!==0?"occupancy-or-unsafe":null;
  // A clean proof of one nominal is slot-scoped; account-wide unsafe evidence
  // cancels any active lease on this account, including a distinct later slot.
  if(observedCancel)coordinator.signal(unsafeAccount?null:key,observedCancel);
  // Observe the current state after I/O, not the pre-read state. An active
  // sender keeps the lease but receives a durable cancellation fence if
  // another authenticated read sees publication/occupancy/unsafe state.
  let live;try{live=await stateRead(storage,account,contract)}catch{return noSend("durable-state-held")}
  if(live.blocked)return noSend("account-permanent-held",{slot:key});
  if(live.flight&&coordinator.active(live.flight.requestId)){
   if(live.flight.key===key||unsafeAccount){
    const activeKey=live.flight.key;
    const cancel=observedCancel;
    if(cancel)try{await coordinator.serial(()=>mutate(storage,account,contract,current=>{if(current.flight?.key!==activeKey||current.flight.requestId!==live.flight.requestId)return {state:current,value:false};if(current.flight.cancel!=="verified-ledger")current.flight.cancel=cancel;return {state:current,value:true};}));}catch{return noSend("durable-state-held")}
   }
   return noSend("account-flight-active",{slot:key});
  }
  if(JSON.stringify(live.records[key])!==JSON.stringify(r))return noSend("record-changed-reconcile",{slot:key});
  if(ledger==="already-published"){
   if(!exactPublished(e,slot,contract))return noSend("publication-format-or-nominal-held",{slot:key});
   try{await coordinator.serial(()=>updateRecord(storage,account,contract,key,r,{...r,phase:"complete",verifiedLedger:true},s.flight?.key===key));}catch{return noSend("durable-state-held")}
   s=await stateRead(storage,account,contract);continue;
  }
  if(ownerWaiver(slot)){
   if(e.queueIdle&&e.accountClean&&e.exactCommandCount===0&&!s.flight&&r.attempts===0){
    try{await updateRecord(storage,account,contract,key,r,{...r,phase:"waived"});}catch{return noSend("durable-state-held")}
    s=await stateRead(storage,account,contract);continue;
   }
   parked=true;continue;
  }
  if(["sending","accepted","uncertain"].includes(r.phase)){
   const p=exactRuntimeProof(e,r,contract);
   if(p&&(r.phase!=="accepted"||r.receipt.runId!==p.receipt.runId||r.runtimeState!==p.state)){
    try{await coordinator.serial(()=>updateRecord(storage,account,contract,key,r,{...r,phase:"accepted",receipt:p.receipt,runtimeState:p.state},r.phase==="sending"));}catch{return noSend("durable-state-held")}
    s=await stateRead(storage,account,contract);
   }
   // Even terminal generation failure/retry/complete cannot launch another
   // GitHub command; the stage machine owns retry and ledger is sole proof.
   if(s.flight||!e.queueIdle||!e.accountClean||e.exactCommandCount>1||p&&["pending","running","retry"].includes(p.state)||["slot-occupied","unresolved-ledger","ledger-invalid"].includes(ledger))return noSend("account-reconciliation-held",{slot:key});
   parked=true;continue;
  }
  if(r.phase==="held"){parked=true;continue;}
  if(s.flight)return noSend("account-reconciliation-held",{slot:key});
  if(qualityHeld(slot,clock())){parked=true;continue;} // current real quality gate cannot be bypassed
  if(r.phase==="retry-wait"&&clock()<r.retryAt){parked=true;continue;}
  const why=safePreflight(e,slot,contract);
  if(why!==null){
   if(transient.has(why)){parked=true;continue;} // no claim or POST yet
   if(why==="ambiguous-publish")return noSend("account-reconciliation-held",{slot:key});
   try{await updateRecord(storage,account,contract,key,r,{...r,phase:"held",reason:why});}catch{return noSend("durable-state-held")}
   s=await stateRead(storage,account,contract);parked=true;continue;
  }
  let intent,owned=false;
  try{intent=intentFor(slot,contract,r.attempts+1,makeId());if(intent.requestId===r.intent?.requestId||coordinator.active(intent.requestId))throw Error("reused-request");
   if(!coordinator.begin(intent))throw Error("account-owner-active");owned=true;
   await mutate(storage,account,contract,current=>{
    if(current.blocked||current.flight||JSON.stringify(current.records[key])!==JSON.stringify(r))throw Error("claim-race");
    const history=r.intent?[...r.history,{attempt:r.intent.attempt,requestId:r.intent.requestId,provenNoSend:r.provenNoSend===true,reason:r.reason}]:r.history;
    current.records[key]={...r,phase:"sending",intent,attempts:intent.attempt,history,provenNoSend:false};
    current.flight={key,requestId:intent.requestId};return {state:current,value:true};
   });
  }catch{if(owned)coordinator.finish(intent.requestId);return noSend("durable-claim-held",{slot:key})}
  try{
  // Second complete evidence read after persisted/synced write-ahead lease.
  let pre,reason;
  try{shared.take();pre=await adapter.read({slotKey:key,account,head:contract.head,contractDigest:contract.contractDigest,requestId:intent.requestId},shared);reason=safePreflight(pre,slot,contract)}catch{reason="temporary-transport"}
  if(reason===null&&(!isDue(slot,clock())||qualityHeld(slot,clock())))reason="quality-hold";
  if(reason!==null){
   let delay=transient.has(reason)?terminalRetry(clock(),intent.attempt,pre?.retryAfter,jitter):null;
   try{await coordinator.serial(()=>finishFlight(storage,account,contract,intent,delay===null?"held":"retry-wait",{reason,provenNoSend:true,...(delay===null?{}:{retryAt:delay})},permanent.has(reason)?{reason,at:clock()}:transient.has(reason)&&delay===null?{reason:"read-retry-exhausted",at:clock()}:null,delay===null?null:{reason,retryAt:delay,attempts:intent.attempt}));}catch{return noSend("durable-state-held")}
   return noSend(delay===null?"pre-send-held":"safe-pre-send-retry-wait",{slot:key});
  }
  // Final authorization is a serializable transaction, not a generic
  // (potentially stale) storage.get snapshot. Single account coordinator
  // serializes the sender and reconciliation writes; synchronous cancellation
  // signals cover the interval while the durable send-ready CAS sync awaits.
  return await coordinator.serial(async()=>{
   let decision;
   try{
    decision=await mutate(storage,account,contract,current=>{
     const cr=current.records[key],f=current.flight;
     if(!coordinator.owns(intent.requestId,key)||cr?.phase!=="sending"||cr.intent.requestId!==intent.requestId||f?.key!==key||f.requestId!==intent.requestId||f.sendReady===true)throw Error("send-ready-cas-failed");
     const cancel=f.cancel??coordinator.cancellation(intent.requestId);
     if(current.blocked||cancel||current.readBackoff&&clock()<current.readBackoff.retryAt)return {state:current,value:{stop:true,cancel,blocked:!!current.blocked,throttle:current.readBackoff?.retryAt}};
     f.sendReady=true; // persisted atomic one-shot readiness; crash remains uncertain
     return {state:current,value:{stop:false}};
    });
   }catch{return noSend("send-fence-held",{slot:key})}
   // mutate's sync finished. No await between signal check, budget reservation
   // and invoking the single downstream idempotent transport.
   const signaled=coordinator.cancellation(intent.requestId);
   if(decision.stop||signaled){
    const cancel=signaled==="verified-ledger"?"verified-ledger":decision.cancel??signaled;
    const next=!cancel&&!decision.blocked&&decision.throttle?terminalRetry(clock(),intent.attempt,decision.throttle,jitter):null;
    const phase=cancel==="verified-ledger"?"complete":next!==null?"retry-wait":"held";
    try{await finishFlight(storage,account,contract,intent,phase,{reason:"concurrent-reconciliation-before-send",provenNoSend:true,...(phase==="complete"?{verifiedLedger:true}:next!==null?{retryAt:next}:{})});}catch{return noSend("durable-state-held")}
    return noSend("send-fence-cancelled",{slot:key});
   }
   try{shared.take()}catch{
    try{await finishFlight(storage,account,contract,intent,"held",{reason:"request-budget",provenNoSend:true});}catch{}
    return noSend("pre-send-budget-held",{slot:key});
   }
   try{
    const receipt=await adapter.sendFixture(copy(intent),shared);
    if(!receiptOk(receipt,intent,contract))throw Error("unconfirmed-receipt");
    await finishFlight(storage,account,contract,intent,"accepted",{receipt,runtimeState:"pending"});
    return {status:"accepted-not-published",dispatched:true,slot:key,commentId:receipt.commentId};
   }catch{
    try{await finishFlight(storage,account,contract,intent,"uncertain",{reason:"transport-outcome-unresolved"});}catch{}
    return {status:"dispatch-outcome-uncertain",dispatched:true,slot:key};
   }
  });
  }finally{coordinator.finish(intent.requestId)}
 }
 return noSend(parked||s.flight?"pending-reconciliation":"no-due-slot");
}
