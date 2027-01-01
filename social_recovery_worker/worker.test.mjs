import {readFileSync} from "node:fs";
import {CONTRACTS} from "./contract.mjs";
import test from "node:test";
import assert from "node:assert/strict";
import worker,{RecoveryCoordinator,runRecovery,scanAccount} from "./worker.mjs";
import {GitHub,approvalKey,approvedPriorKey,LEGACY_APPROVAL_KEYS,MIDDLE_APPROVAL_KEYS} from "./github.mjs";
import {dueSlots,catchupSlots,slotFromKey,isDue,CUTOVER,SCHEDULE_CUTOVER_DAY,THREE_REELS_CUTOVER_DAY,routeHours,OWNER_WAIVERS,ownerWaiver,qualityHeld,QUALITY_HOLD,HELPER_SHA,ROUTES,REPO,REPO_ID,OWNER,OWNER_ID,ASSET_IDS} from "./registry.mjs";
import {slotStatus} from "./ledger.mjs";
import {AuditGitHub,AUDIT_MODE} from "./audit.mjs";

const BASE="https://api.github.com/repos/"+REPO;
const DAY="2027-01-01";
const at=(hour,minute=10)=>Date.parse(DAY+"T"+String(hour).padStart(2,"0")+":00:00Z")+(minute-330)*60_000;
const main="a".repeat(40),state="b".repeat(40);
const media=(kind="p")=>({status:"published",media_id:"12345",permalink_verified:true,permalink:"https://www.instagram.com/"+kind+"/Example/"});
const person={login:OWNER,id:OWNER_ID};
const examKind=slot=>slot.day<SCHEDULE_CUTOVER_DAY?({6:"carousel",10:"concept_reel",14:"carousel",18:"mcq_reel"})[slot.hour]:slot.day<THREE_REELS_CUTOVER_DAY?({6:"mcq_reel",10:"carousel",14:"carousel",18:"mcq_reel",20:"mcq_reel",22:"concept_reel"})[slot.hour]:({6:"mcq_reel",10:"carousel",16:"mcq_reel",20:"concept_reel"})[slot.hour];
const publishEntry=(r,slot)=>({...media(r.kind==="reel"||(r.account==="exams"&&examKind(slot)!=="carousel")?"reel":"p"),
  ...(r.account==="exams"?{kind:examKind(slot)}:{})});
function ledgerFor(account) {
  if(account==="exams")return {version:1,account:"sarkaripe.exams",slots:{},used_ids:[],used_stems:[]};
  return {version:1,slots:{"2030-01-01-06":{...media(),test_verified:true},
    "reel-test-2026-12-28":{...media("reel"),content_mode:"reel_test"},
    // A historical proof for an earlier date is not required for new standalone reels.
    "2026-12-30-06":{...media(),content_mode:"concept",concept_id:"reviewed",paired_question_id:"q1",
      paired_stem_text:"reviewed question",paired_stem_hash:"c".repeat(64)}},
    test_slot:"2030-01-01-06",used_ids:[],used_stems:[]};
}
class MemoryStorage {
  constructor(){this.values=new Map();this.tail=Promise.resolve();}
  async get(k){return this.values.get(k);}
  async put(k,v){this.values.set(k,v);}
  async sync(){}
  async transaction(fn) {
    const next=this.tail.then(()=>fn(this));this.tail=next.catch(()=>{});return next;
  }
}
function fake(slot) {
  const ctx={slot,posts:[],reads:[],comments:[],runs:{},vars:{IG_USER_ID:ASSET_IDS.nursing,IG_PUBLISH_ENABLED:"true",
    IG_REEL_PUBLISH_ENABLED:"true",EXAMS_IG_USER_ID:ASSET_IDS.exams,EXAMS_IG_PUBLISH_ENABLED:"true",EXAMS_IG_TOKEN_SOURCE:"dedicated"},
    ledger:ledgerFor(slot.route.account),repo:{id:REPO_ID,full_name:REPO,owner:person,default_branch:"main",archived:false,fork:false,disabled:false},
    owner:person,stateSha:state,mainCount:0,issueLocked:true,drift:false,pinMismatch:false,failPost:false,failReadback:false,
    jobs:{total_count:1,jobs:[{name:"publish",status:"completed",conclusion:"skipped"}]},commentStamp:null,commentTruncated:false,workflowReads:0};
  if(slot.route.account==="nursing"&&slot.day==="2026-12-30"&&slot.hour===6) delete ctx.ledger.slots["2026-12-30-06"];
  const workflowId=route=>100+ROUTES.indexOf(route);
  const routeByWorkflow=name=>ROUTES.find(r=>r.workflow===name);
  const json=(v,code=200,headers={})=>new Response(JSON.stringify(v),{status:code,headers:{"content-type":"application/json",...headers}});
  ctx.fetch=async (input,init={})=>{
    const u=new URL(input);assert.equal(u.origin,"https://api.github.com");
    assert.equal(init.redirect,"error");
    const path=decodeURIComponent(u.pathname);
    if(init.method==="POST"){
      assert.equal(path,"/repos/"+REPO+"/issues/"+slot.route.issue+"/comments");
      const body=JSON.parse(init.body);
      assert.deepEqual(body,{body:slot.command});
      const stamp=ctx.commentStamp??new Date(slot.nominal+10*60000).toISOString();
      const c={id:Math.max(9000,...ctx.comments.map(c=>c.id))+1,body:body.body,user:person,author_association:"OWNER",issue_url:BASE+"/issues/"+slot.route.issue,
        created_at:stamp,updated_at:stamp};
      ctx.posts.push(c);ctx.comments.push(c);
      return ctx.failPost?json({},500):json(c,201);
    }
    assert.equal(init.method,"GET");ctx.reads.push(path);
    if(path==="/user")return ctx.userStatus?json({},ctx.userStatus):json(ctx.owner);
    const repoPath="/repos/"+REPO;
    if(path===repoPath)return json(ctx.repo);
    const tail=path.slice(repoPath.length);
    if(tail==="/git/ref/heads/main") {
      ctx.mainCount++;
      return json({ref:"refs/heads/main",object:{type:"commit",sha:ctx.drift&&ctx.mainCount>=3?"d".repeat(40):main}});
    }
    if(tail==="/git/ref/heads/"+slot.route.branch)return json({ref:"refs/heads/"+slot.route.branch,object:{type:"commit",sha:ctx.stateSha}});
    if(tail==="/contents/ledger.json") {
      assert.equal(u.searchParams.get("ref"),ctx.stateSha);return json(ctx.ledger);
    }
    if(tail.startsWith("/contents/")) {
      const name=tail.slice("/contents/".length);
      if(Object.hasOwn(CONTRACTS,name)){
        assert.equal(u.searchParams.get("ref"),main);
        const source=readFileSync(new URL("../"+name,import.meta.url),"utf8");
        return new Response(ctx.contractDrift?source.replace('state.data["slots"]','state.data["changed"]'):source,{status:200});
      }
      if(name==="social_carousel/manual_publish_event.py")return json({type:"file",path:name,sha:ctx.pinMismatch?"e".repeat(40):HELPER_SHA});
      const route=ROUTES.find(r=>name===".github/workflows/"+r.workflow||name===r.gate);
      assert.ok(route);assert.equal(u.searchParams.get("ref"),main);
      return json({type:"file",path:name,sha:ctx.pinMismatch?"e".repeat(40):name===route.gate?route.gateSha:route.workflowSha});
    }
    if(tail==="/actions/variables"){
      assert.equal(u.searchParams.get("per_page"),"30");
      const page=Number(u.searchParams.get("page"));assert.ok(page>=1&&page<=3);
      const all=Object.entries(ctx.vars).map(([name,value])=>({name,value}));
      const values=all.slice((page-1)*30,page*30);
      if(ctx.variableDuplicate&&page===2)values[0]=all[0];
      return json({total_count:all.length,variables:values},200,!ctx.variableTruncated&&all.length>page*30?{link:'<?page='+String(page+1)+'>; rel="next"'}:{});
    }
    if(tail==="/actions/runs"){
      assert.equal(u.searchParams.get("created"),null,"active runs must be independent of creation age");
      const source=ctx.runsAfterClaim&&ctx.mainCount>=3?{...ctx.runs,...ctx.runsAfterClaim}:ctx.runs;
      const runs=Object.values(source).flat().filter(run=>run.status===u.searchParams.get("status"));
      if(ctx.activePage2&&u.searchParams.get("status")==="queued"){
        const all=[...Array.from({length:100},(_,i)=>({id:2000+i,workflow_id:999,status:"queued",event:"pull_request",head_branch:"main"})),...runs];
        const page=Number(u.searchParams.get("page"));return json({total_count:all.length,workflow_runs:all.slice((page-1)*100,page*100)},200,page===1&&all.length>100?{link:'<?page=2>; rel="next"'}:{});
      }
      return json({total_count:ctx.activeTruncated?101:runs.length,workflow_runs:runs});
    }
    if(tail.startsWith("/actions/workflows/")) {
      const parts=tail.split("/");const route=routeByWorkflow(parts[3]);assert.ok(route);
      if(parts[4]==="runs"){
        let runs=ctx.runsAfterClaim&&ctx.mainCount>=3?(ctx.runsAfterClaim[route.id]??ctx.runs[route.id]??[]):(ctx.runs[route.id]??[]);
        if(u.searchParams.get("event"))runs=runs.filter(r=>r.event===u.searchParams.get("event"));
        const range=u.searchParams.get("created")?.split("..");if(range?.length===2)runs=runs.filter(r=>Date.parse(r.created_at)>=Date.parse(range[0])&&Date.parse(r.created_at)<=Date.parse(range[1]));
        return json({total_count:ctx.truncated?101:runs.length,workflow_runs:u.searchParams.get("per_page")==="1"?runs.slice(0,1):runs});
      }
      ctx.workflowReads++;
      return json({id:workflowId(route),path:".github/workflows/"+route.workflow,state:ctx.inactiveAfter&&ctx.workflowReads>=ctx.inactiveAfter?"disabled_manually":"active"});
    }
    if(/^\/actions\/runs\/\d+\/jobs$/.test(tail))return json(ctx.jobs);
    if(tail==="/issues/"+slot.route.issue)return json({number:slot.route.issue,locked:ctx.issueLocked,state:"open",repository_url:BASE});
    if(tail==="/issues/"+slot.route.issue+"/comments") {
      const since=Date.parse(u.searchParams.get("since"));ctx.lastCommentSince=since;
      return json(ctx.comments.filter(c=>Date.parse(c.updated_at)>=since),200,ctx.commentTruncated?{link:'<?page=2>; rel="next"'}:{});
    }
    if(/^\/issues\/comments\/\d+$/.test(tail))return ctx.failReadback?json({},404):json(ctx.comments.find(c=>c.id===Number(tail.split("/").at(-1))));
    assert.fail("unexpected GET "+tail);
  };
  ctx.workflowId=workflowId;
  return ctx;
}
const due=(route,hour,day=DAY)=>dueSlots(Date.parse(day+'T'+String(hour).padStart(2,'0')+':10:00+05:30')).find(s=>s.route.id===route&&s.hour===hour);
const run=(slot,ctx,{armed=true,storage=new MemoryStorage(),clock=()=>at(slot.hour)}={})=>
  runRecovery({slot,github:new GitHub("test-only-owner-token",ctx.fetch),storage,clock,armed});
