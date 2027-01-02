import test from "node:test";
import assert from "node:assert/strict";
import {plannedSlots,validateEvent,releaseReady,runDirect,GitStateStore,DirectGithub} from "./direct_cron.mjs";
const head="a".repeat(40), hash="b".repeat(64), now=Date.parse("2027-01-03T00:30:00Z");
const route=(kind)=>({workflow:"recurring-"+kind+".yml",workflow_id:1,issue_id:2,workflow_blob:head,contract_sha256:hash,schedule_sha256:hash,route_map_sha256:hash,ready:"verified-full-publisher"});
const admitted={schema:1,release:{starts_at:"2027-01-02T18:30:00Z",repo_id:1471139370,owner_id:360935507,approval_sha256:hash,accounts:{nursing:{routes:{reel:route("reel"),carousel:route("carousel")}},exams:{routes:{reel:route("reel"),carousel:route("carousel")}}}}};
const held={schema:1,release:null};
test("owner workflow dispatch, no dynamic input or replay",()=>{
 const e={GITHUB_EVENT_NAME:"workflow_dispatch",GITHUB_REPOSITORY:"lazyinvestor1209/test-ai-platform",GITHUB_REPOSITORY_ID:"1471139370",GITHUB_REPOSITORY_OWNER_ID:"360935507",GITHUB_ACTOR_ID:"360935507",GITHUB_REF:"refs/heads/main",GITHUB_RUN_ATTEMPT:"1",GITHUB_SHA:head};
 validateEvent(e);
 for(const [k,v] of Object.entries({GITHUB_ACTOR_ID:"1",GITHUB_RUN_ATTEMPT:"2",GITHUB_REF:"refs/heads/other",GITHUB_EVENT_NAME:"schedule"}))assert.throws(()=>validateEvent({...e,[k]:v}));
});
test("local nominal times, two accounts, no previous day replay in diagnostic",()=>{
 assert.deepEqual(plannedSlots(Date.parse("2027-01-02T18:29:59Z")),[]);
 assert.equal(plannedSlots(now-1).length,0);
 assert.deepEqual(plannedSlots(now).map(s=>s.nominalKey),["reel-2027-01-03-06","2027-01-03-0600"]);
 const noon=plannedSlots(Date.parse("2027-01-03T04:30:00Z"));
 assert.equal(noon.length,4);assert.equal(noon.filter(s=>s.kind==="carousel").length,2);
 assert.equal(plannedSlots(Date.parse("2027-01-03T10:30:00Z")).length,6);
 assert.equal(plannedSlots(Date.parse("2027-01-03T13:30:00Z")).length,8);
 assert.equal(plannedSlots(Date.parse("2027-01-03T18:30:00Z")).length,0);
});
test("release null never calls effects",async()=>{
 const r=await runDirect({config:held,head,now,makeStore(){throw Error("no store allowed")},github:new Proxy({},{get(){throw Error("no github allowed")}})});
 assert.equal(r.status,"release-held");assert.equal(r.published,false);assert.equal(r.slots.length,2);
 assert.throws(()=>releaseReady({...admitted,release:{...admitted.release,starts_at:"2027-01-01T00:00:00Z"}},head));
});
class MemoryStore{
 value=undefined;
 get=async()=>this.value;
 async transaction(fn){return fn({get:()=>this.value,put:async(_,v)=>{this.value=v}})}
}
function makeHarness(){
 const stores=new Map(),sent=[],done=new Set();
 const github={verify:async()=>{},ref:async()=>head,config:async()=>admitted,ledger:async s=>done.has(s.key)?"already-published":"missing",receiver:async()=>{},dispatch:async(_r,i)=>{sent.push(i);return {runId:sent.length}},run:async()=>({id:1,status:"in_progress",head_sha:head,workflow_id:1,display_title:"Prospective "+sent[0].request_id})};
 return {sent,done,github,makeStore:a=>{if(!stores.has(a))stores.set(a,new MemoryStore());return stores.get(a)}};
}
test("real existing dispatcher: owner, exact head, stable reservation, repeated trigger",async()=>{
 const h=makeHarness();
 h.github.run=async id=>({id,status:"in_progress",head_sha:head,workflow_id:1,display_title:"Prospective "+h.sent[id-1].request_id});
 const r=await runDirect({config:admitted,head,now,...h});
 assert.equal(r.results.length,2);assert.equal(h.sent.length,2);assert.ok(r.results.every(x=>x.status==="dispatch-accepted-not-published"));assert.equal(r.published,false);
 assert.ok(h.sent.every(x=>x.head===head&&x.hour===6&&x.day==="2027-01-03"));
 const repeat=await runDirect({config:admitted,head,now,...h});
 assert.equal(h.sent.length,2);assert.ok(repeat.results.every(x=>x.status==="runner-active"));
 // At the next slot, verified prior posts advance and both carousel routes dispatch.
 for(const s of plannedSlots(now))h.done.add(s.key);
 const later=await runDirect({config:admitted,head,now:Date.parse("2027-01-03T04:30:00Z"),...h});
 assert.equal(h.sent.length,4);assert.ok(h.sent.slice(2).every(x=>x.hour===10));assert.equal(later.results.filter(x=>x.status==="published-verified").length,2);
});
test("uncertain dispatch remains reserved, never blindly resends",async()=>{
 const h=makeHarness();
 h.github.dispatch=async()=>{h.sent.push("attempt");throw Error("timeout")};
 h.github.recoverRun=async()=>null;
 await runDirect({config:admitted,head,now,...h});
 const repeat=await runDirect({config:admitted,head,now,...h});
 assert.equal(h.sent.length,2);assert.ok(repeat.results.every(x=>x.status==="dispatch-outcome-unknown"));
});
test("state permission failure cannot look like an absent ref",async()=>{
 const s=new GitStateStore("nursing","fake",async()=>new Response("{}",{status:403}));
 await assert.rejects(s.read(),/state-api-403/);
});
test("CAS appends a commit without force and observes collisions",async()=>{
 const calls=[];
 const s=new GitStateStore("nursing","fake",async(url,options)=>{
  calls.push([url,options.method,options.body?JSON.parse(options.body):undefined]);
  if(options.method==="GET"&&url.includes("git/ref"))return new Response(JSON.stringify({ref:"refs/heads/social-cron-state-v1/nursing",object:{type:"commit",sha:head}}));
  if(options.method==="GET")return new Response(JSON.stringify({path:"clock.json",size:2,encoding:"base64",content:"e30="}));
  if(options.method==="PATCH")return new Response("{}",{status:422});
  return new Response(JSON.stringify({sha:head}),{status:201});
 });
 const won=await s.transaction(async tx=>{assert.deepEqual(await tx.get("prospective-v1"),{});await tx.put("prospective-v1",{flight:1});return true});
 assert.equal(won,false);assert.deepEqual(calls.find(x=>x[1]==="PATCH")[2],{sha:head,force:false});
 assert.deepEqual(calls.find(x=>x[0].endsWith("/git/commits"))[2].parents,[head]);
});

test("missing current ledger plus existing stable remote journal holds the slot",async()=>{
 const g=new DirectGithub("fake",head,async(url)=>{
  const u=String(url);
  if(u.includes("/git/ref/heads/social-slots-v1/"))return new Response("{}",{status:200});
  if(u.includes("/git/ref/heads/"))return new Response(JSON.stringify({ref:"refs/heads/sarkaripe-exams-publisher-state",object:{sha:head,type:"commit"}}),{status:200});
  if(u.includes("/contents/ledger.json"))return new Response(JSON.stringify({version:1,account:"sarkaripe.exams",slots:{},used_ids:[],used_stems:[]}),{status:200});
  throw Error("Unexpected scope");
 });
 assert.equal(await g.ledger(plannedSlots(now).find(s=>s.account==="exams")),"journal-existing");
});
