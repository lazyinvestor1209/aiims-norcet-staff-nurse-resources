// Prospective publisher clock. Existing historical recovery/audit Worker is unchanged.
import {REPO,REPO_ID,OWNER,OWNER_ID} from "./registry.mjs";
import {slotStatus} from "./ledger.mjs";
const ACCOUNTS=Object.freeze(["nursing","exams"]), HOURS=Object.freeze([6,10,16,19]);
const OFFSET=330*60000,DAY=86400000,MINUTE=60000,MAX_ATTEMPTS=3;
const ROOT="/repos/"+REPO,API="https://api.github.com";
const CRON="*/5 * * * *",INTERNAL="https://prospective.internal/tick";
const CONTROL="social_pipeline/prospective_dispatch_admission.json";
const ROUTE={
 nursing:{branch:"sarkaripe-social-publisher-state",reel:["nursing-reel",820],carousel:["nursing-carousel",800]},
 exams:{branch:"sarkaripe-exams-publisher-state",reel:["exams",886],carousel:["exams",886]}
};
const WORKFLOW={reel:"recurring-reel.yml",carousel:"recurring-carousel.yml"};
const obj=v=>v!==null&&typeof v==="object"&&!Array.isArray(v),sha=(v,n=64)=>typeof v==="string"&&new RegExp("^[a-f0-9]{"+n+"}$").test(v);
const positive=v=>Number.isSafeInteger(v)&&v>0;
const utc=v=>typeof v==="string"&&/^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$/.test(v)&&new Date(Date.parse(v)).toISOString()===v.replace("Z",".000Z");
class Held extends Error{constructor(code){super(code);this.code=code;}}
const need=(truth,code)=>{if(!truth)throw new Held(code)};
const status=e=>e instanceof Held?e.code:"internal-held";
const result=(account,code,extra={})=>({account,status:code,...extra});
export function nominal(account,day,hour){
 need(ACCOUNTS.includes(account)&&HOURS.includes(hour)&&/^\d{4}-\d\d-\d\d$/.test(day),"nominal-scope");
 const local=Date.parse(day+"T00:00:00Z");
 need(Number.isFinite(local)&&new Date(local).toISOString().slice(0,10)===day,"nominal-date");
 const kind=hour===10?"carousel":"reel",route=ROUTE[account],nominalKey=account==="nursing"?(kind==="reel"?"reel-":"")+day+"-"+String(hour).padStart(2,"0"):day+"-"+String(hour).padStart(2,"0")+"00";
 return {account,day,hour,kind,nominal:local+hour*3600000-OFFSET,nominalKey,
   key:REPO_ID+":"+route[kind][0]+":"+nominalKey,route:{id:route[kind][0],issue:route[kind][1],account,kind,branch:route.branch}};
}
// Inclusive cutover/cursor. Clock catches every future nominal slot, not wall-clock equality.
export function nextSlot(account,cursor,now){
 if(!Number.isSafeInteger(cursor)||!Number.isSafeInteger(now)||cursor>now)return null;
 let day=Math.floor((cursor+OFFSET)/DAY)*DAY-OFFSET;
 // Each day contains four slots; only one missed slot is started per account tick.
 for(let d=day;d<=now;d+=DAY){
   const label=new Date(d+OFFSET).toISOString().slice(0,10);
   for(const h of HOURS){const slot=nominal(account,label,h);if(slot.nominal>=cursor&&slot.nominal<=now)return slot}
   if(d-day>=DAY)break; // first day or next has the earliest candidate.
 }
 return null;
}
export function admission(raw,head,account){
 need(obj(raw)&&raw.schema===1&&Object.hasOwn(raw,"release"),"admission-invalid");
 if(raw.release===null)return null;
 const r=raw.release;
 need(obj(r)&&utc(r.starts_at)&&obj(r.accounts)&&sha(r.approval_sha256)&&r.repo_id===REPO_ID&&r.owner_id===OWNER_ID,"admission-invalid");
 const a=r.accounts[account];
 if(a===null||a===undefined)return null;
 // A route-specific full-format producer must be reviewed, not the existing source-only preview.
 need(obj(a)&&obj(a.routes),"receiver-held");
 const routes={};
 for(const kind of ["reel","carousel"]){
  const v=a.routes[kind];
  if(v===null||v===undefined){routes[kind]=null;continue}
  need(obj(v)&&v.workflow===WORKFLOW[kind]&&positive(v.workflow_id)&&positive(v.issue_id)&&sha(v.workflow_blob,40)&&
   sha(v.contract_sha256)&&sha(v.schedule_sha256)&&sha(v.route_map_sha256)&&v.ready==="verified-full-publisher","route-held");
  routes[kind]=v;
 }
 return {start:Date.parse(r.starts_at),head,routes,approval:r.approval_sha256};
}
const toIntent=(s,a,route,requestId)=>({account:s.account,day:s.day,hour:s.hour,repo_id:REPO_ID,owner_id:OWNER_ID,route_id:s.route.id,issue_number:s.route.issue,issue_id:route.issue_id,head:a.head,contract_sha256:route.contract_sha256,schedule_sha256:route.schedule_sha256,route_map_sha256:route.route_map_sha256,request_id:requestId,idempotency_key:[s.account,s.key,route.contract_sha256,route.route_map_sha256].join("|")});
const makeId=()=>crypto.randomUUID().replaceAll("-","");
class Github {
 constructor(token,fetcher=(...x)=>globalThis.fetch(...x)){
  need(typeof token==="string"&&token.trim()===token&&token.length>0&&!/\s/.test(token),"dispatch-token-unavailable");this.token=token;this.fetcher=fetcher;this.count=0;
 }
 async call(method,path,data,raw=false){
  need((method==="GET"&&(path==="/user"||path===ROOT||path.startsWith(ROOT+"/")))||
      (method==="POST"&&/^\/repos\/[A-Za-z0-9_-]+\/[A-Za-z0-9_-]+\/actions\/workflows\/[1-9]\d*\/dispatches$/.test(path)&&path.startsWith(ROOT+"/")),"api-scope");
  need(++this.count<=48,"request-budget");
  let response;
  try{response=await this.fetcher(API+path,{method,redirect:"manual",signal:AbortSignal.timeout(12000),
   headers:{Authorization:"Bearer "+this.token,Accept:raw?"application/vnd.github.raw+json":"application/vnd.github+json","User-Agent":"JustMockAI-prospective-scheduler","X-GitHub-Api-Version":"2026-03-10",...(data===undefined?{}:{"Content-Type":"application/json"})},
   ...(data===undefined?{}:{body:JSON.stringify(data)})})}catch{throw new Held(method==="POST"?"dispatch-uncertain":"github-read-unavailable")}
  // 200 dispatch acknowledgement contains a run ID in explicitly pinned API version.
  // A 204, timeout, server failure or malformed receipt cannot safely authorize a second POST.
  if(method==="POST"&&response.status!==200){
   if(response.status===429||(response.status===403&&response.headers.has("retry-after")))return {rejected:"rate-limited",retryAfter:Number(response.headers.get("retry-after"))||0};
   if([401,403,404,422].includes(response.status))return {rejected:"dispatch-config-denied"};
   throw new Held("dispatch-uncertain");
  }
  if(response.status===404&&method==="GET")return null;
  need(response.status===200,"github-read-unavailable");
  try{const text=await response.text();need(text.length<=5_000_000,"response-limit");return raw?text:JSON.parse(text)}
  catch(e){throw new Held(method==="POST"?"dispatch-uncertain":status(e))}
 }
 get(path,raw=false){return this.call("GET",path,undefined,raw)}
 async verify(){
  const [user,repo]=await Promise.all([this.get("/user"),this.get(ROOT)]);
  need(user?.id===OWNER_ID&&user?.login===OWNER&&repo?.id===REPO_ID&&repo.full_name===REPO&&repo.owner?.id===OWNER_ID&&repo.default_branch==="main"&&!repo.archived&&!repo.fork&&!repo.disabled,"repository-owner-mismatch");
 }
 async ref(branch){
  const r=await this.get(ROOT+"/git/ref/heads/"+encodeURIComponent(branch));need(r?.ref==="refs/heads/"+branch&&r.object?.type==="commit"&&sha(r.object.sha,40),"ref-unavailable");return r.object.sha;
 }
 async config(head){
  const v=await this.get(ROOT+"/contents/"+CONTROL+"?ref="+head,true);need(typeof v==="string","admission-unavailable");
  try{return JSON.parse(v)}catch{throw new Held("admission-invalid")}
 }
 async ledger(slot){
  const branch=slot.route.branch,tip=await this.ref(branch);
  const raw=await this.get(ROOT+"/contents/ledger.json?ref="+tip,true);let l;
  try{l=JSON.parse(raw)}catch{throw new Held("ledger-invalid")}
  need(await this.ref(branch)===tip,"ledger-drift");
  return slotStatus(l,slot);
 }
 async receiver(route,head){
  const [w,b]=await Promise.all([this.get(ROOT+"/actions/workflows/"+route.workflow_id),this.get(ROOT+"/contents/.github/workflows/"+route.workflow+"?ref="+head)]);
  need(w?.id===route.workflow_id&&w.path===".github/workflows/"+route.workflow&&w.state==="active"&&b?.sha===route.workflow_blob,"receiver-workflow-drift");
  // Never dispatch the source-only experiment accidentally. Full-format admission
  // is an explicit separate review of receiver code and shared slot write-ahead ledger.
  if(route.workflow===WORKFLOW.reel){
   const [s,v]=await Promise.all([this.get(ROOT+"/contents/social_pipeline/recurring_source_admission.json?ref="+head,true),this.get(ROOT+"/contents/social_pipeline/recurring_voice_admission.json?ref="+head,true)]);
   let sa,va;try{sa=JSON.parse(s);va=JSON.parse(v)}catch{throw new Held("receiver-held")}
   need(obj(sa?.admission)&&obj(va?.admission),"receiver-held");
  }
 }
 async smokeReceiver(blob,head){
  const [w,b]=await Promise.all([this.get(ROOT+"/actions/workflows/"+SMOKE_WORKFLOW),this.get(ROOT+"/contents/.github/workflows/"+SMOKE_WORKFLOW+"?ref="+head)]);
  need(positive(w?.id)&&w.path===".github/workflows/"+SMOKE_WORKFLOW&&w.state==="active"&&b?.sha===blob,"smoke-receiver-drift");return {workflow:SMOKE_WORKFLOW,workflow_id:w.id,workflow_blob:blob};
 }
 async dispatch(route,intent){
  const d=await this.call("POST",ROOT+"/actions/workflows/"+route.workflow_id+"/dispatches",{ref:"main",inputs:{intent:JSON.stringify(intent)}});
  if(d?.rejected)return d;
  need(positive(d?.workflow_run_id)&&d.run_url===API+ROOT+"/actions/runs/"+d.workflow_run_id,"dispatch-uncertain");
  return {runId:d.workflow_run_id};
 }
 async run(runId){
  const data=await this.get(ROOT+"/actions/runs/"+runId);
  need(data?.id===runId&&data.event==="workflow_dispatch"&&data.head_branch==="main"&&data.repository?.id===REPO_ID&&data.actor?.id===OWNER_ID&&data.run_attempt===1,"dispatch-run-unconfirmed");
  return data;
 }
 async recoverRun(flight){
  // The receiving run-name must expose the request ID. Absence is not a negative proof.
  const r=await this.get(ROOT+"/actions/workflows/"+flight.route.workflow_id+"/runs?event=workflow_dispatch&branch=main&per_page=30");
  need(Array.isArray(r?.workflow_runs),"dispatch-run-history-unavailable");
  const rows=r.workflow_runs.filter(x=>x.display_title==="Prospective "+flight.intent.request_id);
  if(rows.length!==1)return null;
  return this.run(rows[0].id);
 }
 async noEffect(slot){
  // Receiver's shared write-ahead journal branch must exist before any provider or publish call.
  // Re-read absence before retrying only a completed failed known run; an uncertain dispatch never retries.
  const key="social-slots-v1/"+slot.account+"/"+slot.day+"/"+String(slot.hour).padStart(2,"0")+"00";
  return await this.get(ROOT+"/git/ref/heads/"+key)===null&&await this.ledger(slot)==="missing";
 }
}
export {Github};
const stateKey="prospective-v1";
const clean=(start)=>({schema:1,start,cursor:start,flight:null,retry:null});
const exact=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
async function cas(store,old,next){
 const won=await store.transaction(async tx=>{const current=await tx.get(stateKey);if(!exact(current,old))return false;await tx.put(stateKey,next);return true});
 if(won&&typeof store.sync==="function")await store.sync();return won;
}
function validateState(s,a){
 need(obj(s)&&s.schema===1&&s.start===a.start&&Number.isSafeInteger(s.cursor)&&s.cursor>=s.start&&
   (s.flight===null||obj(s.flight))&&(s.retry===null||obj(s.retry)),"clock-state-drift");
}
function slotAfter(s,slot){return {...s,cursor:slot.nominal+1,flight:null,retry:null}}
export async function tick({account,store,github,clock=Date.now,uuid=makeId}){
 try{
  await github.verify();const head=await github.ref("main"),config=admission(await github.config(head),head,account);
  if(config===null)return result(account,"release-held");const now=clock();
  need(Number.isSafeInteger(now),"clock-invalid");
  let prior=await store.get(stateKey);
  if(prior===undefined){if(!await cas(store,undefined,clean(config.start)))return result(account,"concurrent");prior=clean(config.start)}
  validateState(prior,config);
  const slot=nextSlot(account,prior.cursor,now);
  if(!slot)return result(account,"nothing-due");
  const ledger=await github.ledger(slot);
  if(ledger==="already-published"){
   if(!await cas(store,prior,slotAfter(prior,slot)))return result(account,"concurrent");
   return result(account,"published-verified",{slot:slot.key});
  }
  if(prior.flight){
   const f=prior.flight;
   need(f.slot===slot.key&&sha(f.intent?.request_id,32)&&positive(f.attempt),"flight-drift");
   if(f.rejected)return result(account,f.rejected,{slot:slot.key});
   if(f.rejected)return result(account,f.rejected,{slot:slot.key});
   let run=null;
   if(f.runId)run=await github.run(f.runId);
   else run=await github.recoverRun(f);
   if(run===null)return result(account,"dispatch-outcome-unknown",{slot:slot.key});
   need(run.head_sha===f.intent.head&&run.workflow_id===f.route.workflow_id&&run.display_title==="Prospective "+f.intent.request_id,"dispatch-run-drift");
   if(!f.runId){const adopted={...prior,flight:{...f,runId:run.id}};if(!await cas(store,prior,adopted))return result(account,"concurrent");prior=adopted}
   if(run.status!=="completed")return result(account,"runner-active",{slot:slot.key,runId:run.id});
   // A completed action alone is not a publication receipt. Retry only a
   // proven failed run with no provider journal and missing authoritative slot.
   if(run.conclusion==="success")return result(account,"completed-without-publication-proof",{slot:slot.key,runId:run.id});
   if(!["failure","cancelled","timed_out"].includes(run.conclusion)||!await github.noEffect(slot))return result(account,"completed-needs-reconciliation",{slot:slot.key,runId:run.id});
   if(f.attempt>=MAX_ATTEMPTS)return result(account,"retry-limit-held",{slot:slot.key,runId:run.id});
   const retry={slot:slot.key,attempt:f.attempt+1,notBefore:now+Math.min(60,5*2**(f.attempt-1))*MINUTE};
   if(!await cas(store,prior,{...prior,flight:null,retry}))return result(account,"concurrent");
   return result(account,"safe-retry-scheduled",{slot:slot.key});
  }
  if(ledger!=="missing")return result(account,ledger,{slot:slot.key});
  const route=config.routes[slot.kind];if(!route)return result(account,"receiver-held",{slot:slot.key});
  const attempt=prior.retry?.attempt??1;
  if(prior.retry){need(prior.retry.slot===slot.key&&positive(attempt)&&attempt<=MAX_ATTEMPTS&&Number.isSafeInteger(prior.retry.notBefore),"retry-drift");if(prior.retry.notBefore>now)return result(account,"retry-backoff",{slot:slot.key})}
  await github.receiver(route,config.head);
  need(await github.ref("main")===config.head&&await github.ledger(slot)==="missing","pre-dispatch-drift");
  const requestId=uuid();need(sha(requestId,32),"request-id-invalid");
  const intent=toIntent(slot,config,route,requestId),flight={slot:slot.key,attempt,intent,route,runId:null,at:now};
  const reserved={...prior,flight,retry:null};
  if(!await cas(store,prior,reserved))return result(account,"concurrent");
  // Reservation durable before POST. One uncertain send is a hold, never blind retry.
  let receipt;
  try{receipt=await github.dispatch(route,intent)}catch(e){return result(account,status(e),{slot:slot.key})}
  if(receipt.rejected==="rate-limited"){
   if(attempt>=MAX_ATTEMPTS){await cas(store,reserved,{...reserved,flight:{...flight,rejected:"retry-limit-held"}});return result(account,"retry-limit-held",{slot:slot.key});}
   const retry={slot:slot.key,attempt:attempt+1,notBefore:now+Math.max(MINUTE,Math.min(86400,receipt.retryAfter||0)*1000,5*MINUTE)};
   if(!await cas(store,reserved,{...reserved,flight:null,retry}))return result(account,"concurrent");
   return result(account,"rate-limit-retry",{slot:slot.key});
  }
  if(receipt.rejected){await cas(store,reserved,{...reserved,flight:{...flight,rejected:receipt.rejected}});return result(account,receipt.rejected,{slot:slot.key});}
  need(positive(receipt.runId),"dispatch-uncertain");
  if(!await cas(store,reserved,{...reserved,flight:{...flight,runId:receipt.runId}}))return result(account,"dispatch-outcome-unknown",{slot:slot.key});
  return result(account,"dispatch-accepted-not-published",{slot:slot.key,runId:receipt.runId});
 }catch(e){return result(account,status(e))}
}
const SMOKE="https://prospective.internal/smoke",SMOKE_WORKFLOW="prospective-dispatch-smoke.yml",SMOKE_KEY="prospective-smoke-once-v1";
export function smokeAdmission(raw){
 if(raw===undefined||raw==="")return null;
 need(typeof raw==="string"&&raw.length<1024,"smoke-admission-invalid");
 let a;try{a=JSON.parse(raw)}catch{throw new Held("smoke-admission-invalid")}
 need(obj(a)&&Object.keys(a).sort().join(",")==="id,not_before,workflow_blob"&&sha(a.id,32)&&utc(a.not_before)&&sha(a.workflow_blob,40),"smoke-admission-invalid");
 return a;
}
async function smokeCas(store,old,next){
 const won=await store.transaction(async tx=>{const current=await tx.get(SMOKE_KEY);if(!exact(current,old))return false;await tx.put(SMOKE_KEY,next);return true});
 if(won&&typeof store.sync==="function")await store.sync();return won;
}
// Exactly one harmless dispatch per explicit smoke ID. This does not consult
// or arm the production routes. No content, Gemini or Instagram operations.
export async function smokeTick({store,github,config,clock=Date.now}){
 try{
  const a=smokeAdmission(config);if(a===null)return {status:"smoke-held"};
  const now=clock();if(now<Date.parse(a.not_before))return {status:"smoke-not-due"};
  const old=await store.get(SMOKE_KEY);
  // Once confirmed or explicitly rejected, the same smoke ID never accesses the API again.
  if(old?.done===true||old?.rejected){need(old.intent?.request_id===a.id&&old.route?.workflow_blob===a.workflow_blob,"smoke-claim-drift");return {status:old.done?"smoke-verified":old.rejected,...(old.runId?{runId:old.runId}:{})};}
  await github.verify();
  const head=await github.ref("main"),route=await github.smokeReceiver(a.workflow_blob,head);
  if(old!==undefined){
   need(old.intent?.request_id===a.id&&old.route?.workflow_id===route.workflow_id&&old.route?.workflow_blob===a.workflow_blob,"smoke-claim-drift");
   if(old.rejected)return {status:old.rejected};
   if(old.done)return {status:"smoke-verified",runId:old.runId};
   const run=old.runId?await github.run(old.runId):await github.recoverRun(old);
   if(run===null)return {status:"smoke-dispatch-unknown"};
   need(run.head_sha===old.intent.head&&run.workflow_id===old.route.workflow_id&&run.display_title==="Prospective "+a.id,"smoke-run-drift");
   if(run.status!=="completed")return {status:"smoke-run-active",runId:run.id};
   if(run.conclusion!=="success")return {status:"smoke-run-failed-held",runId:run.id};
   if(!await smokeCas(store,old,{...old,done:true,runId:run.id}))return {status:"smoke-concurrent"};
   return {status:"smoke-verified",runId:run.id,githubWrites:"workflow_dispatch-only",publication:false};
  }
  need(await github.ref("main")===head,"smoke-main-drift");
  const intent={scope:"prospective-dispatch-smoke",request_id:a.id,repo_id:REPO_ID,owner_id:OWNER_ID,head};
  const claim={intent,route,runId:null,done:false};
  if(!await smokeCas(store,undefined,claim))return {status:"smoke-concurrent"};
  let receipt;try{receipt=await github.dispatch(route,intent)}catch{return {status:"smoke-dispatch-unknown"}}
  if(receipt.rejected){await smokeCas(store,claim,{...claim,rejected:receipt.rejected});return {status:receipt.rejected}}
  need(positive(receipt.runId),"smoke-dispatch-unknown");
  if(!await smokeCas(store,claim,{...claim,runId:receipt.runId}))return {status:"smoke-dispatch-unknown"};
  return {status:"smoke-dispatch-accepted",runId:receipt.runId,publication:false};
 }catch(e){return {status:status(e)}}
}
export class ProspectiveCoordinator{
 constructor(ctx,env){this.store=ctx.storage;this.env=env;this.running=false}
 async fetch(req){
  if(req.method==="POST"&&req.url===SMOKE){
   if(this.running)return Response.json({status:"smoke-concurrent"});
   this.running=true;let r;try{r=await smokeTick({store:this.store,github:new Github(this.env.GH_PROSPECTIVE_DISPATCH_TOKEN),config:this.env.PROSPECTIVE_SMOKE_ONCE})}catch(e){r={status:status(e)}}finally{this.running=false}
   console.log(JSON.stringify(r));return Response.json(r);
  }
  if(req.method!=="POST"||req.url!==INTERNAL)return new Response("Not found",{status:404});
  let account;try{const raw=await req.text();need(raw.length<256,"bad-request");const v=JSON.parse(raw);need(Object.keys(v).length===1&&ACCOUNTS.includes(v.account),"bad-request");account=v.account}catch{return new Response("Bad request",{status:400})}
  if(this.env.PROSPECTIVE_DISPATCH_ARMED!=="true")return Response.json(result(account,"release-held"));
  if(this.running)return Response.json(result(account,"concurrent"));
  this.running=true;let r;
  try{r=await tick({account,store:this.store,github:new Github(this.env.GH_PROSPECTIVE_DISPATCH_TOKEN)})}catch(e){r=result(account,status(e))}
  finally{this.running=false}
  console.log(JSON.stringify(r));return Response.json(r)
 }
}
export default {
 async fetch(){return new Response("Not found",{status:404})},
 async scheduled(controller,env){
  if(controller.cron!==CRON||!Number.isSafeInteger(controller.scheduledTime)||controller.scheduledTime>Date.now()+2000)return [];
  const tasks=ACCOUNTS.map(async account=>{try{
   const id=env.PROSPECTIVE_COORDINATOR.idFromName("prospective-v1:"+account);
   return await (await env.PROSPECTIVE_COORDINATOR.get(id).fetch(INTERNAL,{method:"POST",body:JSON.stringify({account})})).json();
  }catch{return result(account,"coordinator-unavailable")}});
  try{const a=smokeAdmission(env.PROSPECTIVE_SMOKE_ONCE);if(a!==null){tasks.push((async()=>{const id=env.PROSPECTIVE_COORDINATOR.idFromName("smoke-v1:"+a.id);return await (await env.PROSPECTIVE_COORDINATOR.get(id).fetch(SMOKE,{method:"POST"})).json()})().catch(()=>({status:"smoke-coordinator-unavailable"})))}}catch(e){tasks.push(Promise.resolve({status:status(e)}))}
  return Promise.all(tasks);
 }
};