const workflowRun=(ctx,route,status="in_progress",conclusion=null,event="schedule")=>({id:500,workflow_id:ctx.workflowId(route),
  head_branch:"main",created_at:new Date(at(ctx.slot.hour,0)).toISOString(),event,status,conclusion,run_attempt:1});

test("the exact eight nominal slots; time boundaries in IST",()=>{
  assert.equal(ROUTES.reduce((n,r)=>n+r.hours.length,0),8);
  for(const r of ROUTES)for(const h of r.hours) {
    const s=due(r.id,h);assert.ok(s);assert.equal(s.command,r.prefix+" "+DAY+" "+String(h).padStart(2,"0"));
    assert.ok(!dueSlots(at(h,9)).some(x=>x.recoveryKey===s.recoveryKey));
    assert.ok(isDue(s,at(h,120)));
    assert.ok(isDue(s,at(h,120)+2*86400000));
    assert.deepEqual(slotFromKey(s.recoveryKey),s);
    assert.ok(dueSlots(at(h,15)).some(x=>x.recoveryKey===s.recoveryKey));
  }
  assert.deepEqual(dueSlots(at(5)),[]);
});
test("all eight account/format combinations are audit-only by default",async()=>{
  for(const route of ROUTES)for(const h of route.hours){
    const s=due(route.id,h),ctx=fake(s),storage=new MemoryStorage();
    const out=await run(s,ctx,{armed:false,storage});
    assert.equal(out.status,"audit-would-recover",s.recoveryKey);
    assert.equal(ctx.posts.length,0);assert.equal(await storage.get("claim"),undefined);
  }
});
test("Jan2 quality hold parks all old Reel routes and still checks/carousel routes",async()=>{
 const t=Date.parse("2027-01-02T20:30:00+05:30");
 for(const route of ROUTES)for(const h of route.hours){
  const slot=due(route.id,h,"2027-01-02"),ctx=fake(slot),storage=new MemoryStorage();
  const isReel=route.kind==="reel"||(route.kind==="mixed"&&h!==10);
  assert.equal(qualityHeld(slot,t),isReel);
  if(isReel){
   assert.equal((await run(slot,ctx,{storage,clock:()=>t})).status,"legacy-reel-quality-hold");
   assert.equal(ctx.posts.length,0);assert.equal(await storage.get("claim"),undefined);
   ctx.ledger.slots[slot.nominalKey]=publishEntry(route,slot);
   assert.equal((await run(slot,ctx,{storage,clock:()=>t})).status,"already-published");
  }
  else{
   assert.equal((await run(slot,ctx,{armed:false,storage,clock:()=>t})).status,"audit-would-recover");
   assert.equal(ctx.posts.length,0);
  }
 }
 const oldest=due("exams",6,"2027-01-01"),ctx=fake(oldest);
 assert.equal(qualityHeld(oldest,QUALITY_HOLD-1),false);
 assert.equal(qualityHeld(oldest,QUALITY_HOLD),true);
 assert.equal((await run(oldest,ctx,{clock:()=>t})).status,"legacy-reel-quality-hold");
 assert.equal(ctx.posts.length,0);
 const first=due("exams",6,"2027-01-02"),carousel=due("exams",10,"2027-01-02"),store=new MemoryStorage(),seen=[];
 const scanContext=fake(first);
 await store.put("cursor",first.nominal);
 const runSlot=async slot=>{seen.push(slot.hour);return {route:slot.route.id,slot:slot.nominalKey,status:qualityHeld(slot,t)?"legacy-reel-quality-hold":"audit-would-recover"}};
 let out=await scanAccount({account:"exams",github:new GitHub("test-only-owner-token",scanContext.fetch),storage:store,clock:()=>t,runSlot});
 assert.equal(out.status,"legacy-reel-quality-hold");assert.equal(out.pending,true);
 out=await scanAccount({account:"exams",github:new GitHub("test-only-owner-token",scanContext.fetch),storage:store,clock:()=>t,runSlot});
 assert.equal(out.slot,carousel.nominalKey);assert.deepEqual(seen,[6,10]);
 assert.ok((await store.get("pending")).some(row=>row.key===first.recoveryKey&&row.reason==="legacy-reel-quality-hold"));
});
test("real Cron checks both accounts even with no due slots, armed env cannot write or touch durable state",async()=>{
 const originalFetch=globalThis.fetch,originalNow=Date.now;
 const exams=fake(due("exams",10)),nursing=fake(due("nursing-carousel",10)),reel=fake(due("nursing-reel",16));
 nursing.stateSha="c".repeat(40);
 Date.now=()=>at(5);
 globalThis.fetch=function(input,init){
   assert.equal(this,globalThis);assert.equal(init.method,"GET");assert.equal(init.body,undefined);
   const u=new URL(input),target=decodeURIComponent(u.pathname);
   const nursingState=target.endsWith("/git/ref/heads/"+nursing.slot.route.branch)||u.searchParams.get("ref")===nursing.stateSha;
   const issue=target.includes("/issues/820")?reel:target.includes("/issues/800")?nursing:null;
   return (nursingState?nursing:issue??exams).fetch(input,init);
 };
 const objects=new Map(),names=[];
 try{
   const env={GH_RECOVERY_TOKEN:"test-only-owner-token",RECOVERY_ARMED:"true",RECOVERY_COORDINATOR:{
     idFromName:key=>{names.push(key);return key},get:key=>({fetch:async(url,init)=>{
       if(!objects.has(key))objects.set(key,new RecoveryCoordinator({get storage(){throw Error("storage forbidden")}},env));
       return objects.get(key).fetch(new Request(url,init));
     }})}};
   const out=await worker.scheduled({cron:"*/5 * * * *",scheduledTime:at(5)},env);
   assert.deepEqual(names,["catchup-v3:nursing","catchup-v3:exams"]);
   assert.equal(out.length,2);
   for(const v of out){
     assert.equal(v.status,"audit-read-ok");assert.equal(v.audit.status,"audit-read-ok");assert.equal(v.mode,AUDIT_MODE);
     assert.equal(v.githubWrites,false);assert.equal(v.durableWrites,false);
     assert.ok(v.githubReadsTotal<=48);
   }
   assert.equal(out.find(v=>v.account==="nursing").audit.checkedRoutes,2);
   assert.equal(out.find(v=>v.account==="exams").audit.checkedRoutes,1);
   assert.equal((await objects.get("catchup-v3:nursing").fetch(new Request("https://recovery.internal/run",{method:"POST",body:"{}"}))).status,404);
   assert.equal((await worker.fetch()).status,404);
   assert.deepEqual(await worker.scheduled({cron:"0 * * * *",scheduledTime:at(5)},env),[]);
   exams.pinMismatch=true;
   const drift=await worker.scheduled({cron:"*/5 * * * *",scheduledTime:at(5)},env);
   assert.equal(drift.find(v=>v.account==="exams").status,"audit-pin-drift");
   assert.equal(drift.find(v=>v.account==="exams").audit.reason,"reviewed-interface-drift");
   assert.equal(exams.posts.length+nursing.posts.length+reel.posts.length,0);
 }finally{globalThis.fetch=originalFetch;Date.now=originalNow}
});
test("default global fetch uses the global receiver; GET errors expose only fixed safe codes",async()=>{
  const original=globalThis.fetch;
  const fixtures=[
    [async()=>new Response("private fixture payload",{status:404}),"github-read-not-found"],
    [async()=>new Response("private fixture payload",{status:503}),"github-read-server-error"],
    [async()=>{throw Error("private fixture transport detail")},"github-read-transport"],
    [async()=>new Response("{private fixture invalid JSON"),"github-read-invalid-json"],
    [async()=>new Response(Uint8Array.of(0xff)),"github-read-invalid-utf8"],
    [async()=>new Response(new ReadableStream({start(c){c.error(Error("private fixture stream detail"))}})),"github-read-response-failed"]
  ];
  try{
    for(const [response,code] of fixtures){
      globalThis.fetch=function(input,init){
        assert.equal(this,globalThis);assert.equal(new URL(input).origin,"https://api.github.com");
        assert.equal(init.method,"GET");return response();
      };
      const client=new GitHub("test-only-owner-token");
      await assert.rejects(client.get("/user"),e=>e.code===code&&e.message===code);
    }
    // Transport or malformed successful POST body remains unconfirmed, never
    // a retryable GET classification (the slot claim must remain uncertain).
    for(const responder of [async()=>{throw Error("private fixture transport")},async()=>new Response("{invalid",{status:201})]){
      globalThis.fetch=function(){assert.equal(this,globalThis);return responder()};
      await assert.rejects(new GitHub("test-only-owner-token").request("/test",{method:"POST",body:{body:"fixture"}}),e=>e.code==="comment-response-unconfirmed"&&e.message===e.code);
    }
  }finally{globalThis.fetch=original;}
});
test("one atomic claim under concurrent Cron invocations and exact comment readback",async()=>{
  const s=due("exams",10),ctx=fake(s),storage=new MemoryStorage();
  const out=await Promise.all([run(s,ctx,{storage}),run(s,ctx,{storage})]);
  assert.equal(ctx.posts.length,1);
  assert.ok(out.some(x=>x.status==="recovery-comment-confirmed"));
  assert.equal((await storage.get("claim")).status,"sent");
  assert.equal((await run(s,ctx,{storage})).status,"retry-run-unconfirmed");
  assert.equal(ctx.posts.length,1);
});
test("all three exact recovery routes write only their own command",async()=>{
  for(const [id,h] of [["nursing-carousel",10],["nursing-reel",6],["exams",16]]){
    const s=due(id,h),ctx=fake(s);
    assert.equal((await run(s,ctx)).status,"recovery-comment-confirmed");
    assert.equal(ctx.posts[0].body,s.command);
  }
});
test("published, aliases, occupied and unresolved ledger remain no-write",async()=>{
  const s=due("exams",10);
  for(const [key,entry,wanted] of [
    [s.nominalKey,publishEntry(s.route,s),"already-published"],
    [s.nominalKey.slice(0,-2)+"30",publishEntry(s.route,s),"already-published"],
    [s.nominalKey,{status:"reserved"},"slot-occupied"],
    ["2031-05-01-1800",{status:"publishing"},"unresolved-ledger"],
  ]) {
    const ctx=fake(s);ctx.ledger.slots[key]=entry;
    assert.equal((await run(s,ctx)).status,wanted);assert.equal(ctx.posts.length,0);
  }
  const ns=due("nursing-reel",7,"2026-12-30"),ctx=fake(ns);delete ctx.ledger.slots["2026-12-30-06"];
  assert.equal((await run(ns,ctx,{clock:()=>ns.nominal+10*60000})).status,"paired-parent-missing");assert.equal(ctx.posts.length,0);
  const newReel=due("nursing-reel",6),newCtx=fake(newReel);assert.equal(slotStatus(newCtx.ledger,newReel),"missing");
  newCtx.ledger.slots[DAY+"-06"]=media();assert.equal(slotStatus(newCtx.ledger,newReel),"slot-occupied");
  const newCarousel=due("nursing-carousel",10),newCarouselCtx=fake(newCarousel);newCarouselCtx.ledger.slots["reel-"+DAY+"-10"]=media("reel");assert.equal(slotStatus(newCarouselCtx.ledger,newCarousel),"slot-occupied");
});
test("missing owner, disabled, changed workflow, locked issue and pause all fail closed",async()=>{
  const s=due("exams",10);
  for(const [change,wanted] of [
    [c=>c.owner={id:1,login:"other"},"owner-or-repository-mismatch"],
    [c=>c.repo.disabled=true,"owner-or-repository-mismatch"],
    [c=>c.pinMismatch=true,"reviewed-interface-drift"],
    [c=>c.contractDrift=true,"reviewed-contract-drift"],
    [c=>c.issueLocked=false,"locked-issue-unavailable"],
    [c=>c.vars.EXAMS_IG_PUBLISH_ENABLED="false","publisher-paused-or-unconfigured"],
    [c=>delete c.vars.EXAMS_IG_USER_ID,"publisher-paused-or-unconfigured"],
    [c=>c.vars.EXAMS_IG_USER_ID=ASSET_IDS.nursing,"publisher-paused-or-unconfigured"],
    [c=>c.truncated=true,"workflow-history-incomplete"],
  ]){const ctx=fake(s);change(ctx);assert.equal((await run(s,ctx)).status,wanted);assert.equal(ctx.posts.length,0);}
});
test("active sibling Nursing Reel prevents recovery and successful primary without proof is ambiguous",async()=>{
  const s=due("nursing-carousel",10),ctx=fake(s);
  const sibling=ROUTES.find(r=>r.id==="nursing-reel");
  ctx.runs[sibling.id]=[workflowRun(ctx,sibling,"queued",null,"issue_comment")];
  assert.equal((await run(s,ctx)).status,"publisher-active");assert.equal(ctx.posts.length,0);
  const e=due("exams",10),ec=fake(e);
  ec.runs[e.route.id]=[workflowRun(ec,e.route,"completed","success")];
  ec.jobs.jobs[0].conclusion="success";
  assert.equal((await run(e,ec)).status,"primary-success-without-proof");assert.equal(ec.posts.length,0);
});
test("skipped primary publish job or terminal failed primary with clean ledger allows recovery",async()=>{
  const s=due("exams",10);
  for(const conclusion of ["success","failure"]){
    const ctx=fake(s);ctx.runs[s.route.id]=[workflowRun(ctx,s.route,"completed",conclusion)];
    assert.equal((await run(s,ctx)).status,"recovery-comment-confirmed");assert.equal(ctx.posts.length,1);
  }
  for(const [id,h] of [["nursing-carousel",10],["nursing-reel",20]]){
    const ns=due(id,h),nc=fake(ns);nc.runs[ns.route.id]=[workflowRun(nc,ns.route,"completed","success")];
    assert.equal((await run(ns,nc)).status,"recovery-comment-confirmed");
    assert.equal(nc.posts.length,1);assert.ok(nc.reads.length+nc.posts.length<=48);
    assert.equal(nc.reads.filter(p=>p.includes("/contents/")&&!p.endsWith("ledger.json")&&!p.endsWith("publisher.py") ).length,7,"workflow/gate, helper and identity/schedule-path pins read once across two account routes");
  }
});
test("previous recovery or edited owner comment prevents another comment",async()=>{
  const s=due("exams",10),stamp=new Date(at(10)).toISOString();
  for(const [body,updated,wanted] of [[s.command,stamp,"owner-recovery-already-requested"],
    [s.command,new Date(at(10,11)).toISOString(),"owner-comment-edited"]]){
    const ctx=fake(s);ctx.comments.push({id:1,body,user:person,author_association:"OWNER",created_at:stamp,updated_at:updated});
    assert.equal((await run(s,ctx)).status,wanted);assert.equal(ctx.posts.length,0);
  }
});
test("final exact ref change after durable claim blocks POST",async()=>{
  const s=due("exams",10),ctx=fake(s),storage=new MemoryStorage();ctx.drift=true;
  assert.equal((await run(s,ctx,{storage})).status,"state-changed");
  assert.equal((await storage.get("claim")).status,"stopped-before-post");
  assert.equal(ctx.posts.length,0);
});
test("unknown POST result or missing exact readback is not retried",async()=>{
  const s=due("exams",10);
  for(const field of ["failPost","failReadback"]){
    const ctx=fake(s),storage=new MemoryStorage();ctx[field]=true;
    assert.equal((await run(s,ctx,{storage})).status,"comment-outcome-unknown");
    assert.equal((await storage.get("claim")).status,"uncertain");
    assert.equal((await run(s,ctx,{storage})).status,"comment-outcome-unknown");
    assert.equal(ctx.posts.length,1);
  }
});

