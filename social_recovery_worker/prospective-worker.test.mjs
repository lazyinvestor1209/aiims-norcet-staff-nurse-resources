import test from "node:test";import assert from "node:assert/strict";
import worker,{ProspectiveCoordinator,nominal,nextSlot,admission,tick,Github,smokeTick} from "./prospective-worker.mjs";
const HEAD="a".repeat(40),DAY="2027-01-03",S="2027-01-03T00:00:00Z",nowAt=x=>Date.parse(x),sha=x=>x.repeat(64),requestId="d".repeat(32);
const route=(kind,id)=>({workflow:kind==="reel"?"recurring-reel.yml":"recurring-carousel.yml",workflow_id:id,issue_id:id+100,workflow_blob:"e".repeat(40),contract_sha256:sha("a"),schedule_sha256:sha("b"),route_map_sha256:sha("c"),ready:"verified-full-publisher"});
const config=()=>({schema:1,release:{repo_id:1471139370,owner_id:360935507,starts_at:S,approval_sha256:sha("e"),accounts:{nursing:{routes:{reel:route("reel",101),carousel:route("carousel",102)}},exams:{routes:{reel:route("reel",101),carousel:route("carousel",102)}}}}});
class Store{
 constructor(){this.map=new Map();this.tail=Promise.resolve()}
 async get(k){return structuredClone(this.map.get(k))}
 async put(k,v){this.map.set(k,structuredClone(v))}
 async sync(){}
 async transaction(cb){const p=this.tail.then(()=>cb(this));this.tail=p.catch(()=>{});return p}
}
class Fake{
 constructor(){this.cfg=config();this.sends=[];this.receivers=[];this.ledgers={};this.mode="ok";this.runStatus="queued";this.conclusion=null;this.effectAbsent=true;this.last=null}
 async verify(){this.verifyCount=(this.verifyCount??0)+1}
 async smokeReceiver(blob){return {workflow:"prospective-dispatch-smoke.yml",workflow_id:777,workflow_blob:blob}}
 async config(){return this.cfg}
 async ref(){return HEAD}
 async ledger(s){return this.ledgers[s.key]??"missing"}
 async receiver(r,h){this.receivers.push([r.workflow,h])}
 async dispatch(r,i){this.sends.push([r,i]);this.last={r,i};if(this.mode==="unknown")throw Error("unknown");if(this.mode==="rate")return {rejected:"rate-limited",retryAfter:900};if(this.mode==="denied")return {rejected:"dispatch-config-denied"};return {runId:this.sends.length}}
 async run(id){return {id,workflow_id:this.last.r.workflow_id,head_sha:this.last.i.head,display_title:"Prospective "+this.last.i.request_id,status:this.runStatus,conclusion:this.conclusion}}
 async recoverRun(){return this.mode==="recover"?this.run(1):null}
 async noEffect(){return this.effectAbsent}
}
const slot=(account,h)=>nominal(account,DAY,h);
const run=(store,github,h=7,account="nursing",minute=0)=>tick({account,store,github,clock:()=>slot(account,6).nominal+(h-6)*3600000+minute*60000,uuid:()=>requestId});
test("prospective slot schedule is exactly 06/10/16/19 IST, no legacy keys or historical backfill",()=>{
 for(const a of ["nursing","exams"]){
  const start=Date.parse(S),end=slot(a,19).nominal+1000;let c=start,hours=[];
  for(let s;s=nextSlot(a,c,end);c=s.nominal+1)hours.push(s.hour);
  assert.deepEqual(hours,[6,10,16,19]);assert.throws(()=>slot(a,20));
 }
 assert.equal(nextSlot("nursing",Date.parse(S),Date.parse(S)-1),null);
 assert.equal(slot("nursing",19).nominalKey,"reel-2027-01-03-19");
 assert.equal(slot("exams",10).nominalKey,"2027-01-03-1000");
 assert.equal(admission({schema:1,release:null},HEAD,"nursing"),null);
});
test("held config no provider dispatch or state",async()=>{const store=new Store(),g=new Fake();g.cfg={schema:1,release:null};assert.equal((await run(store,g)).status,"release-held");assert.equal(store.map.size,0);assert.equal(g.sends.length,0)});
test("missed morning slot catches up, accepted action never grants publication credit",async()=>{
 const store=new Store(),g=new Fake();let r=await run(store,g,17);assert.equal(r.status,"dispatch-accepted-not-published");assert.equal(g.sends[0][1].hour,6);
 assert.equal((await run(store,g,17)).status,"runner-active");assert.equal(g.sends.length,1);
 g.runStatus="completed";g.conclusion="success";assert.equal((await run(store,g,17)).status,"completed-without-publication-proof");
 g.ledgers[slot("nursing",6).key]="already-published";assert.equal((await run(store,g,17)).status,"published-verified");
 assert.equal((await run(store,g,17)).status,"dispatch-accepted-not-published");assert.equal(g.sends[1][1].hour,10);assert.equal(g.sends[1][0].workflow,"recurring-carousel.yml");
});
test("uncertain POST never blindly repeats and exact recovered run remains one flight",async()=>{
 const store=new Store(),g=new Fake();g.mode="unknown";
 await run(store,g);assert.equal(g.sends.length,1);assert.equal((await run(store,g)).status,"dispatch-outcome-unknown");assert.equal(g.sends.length,1);
 g.mode="recover";assert.equal((await run(store,g)).status,"runner-active");assert.equal(g.sends.length,1);
});
test("confirmed rate rejection backs off, same slot and capped retry",async()=>{
 const store=new Store(),g=new Fake();g.mode="rate";assert.equal((await run(store,g)).status,"rate-limit-retry");
 assert.equal((await run(store,g,7,"nursing",10)).status,"retry-backoff");
 g.mode="ok";assert.equal((await run(store,g,7,"nursing",15)).status,"dispatch-accepted-not-published");assert.equal(g.sends[0][1].idempotency_key,g.sends[1][1].idempotency_key);
});
test("completed failed runner retries only after no-effect proof and backoff",async()=>{
 const store=new Store(),g=new Fake();await run(store,g);g.runStatus="completed";g.conclusion="failure";g.effectAbsent=false;
 assert.equal((await run(store,g)).status,"completed-needs-reconciliation");
 g.effectAbsent=true;assert.equal((await run(store,g)).status,"safe-retry-scheduled");assert.equal((await run(store,g,7,"nursing",4)).status,"retry-backoff");
 assert.equal((await run(store,g,7,"nursing",5)).status,"dispatch-accepted-not-published");assert.equal(g.sends.length,2);
});
test("concurrent starts claim exactly one POST, ledger occupancy prevents writes",async()=>{
 const g=new Fake(),store=new Store();const both=await Promise.all([run(store,g),run(store,g)]);assert.equal(g.sends.length,1);assert.ok(both.some(x=>x.status==="dispatch-accepted-not-published"));
 const s2=new Store(),g2=new Fake();g2.ledgers[slot("nursing",6).key]="slot-occupied";assert.equal((await run(s2,g2)).status,"slot-occupied");assert.equal(g2.sends.length,0);
});
test("canonical real API dispatch uses reviewed run-id response; old 204/redirect never retried",async()=>{
 let mode=200,calls=[];const gh=new Github("fixture-token",async(url,opt)=>{calls.push([url,opt]);return mode===200?new Response(JSON.stringify({workflow_run_id:12,run_url:"https://api.github.com/repos/lazyinvestor1209/test-ai-platform/actions/runs/12"}),{status:200}):new Response(null,{status:mode})});
 const r=route("reel",101),intent={request_id:requestId};
 assert.equal((await gh.dispatch(r,intent)).runId,12);assert.equal(calls[0][0],"https://api.github.com/repos/lazyinvestor1209/test-ai-platform/actions/workflows/101/dispatches");assert.equal(calls[0][1].redirect,"manual");assert.equal(calls[0][1].headers["X-GitHub-Api-Version"],"2026-03-10");assert.deepEqual(JSON.parse(calls[0][1].body),{ref:"main",inputs:{intent:JSON.stringify(intent)}});
 for(mode of [204,301,500])await assert.rejects(()=>gh.dispatch(r,intent),/dispatch-uncertain/);
 mode=429;assert.equal((await gh.dispatch(r,intent)).rejected,"rate-limited");
 mode=403;assert.equal((await gh.dispatch(r,intent)).rejected,"dispatch-config-denied");
});
test("actual scheduled entrypoint unarmed neither reads storage nor calls GitHub",async()=>{
 const bad=new Proxy({},{get(){throw Error("storage called")}}),env={};
 env.PROSPECTIVE_COORDINATOR={idFromName:k=>k,get:k=>({fetch:(url,opt)=>new ProspectiveCoordinator({storage:bad},env).fetch(new Request(url,opt))})};
 const rows=await worker.scheduled({cron:"*/5 * * * *",scheduledTime:Date.now()},env);assert.deepEqual(rows.map(x=>x.status),["release-held","release-held"]);
 assert.equal((await worker.fetch()).status,404);
});

