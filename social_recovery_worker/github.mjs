import {CONTRACTS,contractPaths,contractDigest} from "./contract.mjs";
import {REPO, REPO_ID, OWNER, OWNER_ID, ROUTES, isSha, ASSET_IDS} from "./registry.mjs";
const API="https://api.github.com";
const MAX_JSON=5*1024*1024;
const object=x=>x && typeof x==="object" && !Array.isArray(x);
export class Closed extends Error {
  constructor(code) { super(code); this.code=code; }
}
const fail=code=>{throw new Closed(code);};
const enc=encodeURIComponent;
const repoPath="/repos/"+REPO;
const ts=x=>typeof x==="string" && Number.isFinite(Date.parse(x))?Date.parse(x):NaN;
export class GitHub {
  constructor(token,fetcher=fetch) {
    if(typeof token!=="string" || !token.trim() || /\s/.test(token)) fail("token-not-configured");
    this.token=token; this.fetcher=fetcher; this.calls=0;
  }
  async request(path,{method="GET",body,raw=false,plain=false}={}) {
    if (typeof path!=="string" || !path.startsWith("/") || path.startsWith("//")) fail("invalid-path");
    if(++this.calls>48)fail("github-request-budget");
    const controller=new AbortController();
    const timer=setTimeout(()=>controller.abort(),12_000);
    try {
      const response=await this.fetcher(API+path,{
        method,redirect:"error",signal:controller.signal,
        headers:{accept:raw?"application/vnd.github.raw+json":"application/vnd.github+json",
          authorization:"Bearer "+this.token,"x-github-api-version":"2022-11-28",
          "user-agent":"SarkariPe-recovery-watchdog","cache-control":"no-cache",
          ...(body===undefined?{}:{"content-type":"application/json"})},
        ...(body===undefined?{}:{body:JSON.stringify(body)})
      });
      if (response.status!==(method==="POST"?201:200)) {
        if(method==="POST")fail("comment-response-unconfirmed");
        if(response.status===401)fail("github-token-invalid-or-expired");
        if(response.status===403)fail("github-permission-or-rate-limit");
        if(response.status===429)fail("github-rate-limited");
        fail("github-read-unavailable");
      }
      if(!response.body) fail("github-empty-response");
      const reader=response.body.getReader();
      const dec=new TextDecoder("utf-8",{fatal:true});
      let length=0, text="";
      for(;;) {
        const {value,done}=await reader.read();
        if(done)break;
        length+=value.byteLength;
        if(length>MAX_JSON) { await reader.cancel(); fail("response-too-large"); }
        text+=dec.decode(value,{stream:true});
      }
      text+=dec.decode();
      return {value:plain?text:JSON.parse(text),next:/rel="next"/.test(response.headers.get("link")??"")};
    } catch(e) {
      if(e instanceof Closed) throw e;
      fail(method==="POST"?"comment-response-unconfirmed":"github-read-unavailable");
    } finally { clearTimeout(timer); }
  }
  async get(path,options) { return (await this.request(path,options)).value; }
  async identity() {
    const [user,repo]=await Promise.all([this.get("/user"),this.get(repoPath)]);
    if(!object(user)||!object(repo)||user.id!==OWNER_ID||user.login!==OWNER||
      repo.id!==REPO_ID||repo.full_name!==REPO||repo.owner?.id!==OWNER_ID||
      repo.default_branch!=="main"||repo.archived!==false||repo.fork!==false||repo.disabled!==false)
      fail("owner-or-repository-mismatch");
  }
  async ref(branch) {
    const data=await this.get(repoPath+"/git/ref/heads/"+enc(branch));
    if(!object(data)||data.ref!=="refs/heads/"+branch||data.object?.type!=="commit"||!isSha(data.object.sha))
      fail("reference-invalid");
    return data.object.sha;
  }
  async pin(path,expected,head) {
    const value=await this.get(repoPath+"/contents/"+path+"?ref="+head);
    if(!object(value)||value.type!=="file"||value.path!==path||value.sha!==expected) fail("reviewed-interface-drift");
  }
  async workflow(route,head,reviewedId=null) {
    const tasks=[this.get(repoPath+"/actions/workflows/"+enc(route.workflow))];
    // When the immutable main SHA is unchanged, reuse the exact source pin
    // verification; still re-read mutable workflow activation and ID.
    if(reviewedId===null)tasks.push(this.pin(".github/workflows/"+route.workflow,route.workflowSha,head),
      this.pin(route.gate,route.gateSha,head));
    const [workflow]=await Promise.all(tasks);
    if(!object(workflow)||workflow.path!==".github/workflows/"+route.workflow||
       workflow.state!=="active"||!Number.isSafeInteger(workflow.id)||workflow.id<=0||
       (reviewedId!==null&&workflow.id!==reviewedId))
      fail("workflow-inactive-or-mismatched");
    return workflow.id;
  }
  async variables(route) {
    const {value,next}=await this.request(repoPath+"/actions/variables?per_page=100");
    if(next||!object(value)||!Array.isArray(value.variables)||value.total_count!==value.variables.length||
       value.variables.some(v=>!object(v)||typeof v.name!=="string"||typeof v.value!=="string")||
       new Set(value.variables.map(v=>v.name)).size!==value.variables.length)
      fail("variables-unavailable");
    const vars=new Map(value.variables.map(v=>[v.name,v.value]));
    if(route.account==="exams") {
      if(vars.get("EXAMS_IG_PUBLISH_ENABLED")!=="true"||vars.get("EXAMS_IG_TOKEN_SOURCE")!=="dedicated"||
         vars.get("EXAMS_IG_USER_ID")!==ASSET_IDS.exams) fail("publisher-paused-or-unconfigured");
    } else {
      if(!["","true"].includes(vars.get("IG_PUBLISH_ENABLED")??"")||
         (route.kind==="reel"&&!["","true"].includes(vars.get("IG_REEL_PUBLISH_ENABLED")??""))||
         vars.get("IG_USER_ID")!==ASSET_IDS.nursing) fail("publisher-paused-or-unconfigured");
    }
  }
  async ledger(branch,head) {
    return this.get(repoPath+"/contents/ledger.json?ref="+head,{raw:true});
  }
  async issue(number) {
    const issue=await this.get(repoPath+"/issues/"+number);
    if(!object(issue)||issue.number!==number||issue.state!=="open"||issue.locked!==true||
       Object.hasOwn(issue,"pull_request")||issue.repository_url!==API+repoPath)
      fail("locked-issue-unavailable");
  }
  async comments(slot) {
    // Include every same-IST-day exact owner comment. The legacy Nursing
    // recovery gate can accept a comment created before the nominal hour.
    const since=new Date(slot.nominal-slot.hour*60*60_000).toISOString();
    const {value,next}=await this.request(repoPath+"/issues/"+slot.route.issue+"/comments?per_page=100&since="+enc(since));
    if(next||!Array.isArray(value)||value.length>=100)fail("comment-history-incomplete");
    for(const c of value) {
      if(!object(c)||!Number.isSafeInteger(c.id)||typeof c.body!=="string"||
         !Number.isFinite(ts(c.created_at))||!Number.isFinite(ts(c.updated_at))||
         !object(c.user))fail("comment-history-invalid");
      if(c.user.id!==OWNER_ID||c.user.login!==OWNER||c.author_association!=="OWNER")continue;
      if(c.body===slot.command)fail("owner-recovery-already-requested");
      if(c.updated_at!==c.created_at&&ts(c.updated_at)>=slot.nominal-60_000)fail("owner-comment-edited");
    }
  }
  async runs(route,workflowId,now) {
    // Main branch only, with a bounded 24h history. Reject truncation, never
    // assume an absent run from an incomplete response. Any active publishing
    // work for the account (including a sibling Nursing workflow) blocks.
    const created=">="+new Date(now-24*60*60_000).toISOString();
    const {value,next}=await this.request(repoPath+"/actions/workflows/"+enc(route.workflow)+
      "/runs?branch=main&per_page=100&created="+enc(created));
    if(next||!object(value)||!Array.isArray(value.workflow_runs)||
      value.total_count!==value.workflow_runs.length||value.workflow_runs.length>=100) fail("workflow-history-incomplete");
    const result=[];
    for(const run of value.workflow_runs) {
      if(!object(run)||!Number.isSafeInteger(run.id)||run.workflow_id!==workflowId||
        run.head_branch!=="main"||!Number.isFinite(ts(run.created_at))||typeof run.event!=="string"||
        typeof run.status!=="string"||!Number.isSafeInteger(run.run_attempt)) fail("workflow-history-invalid");
      if(!["schedule","issue_comment"].includes(run.event))continue;
      if(run.status!=="completed")fail("publisher-active");
      if(!["success","failure","cancelled","timed_out","skipped","neutral","action_required","stale"].includes(run.conclusion))
        fail("workflow-result-unknown");
      result.push(run);
    }
    return result;
  }
  async verifyContracts(account,head) {
    await Promise.all(contractPaths(account).map(async path=>{
      const source=await this.get(repoPath+"/contents/"+path+"?ref="+head,{raw:true,plain:true});
      try{if(await contractDigest(path,source)!==CONTRACTS[path].digest)fail("reviewed-contract-drift");}
      catch(e){fail("reviewed-contract-drift");}
    }));
  }
  async assertNoPrimary(slot,head,now,ids=null) {
    if(!ids)await this.verifyContracts(slot.route.account,head);
    const siblings=ROUTES.filter(r=>r.account===slot.route.account);
    const history=await Promise.all(siblings.map(async route=>{
      const previous=ids?ids[route.id]:null;
      if(ids&&!Number.isSafeInteger(previous))fail("workflow-id-invalid");
      const id=await this.workflow(route,head,previous);
      if(!Number.isSafeInteger(id))fail("workflow-id-invalid");
      return {route,id,runs:await this.runs(route,id,now)};
    }));
    const primary=history.find(h=>h.route.id===slot.route.id).runs.filter(r=>r.event==="schedule"&&ts(r.created_at)>=slot.nominal-60_000);
    // Success without the nominal verified ledger entry is ambiguous. Only
    // an explicitly skipped publish job can be considered a missed trigger.
    for(const run of primary) {
      if(run.conclusion!=="success") {
        if(!["failure","cancelled","timed_out","skipped"].includes(run.conclusion)) fail("primary-result-unknown");
        continue;
      }
      const {value,next}=await this.request(repoPath+"/actions/runs/"+run.id+"/jobs?filter=latest&per_page=100");
      if(next||!object(value)||!Array.isArray(value.jobs)||value.total_count!==value.jobs.length)fail("primary-success-without-proof");
      const jobs=value.jobs.filter(job=>job.name==="publish");
      if(jobs.length!==1||jobs[0].status!=="completed"||jobs[0].conclusion!=="skipped")fail("primary-success-without-proof");
    }
    return Object.fromEntries(history.map(h=>[h.route.id,h.id]));
  }
  async postRecovery(slot,clock=Date.now) {
    if(this.calls>46)fail("github-request-budget");
    const {value}=await this.request(repoPath+"/issues/"+slot.route.issue+"/comments",
      {method:"POST",body:{body:slot.command}});
    const stamp=ts(value?.created_at), observed=clock();
    if(!object(value)||!Number.isSafeInteger(value.id)||value.id<=0||value.body!==slot.command||
       value.user?.id!==OWNER_ID||value.user?.login!==OWNER||value.author_association!=="OWNER"||
       value.issue_url!==API+repoPath+"/issues/"+slot.route.issue||
       !Number.isFinite(stamp)||stamp<slot.nominal||stamp>slot.cutoff+12_000||
       stamp>slot.nominal+slot.publishWindow*60_000||stamp>observed+2000||observed-stamp>10*60_000||
       value.created_at!==value.updated_at)
      fail("comment-response-unconfirmed");
    // Exact readback; a failed readback is ambiguous and must never retry POST.
    const confirmed=await this.get(repoPath+"/issues/comments/"+value.id);
    if(!object(confirmed)||confirmed.id!==value.id||confirmed.body!==value.body||
       confirmed.user?.id!==OWNER_ID||confirmed.user?.login!==OWNER||confirmed.author_association!=="OWNER"||
       confirmed.issue_url!==value.issue_url||confirmed.created_at!==value.created_at||
       confirmed.updated_at!==value.created_at)fail("comment-response-unconfirmed");
    return value.id;
  }
}