test("same-day pre-nominal owner recovery and truncated comment history fail closed",async()=>{
  const s=due("nursing-carousel",10),ctx=fake(s),stamp=new Date(at(10,0)-5*60_000).toISOString();
  ctx.comments.push({id:13,body:s.command,user:person,author_association:"OWNER",created_at:stamp,updated_at:stamp});
  assert.equal((await run(s,ctx)).status,"owner-recovery-already-requested");
  assert.equal(ctx.lastCommentSince,Date.parse(DAY+"T00:00:00+05:30"));assert.equal(ctx.posts.length,0);
  const missing=fake(s);missing.commentTruncated=true;
  assert.equal((await run(s,missing)).status,"comment-history-incomplete");assert.equal(missing.posts.length,0);
});
test("workflow disabled after initial pin verification blocks POST",async()=>{
  const s=due("exams",10),ctx=fake(s);ctx.inactiveAfter=2;
  assert.equal((await run(s,ctx)).status,"workflow-inactive-or-mismatched");assert.equal(ctx.posts.length,0);
});
test("out-of-window or future POST creation timestamp stays uncertain and never retries",async()=>{
  const s=due("exams",10);
  for(const stamp of [at(10,0)-60_000,at(10,18),at(10,12)]){
    const ctx=fake(s),storage=new MemoryStorage();ctx.commentStamp=new Date(stamp).toISOString();
    assert.equal((await run(s,ctx,{storage})).status,"comment-outcome-unknown");
    assert.equal((await storage.get("claim")).status,"uncertain");
    assert.equal((await run(s,ctx,{storage})).status,"comment-outcome-unknown");assert.equal(ctx.posts.length,1);
  }
});

