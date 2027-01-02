import {readFileSync} from "node:fs";
import {pathToFileURL} from "node:url";

export const ACCOUNT="ecc9af7f38d772200122739c634457e0", WORKER="sarkaripe-recovery-watchdog";
export const VERSION="99100870-7de0-44a6-b240-e68177a5bdff", DEPLOYMENT="125624ba-ef66-44a7-adb5-7be1d027d353";
const REPO="lazyinvestor1209/aiims-norcet-staff-nurse-resources", OWNER="lazyinvestor1209", OWNER_ID=360935507, REPO_ID=1471139370;
const ISSUE=1148, ISSUE_ID=7441028952, COMMAND="observe-watchdog-normal-cron-once";
const WORKFLOW=".github/workflows/observe-watchdog-normal-cron.yml", PROOF_RUN=53236392011, PROOF_HEAD="0f6776fea3a5c00c8be7bc7a9ef91c277e5b53f7";
const GH="https://api.github.com/repos/"+REPO, CF="https://api.cloudflare.com/client/v4/accounts/"+ACCOUNT+"/workers";
const W="/workers/"+WORKER, S="/scripts/"+WORKER, TAIL=S+"/tails", CRON="*/5 * * * *";
const ACCOUNTS=new Set(["nursing","exams"]), stages=new Set(["transport","http","response","decode","parse"]);
const targets=new Set(["authenticated-user","repository-metadata","main-ref","publisher-state-ref","publisher-ledger","workflow-source","publisher-gate-source","publisher-contract-source","repository-variables","workflow-metadata","workflow-runs","workflow-jobs","issue-metadata","issue-comments","issue-comment","other-read"]);
const hints=new Set(["primary-exhausted","retry-after-present","not-reported"]);
const statuses=new Set(["audit-read-ok","audit-pin-drift","audit-read-failed","coordinator-unavailable","account-scan-active","internal-error","account-invalid","audit-actions-read-invalid","audit-comments-read-invalid","audit-http-write-disabled","audit-registry-invalid","github-empty-response","github-permission-or-rate-limit","github-rate-limited","github-read-invalid-request","github-read-not-found","github-read-server-error","github-read-unavailable","github-request-budget","github-token-invalid-or-expired","github-read-transport","github-read-invalid-utf8","github-read-invalid-json","github-read-response-failed","invalid-path","ledger-invalid","locked-issue-unavailable","owner-or-repository-mismatch","publisher-paused-or-unconfigured","reference-invalid","response-too-large","reviewed-contract-drift","reviewed-interface-drift","state-changed","token-not-configured","variables-unavailable","workflow-id-invalid","workflow-inactive-or-mismatched"]);
const obj=v=>v&&typeof v==="object"&&!Array.isArray(v)?v:{};
class Held extends Error{constructor(code){super(code);this.code=code;}}
const require=(ok,code)=>{if(!ok)throw new Held(code)};
const owner=v=>obj(v).id===OWNER_ID&&obj(v).login===OWNER;
const issueOk=v=>obj(v).number===ISSUE&&v.id===ISSUE_ID&&v.locked===true&&v.state==="open"&&!Object.hasOwn(v,"pull_request")&&owner(v.user);
const commentOk=v=>Number.isSafeInteger(obj(v).id)&&v.id>0&&owner(v.user)&&v.author_association==="OWNER"&&v.body===COMMAND&&v.created_at===v.updated_at;
export function gate(env,event,now){
  const expected={GITHUB_EVENT_NAME:"issue_comment",GITHUB_REPOSITORY:REPO,GITHUB_REPOSITORY_ID:String(REPO_ID),GITHUB_REF:"refs/heads/main",GITHUB_ACTOR:OWNER,GITHUB_ACTOR_ID:String(OWNER_ID),GITHUB_TRIGGERING_ACTOR:OWNER,GITHUB_RUN_ATTEMPT:"1",GITHUB_WORKFLOW_REF:REPO+"/"+WORKFLOW+"@refs/heads/main"};
  require(Object.entries(expected).every(([k,v])=>env[k]===v)&&/^[a-f0-9]{40}$/.test(env.GITHUB_SHA??""),"unauthorized-context");
  const r=obj(event.repository),i=obj(event.issue),c=obj(event.comment);
  require(event.action==="created"&&r.id===REPO_ID&&r.full_name===REPO&&r.default_branch==="main"&&owner(r.owner)&&owner(event.sender)&&issueOk(i)&&commentOk(c),"unauthorized-owner-event");
  require(typeof c.created_at==="string"&&/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$/.test(c.created_at),"bad-comment-time");
  const t=Date.parse(c.created_at);
  require(Number.isFinite(t)&&now-t>=0&&now-t<=30*60000,"stale-comment");
  return {id:c.id,stamp:c.created_at,head:env.GITHUB_SHA};
}
const tokenOk=v=>typeof v==="string"&&/^[A-Za-z0-9._~+/-]+=*$/.test(v);
function sanitizedError(e){return e instanceof Held?e.code:"unexpected-held"}
async function limitedJson(response){
  require(response.body,"empty-response");const reader=response.body.getReader(),decoder=new TextDecoder("utf-8",{fatal:true});let text="",size=0;
  try{
    for(;;){const {value,done}=await reader.read();if(done)break;size+=value.byteLength;require(size<=2_000_000,"response-too-large");text+=decoder.decode(value,{stream:true});}
    text+=decoder.decode();return JSON.parse(text);
  }catch(e){throw new Held(e instanceof Held?e.code:"response-invalid");}
  finally{try{await reader.cancel()}catch{}}
}
async function apiRequest(base,path,token,method="GET",body,fetchImpl=fetch){
  require(tokenOk(token),"invalid-bearer");
  let response;
  try{
    response=await fetchImpl(base+path,{method,redirect:"error",signal:AbortSignal.timeout(15000),headers:{Authorization:"Bearer "+token,Accept:"application/json","Content-Type":"application/json","User-Agent":"justmockai-bounded-watchdog-observation",...(base===GH?{"X-GitHub-Api-Version":"2022-11-28"}:{})},...(body===undefined?{}:{body:JSON.stringify(body)})});
    require(response.status===200&&response.url===base+path,"api-http-"+(Number.isInteger(response.status)?response.status:"unknown"));
    const v=await limitedJson(response);require(v&&typeof v==="object","api-invalid-object");return v;
  }catch(e){throw new Held(e instanceof Held?e.code:"api-transport-unconfirmed");}
}
export async function verifyGitHub(token,event,fetchImpl=fetch){
  const paths=["/git/ref/heads/main","/issues/"+ISSUE,"/issues/comments/"+event.id,"/actions/runs/"+PROOF_RUN];
  const [ref,i,c,proof]=await Promise.all(paths.map(path=>apiRequest(GH,path,token,"GET",undefined,fetchImpl)));
  require(ref.ref==="refs/heads/main"&&obj(ref.object).sha===event.head&&obj(ref.object).type==="commit","main-drift");
  require(issueOk(i)&&commentOk(c)&&c.id===event.id&&c.created_at===event.stamp&&c.issue_url===GH+"/issues/"+ISSUE,"owner-event-drift");
  require(proof.id===PROOF_RUN&&proof.head_sha===PROOF_HEAD&&proof.run_attempt===1&&proof.event==="issue_comment"&&proof.status==="completed"&&proof.conclusion==="success"&&proof.path===".github/workflows/reconcile-watchdog-99100870.yml"&&obj(proof.actor).id===OWNER_ID,"proof-run-drift");
}
function cfResult(value){require(obj(value).success===true&&Object.hasOwn(value,"result"),"cf-response-unconfirmed");return value.result}
export async function verifyCf(token,fetchImpl=fetch){
 const paths=[S+"/deployments",S+"/schedules",W,W+"/versions/"+VERSION];
 const [active,schedule,worker,version]=await Promise.all(paths.map(async path=>cfResult(await apiRequest(CF,path,token,"GET",undefined,fetchImpl))));
 const r=Array.isArray(obj(active).deployments)?obj(active.deployments[0]):{},vs=r.versions;
 require(r.id===DEPLOYMENT&&Array.isArray(vs)&&vs.length===1&&obj(vs[0]).version_id===VERSION&&vs[0].percentage===100,"active-version-drift");
 require(Array.isArray(obj(schedule).schedules)&&schedule.schedules.length===1&&obj(schedule.schedules[0]).cron===CRON,"cron-drift");
 require(worker.name===WORKER&&obj(worker.subdomain).enabled===false&&obj(worker.subdomain).previews_enabled===false&&(obj(worker.references).domains===undefined||Array.isArray(worker.references.domains)&&worker.references.domains.length===0),"worker-route-drift");
 const env=obj(version.env),keys=Object.keys(env).sort(),secret=obj(env.GH_RECOVERY_TOKEN),coordinator=obj(env.RECOVERY_COORDINATOR);
 require(version.id===VERSION&&version.migration_tag==="v1"&&keys.join(",")==="GH_RECOVERY_TOKEN,RECOVERY_COORDINATOR"&&secret.type==="secret_text"&&!Object.hasOwn(secret,"text")&&!Object.hasOwn(secret,"value")&&coordinator.type==="durable_object_namespace"&&coordinator.class_name==="RecoveryCoordinator","version-binding-drift");
}
export function tailUrl(id,url){
  require(typeof id==="string"&&/^[a-f0-9]{32}$/.test(id),"tail-id-unconfirmed");
  require(typeof url==="string"&&url==="wss://tail.developers.workers.dev/"+id,"tail-url-not-reviewed");
  return url;
}
export class TailSession{
 constructor(token,fetchImpl=fetch){require(tokenOk(token),"invalid-cf-bearer");this.token=token;this.fetch=fetchImpl;this.attempted=false;this.id=null;this.cleaned=false}
 async start(){
   require(!this.attempted,"tail-no-retry");this.attempted=true;
   const value=cfResult(await apiRequest(CF,TAIL,this.token,"POST",{filters:[{scriptVersion:VERSION}]},this.fetch));
   // Keep a strictly validated ID before URL validation, so cleanup remains possible.
   require(typeof obj(value).id==="string"&&/^[a-f0-9]{32}$/.test(value.id),"tail-id-unconfirmed");
   this.id=value.id;
   const url=tailUrl(this.id,value.url);
   require(typeof value.expires_at==="string"&&Number.isFinite(Date.parse(value.expires_at))&&Date.parse(value.expires_at)>Date.now(),"tail-expiry-unconfirmed");
   return {url,expires:Date.parse(value.expires_at)};
 }
 async cleanup(){
   if(this.cleaned||!this.id)return false;
   this.cleaned=true;
   const reply=await apiRequest(CF,TAIL+"/"+this.id,this.token,"DELETE",undefined,this.fetch);
   require(obj(reply).success===true,"tail-cleanup-unconfirmed");
   return true;
 }
}
const plausibleTime=(t,start,end)=>Number.isFinite(t)&&t>=start-2000&&t<=end+2000;
export function safeRow(log,time){
 let r;try{if(typeof log==="string"&&log.length<=16384)r=JSON.parse(log);else if(log&&typeof log==="object"&&!Array.isArray(log))r=log;else return null}catch{return null}
 if(!ACCOUNTS.has(obj(r).account)||r.mode!=="audit-only"||r.githubWrites!==false||r.durableWrites!==false)return null;
 const status=statuses.has(r.status)?r.status:"unrecognized-status";
 const out={account:r.account,mode:"audit-only",githubWrites:false,durableWrites:false,status,time};
 if(Number.isSafeInteger(r.githubReadsTotal)&&r.githubReadsTotal>=0&&r.githubReadsTotal<=100)out.githubReadsTotal=r.githubReadsTotal;
 const a=obj(r.audit);
 if(Number.isSafeInteger(a.checkedRoutes)&&a.checkedRoutes>=1&&a.checkedRoutes<=2)out.checkedRoutes=a.checkedRoutes;
 if(status==="audit-pin-drift"&&["reviewed-interface-drift","reviewed-contract-drift"].includes(a.reason))out.reason=a.reason;
 const d=obj(r.diagnostic);
 if(targets.has(d.target)&&stages.has(d.stage)&&hints.has(d.rateLimitHint)&&(d.httpStatus===null||Number.isSafeInteger(d.httpStatus)&&d.httpStatus>=100&&d.httpStatus<=599))out.diagnostic={target:d.target,stage:d.stage,httpStatus:d.httpStatus,rateLimitHint:d.rateLimitHint};
 return out;
}
export function projectEvent(message,start,end){
 const result={cron:[],rows:[]};
 if(message instanceof ArrayBuffer&&message.byteLength>512000)return result;
 const text=typeof message==="string"?message:message instanceof ArrayBuffer?new TextDecoder("utf-8",{fatal:true}).decode(message):"";
 if(!text||text.length>512000)return result;
 let event;try{event=JSON.parse(text)}catch{return result}
 for(const item of (Array.isArray(event)?event:[event])){
  const it=obj(item);
  if(it.scriptName!==undefined&&it.scriptName!==WORKER)continue;
  if(Object.hasOwn(it,"scriptVersion")){const v=typeof it.scriptVersion==="string"?it.scriptVersion:obj(it.scriptVersion).id;if(v!==VERSION)continue;}
  if(Object.hasOwn(it,"scriptVersionId")&&it.scriptVersionId!==VERSION)continue;
  if(Object.hasOwn(it,"versionId")&&it.versionId!==VERSION)continue;
  const e=obj(it.event),isCron=e.cron===CRON&&plausibleTime(e.scheduledTime,start,end),isInternal=obj(e.request).method==="POST"&&obj(e.request).url==="https://recovery.internal/scan";
  if(isCron)result.cron.push({time:e.scheduledTime,outcome:it.outcome==="ok"?"ok":"not-ok-or-unconfirmed"});
  if(!isCron&&!isInternal)continue;
  for(const log of Array.isArray(it.logs)?it.logs.slice(0,64):[]){
   if(!plausibleTime(obj(log).timestamp,start,end))continue;
   for(const m of Array.isArray(log.message)?log.message.slice(0,4):[]){
    const r=safeRow(m,log.timestamp);
    if(r)result.rows.push(r);
   }
  }
 }
 return result;
}
export function paired(crons,rows){
 for(const c of crons){
  const per={};
  for(const r of rows)if(r.time>=c.time-2000&&r.time<=c.time+90000)per[r.account]??=r;
  if(per.nursing&&per.exams)return {naturalCronTime:new Date(c.time).toISOString(),cronOutcome:c.outcome,accounts:[per.nursing,per.exams].map(({time,...r})=>({...r,observedAt:new Date(time).toISOString()})),bothAccountResults:true};
 }
 return null;
}
async function observeSocket(url,expires,started,stopSignal,WebSocketImpl=WebSocket){
 const end=Math.min(started+360000,expires-1500),rows=[],crons=[];
 require(end>Date.now(),"tail-window-expired");
 let ws;try{ws=new WebSocketImpl(url,"trace-v1");ws.binaryType="arraybuffer"}catch{throw new Held("websocket-open-unconfirmed")}
 let timer,abortHandler;
 try{
  return await new Promise((resolve)=>{
   let finished=false;
   const finish=reason=>{
     if(finished)return;finished=true;clearTimeout(timer);
     const pair=paired(crons,rows);
     resolve(pair?{...pair,observation:"paired-audit-rows"}:{observation:reason,naturalCronObserved:crons.length>0,accounts:[...new Map(rows.map(({time,...r})=>[r.account,{...r,observedAt:new Date(time).toISOString()}])).values()],bothAccountResults:false});
   };
   abortHandler=()=>finish("observation-interrupted");stopSignal.addEventListener("abort",abortHandler,{once:true});
   if(stopSignal.aborted)return finish("observation-interrupted");
   timer=setTimeout(()=>finish("bounded-window-expired"),Math.max(0,end-Date.now()));
   ws.addEventListener("open",()=>{try{ws.send(JSON.stringify({debug:false}))}catch{finish("websocket-subscribe-failed")}},{once:true});
   ws.addEventListener("error",()=>finish("websocket-error"),{once:true});
   ws.addEventListener("close",()=>finish("websocket-closed"),{once:true});
   ws.addEventListener("message",event=>{
    if(finished)return;
    try{
     const x=projectEvent(event.data,started,end);crons.push(...x.cron.slice(0,4));rows.push(...x.rows.slice(0,8));
     if(crons.length>8||rows.length>64)return finish("bounded-event-limit");
     if(paired(crons,rows))finish("paired-audit-rows");
    }catch{finish("websocket-decode-unconfirmed")}
   });
  })
 }finally{clearTimeout(timer);if(abortHandler)stopSignal.removeEventListener("abort",abortHandler);try{ws.close(1000)}catch{}}
}
async function main(){
 let session=null,outcome=null,cleanup=false,reason=null,event=null,gh=null,cf=null,configAfter=false;
 const controller=new AbortController(),stop=()=>controller.abort();
 process.once("SIGINT",stop);process.once("SIGTERM",stop);
 try{
  const env=process.env;event=gate(env,JSON.parse(readFileSync(env.GITHUB_EVENT_PATH,"utf8")),Date.now());
  gh=env.WATCHDOG_GH_READ_TOKEN;cf=env.CF_WATCHDOG_DEPLOY_TOKEN;delete env.WATCHDOG_GH_READ_TOKEN;delete env.CF_WATCHDOG_DEPLOY_TOKEN;
  require(typeof WebSocket==="function"&&tokenOk(gh)&&tokenOk(cf),"runtime-or-token-unavailable");
  await verifyGitHub(gh,event);await verifyCf(cf);
  require(!controller.signal.aborted,"observation-interrupted");
  const started=Date.now();session=new TailSession(cf);
  const ep=await session.start();
  outcome=await observeSocket(ep.url,ep.expires,started,controller.signal);
 }catch(e){reason=sanitizedError(e)}
 finally{
  if(session?.id)try{cleanup=await session.cleanup()}catch(e){reason=sanitizedError(e)}
  if(cleanup&&!controller.signal.aborted)try{await verifyGitHub(gh,event);await verifyCf(cf);configAfter=true}catch(e){reason=sanitizedError(e)}
  process.removeListener("SIGINT",stop);process.removeListener("SIGTERM",stop);
 }
 const result={workerVersion:VERSION,readOnlyDiagnostic:true,tailCleanupConfirmed:cleanup,postObservationConfigVerified:configAfter,observation:outcome??{bothAccountResults:false},...(reason?{held:reason}:{})};
 // No raw trace events, URLs, tokens, session IDs, arbitrary exceptions or headers.
 console.log(JSON.stringify(result));
 return !reason&&cleanup&&configAfter&&outcome?.bothAccountResults===true?0:1;
}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href)main().then(code=>{process.exitCode=code},()=>{console.log('{"held":"unexpected-held","tailCleanupConfirmed":false}');process.exitCode=1});
