// Sole external clock entry; existing production admission and prospective dispatcher stay authoritative.
import fs from "node:fs";
import {pathToFileURL} from "node:url";
import {REPO,REPO_ID,OWNER_ID} from "../social_recovery_worker/registry.mjs";
import {nominal,admission,Github,tick} from "../social_recovery_worker/prospective-worker.mjs";
const CONTROL= "social_pipeline/prospective_dispatch_admission.json";
const ACCOUNTS=["nursing","exams"], HOURS=[6,10,16,19];
const CUTOVER=Date.parse("2027-01-03T00:00:00+05:30"), OFFSET=330*60000;
const ROOT="https://api.github.com/repos/"+REPO;
const SHA=/^[0-9a-f]{40}$/;
const isoDay=now=>new Date(now+OFFSET).toISOString().slice(0,10);
const need=(truth,reason)=>{if(!truth)throw Error(reason)};
export function validateEvent(env){
 need(env.GITHUB_EVENT_NAME==="workflow_dispatch"&&env.GITHUB_REPOSITORY===REPO&&
      env.GITHUB_REPOSITORY_ID===String(REPO_ID)&&env.GITHUB_REPOSITORY_OWNER_ID===String(OWNER_ID)&&
      env.GITHUB_ACTOR_ID===String(OWNER_ID)&&env.GITHUB_REF==="refs/heads/main"&&
      env.GITHUB_RUN_ATTEMPT==="1"&&SHA.test(env.GITHUB_SHA??""),"unauthorized-direct-clock");
}
export function plannedSlots(now){
 need(Number.isSafeInteger(now),"invalid-clock");
 if(now<CUTOVER)return [];
 return ACCOUNTS.flatMap(account=>HOURS.map(hour=>nominal(account,isoDay(now),hour))).filter(s=>s.nominal<=now&&s.nominal>=CUTOVER);
}
export function releaseReady(config,head){
 need(config?.schema===1&&Object.hasOwn(config,"release"),"invalid-admission");
 if(config.release===null)return false;
 for(const a of ACCOUNTS)admission(config,head,a);
 need(Date.parse(config.release.starts_at)>=CUTOVER,"pre-cutover-release-rejected");
 return true;
}
// Use an append-only ref per account. Fast-forward publication is the atomic CAS;
// never overwrite a divergent reservation or reset on read error.
export class GitStateStore {
 constructor(account,token,fetcher=fetch){
  need(ACCOUNTS.includes(account)&&typeof token==="string"&&token.length>0&&!/\s/.test(token),"state-token-unavailable");
  this.ref="heads/social-cron-state-v1/"+account;this.token=token;this.fetcher=fetcher;
 }
 async request(method,path,data,allowed=[200,201]){
  let response;
  try{response=await this.fetcher(ROOT+path,{method,redirect:"error",signal:AbortSignal.timeout(15000),headers:{Authorization:"Bearer "+this.token,Accept:"application/vnd.github+json","Content-Type":"application/json","User-Agent":"JustMockAI-direct-clock","X-GitHub-Api-Version":"2026-03-10"},...(data===undefined?{}:{body:JSON.stringify(data)})})}catch{throw Error("state-api-unavailable")}
  need(allowed.includes(response.status),"state-api-"+response.status);
  return {code:response.status,body:await response.json()};
 }
 async read(){
  const r=await this.request("GET","/git/ref/"+this.ref,undefined,[200,404]);
  if(r.code===404)return {tip:null,value:undefined};
  const tip=r.body.object?.sha;need(r.body.ref==="refs/"+this.ref&&r.body.object?.type==="commit"&&SHA.test(tip),"state-ref-invalid");
  const o=(await this.request("GET","/contents/clock.json?ref="+tip)).body;
  need(o.path==="clock.json"&&o.encoding==="base64"&&o.size<100000,"state-file-invalid");
  return {tip,value:JSON.parse(Buffer.from(o.content,"base64").toString("utf8"))};
 }
 async get(key){need(key==="prospective-v1","state-key-invalid");return (await this.read()).value}
 async transaction(fn){
  const old=await this.read();let next;
  const result=await fn({get:async key=>{need(key==="prospective-v1","state-key-invalid");return old.value},put:async(key,value)=>{need(key==="prospective-v1","state-key-invalid");next=value}});
  if(!result||next===undefined)return result;
  const tree=(await this.request("POST","/git/trees",{tree:[{path:"clock.json",mode:"100644",type:"blob",content:JSON.stringify(next)}]})).body.sha;
  need(SHA.test(tree),"state-tree-invalid");
  const commit=(await this.request("POST","/git/commits",{message:"Reserve or reconcile social clock slot",tree,parents:old.tip?[old.tip]:[]})).body.sha;
  need(SHA.test(commit),"state-commit-invalid");
  const update=old.tip?await this.request("PATCH","/git/refs/"+this.ref,{sha:commit,force:false},[200,409,422]):await this.request("POST","/git/refs",{ref:"refs/"+this.ref,sha:commit},[201,409,422]);
  if([409,422].includes(update.code))return false;
  return true;
 }
}
// Worker transport already validates exact owner, workflow pins, intent and
// publication status. Add journal presence to the first-dispatch check too.
export class DirectGithub extends Github {
 constructor(token,head,fetcher){super(token,fetcher);this.expectedHead=head}
 async ref(branch){
  const tip=await super.ref(branch);
  if(branch==="main")need(tip===this.expectedHead,"checkout-head-drift");
  return tip;
 }
 async config(head){
  const value=await super.config(head);
  releaseReady(value,head);
  return value;
 }
 async ledger(slot){
  const status=await super.ledger(slot);
  if(status!=="missing")return status;
  const ref="social-slots-v1/"+slot.account+"/"+slot.day+"/"+String(slot.hour).padStart(2,"0")+"00";
  return await this.get("/repos/"+REPO+"/git/ref/heads/"+ref)===null?"missing":"journal-existing";
 }
}
export async function runDirect({config,head,now=Date.now(),makeStore,github,makeGithub,runner=tick}){
 const slots=plannedSlots(now).map(({account,kind,key,nominal})=>({account,kind,key,nominal:new Date(nominal).toISOString()}));
 if(!releaseReady(config,head))return {status:"release-held",published:false,slots,results:[]};
 need((github||makeGithub)&&makeStore,"owner-dispatch-token-unavailable");
 // A completed prior flight may be reconciled and next due slot dispatched in
 // this same wake. Only a verified permalink advances a successful flight.
 const results=[];
 for(const account of ACCOUNTS){
  const store=makeStore(account);
  for(let n=0;n<8;n++){
   const r=await runner({account,store,github:makeGithub?makeGithub():github,clock:()=>now});
   results.push(r);if(r.status!=="published-verified")break;
  }
 }
 return {status:"dispatch-cycle",published:false,slots,results};
}
async function main(){
 const env=process.env;validateEvent(env);
 const config=JSON.parse(fs.readFileSync(CONTROL,"utf8")),head=env.GITHUB_SHA,now=Date.now();
 const ready=releaseReady(config,head);
 if(env.GITHUB_OUTPUT)fs.appendFileSync(env.GITHUB_OUTPUT,"ready="+ready+"\n");
 // Diagnostic job has no provider, write or dispatch credentials. The active
 // job executes only when a separately approved release is present.
 if(env.DIRECT_CRON_MODE==="dispatch"){
  need(ready,"release-held");
  const makeGithub=()=>new DirectGithub(env.GH_SOCIAL_DISPATCH_TOKEN,head);
  await makeGithub().ref("main");
  const report=await runDirect({config,head,now,makeGithub,makeStore:a=>new GitStateStore(a,env.GITHUB_TOKEN)});
  console.log(JSON.stringify({run:env.GITHUB_RUN_ID,...report},null,2));
  if(report.results.some(r=>!["published-verified","nothing-due","dispatch-accepted-not-published","runner-active","retry-backoff","safe-retry-scheduled","rate-limit-retry","release-held"].includes(r.status)))process.exitCode=1;
 }else{
  const report={status:ready?"release-admitted-awaiting-dispatch":"release-held",published:false,run:env.GITHUB_RUN_ID,head,now:new Date(now).toISOString(),nominalSlots:plannedSlots(now).map(({key,kind,nominal})=>({key,kind,nominal:new Date(nominal).toISOString()})),effects:"none"};
  console.log(JSON.stringify(report,null,2));
  if(env.GITHUB_STEP_SUMMARY)fs.appendFileSync(env.GITHUB_STEP_SUMMARY,"## Direct clock receipt\n\n"+report.status+"; no publication occurred in this diagnostic job.\n\n```json\n"+JSON.stringify(report,null,2)+"\n```\n");
 }
}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href)main().catch(e=>{console.error("Direct clock held:",e.message);process.exitCode=1});