test("late active primary defers, then clean terminal failure recovers at +20/+45; late success wins",async()=>{
  for(const [id,h,later] of [["nursing-reel",6,20],["exams",10,45]]){
    const s=due(id,h),ctx=fake(s),storage=new MemoryStorage();
    ctx.runs[id]=[workflowRun(ctx,s.route,"in_progress")];
    assert.equal((await run(s,ctx,{storage,clock:()=>at(h,10)})).status,"publisher-active");
    assert.equal((await run(s,ctx,{storage,clock:()=>at(h,15)})).status,"publisher-active");
    assert.equal(await storage.get("claim"),undefined);
    ctx.runs[id]=[workflowRun(ctx,s.route,"completed","failure")];
    ctx.commentStamp=new Date(at(h,later)).toISOString();
    assert.equal((await run(s,ctx,{storage,clock:()=>at(h,later)})).status,"recovery-comment-confirmed");
    assert.equal(ctx.posts.length,1);
  }
  const s=due("nursing-reel",6),ctx=fake(s),storage=new MemoryStorage();
  ctx.runs[s.route.id]=[workflowRun(ctx,s.route,"in_progress")];
  assert.equal((await run(s,ctx,{storage,clock:()=>at(6,15)})).status,"publisher-active");
  ctx.ledger.slots[s.nominalKey]=publishEntry(s.route,s);
  ctx.runs[s.route.id]=[workflowRun(ctx,s.route,"completed","success")];
  assert.equal((await run(s,ctx,{storage,clock:()=>at(6,20)})).status,"already-published");
  assert.equal(ctx.posts.length,0);
});
test("a provable stopped-before-post can reclaim only on a later tick after fresh refs and checks",async()=>{
  const s=due("exams",10),ctx=fake(s),storage=new MemoryStorage();ctx.drift=true;
  assert.equal((await run(s,ctx,{storage,clock:()=>at(10,10)})).status,"state-changed");
  const first=await storage.get("claim");
  assert.equal(first.status,"stopped-before-post");assert.equal(first.attempt,1);assert.equal(ctx.posts.length,0);
  ctx.drift=false;
  assert.equal((await run(s,ctx,{storage,clock:()=>at(10,10)})).status,"retry-backoff");
  ctx.commentStamp=new Date(at(10,20)).toISOString();
  const out=await Promise.all([run(s,ctx,{storage,clock:()=>at(10,20)}),run(s,ctx,{storage,clock:()=>at(10,20)})]);
  assert.ok(out.some(x=>x.status==="recovery-comment-confirmed"));assert.equal(ctx.posts.length,1);
  assert.equal((await storage.get("claim")).attempt,2);
});
test("primary appears after claim; next tick accepts verified publication instead of sending",async()=>{
  const s=due("nursing-carousel",10),ctx=fake(s),storage=new MemoryStorage();
  ctx.runsAfterClaim={[s.route.id]:[workflowRun(ctx,s.route,"queued")]};
  assert.equal((await run(s,ctx,{storage,clock:()=>at(10,10)})).status,"publisher-active");
  assert.equal((await storage.get("claim")).status,"stopped-before-post");
  ctx.ledger.slots[s.nominalKey]=publishEntry(s.route,s);
  assert.equal((await run(s,ctx,{storage,clock:()=>at(10,20)})).status,"already-published");
  assert.equal(ctx.posts.length,0);
});
test("durable ambiguous/malformed/backoff claims never reclaim; pre-POST retry still checks exact comment",async()=>{
  const s=due("exams",10),stamp=new Date(at(10,10)).toISOString();
  for(const prior of [
    {key:s.recoveryKey,status:"sending",attempt:1,at:stamp},
    {key:s.recoveryKey,status:"uncertain",attempt:1,at:stamp},
    {key:s.recoveryKey,status:"sent",attempt:1,at:stamp},
    {key:s.recoveryKey,status:"stopped-before-post",attempt:12,at:stamp},
    {key:s.recoveryKey,status:"stopped-before-post",attempt:0,at:stamp},
    {key:"wrong",status:"stopped-before-post",attempt:1,at:stamp}
  ]){
    const ctx=fake(s),storage=new MemoryStorage();await storage.put("claim",prior);
    const status=(await run(s,ctx,{storage,clock:()=>at(10,30)})).status;
    assert.ok(["comment-outcome-unknown","claim-invalid","retry-backoff"].includes(status),status);
    assert.equal(ctx.posts.length,0);
  }
  const ctx=fake(s),storage=new MemoryStorage();
  await storage.put("claim",{key:s.recoveryKey,status:"stopped-before-post",at:stamp});
  ctx.comments.push({id:4,body:s.command,user:person,author_association:"OWNER",created_at:stamp,updated_at:stamp});
  assert.equal((await run(s,ctx,{storage,clock:()=>at(10,30)})).status,"owner-recovery-already-requested");
  assert.equal(ctx.posts.length,0);
});
test("expired/missing token and permission/rate errors expose only fixed reasons; later valid token still eligible",async()=>{
  const s=due("exams",10);
  for(const [status,reason] of [[401,"github-token-invalid-or-expired"],[403,"github-permission-or-rate-limit"],[429,"github-rate-limited"]]){
    const ctx=fake(s),storage=new MemoryStorage();ctx.userStatus=status;
    assert.deepEqual(await run(s,ctx,{storage}),{route:s.route.id,slot:s.nominalKey,status:reason});
    assert.equal(await storage.get("claim"),undefined);assert.equal(ctx.posts.length,0);
    ctx.userStatus=null;ctx.commentStamp=new Date(at(10,20)).toISOString();
    assert.equal((await run(s,ctx,{storage,clock:()=>at(10,20)})).status,"recovery-comment-confirmed");
  }
  assert.throws(()=>new GitHub(""),e=>e.code==="token-not-configured");
  const n=due("nursing-carousel",10),nc=fake(n);
  nc.vars.IG_USER_ID=ASSET_IDS.exams;
  assert.equal((await run(n,nc)).status,"publisher-paused-or-unconfigured");
  assert.equal(nc.posts.length,0);
});
test("catch-up cursor crosses midnight without expiration, bounded and chronological",async()=>{
  assert.equal(catchupSlots("nursing",CUTOVER,CUTOVER-1).length,0);
  const priorDay=Date.parse("2026-12-30T23:59:00+05:30"),nextDay=priorDay+12*60*60_000;
  const rows=catchupSlots("nursing",CUTOVER,nextDay);
  assert.deepEqual(rows.slice(0,6).map(s=>s.hour),[6,7,13,18,20,22]);
  assert.ok(rows.some(s=>s.day==="2026-12-31"));
  assert.equal(catchupSlots("exams",CUTOVER,Date.parse("2031-05-02T18:30:00+05:30"),32).length,32);
  const s=due("exams",10),ctx=fake(s),storage=new MemoryStorage();
  await storage.put("cursor",s.nominal);
  ctx.ledger.slots[s.nominalKey]=publishEntry(s.route,s);
  const selected=[];
  const out=await scanAccount({account:"exams",github:new GitHub("fixture",ctx.fetch),storage,clock:()=>at(18,30),runSlot:async slot=>{selected.push(slot);return {slot:slot.nominalKey,status:"audit-would-recover"}}});
  assert.equal(selected[0].hour,16);assert.equal(out.slot,DAY+"-1600");assert.equal(await storage.get("cursor"),s.nominal+1);
  ctx.ledger.slots[DAY+"-1600"]={status:"publishing"};
  const blocked=await scanAccount({account:"exams",github:new GitHub("fixture",ctx.fetch),storage,clock:()=>at(18,30),runSlot:async()=>assert.fail("ambiguous predecessor must block")});
  assert.equal(blocked.status,"slot-occupied");
});
test("confirmed failed exact owner-comment run retries with backoff; ambiguous, mismatched, successful or active do not",async()=>{
 const s=due("exams",10),ctx=fake(s),storage=new MemoryStorage();
 assert.equal((await run(s,ctx,{storage})).status,"recovery-comment-confirmed");
 const first=await storage.get("claim");
 assert.equal((await run(s,ctx,{storage,clock:()=>at(10,25)})).status,"retry-run-unconfirmed");
 ctx.runs[s.route.id]=[{...workflowRun(ctx,s.route,"completed","failure","issue_comment"),head_sha:main,display_title:"Owner comment "+first.commentId,created_at:new Date(at(10,10)).toISOString()}];
 ctx.jobs.jobs[0].conclusion="failure";
 assert.equal((await run(s,ctx,{storage,clock:()=>at(10,25)})).status,"retry-backoff");
 ctx.commentStamp=new Date(at(10,45)).toISOString();
 assert.equal((await run(s,ctx,{storage,clock:()=>at(10,45)})).status,"recovery-comment-confirmed");
 assert.equal(ctx.posts.length,2);assert.deepEqual((await storage.get("claim")).commentIds,[9001,9002]);
 for(const [title,status,conclusion,wanted] of [["other","completed","failure","retry-run-unconfirmed"],["Owner comment 9001","completed","success","retry-run-not-proven-failed"],["Owner comment 9001","queued",null,"retry-run-not-proven-failed"]]){
   const c=fake(s),mem=new MemoryStorage();c.comments=ctx.comments.slice(0,1);await mem.put("claim",first);
   c.runs[s.route.id]=[{...workflowRun(c,s.route,status,conclusion,"issue_comment"),head_sha:main,display_title:title,created_at:new Date(at(10,10)).toISOString()}];
   const out=await run(s,c,{storage:mem,clock:()=>at(10,45)});assert.ok(out.status===wanted||(status==="queued"&&out.status==="publisher-active"),JSON.stringify(out));assert.equal(c.posts.length,0);
 }
});

