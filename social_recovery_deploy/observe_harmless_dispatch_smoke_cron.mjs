import {readFileSync} from "node:fs";
import {pathToFileURL} from "node:url";
import {createHash} from "node:crypto";

export const ACCOUNT="ecc9af7f38d772200122739c634457e0", WORKER="sarkaripe-recovery-watchdog";
export const VERSION="f71da6bf-b2c4-4e0b-9832-9d15a5a517ae", DEPLOYMENT="4c913b7d-1336-4d37-9ce2-f9c036fcbd27";
const REPO="lazyinvestor1209/test-ai-platform", OWNER="lazyinvestor1209", OWNER_ID=360935507, REPO_ID=1471139370;
const ISSUE=1148, ISSUE_ID=7441028952, COMMAND="observe-harmless-dispatch-smoke-d0bc93d9-cron-once";
const WORKFLOW=".github/workflows/observe-harmless-dispatch-smoke-cron.yml", PROOF_RUN=53326192793, PROOF_HEAD="08b8d08d1330e7b919c886105b4a0d539954fa89";
const CORRECTED_BLOB="8119f763da812a88557b4e43d0914d9e379292e5";
export const MODULE_PINS=Object.freeze({"audit.mjs":"c5a6788bd401e17e1b0a5a8112893f55c5a6b376","contract.mjs":"b59cb1663b1c664adf3c2bbe353a9f1f72320c96","github.mjs":CORRECTED_BLOB,"ledger.mjs":"a14739662969c096f9c41e66fffc671b98d14592","registry.mjs":"de7f8d922434e5bd3910c362e8adf333e8cf2e4a","worker.mjs":"1f3c0cddf6cc978b66a08b75101de5710ceeed1d","prospective-worker.mjs":"f3c581564a8fcac27b67b03a476c8231910083f1"});
export const CLAIM_PINS=Object.freeze([
 ["refs/heads/watchdog-diagnostic-claims/2d35d1fe0d164ee6d0bf615fefc46342c7b43c0c","6487cc38a7610a27c859786105168a8bd41e4157","915dcedb75f3ad94960b22bb45adeea8bdb46b18","51c05c9e17b81160acf01089b7281d0f9cb844a3"],
 ["refs/heads/watchdog-candidate-admission-claims/99100870-7de0-44a6-b240-e68177a5bdff","cfb7dddbc24c27cf707bcb3b4f2b95e618ef5a51","85f9c7cb9676ec2e33eebb3458a3abf83e5e6838","44c7a7ebb579f11eef7a51e170cd75e1530219c1"],
 ["refs/heads/watchdog-redirect-stage-claims/"+CORRECTED_BLOB,"a34f2325b4071554597c03d0cc0633b31ba1803c","24bc4ceb3033c29d7ea43198070c682f0c96dd50","2cae7e0248ad540c9225b0e19732d9b8bcdf1801"],
 ["refs/heads/watchdog-redirect-admission-claims/"+CORRECTED_BLOB,"35e8f5b39a9d410b317e8ad59843cbfa4b841491","c59c7392d601fd69ae55908a21ca301c7ed65afa","1f5e942c7d0d7f885d8892480c34b5a4b306aeed"],
 ["refs/heads/watchdog-rename-stage-claims/de7f8d922434e5bd3910c362e8adf333e8cf2e4a","1b3aa2fb367e40c557787e3fa59b82bd3fe5efe1","b0cc33bfc04778873f041982aa89da3d8a05fb9f","9b38a3a20f2451389c4d68d74d8efe64001f49be"],
 ["refs/heads/watchdog-rename-admission-claims/de7f8d922434e5bd3910c362e8adf333e8cf2e4a","cbada67c7420efa9c851ba8629c47473ccaf2d6b","72db0f7ab484e1b90ac05169437db783316a47d3","c4f9d7f1c24dc222818970d70ed508dccaf622fb"],
 ["refs/heads/watchdog-smoke-stage-claims/1f3c0cddf6cc978b66a08b75101de5710ceeed1d","106ff4ad90e28bb5caba58ac5a4ef814a67cb86d","86b7e36363b41954b632f455bef94c5aa52deb63","6d144af7ac324f75553ec87654b3948f0afe9e14"],
 ["refs/heads/watchdog-smoke-admission-claims/1f3c0cddf6cc978b66a08b75101de5710ceeed1d","b3ca05e77da0c532dbe97218f0e695988345645c","f41fe1fbe285b6ddc91b7dcd86d092b0fac6614b","ae1d7e994580ba703c7827e447b4f13ce1cfc28d"]
]);
function blobSha(b){return createHash("sha1").update("blob "+b.length+"\0").update(b).digest("hex")}
function decodedBlob(encoded){
  require(typeof encoded==="string"&&encoded.length<=500000,"blob-encoding-unconfirmed");
  const clean=encoded.replace(/\s/g,"");
  require(/^[A-Za-z0-9+/]*={0,2}$/.test(clean)&&clean.length%4===0,"blob-encoding-unconfirmed");
  const bytes=Buffer.from(clean,"base64");require(bytes.toString("base64")===clean,"blob-encoding-unconfirmed");return bytes;
}
export function verifyModulePins(version,pins=MODULE_PINS){
 const rows=version.modules;require(version.main_module==="worker.mjs"&&Array.isArray(rows)&&rows.length===Object.keys(pins).length,"module-count-drift");
 const seen=new Set();
 for(const raw of rows){const m=obj(raw);require(Object.hasOwn(pins,m.name)&&!seen.has(m.name)&&m.content_type==="application/javascript+module","module-identity-drift");seen.add(m.name);require(blobSha(decodedBlob(m.content_base64))===pins[m.name],"module-byte-pin-drift");}
}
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
  const expected={GITHUB_EVENT_NAME:"issue_comment",GITHUB_REPOSITORY:REPO,GITHUB_REPOSITORY_ID:String(REPO_ID),GITHUB_REPOSITORY_OWNER_ID:String(OWNER_ID),GITHUB_REF:"refs/heads/main",GITHUB_ACTOR:OWNER,GITHUB_ACTOR_ID:String(OWNER_ID),GITHUB_TRIGGERING_ACTOR:OWNER,GITHUB_RUN_ATTEMPT:"1",GITHUB_WORKFLOW_REF:REPO+"/"+WORKFLOW+"@refs/heads/main"};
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
  const paths=["/git/ref/heads/main","/issues/"+ISSUE,"/issues/comments/"+event.id,"/actions/runs/"+PROOF_RUN,"/actions/runs/"+PROOF_RUN+"/jobs"];
  const [ref,i,c,proof,jobs]=await Promise.all(paths.map(path=>apiRequest(GH,path,token,"GET",undefined,fetchImpl)));
  require(ref.ref==="refs/heads/main"&&obj(ref.object).sha===event.head&&obj(ref.object).type==="commit","main-drift");
  require(issueOk(i)&&commentOk(c)&&c.id===event.id&&c.created_at===event.stamp&&c.issue_url===GH+"/issues/"+ISSUE,"owner-event-drift");
  require(proof.id===PROOF_RUN&&proof.head_sha===PROOF_HEAD&&proof.run_attempt===1&&proof.event==="issue_comment"&&proof.status==="completed"&&proof.conclusion==="success"&&proof.path===".github/workflows/deploy-harmless-dispatch-smoke-once.yml"&&obj(proof.actor).id===OWNER_ID&&obj(proof.triggering_actor).id===OWNER_ID,"proof-run-drift");
  require(jobs.total_count===2&&Array.isArray(jobs.jobs)&&jobs.jobs.length===2&&jobs.jobs.some(x=>x.id===165145960396&&x.name==="deploy"&&x.status==="completed"&&x.conclusion==="success")&&jobs.jobs.some(x=>x.id===165145963444&&x.name==="offline"&&x.status==="completed"&&x.conclusion==="skipped"),"proof-jobs-drift");
  await Promise.all(CLAIM_PINS.map(async ([refName,commit,tree,blob])=>{
   const urls=["/git/ref/"+refName.slice(5),"/git/commits/"+commit,"/git/trees/"+tree,"/git/blobs/"+blob];
   const [ref,co,tr,bl]=await Promise.all(urls.map(path=>apiRequest(GH,path,token,"GET",undefined,fetchImpl)));
   require(ref.ref===refName&&obj(ref.object).type==="commit"&&obj(ref.object).sha===commit&&co.sha===commit&&Array.isArray(co.parents)&&!co.parents.length&&obj(co.tree).sha===tree,"claim-ref-or-commit-drift");
   const rows=tr.tree;require(tr.sha===tree&&tr.truncated===false&&Array.isArray(rows)&&rows.length===1&&rows[0].path==="receipt.json"&&rows[0].type==="blob"&&rows[0].mode==="100644"&&rows[0].sha===blob,"claim-tree-drift");
   const raw=decodedBlob(bl.content);require(bl.sha===blob&&bl.encoding==="base64"&&bl.size===raw.length&&rows[0].size===raw.length&&blobSha(raw)===blob,"claim-raw-drift");
  }));
}
const canonical=v=>Array.isArray(v)?v.map(canonical):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])])):v;
const plain=v=>v&&typeof v==="object"&&!Array.isArray(v);
function cfResult(value){require(obj(value).success===true&&Object.hasOwn(value,"result"),"cf-response-unconfirmed");return value.result}
export async function verifyCf(token,fetchImpl=fetch){
 const paths=[S+"/deployments",S+"/schedules",W,W+"/versions/"+VERSION+"?include=modules",S+"/secrets/GH_RECOVERY_TOKEN"];
 const [active,schedule,worker,version,secretMetadata]=await Promise.all(paths.map(async path=>cfResult(await apiRequest(CF,path,token,"GET",undefined,fetchImpl))));
 const r=Array.isArray(obj(active).deployments)?obj(active.deployments[0]):{},vs=r.versions;
 require(r.id===DEPLOYMENT&&Array.isArray(vs)&&vs.length===1&&obj(vs[0]).version_id===VERSION&&vs[0].percentage===100,"active-version-drift");
 require(Array.isArray(obj(schedule).schedules)&&schedule.schedules.length===1&&obj(schedule.schedules[0]).cron===CRON,"cron-drift");
 require(worker.name===WORKER&&obj(worker.subdomain).enabled===false&&obj(worker.subdomain).previews_enabled===false&&(obj(worker.references).domains===undefined||Array.isArray(worker.references.domains)&&worker.references.domains.length===0),"worker-route-drift");
 const env=obj(version.env),keys=Object.keys(env).sort(),secret=obj(env.GH_RECOVERY_TOKEN),coordinator=obj(env.RECOVERY_COORDINATOR);
 require(version.id===VERSION&&version.migration_tag==="v1"&&keys.join(",")==="GH_RECOVERY_TOKEN,RECOVERY_COORDINATOR"&&secret.type==="secret_text"&&!Object.hasOwn(secret,"text")&&!Object.hasOwn(secret,"value")&&coordinator.type==="durable_object_namespace"&&coordinator.class_name==="RecoveryCoordinator"&&typeof coordinator.namespace_id==="string"&&coordinator.namespace_id.length>0&&[undefined,null,WORKER].includes(coordinator.script_name),"version-binding-drift");
 require(version.compatibility_date==="2026-01-01"&&(!Object.hasOwn(version,"compatibility_flags")||Array.isArray(version.compatibility_flags)&&version.compatibility_flags.length===0)&&(version.migrations===undefined||version.migrations===null||plain(version.migrations)&&Object.keys(version.migrations).length===0)&&(version.exports_reconciliation===undefined||version.exports_reconciliation===null||plain(version.exports_reconciliation)&&Object.values(version.exports_reconciliation).every(v=>Array.isArray(v)&&v.length===0)),"version-compat-or-migration-drift");
 require(secretMetadata.name==="GH_RECOVERY_TOKEN"&&secretMetadata.type==="secret_text"&&!Object.hasOwn(secretMetadata,"text")&&!Object.hasOwn(secretMetadata,"value"),"secret-metadata-drift");
 verifyModulePins(version);
 // Keep exact pre/post metadata equality internal; do not share any namespace IDs or other metadata.
 const stableWorker=Object.fromEntries(Object.entries(worker).filter(([k])=>!["updated_on","deployed_on"].includes(k)));
 return JSON.stringify(canonical({active:r,schedule,worker:stableWorker,version,secretMetadata}));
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
const SMOKE_STATUS=new Set(["smoke-held","smoke-admission-invalid","smoke-not-due","smoke-claim-drift","smoke-dispatch-unknown","smoke-dispatch-accepted","smoke-run-active","smoke-run-failed-held","smoke-verified","dispatch-config-denied","rate-limited","smoke-main-drift","smoke-receiver-drift","smoke-run-drift","smoke-coordinator-unavailable","smoke-concurrent","dispatch-token-unavailable","repository-owner-mismatch","github-read-unavailable","api-scope","internal-held","ref-unavailable","request-budget","dispatch-run-unconfirmed","dispatch-run-history-unavailable"]);
export function safeSmokeRow(r,time){
 if(!r||r.mode!=="harmless-dispatch-smoke"||r.publication!==false)return null;
 const out={account:"smoke",mode:"harmless-dispatch-smoke",publication:false,status:SMOKE_STATUS.has(r.status)?r.status:"unrecognized-smoke-status",time};
 if(Number.isSafeInteger(r.runId)&&r.runId>0)out.runId=r.runId;
 return out;
}
export function safeRow(log,time){
 let r;try{if(typeof log==="string"&&log.length<=16384)r=JSON.parse(log);else if(log&&typeof log==="object"&&!Array.isArray(log))r=log;else return null}catch{return null}
 if(r?.mode==="harmless-dispatch-smoke")return safeSmokeRow(r,time);
 if(!ACCOUNTS.has(obj(r).account)||r.mode!=="audit-only"||r.githubWrites!==false||r.durableWrites!==false)return null;
 const status=statuses.has(r.status)?r.status:"unrecognized-status";
 const out={account:r.account,mode:"audit-only",githubWrites:false,durableWrites:false,status,time};
 if(Number.isSafeInteger(r.githubReadsTotal)&&r.githubReadsTotal>=0&&r.githubReadsTotal<=100)out.githubReadsTotal=r.githubReadsTotal;
 const a=obj(r.audit);
 if(status==="audit-read-ok"&&typeof a.reviewedMain==="string"&&/^[a-f0-9]{40}$/.test(a.reviewedMain))out.reviewedMain=a.reviewedMain;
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
  const e=obj(it.event),isCron=e.cron===CRON&&plausibleTime(e.scheduledTime,start,end),isInternal=obj(e.request).method==="POST"&&["https://recovery.internal/scan","https://recovery.internal/dispatch-smoke"].includes(obj(e.request).url);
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
  if(per.nursing&&per.exams&&per.smoke)return {naturalCronTime:new Date(c.time).toISOString(),cronOutcome:c.outcome,accounts:[per.nursing,per.exams].map(({time,...r})=>({...r,observedAt:new Date(time).toISOString()})),bothAccountResults:true,smoke:{status:per.smoke.status,runId:per.smoke.runId??null,observedAt:new Date(per.smoke.time).toISOString(),publication:false}};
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
export function auditReceiptOk(outcome,head){
 return /^[a-f0-9]{40}$/.test(head??"")&&outcome?.bothAccountResults===true&&outcome.cronOutcome==="ok"&&Array.isArray(outcome.accounts)&&outcome.accounts.length===2&&new Set(outcome.accounts.map(row=>row.account)).size===2&&outcome.smoke?.publication===false&&SMOKE_STATUS.has(outcome.smoke.status)&&outcome.accounts.every(row=>ACCOUNTS.has(row.account)&&row.status==="audit-read-ok"&&row.githubWrites===false&&row.durableWrites===false&&row.reviewedMain===head);
}
async function main(){
 let session=null,outcome=null,cleanup=false,reason=null,event=null,gh=null,cf=null,configAfter=false,preConfig=null;
 const controller=new AbortController(),stop=()=>controller.abort();
 process.once("SIGINT",stop);process.once("SIGTERM",stop);
 try{
  const env=process.env;event=gate(env,JSON.parse(readFileSync(env.GITHUB_EVENT_PATH,"utf8")),Date.now());
  gh=env.WATCHDOG_GH_READ_TOKEN;cf=env.CF_WATCHDOG_DEPLOY_TOKEN;delete env.WATCHDOG_GH_READ_TOKEN;delete env.CF_WATCHDOG_DEPLOY_TOKEN;
  require(typeof WebSocket==="function"&&tokenOk(gh)&&tokenOk(cf),"runtime-or-token-unavailable");
  await verifyGitHub(gh,event);preConfig=await verifyCf(cf);
  require(!controller.signal.aborted,"observation-interrupted");
  const started=Date.now();session=new TailSession(cf);
  const ep=await session.start();
  outcome=await observeSocket(ep.url,ep.expires,started,controller.signal);
 }catch(e){reason=sanitizedError(e)}
 finally{
  if(session?.id)try{cleanup=await session.cleanup()}catch(e){reason=sanitizedError(e)}
  if(cleanup&&!controller.signal.aborted)try{await verifyGitHub(gh,event);require(await verifyCf(cf)===preConfig,"post-observation-config-drift");configAfter=true}catch(e){reason=sanitizedError(e)}
  process.removeListener("SIGINT",stop);process.removeListener("SIGTERM",stop);
 }
 const result={workerVersion:VERSION,workerDeployment:DEPLOYMENT,correctedModuleBlob:CORRECTED_BLOB,renamedModulePins:{registry:MODULE_PINS["registry.mjs"],contract:MODULE_PINS["contract.mjs"]},readOnlyDiagnostic:true,tailCleanupConfirmed:cleanup,postObservationConfigVerified:configAfter,observation:outcome??{bothAccountResults:false},...(reason?{held:reason}:{})};
 // No raw trace events, URLs, tokens, session IDs, arbitrary exceptions or headers.
 console.log(JSON.stringify(result));
 const audited=auditReceiptOk(outcome,event?.head);
 return !reason&&cleanup&&configAfter&&audited?0:1;
}
// Native WebSocket may retain its close-handshake handle after confirmed DELETE.
// Flush the already emitted safe receipt, then exit rather than letting the job time out.
export function exitAfterFlush(code,write=(s,cb)=>process.stdout.write(s,cb),exit=c=>process.exit(c)){write("",()=>exit(code))}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href)main().then(code=>exitAfterFlush(code),()=>{console.log('{"held":"unexpected-held","tailCleanupConfirmed":false}');exitAfterFlush(1)});