test("one-use smoke on harmless workflow never changes production admission or replays",async()=>{const store=new Store(),g=new Fake(),cfg=JSON.stringify({id:"f".repeat(32),not_before:S,workflow_blob:"a".repeat(40)}),clock=()=>Date.parse(S)+1000;
 let r=await smokeTick({store,github:g,config:cfg,clock});assert.equal(r.status,"smoke-dispatch-accepted");assert.equal(g.sends[0][0].workflow,"prospective-dispatch-smoke.yml");assert.equal(g.sends[0][1].scope,"prospective-dispatch-smoke");
 assert.equal((await smokeTick({store,github:g,config:cfg,clock})).status,"smoke-run-active");g.runStatus="completed";g.conclusion="success";assert.equal((await smokeTick({store,github:g,config:cfg,clock})).status,"smoke-verified");
 const n=g.verifyCount;assert.equal((await smokeTick({store,github:g,config:cfg,clock})).status,"smoke-verified");assert.equal(g.verifyCount,n);assert.equal(g.sends.length,1);
});
test("smoke denied or ambiguous cannot issue another POST",async()=>{for(const mode of ["denied","unknown"]){const store=new Store(),g=new Fake();g.mode=mode;const cfg=JSON.stringify({id:"f".repeat(32),not_before:S,workflow_blob:"a".repeat(40)}),clock=()=>Date.parse(S)+1000;
 await smokeTick({store,github:g,config:cfg,clock});await smokeTick({store,github:g,config:cfg,clock});assert.equal(g.sends.length,1)}});