test("historical run head must match the durable pinned main at the original send",async()=>{
 const s=due("exams",10),ctx=fake(s),storage=new MemoryStorage();
 assert.equal((await run(s,ctx,{storage})).status,"recovery-comment-confirmed");
 const first=await storage.get("claim");
 assert.equal(first.approvedMain,main);assert.equal(first.contractVersion,3);assert.ok(first.approvalKey.includes(s.route.workflowSha));
 ctx.runs[s.route.id]=[{...workflowRun(ctx,s.route,"completed","failure","issue_comment"),head_sha:"e".repeat(40),display_title:"Owner comment "+first.commentId,created_at:new Date(at(10,10)).toISOString()}];
 assert.equal((await run(s,ctx,{storage,clock:()=>at(10,45)})).status,"retry-run-not-proven-failed");
 assert.equal(ctx.posts.length,1);
});
test("known blocked predecessor persists pending but later slots proceed; uncertainty blocks account",async()=>{
 const s=due("exams",10),ctx=fake(s),storage=new MemoryStorage();await storage.put("cursor",s.nominal);
 const chosen=[],scan=(now,reason)=>scanAccount({account:"exams",github:new GitHub("fixture",ctx.fetch),storage,clock:()=>now,runSlot:async slot=>{chosen.push(slot.hour);return {slot:slot.nominalKey,status:reason}}});
 const first=await scan(at(16,10),"owner-recovery-already-requested");assert.equal(first.pending,true);
 assert.equal((await storage.get("pending"))[0].key,s.recoveryKey);
 const next=await scan(at(16,15),"recovery-comment-confirmed");assert.equal(next.status,"recovery-comment-confirmed");
 assert.equal(next.slot,DAY+"-1600");assert.ok(chosen.includes(16));
 ctx.ledger.slots[DAY+"-1600"]={status:"publishing"};
 const blocked=await scan(at(16,20),"recovery-comment-confirmed");assert.ok(["slot-occupied","unresolved-ledger"].includes(blocked.status));
 assert.equal((await storage.get("pending")).length,1);
});

