// Deliberately non-writing release gate. This module is the only production
// entrypoint's GitHub client and storage adapter; there is no env escape hatch.
import {GitHub,Closed} from "./github.mjs";
import {ACCOUNTS,ROUTES,REPO} from "./registry.mjs";

export const AUDIT_MODE="audit-only";
const obj=x=>x&&typeof x==="object"&&!Array.isArray(x);
const clone=x=>x===undefined?undefined:structuredClone(x);
export class AuditGitHub extends GitHub {
  async request(path,options={}){
    if((options.method??"GET")!=="GET"||options.body!==undefined)throw new Closed("audit-http-write-disabled");
    return super.request(path,options);
  }
  async postRecovery(){throw new Closed("audit-http-write-disabled")}
}
// Old namespaces and records are read in-place. The scanner can simulate
// advancing a verified frontier but cannot persist cursor, pending, claim,
// waiver, or any new key. No reset, deletion, transaction or sync on base.
export class AuditStorage {
  constructor(base){this.base=base;this.overlay=new Map()}
  async get(key){return clone(this.overlay.has(key)?this.overlay.get(key):await this.base.get(key))}
  async put(key,value){this.overlay.set(key,clone(value))}
  async transaction(fn){return fn(this)}
  async sync(){}
}
export async function auditAccount(account,github){
  if(!ACCOUNTS.includes(account))throw new Closed("account-invalid");
  const routes=ROUTES.filter(r=>r.account===account);
  if(!routes.length||new Set(routes.map(r=>r.branch)).size!==1)throw new Closed("audit-registry-invalid");
  await github.identity();
  const main=await github.ref("main"),state=await github.ref(routes[0].branch);
  const ledger=await github.ledger(routes[0].branch,state);
  if(!obj(ledger)||ledger.version!==1||!obj(ledger.slots)||!Array.isArray(ledger.used_ids)||
     !Array.isArray(ledger.used_stems)||(account==="exams"&&ledger.account!=="sarkaripe.exams"))
     throw new Closed("ledger-invalid");
  // Pins and full read permissions are checked even when there is no due
  // slot; a successful health check is NOT a proof that a POST is allowed.
  await github.verifyContracts(account,main);
  const repo="/repos/"+REPO;
  for(const r of routes){
    await github.workflow(r,main);
    await github.variables(r);
    await github.issue(r.issue);
    const {value:runs}=await github.request(repo+"/actions/workflows/"+encodeURIComponent(r.workflow)+"/runs?branch=main&per_page=1&page=1");
    if(!obj(runs)||!Number.isSafeInteger(runs.total_count)||runs.total_count<0||!Array.isArray(runs.workflow_runs)||
      runs.workflow_runs.length>1||runs.workflow_runs.length>runs.total_count)throw new Closed("audit-actions-read-invalid");
    const {value:comments}=await github.request(repo+"/issues/"+r.issue+"/comments?per_page=1&page=1");
    if(!Array.isArray(comments)||comments.length>1)throw new Closed("audit-comments-read-invalid");
  }
  const [mainAgain,stateAgain]=await Promise.all([github.ref("main"),github.ref(routes[0].branch)]);
  if(main!==mainAgain||state!==stateAgain)throw new Closed("state-changed");
  return {status:"audit-read-ok",reviewedMain:main,checkedRoutes:routes.length,githubReads:github.calls};
}
