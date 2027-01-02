import test from "node:test";
import assert from "node:assert/strict";
import {tick,initState,LIVE_ROUTER_ENABLED,MAX_ATTEMPTS,routeIdentityDigest,createAccountCoordinator} from "./router.mjs";
import {slotFromKey,REPO_ID,OWNER_ID} from "../registry.mjs";
const day="2027-01-01",at=(h,m=0)=>Date.parse(day+"T"+String(h).padStart(2,"0")+":"+String(m).padStart(2,"0")+":00+05:30");
const FIRST=REPO_ID+":exams:"+day+"-0600",SECOND=REPO_ID+":exams:"+day+"-1000";
const C={mode:"offline-fixture",releaseReviewed:true,generativeEntryReviewed:true,downstreamIdempotencyReviewed:true,idempotencyScope:"account-slot-contract",head:"a".repeat(40),contractDigest:"b".repeat(64),scheduleDigest:"c".repeat(64),releaseAt:at(6),issueIds:{"nursing-carousel":101,"nursing-reel":103,exams:102},transport:"owner-comment"};
C.routeMapDigest=await routeIdentityDigest(C);
const key="held-router-v1:exams";
const empty=()=>({version:1,account:"sarkaripe.exams",slots:{},used_ids:[],used_stems:[]});
const published=k=>({status:"published",media_id:"12345",kind:k,permalink_verified:true,permalink:"https://www.instagram.com/"+(k==="carousel"?"p":"reel")+"/Example/"});
function store(){
 let data={},tail=Promise.resolve(),syncs=0;
 const self={failSyncAt:null,syncHook:null,get:async k=>structuredClone(data[k]),put:async(k,v)=>{data[k]=structuredClone(v)},
  transaction(fn){const next=tail.then(async()=>{let tmp=structuredClone(data);let out=await fn({get:async k=>structuredClone(tmp[k]),put:async(k,v)=>{tmp[k]=structuredClone(v)}});data=tmp;return out});tail=next.catch(()=>{});return next},
  async sync(){if(++syncs===self.failSyncAt)throw Error("storage-sync-fixture-failure");if(self.syncHook)await self.syncHook(syncs,structuredClone(data))}
 };return self;
}
function fixture(){
 let now=at(6,12),counter=0;
 const storage=store(),coordinator=createAccountCoordinator(storage,"exams"),calls=[],accepted=new Map(),readCounts=new Map(),ctx={ledger:empty(),queueIdle:true,accountClean:true,readHook:null,sendHook:null,runtimeState:"pending",ownerId:OWNER_ID,exactCount:null};
 function receipt(i){return {status:"accepted",repoId:REPO_ID,ownerId:OWNER_ID,issueId:i.issueId,issueNumber:i.issueNumber,routeId:i.routeId,slotKey:i.slotKey,account:i.account,head:i.head,contractDigest:i.contractDigest,scheduleDigest:i.scheduleDigest,routeMapDigest:i.routeMapDigest,idempotencyKey:i.idempotencyKey,requestId:i.requestId,commentId:123+calls.length,runId:456+calls.length}}
 const adapter={
  async read(query,b){
   const n=(readCounts.get(query.slotKey)??0)+1;readCounts.set(query.slotKey,n);
   const s=slotFromKey(query.slotKey),p=accepted.get(query.slotKey);
   const e={complete:true,authoritativeLedger:true,checked:true,repoId:REPO_ID,ownerId:ctx.ownerId,issueId:C.issueIds[s.route.id],issueNumber:s.route.issue,routeId:s.route.id,account:query.account,slotKey:query.slotKey,head:C.head,contractDigest:C.contractDigest,scheduleDigest:C.scheduleDigest,queueIdle:ctx.queueIdle,accountClean:ctx.accountClean,ledger:ctx.ledger,exactCommandCount:ctx.exactCount??(p?1:0),...(p?{runtime:{state:ctx.runtimeState,receipt:p}}:{})};
   const entry=ctx.ledger.slots[s.nominalKey];
   if(entry?.status==="published")e.publicationProof={slotKey:s.recoveryKey,nominalKey:s.nominalKey,routeId:s.route.id,account:s.route.account,format:entry.kind==="carousel"?"carousel":"reel",contractDigest:C.contractDigest,actualArtifactVerified:true,mediaId:entry.media_id,permalink:entry.permalink};
   return ctx.readHook?ctx.readHook(e,n,b):e;
  },
  async sendFixture(i,b){calls.push(i);const r=receipt(i);return ctx.sendHook?ctx.sendHook(i,r,b): (accepted.set(i.slotKey,r),r)}
 };
 return {ctx,storage,coordinator,calls,accepted,adapter,readCounts,clock:()=>now,setNow:v=>{now=v},run:(extra={})=>tick({account:"exams",contract:C,storage,adapter,coordinator,clock:()=>now,makeId:()=> (++counter).toString(16).padStart(32,"0"),jitter:()=>0,...extra}),state:()=>storage.get(key)};
}
test("production impossible and no idle external read or dispatch",async()=>{
 assert.equal(LIVE_ROUTER_ENABLED,false);let f=fixture();f.setNow(at(6,5));
 assert.equal((await f.run()).status,"no-due-slot");assert.equal(f.readCounts.size,0);assert.equal(f.calls.length,0);
 assert.equal((await f.run({contract:{...C,mode:"production"}})).status,"held-no-production-admission");
});
test("missed clock catches oldest due, later parked slot retained durably",async()=>{
 let f=fixture();f.setNow(at(10,30));let r=await f.run();
 assert.equal(r.slot,FIRST);assert.equal(r.status,"accepted-not-published");assert.equal(f.calls.length,1);
 let s=await f.state();assert.equal(s.records[FIRST].phase,"accepted");assert.equal(s.records[SECOND].phase,"pending");assert.ok(s.cursor>slotFromKey(SECOND).nominal);
 f.ctx.ledger.slots[day+"-0600"]=published("mcq_reel");
 r=await f.run();assert.equal(r.slot,SECOND);assert.equal((await f.state()).records[FIRST].phase,"complete");
});
test("simultaneous tick and storage CAS sends same exact nominal once",async()=>{
 let f=fixture();await Promise.all([f.run(),f.run(),f.run()]);assert.equal(f.calls.length,1);assert.equal((await f.state()).records[FIRST].phase,"accepted");
});
test("accepted command never replayed on stage pending/running/retry/held/complete",async()=>{
 let f=fixture();await f.run();for(const x of ["pending","running","retry","held","complete"]){f.ctx.runtimeState=x;await f.run();assert.equal(f.calls.length,1);assert.equal((await f.state()).records[FIRST].phase,"accepted");}
});
test("complete stage not publication; verified final ledger resolves",async()=>{
 let f=fixture();f.ctx.runtimeState="complete";await f.run();await f.run();assert.equal((await f.state()).records[FIRST].phase,"accepted");
 f.ctx.ledger.slots[day+"-0600"]=published("mcq_reel");await f.run();assert.equal((await f.state()).records[FIRST].phase,"complete");assert.equal(f.calls.length,1);
});
test("accepted-then-timeout reconciles exact receipt without reissue",async()=>{
 let f=fixture();f.ctx.sendHook=(i,r)=>{f.accepted.set(i.slotKey,r);throw Error("transport-timeout-after-accept")};
 assert.equal((await f.run()).status,"dispatch-outcome-uncertain");assert.equal((await f.state()).records[FIRST].phase,"uncertain");
 await f.run();assert.equal((await f.state()).records[FIRST].phase,"accepted");assert.equal(f.calls.length,1);
});
test("unknown transport absence never proves no-send; distinct later clean slot can proceed",async()=>{
 let f=fixture();f.ctx.sendHook=()=>{throw Error("fixture-uncertain")};await f.run();
 await f.run();assert.equal(f.calls.length,1);assert.equal((await f.state()).records[FIRST].phase,"uncertain");
 f.setNow(at(10,20));f.ctx.sendHook=null;await f.run();assert.equal(f.calls.length,2);assert.equal(f.calls[1].slotKey,SECOND);
});
test("unknown account publication or queue busy holds later due slot",async()=>{
 for(const bad of ["queueIdle","accountClean"]){let f=fixture();f.ctx.sendHook=()=>{throw Error("uncertain")};await f.run();f.ctx[bad]=false;f.setNow(at(10,20));assert.equal((await f.run()).status,"account-reconciliation-held");assert.equal(f.calls.length,1)}
});
test("malformed receipt or invalid owner cannot authorize repeat",async()=>{
 let f=fixture();f.ctx.sendHook=(i,r)=>({...r,ownerId:999});await f.run();assert.equal((await f.state()).records[FIRST].phase,"uncertain");await f.run();assert.equal(f.calls.length,1);
 f=fixture();f.ctx.ownerId=999;assert.equal((await f.run()).status,"owner-or-contract-held");assert.equal(f.calls.length,0);
});
test("exact existing comment count, authorization failure and source drift hold no send",async()=>{
 for(const variant of ["existing","authorization","contract"]){let f=fixture();
  if(variant==="existing")f.ctx.exactCount=1;
  if(variant==="authorization")f.ctx.readHook=e=>({...e,checked:false,reason:"authorization"});
  if(variant==="contract")f.ctx.readHook=e=>({...e,contractDigest:"f".repeat(64)});
  await f.run();assert.equal(f.calls.length,0);
 }
});
test("proven no-send transient retry honors Retry-After, new request id and persisted history",async()=>{
 let f=fixture();f.ctx.readHook=(e,n)=>n===2?{...e,checked:false,reason:"rate-limit",retryAfter:at(6,35)}:e;
 assert.equal((await f.run()).status,"safe-pre-send-retry-wait");let s=await f.state();const first=s.records[FIRST].intent.requestId;
 assert.equal(s.records[FIRST].retryAt,at(6,35));assert.equal(f.calls.length,0);
 f.setNow(at(6,34));await f.run();assert.equal(f.calls.length,0);
 f.setNow(at(6,35));assert.equal((await f.run()).status,"accepted-not-published");
 s=await f.state();assert.equal(s.records[FIRST].attempts,2);assert.equal(s.records[FIRST].history[0].requestId,first);assert.notEqual(s.records[FIRST].intent.requestId,first);assert.equal(f.calls.length,1);
});
test("permanent second recheck does not retry",async()=>{
 let f=fixture();f.ctx.readHook=(e,n)=>n===2?{...e,checked:false,reason:"configuration"}:e;
 assert.equal((await f.run()).status,"pre-send-held");f.setNow(at(7));assert.equal((await f.run()).status,"account-permanent-held");assert.equal(f.calls.length,0);assert.equal((await f.state()).records[FIRST].phase,"held");
});
test("bounded transient pre-send retries stop permanently after four claims",async()=>{
 let f=fixture();f.ctx.readHook=(e,n)=>n%2===0?{...e,checked:false,reason:"temporary-transport"}:e;
 for(let i=0;i<MAX_ATTEMPTS;i++){await f.run();let r=(await f.state()).records[FIRST];if(r.retryAt)f.setNow(r.retryAt)}
 const r=(await f.state()).records[FIRST];assert.equal(r.attempts,MAX_ATTEMPTS);assert.equal(r.phase,"held");assert.equal(r.history.length,MAX_ATTEMPTS-1);assert.equal(f.calls.length,0);
});
test("durable sync failure retains sending lease and forbids POST after restart",async()=>{
 let f=fixture();f.storage.failSyncAt=2;assert.equal((await f.run()).status,"durable-claim-held");
 const s=await f.state();assert.equal(s.records[FIRST].phase,"sending");assert.equal(s.flight.key,FIRST);assert.equal(f.calls.length,0);
 f.storage.failSyncAt=null;f.setNow(at(10,20));assert.equal((await f.run()).status,"account-reconciliation-held");assert.equal(f.calls.length,0);
});
test("source contract or schedule drift cannot reinterpret existing state",async()=>{
 let f=fixture();await f.run();assert.equal((await f.run({contract:{...C,scheduleDigest:"d".repeat(64)}})).status,"durable-state-held");assert.equal(f.calls.length,1);
});
test("quality hold refuses current Reel even synthetic fixture",async()=>{
 let f=fixture();let day2="2027-01-02";let newC={...C,releaseAt:Date.parse(day2+"T06:00:00+05:30")};f.setNow(Date.parse(day2+"T06:12:00+05:30"));
 await f.run({contract:newC});assert.equal(f.calls.length,0);
});
test("accepted live stage blocks a distinct later slot even if queue snapshot says idle",async()=>{
 const f=fixture();await f.run();f.setNow(at(10,20));for(const state of ["pending","running","retry"]){f.ctx.runtimeState=state;assert.equal((await f.run()).status,"account-reconciliation-held");assert.equal(f.calls.length,1)}
});
test("corrupt durable intent or unproven ledger cannot authorize dispatch",async()=>{
 const f=fixture();await f.run();const s=await f.state();s.records[FIRST].intent.issueId=999;await f.storage.put(key,s);assert.equal((await f.run()).status,"durable-state-held");assert.equal(f.calls.length,1);
 const g=fixture();g.ctx.readHook=e=>({...e,authoritativeLedger:false});assert.equal((await g.run()).status,"owner-or-contract-held");assert.equal(g.calls.length,0);
});
test("auth failure at first of two due slots freezes entire account and future ticks",async()=>{
 const f=fixture();f.setNow(at(10,20));f.ctx.readHook=(e,n)=>e.slotKey===FIRST?{...e,checked:false,reason:"authorization"}:e;
 assert.equal((await f.run()).status,"account-permanent-held");assert.equal(f.calls.length,0);assert.equal(f.readCounts.get(SECOND),undefined);
 f.ctx.readHook=null;f.setNow(at(10,30));assert.equal((await f.run()).status,"account-permanent-held");assert.equal((await f.state()).blocked.reason,"authorization");assert.equal(f.calls.length,0);
});
test("failed authentication cannot consume superficially published ledger or runtime",async()=>{
 let f=fixture();f.ctx.ledger.slots[day+"-0600"]=published("mcq_reel");f.ctx.readHook=e=>({...e,checked:false,reason:"authorization"});
 assert.equal((await f.run()).status,"account-permanent-held");assert.notEqual((await f.state()).records[FIRST].phase,"complete");assert.equal(f.calls.length,0);
});
test("concurrent read-only verified publication cancels stale sender without clearing live flight",async()=>{
 const f=fixture();let release,entered;const barrier=new Promise(r=>{release=r}),started=new Promise(r=>{entered=r});
 f.ctx.readHook=async(e,n)=>{if(n===2){entered();await barrier;return e}return e};
 const a=f.run();await started;
 f.ctx.ledger={...empty(),slots:{[day+"-0600"]:published("mcq_reel")}};
 const b=await f.run();assert.equal(b.status,"account-flight-active");
 let s=await f.state();assert.equal(s.flight.cancel,"verified-ledger");assert.equal(s.records[FIRST].phase,"sending");
 release();const stopped=await a;assert.equal(stopped.status,"send-fence-cancelled");assert.equal(f.calls.length,0);
 s=await f.state();assert.equal(s.records[FIRST].phase,"complete");assert.equal(s.flight,null);
});
test("route-specific IDs immutable even unchanged contract digest and head",async()=>{
 let f=fixture();await f.run();
 assert.equal((await f.run({contract:{...C,issueIds:{...C.issueIds,exams:999}}})).status,"held-no-production-admission");
 const forged={...C,issueIds:{...C.issueIds,exams:999}};forged.routeMapDigest=await routeIdentityDigest(forged);assert.equal((await f.run({contract:forged})).status,"durable-state-held");
 assert.equal(f.calls.length,1);
});
test("initial transient read throttle honors retry-after and prevents later-slot hammer",async()=>{
 let f=fixture();f.setNow(at(10,20));f.ctx.readHook=e=>({...e,checked:false,reason:"rate-limit",retryAfter:at(10,45)});
 assert.equal((await f.run()).status,"account-read-backoff");assert.equal(f.readCounts.size,1);assert.equal(f.calls.length,0);
 f.setNow(at(10,30));assert.equal((await f.run()).status,"account-read-backoff");assert.equal(f.readCounts.get(FIRST),1);
 f.setNow(at(10,45));f.ctx.readHook=null;assert.equal((await f.run()).status,"accepted-not-published");
});
test("read retry exhaustion freezes entire account without later send",async()=>{
 let f=fixture();f.ctx.readHook=e=>({...e,checked:false,reason:"temporary-transport"});
 for(let i=0;i<MAX_ATTEMPTS;i++){await f.run();const s=await f.state();if(s.readBackoff)f.setNow(s.readBackoff.retryAt)}
 assert.equal((await f.state()).blocked.reason,"read-retry-exhausted");assert.equal(f.calls.length,0);
});
test("occupied +30 alias or wrong format not nominal completion",async()=>{
 for(const aliasOrWrong of ["alias","wrong"]){let f=fixture();f.ctx.ledger.slots[day+(aliasOrWrong==="alias"?"-0630":"-0600")]=published(aliasOrWrong==="alias"?"mcq_reel":"carousel");
 assert.equal((await f.run()).status,"publication-format-or-nominal-held");assert.equal((await f.state()).records[FIRST].phase,"pending");assert.equal(f.calls.length,0)}
});
test("final send-ready durable sync barrier: authenticated concurrent publication signals before POST",async()=>{
 const f=fixture();let release,reached;const barrier=new Promise(r=>{release=r}),ready=new Promise(r=>{reached=r});
 f.storage.syncHook=async(_n,data)=>{if(data[key]?.flight?.sendReady===true){f.storage.syncHook=null;reached();await barrier}};
 const a=f.run();await ready;
 const flight=(await f.state()).flight;assert.equal(flight.sendReady,true);assert.equal(f.calls.length,0);
 f.ctx.ledger={...empty(),slots:{[day+"-0600"]:published("mcq_reel")}};
 const b=f.run();
 // B has exact authenticated publication and signals before its serialized
 // durable cancellation can enter A's mutex. A still owns the lease.
 for(let i=0;i<100&&f.coordinator.cancellation(flight.requestId)!=="verified-ledger";i++)await new Promise(r=>setImmediate(r));
 assert.equal(f.coordinator.cancellation(flight.requestId),"verified-ledger");assert.equal((await f.state()).flight.sendReady,true);
 release();const [aa]=await Promise.all([a,b]);
 assert.equal(aa.status,"send-fence-cancelled");assert.equal(f.calls.length,0);assert.equal((await f.state()).records[FIRST].phase,"complete");
});
test("send-ready sync crash leaves durable sending claim and never retries",async()=>{
 let f=fixture();f.storage.failSyncAt=3;
 assert.equal((await f.run()).status,"send-fence-held");const s=await f.state();assert.equal(s.flight.sendReady,true);assert.equal(f.calls.length,0);
 f.storage.failSyncAt=null;f.setNow(at(10,20));assert.equal((await f.run()).status,"account-reconciliation-held");assert.equal(f.calls.length,0);
});
test("second preflight Retry-After applies to entire account and every later due read",async()=>{
 let f=fixture();f.setNow(at(10,20));f.ctx.readHook=(e,n)=>e.slotKey===FIRST&&n===2?{...e,checked:false,reason:"rate-limit",retryAfter:at(10,45)}:e;
 assert.equal((await f.run()).status,"safe-pre-send-retry-wait");assert.equal((await f.state()).readBackoff.retryAt,at(10,45));
 f.setNow(at(10,30));assert.equal((await f.run()).status,"account-read-backoff");assert.equal(f.readCounts.get(FIRST),2);assert.equal(f.readCounts.get(SECOND),undefined);assert.equal(f.calls.length,0);
 f.setNow(at(10,45));assert.equal((await f.run()).status,"accepted-not-published");assert.equal(f.calls[0].slotKey,FIRST);
});
test("downstream idempotency key stable across proven no-send retry, exact receipt binding required",async()=>{
 let f=fixture();f.ctx.readHook=(e,n)=>n===2?{...e,checked:false,reason:"temporary-transport"}:e;
 await f.run();let prior=(await f.state()).records[FIRST].intent;f.setNow((await f.state()).records[FIRST].retryAt);await f.run();
 assert.notEqual(prior.requestId,f.calls[0].requestId);assert.equal(prior.idempotencyKey,f.calls[0].idempotencyKey);
 let g=fixture();g.ctx.sendHook=(i,r)=>({...r,idempotencyKey:"wrong"});assert.equal((await g.run()).status,"dispatch-outcome-uncertain");await g.run();assert.equal(g.calls.length,1);
});
test("earlier-slot unsafe evidence during distinct later send-ready sync cancels account-wide",async()=>{
 const f=fixture();await f.run();f.ctx.runtimeState="complete";f.setNow(at(10,20));
 let releaseOld,enteredOld,releaseReady,enteredReady;
 const oldBarrier=new Promise(r=>releaseOld=r),oldEntered=new Promise(r=>enteredOld=r),readyBarrier=new Promise(r=>releaseReady=r),readyEntered=new Promise(r=>enteredReady=r);
 let first=true;
 f.ctx.readHook=async e=>{if(e.slotKey===FIRST&&first){first=false;enteredOld();await oldBarrier;return {...e,accountClean:false}}return e};
 const b=f.run();await oldEntered;
 f.storage.syncHook=async(_n,data)=>{if(data[key]?.flight?.key===SECOND&&data[key]?.flight?.sendReady===true){f.storage.syncHook=null;enteredReady();await readyBarrier}};
 const a=f.run();await readyEntered;const flight=(await f.state()).flight;
 assert.equal(flight.key,SECOND);assert.equal(f.calls.length,1);
 releaseOld();
 for(let i=0;i<100&&f.coordinator.cancellation(flight.requestId)!=="occupancy-or-unsafe";i++)await new Promise(r=>setImmediate(r));
 assert.equal(f.coordinator.cancellation(flight.requestId),"occupancy-or-unsafe");
 releaseReady();const [aa]=await Promise.all([a,b]);
 assert.equal(aa.status,"send-fence-cancelled");assert.equal(f.calls.length,1);assert.equal((await f.state()).records[SECOND].phase,"held");
});