test("active run checks cover old queued/waiting/pending/requested publisher events and fail closed on truncation",async()=>{
 const s=due("nursing-carousel",10);
 for(const status of ["queued","in_progress","waiting","pending","requested"]){
  const ctx=fake(s),sibling=ROUTES.find(r=>r.id==="nursing-reel");
  ctx.runs[sibling.id]=[{...workflowRun(ctx,sibling,status,null,"issue_comment"),created_at:new Date(at(10)-3*86400000).toISOString()}];
  assert.equal((await run(s,ctx)).status,"publisher-active");assert.equal(ctx.posts.length,0);
 }
 const paged=fake(s);paged.activePage2=true;paged.runs[s.route.id]=[{...workflowRun(paged,s.route,"queued",null,"issue_comment"),created_at:new Date(at(10)-3*86400000).toISOString()}];
 assert.equal((await run(s,paged)).status,"publisher-active");assert.equal(paged.posts.length,0);
 const ctx=fake(s);ctx.activeTruncated=true;
 assert.equal((await run(s,ctx)).status,"active-workflow-history-incomplete");assert.equal(ctx.posts.length,0);
});
test("unrelated edited owner comments do not block; exact changed recovery and known ID edits still block",async()=>{
 const s=due("exams",10),ctx=fake(s),stamp=new Date(at(10)).toISOString();
 ctx.comments.push({id:77,body:"unrelated website note",user:person,author_association:"OWNER",created_at:stamp,updated_at:new Date(at(10,11)).toISOString()});
 assert.equal((await run(s,ctx)).status,"recovery-comment-confirmed");
 const exact=fake(s);exact.comments.push({id:77,body:s.command,user:person,author_association:"OWNER",created_at:stamp,updated_at:new Date(at(10,11)).toISOString()});
 assert.equal((await run(s,exact)).status,"owner-comment-edited");
});
test("long comment history is parked for reconciliation without starving newer independent slots",async()=>{
 const s=due("exams",10),ctx=fake(s),storage=new MemoryStorage();await storage.put("cursor",s.nominal);
 const seen=[],now=()=>at(16,10);
 const out=await scanAccount({account:"exams",github:new GitHub("fixture",ctx.fetch),storage,clock:now,runSlot:async slot=>{seen.push(slot.hour);return {slot:slot.nominalKey,status:"comment-history-incomplete"}}});
 assert.equal(out.pending,true);assert.equal((await storage.get("pending"))[0].reason,"comment-history-incomplete");
 const later=await scanAccount({account:"exams",github:new GitHub("fixture",ctx.fetch),storage,clock:()=>at(16,15),runSlot:async slot=>{seen.push(slot.hour);return {slot:slot.nominalKey,status:"audit-would-recover"}}});
 assert.equal(later.slot,DAY+"-1600");assert.deepEqual(seen,[10,16]);
});

test("47 GET budget exhaustion before POST is provably stopped-before-post and can safely retry",async()=>{
 const s=due("exams",10),ctx=fake(s),storage=new MemoryStorage(),github=new GitHub("test-only-owner-token",ctx.fetch);
 const original=github.assertNoPrimary.bind(github);let checks=0;
 github.assertNoPrimary=async(...args)=>{const result=await original(...args);if(++checks===2)github.calls=47;return result};
 const first=await runRecovery({slot:s,github,storage,clock:()=>at(10,10),armed:true});
 assert.equal(first.status,"github-request-budget");assert.equal((await storage.get("claim")).status,"stopped-before-post");
 assert.equal(ctx.posts.length,0);
 ctx.commentStamp=new Date(at(10,20)).toISOString();
 assert.equal((await run(s,ctx,{storage,clock:()=>at(10,20)})).status,"recovery-comment-confirmed");assert.equal(ctx.posts.length,1);
});

