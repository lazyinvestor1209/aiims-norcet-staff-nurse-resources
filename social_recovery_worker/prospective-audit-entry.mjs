// Candidate entrypoint for the existing *read-only* compatibility watchdog.
// Package the retained audit.mjs, corrected github.mjs, ledger, registry and
// contract byte pins. Replace only worker.mjs entrypoint and add prospective-worker.mjs.
// No production tick import/invocation; never read/copy a raw secret.
import {AuditGitHub,auditAccount} from "./audit.mjs";
import {Closed} from "./github.mjs";
import {ACCOUNTS} from "./registry.mjs";
import {Github,smokeTick} from "./prospective-worker.mjs";
const CRON="*/5 * * * *",SCAN="https://recovery.internal/scan",SMOKE="https://recovery.internal/dispatch-smoke";
const SMOKE_ADMISSION="{\"id\":\"d0bc93d918824672a05812e359cbd1e1\",\"not_before\":\"2027-01-02T16:32:00Z\",\"workflow_blob\":\"894580148c849e226142d66b4d559ba48d7b5a59\"}",SMOKE_ID="d0bc93d918824672a05812e359cbd1e1";
const fail=e=>e instanceof Closed?e.code:"internal-error";
export class RecoveryCoordinator{
 constructor(ctx,env){this.ctx=ctx;this.env=env;this.running=false;}
 async fetch(request){
  if(request.method!=="POST"||![SCAN,SMOKE].includes(request.url))return new Response("Not found",{status:404});
  if(request.url===SMOKE){
   if(this.running)return Response.json({status:"smoke-active"});
   this.running=true;let out;
   try{out=await smokeTick({store:this.ctx.storage,github:new Github(this.env.GH_RECOVERY_TOKEN),config:SMOKE_ADMISSION})}
   catch{out={status:"smoke-held"}}finally{this.running=false}
   console.log(JSON.stringify({mode:"harmless-dispatch-smoke",publication:false,...out}));return Response.json(out);
  }
  let account;
  try{const raw=await request.text();if(raw.length>256)return new Response("Bad request",{status:400});const v=JSON.parse(raw);if(!v||Object.keys(v).length!==1||!ACCOUNTS.includes(v.account))return new Response("Bad request",{status:400});account=v.account}
  catch{return new Response("Bad request",{status:400})}
  const base={account,mode:"audit-only",githubWrites:false,durableWrites:false};
  if(this.running)return Response.json({...base,status:"account-scan-active"});
  this.running=true;let github=null,out;
  try{github=new AuditGitHub(this.env.GH_RECOVERY_TOKEN);const audit=await auditAccount(account,github);out={...base,status:audit.status,audit,githubReadsTotal:github.calls}}
  catch(e){out={...base,status:fail(e),audit:{status:"audit-read-failed"},githubReadsTotal:github?.calls??0,...(e instanceof Closed&&e.diagnostic?{diagnostic:e.diagnostic}:{})}}
  finally{this.running=false}
  console.log(JSON.stringify(out));return Response.json(out);
 }
}
export default {
 async fetch(){return new Response("Not found",{status:404})},
 async scheduled(controller,env){
  if(controller.cron!==CRON||!Number.isFinite(controller.scheduledTime)||controller.scheduledTime>Date.now()+2000)return [];
  const tasks=ACCOUNTS.map(async account=>{
   try{const id=env.RECOVERY_COORDINATOR.idFromName("catchup-v3:"+account);const r=await env.RECOVERY_COORDINATOR.get(id).fetch(SCAN,{method:"POST",headers:{"content-type":"application/json"},body:JSON.stringify({account})});if(!r.ok)throw Error("coordinator-unavailable");return r.json()}
   catch{const out={account,status:"coordinator-unavailable",mode:"audit-only",githubWrites:false,durableWrites:false};console.log(JSON.stringify(out));return out}
  });
  tasks.push((async()=>{const id=env.RECOVERY_COORDINATOR.idFromName("dispatch-smoke-v1:"+SMOKE_ID);return (await env.RECOVERY_COORDINATOR.get(id).fetch(SMOKE,{method:"POST"})).json()})().catch(()=>({status:"smoke-coordinator-unavailable"})));
  return Promise.all(tasks);
 }
};