test("owner's exact cutover-day Exams 06 and 10 waivers never comment while later slots and next days remain eligible",async()=>{
 const time=Date.parse("2026-12-30T14:10:00+05:30"),slots=catchupSlots("exams",CUTOVER,time);
 const [early,morning,later]=slots;
 assert.deepEqual(Object.keys(OWNER_WAIVERS),[early.recoveryKey,morning.recoveryKey]);
 assert.equal(ownerWaiver(early),"owner-requested-no-backfill-2026-12-30");
 assert.equal(ownerWaiver(morning),ownerWaiver(early));assert.equal(ownerWaiver(later),null);
 assert.equal(ownerWaiver(catchupSlots("exams",time+86400000-8*60*60000,time+86400000)[0]),null);
 assert.ok(catchupSlots("nursing",CUTOVER,time).every(s=>ownerWaiver(s)===null));
 for(const slot of [early,morning]){
  const ctx=fake(slot),storage=new MemoryStorage();
  const out=await run(slot,ctx,{storage,clock:()=>time});
  assert.equal(out.status,"owner-waived-no-recovery");assert.equal(ctx.posts.length,0);assert.equal(await storage.get("claim"),undefined);
  ctx.runs[slot.route.id]=[{...workflowRun(ctx,slot.route,"in_progress",null,"issue_comment"),created_at:new Date(time-60000).toISOString()}];
  assert.equal((await run(slot,ctx,{storage,clock:()=>time})).status,"publisher-active");
  assert.equal(ctx.posts.length,0);ctx.runs={};
  ctx.ledger.slots[slot.nominalKey]={status:"publishing"};
  assert.equal((await run(slot,ctx,{storage,clock:()=>time})).status,"slot-occupied");
  delete ctx.ledger.slots[slot.nominalKey];
  await storage.put("claim",{key:slot.recoveryKey,status:"uncertain",attempt:1,at:new Date(time).toISOString()});
  assert.equal((await run(slot,ctx,{storage,clock:()=>time})).status,"comment-outcome-unknown");
  assert.equal(ctx.posts.length,0);
  ctx.ledger.slots[slot.nominalKey]=publishEntry(slot.route,slot);
  assert.equal(slotStatus(ctx.ledger,slot),"already-published");
  assert.equal((await run(slot,ctx,{storage:new MemoryStorage(),clock:()=>time})).status,"already-published");
 }
 const ctx=fake(early),storage=new MemoryStorage(),slotStores=new Map(),chosen=[];
 const scan=()=>scanAccount({account:"exams",github:new GitHub("fixture",ctx.fetch),storage,clock:()=>time,runSlot:async slot=>{
  chosen.push(slot.hour);if(!ownerWaiver(slot))return {route:slot.route.id,slot:slot.nominalKey,status:"audit-would-recover"};
  const mem=slotStores.get(slot.recoveryKey)??new MemoryStorage();slotStores.set(slot.recoveryKey,mem);
  return run(slot,ctx,{storage:mem,clock:()=>time});
 }});
 assert.equal((await scan()).status,"owner-waived-no-recovery");
 assert.equal((await scan()).status,"owner-waived-no-recovery");
 assert.equal((await scan()).slot,later.nominalKey);
 assert.deepEqual(chosen,[6,10,14]);assert.deepEqual(Object.keys(await storage.get("waived")),Object.keys(OWNER_WAIVERS));
 assert.deepEqual(await storage.get("pending"),[]);assert.equal(ctx.posts.length,0);
 assert.deepEqual(ctx.ledger.slots,{});
});

test("waiver never advances a stopped-before-POST retry with unresolved previous confirmed comment",async()=>{
 const now=Date.parse("2026-12-30T14:10:00+05:30"),s=catchupSlots("exams",CUTOVER,now)[1],ctx=fake(s),storage=new MemoryStorage(),created=new Date(s.nominal+10*60000).toISOString();
 const prior={key:s.recoveryKey,status:"stopped-before-post",attempt:2,commentId:9001,commentIds:[9001],approvedMain:main,contractVersion:3,approvalKey:approvalKey(s.route),at:new Date(now-60000).toISOString()};
 ctx.comments=[{id:9001,body:s.command,user:person,author_association:"OWNER",issue_url:BASE+"/issues/"+s.route.issue,created_at:created,updated_at:created}];
 await storage.put("claim",prior);
 assert.equal((await run(s,ctx,{storage,clock:()=>now})).status,"retry-run-unconfirmed");
 ctx.runs[s.route.id]=[{...workflowRun(ctx,s.route,"completed","success","issue_comment"),head_sha:main,display_title:"Owner comment 9001",created_at:created}];
 assert.equal((await run(s,ctx,{storage,clock:()=>now})).status,"retry-run-not-proven-failed");
 ctx.runs[s.route.id][0].conclusion="failure";ctx.jobs.jobs[0].conclusion="failure";
 assert.equal((await run(s,ctx,{storage,clock:()=>now})).status,"owner-waived-no-recovery");
 assert.deepEqual(await storage.get("claim"),prior);assert.equal(ctx.posts.length,0);
 await storage.put("claim",{...prior,commentId:null});
 assert.equal((await run(s,ctx,{storage,clock:()=>now})).status,"claim-invalid");
 assert.equal(ctx.posts.length,0);
});

test("date cutover preserves all old nominal keys and only new dates receive new slots",()=>{
 const old=dueSlots(Date.parse("2026-12-30T23:59:00+05:30")),next=dueSlots(Date.parse("2026-12-31T23:59:00+05:30")),latest=dueSlots(Date.parse(THREE_REELS_CUTOVER_DAY+"T23:59:00+05:30"));
 assert.deepEqual(old.filter(s=>s.route.account==="nursing").map(s=>[s.hour,s.route.kind]),[[6,"carousel"],[7,"reel"],[13,"carousel"],[18,"carousel"],[20,"reel"],[22,"reel"]]);
 assert.deepEqual(next.filter(s=>s.route.account==="nursing").map(s=>[s.hour,s.route.kind]),[[6,"reel"],[7,"carousel"],[13,"carousel"],[18,"reel"],[20,"reel"],[22,"reel"]]);
 assert.deepEqual(old.filter(s=>s.route.account==="exams").map(s=>s.hour),[6,10,14,18]);
 assert.deepEqual(next.filter(s=>s.route.account==="exams").map(s=>s.hour),[6,10,14,18,20,22]);
 assert.equal(slotFromKey(REPO_ID+":exams:2026-12-30-2000"),null);
 assert.equal(slotFromKey(REPO_ID+":nursing-reel:reel-2026-12-30-06"),null);
 assert.equal(slotFromKey(REPO_ID+":nursing-carousel:2026-12-31-06"),null);
 assert.deepEqual(latest.filter(s=>s.route.account==="nursing").map(s=>[s.hour,s.route.kind]),[[6,"reel"],[10,"carousel"],[16,"reel"],[20,"reel"]]);
 assert.deepEqual(latest.filter(s=>s.route.account==="exams").map(s=>s.hour),[6,10,16,20]);
 assert.equal(examKind(next.find(s=>s.route.account==="exams"&&s.hour===20)),"mcq_reel");
 assert.equal(examKind(latest.find(s=>s.route.account==="exams"&&s.hour===20)),"concept_reel");
 for(const h of [7,13,14,18,22])assert.ok(!latest.some(s=>s.hour===h));
 assert.equal(slotFromKey(REPO_ID+":nursing-carousel:"+THREE_REELS_CUTOVER_DAY+"-07"),null);
 assert.equal(slotFromKey(REPO_ID+":nursing-carousel:2026-12-31-10"),null);
 assert.equal(slotFromKey(REPO_ID+":nursing-reel:reel-2026-12-31-16"),null);
 assert.equal(slotFromKey(REPO_ID+":nursing-reel:reel-"+THREE_REELS_CUTOVER_DAY+"-16").command,"reel-recover "+THREE_REELS_CUTOVER_DAY+" 16");
 const ns=latest.find(s=>s.route.account==="nursing"&&s.hour===16),nl=ledgerFor("nursing");
 nl.slots[THREE_REELS_CUTOVER_DAY+"-16"]=media();
 assert.equal(slotStatus(nl,ns),"slot-occupied");
 for(const slot of latest){assert.ok(!approvedPriorKey(slot,MIDDLE_APPROVAL_KEYS[slot.route.id]));assert.ok(approvedPriorKey(slot,approvalKey(slot.route)));}
 for(const slot of next)assert.ok(approvedPriorKey(slot,MIDDLE_APPROVAL_KEYS[slot.route.id]));
 for(const slot of old)assert.ok(approvedPriorKey(slot,LEGACY_APPROVAL_KEYS[slot.route.id]));
 for(const slot of next){assert.ok(!approvedPriorKey(slot,LEGACY_APPROVAL_KEYS[slot.route.id]));assert.ok(approvedPriorKey(slot,approvalKey(slot.route)));}
});

test("legacy approval pin reconciles only exact pre-cutover terminal failed comment",async()=>{
 const s=due("exams",14,"2026-12-30"),ctx=fake(s),storage=new MemoryStorage();
 const oldMain="f".repeat(40),created=new Date(s.nominal+10*60000).toISOString();
 const prior={key:s.recoveryKey,status:"sent",attempt:1,commentId:9001,commentIds:[9001],approvedMain:oldMain,contractVersion:3,approvalKey:LEGACY_APPROVAL_KEYS.exams,at:created};
 await storage.put("claim",prior);
 ctx.comments=[{id:9001,body:s.command,user:person,author_association:"OWNER",issue_url:BASE+"/issues/"+s.route.issue,created_at:created,updated_at:created}];
 ctx.runs[s.route.id]=[{id:501,workflow_id:ctx.workflowId(s.route),head_branch:"main",head_sha:oldMain,display_title:"Owner comment 9001",created_at:created,event:"issue_comment",status:"completed",conclusion:"failure",run_attempt:1}];
 ctx.jobs.jobs[0].conclusion="failure";
 const now=s.nominal+45*60000;ctx.commentStamp=new Date(now).toISOString();
 assert.equal((await run(s,ctx,{storage,clock:()=>now})).status,"recovery-comment-confirmed");assert.equal(ctx.posts.length,1);assert.equal(ctx.posts[0].id,9002);
 assert.equal((await storage.get("claim")).approvalKey,approvalKey(s.route));
});

test("durable voice reservation blocks nominal and alias recovery without blocking distinct slots",async()=>{
 const e={model:"gemini-3.8-flash-lite-tts",voice:"Kore",calls:3,provider_day:"2031-05-01",reserved_at:"2031-05-02T00:00:00+00:00",workflow_run:"987",status:"reserved"};
 for(const [route,hour] of [["nursing-reel",6],["nursing-carousel",10],["exams",6]]){
  const s=due(route,hour),ctx=fake(s),k=s.nominalKey;
  ctx.ledger.voice_attempts={[k]:e};
  assert.equal(slotStatus(ctx.ledger,s),"voice-attempt-pending");
  const alias=s.route.account==="exams"?k.slice(0,-2)+"30":k.startsWith("reel-")?k.slice(5):"reel-"+k;
  ctx.ledger.voice_attempts={[alias]:e};
  assert.equal(slotStatus(ctx.ledger,s),"voice-attempt-pending");
  ctx.ledger.voice_attempts={[k]:{...e,calls:2}};
  assert.equal(slotStatus(ctx.ledger,s),"ledger-invalid");
  ctx.ledger.voice_attempts=null;assert.equal(slotStatus(ctx.ledger,s),"ledger-invalid");
  ctx.ledger.voice_attempts={"unrelated":e};
  assert.equal(slotStatus(ctx.ledger,s),"missing");
  ctx.ledger.voice_attempts={[k]:e};
  ctx.ledger.slots[k]=publishEntry(s.route,s);
  assert.equal(slotStatus(ctx.ledger,s),"already-published");
 }
});

test("read-only client denies all external non-GET and body requests before fetch",async()=>{
  let fetches=0;const client=new AuditGitHub("fixture",async()=>{fetches++;return new Response("{}")});
  for(const method of ["POST","PUT","PATCH","DELETE"])await assert.rejects(client.request("/user",{method}),e=>e.code==="audit-http-write-disabled");
  await assert.rejects(client.request("/user",{body:{fixture:true}}),e=>e.code==="audit-http-write-disabled");
  await assert.rejects(client.postRecovery(),e=>e.code==="audit-http-write-disabled");
  assert.equal(fetches,0);
});
test("variable inventory uses documented 30/page with complete bounded pagination and no duplicate/truncation",async()=>{
  const s=due("exams",10),ctx=fake(s);for(let i=0;i<31;i++)ctx.vars["FAKE_"+i]="fixture";
  const client=new AuditGitHub("fixture",ctx.fetch);await client.variables(s.route);
  assert.equal(client.calls,2);
  for(const flag of ["variableDuplicate","variableTruncated"]){
    ctx[flag]=true;
    await assert.rejects(new AuditGitHub("fixture",ctx.fetch).variables(s.route),e=>e.code==="variables-unavailable");
    ctx[flag]=false;
  }
});
test("safe read diagnostics report only fixed category, stage and HTTP/rate hint; never body or header values",async()=>{
  const fixtures=[
    ["/repos/"+REPO+"/contents/ledger.json?ref=x",404,{},"github-read-not-found","publisher-ledger","not-reported"],
    ["/repos/"+REPO,429,{},"github-rate-limited","repository-metadata","not-reported"],
    ["/user",401,{},"github-token-invalid-or-expired","authenticated-user","not-reported"],
    ["/repos/"+REPO+"/actions/variables?per_page=30&page=1",422,{},"github-read-invalid-request","repository-variables","not-reported"],
    ["/repos/"+REPO+"/actions/workflows/x/runs",403,{"x-ratelimit-remaining":"0"},"github-permission-or-rate-limit","workflow-runs","primary-exhausted"],
    ["/repos/"+REPO+"/issues/886/comments",403,{"retry-after":"private-untrusted-header"},"github-permission-or-rate-limit","issue-comments","retry-after-present"],
    ["/repos/"+REPO+"/git/ref/heads/main",304,{},"github-read-unavailable","main-ref","not-reported"]
  ];
  for(const [path,httpStatus,headers,code,target,rateLimitHint] of fixtures){
    const client=new AuditGitHub("synthetic-private-key",async()=>new Response(httpStatus===304?null:"private fixture body",{status:httpStatus,headers}));
    await assert.rejects(client.get(path),e=>{
      assert.equal(e.code,code);assert.deepEqual(e.diagnostic,{target,stage:"http",httpStatus,rateLimitHint});
      assert.doesNotMatch(JSON.stringify(e),/private|fixture|synthetic|https:\/\//);return true;
    });
  }
});

test("actual Worker JSON contains only safe diagnostic details for a transport exception",async()=>{
 const oldFetch=globalThis.fetch;
 try{
  globalThis.fetch=async()=>{throw Error("private synthetic credential and URL")};
  const obj=new RecoveryCoordinator({get storage(){throw Error("storage forbidden")}}, {GH_RECOVERY_TOKEN:"fixture-token",RECOVERY_ARMED:"true"});
  const response=await obj.fetch(new Request("https://recovery.internal/scan",{method:"POST",body:JSON.stringify({account:"exams"})}));
  assert.equal(response.status,200);const body=await response.json();
  assert.equal(body.status,"github-read-transport");assert.equal(body.diagnostic.stage,"transport");
  assert.ok(["repository-metadata","authenticated-user"].includes(body.diagnostic.target));
  assert.equal(body.githubWrites,false);assert.equal(body.durableWrites,false);
  assert.doesNotMatch(JSON.stringify(body),/private|synthetic|fixture-token|https:\\//);
 }finally{globalThis.fetch=oldFetch}
});
