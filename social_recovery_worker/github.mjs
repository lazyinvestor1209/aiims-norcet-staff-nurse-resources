import {CONTRACTS,contractPaths,contractDigest} from "./contract.mjs";
import {REPO, REPO_ID, OWNER, OWNER_ID, ROUTES, isSha, ASSET_IDS, HELPER_SHA, SCHEDULE_CUTOVER_DAY, THREE_REELS_CUTOVER_DAY, voiceRequired, QUALITY_HOLD_DAY, qualityHeld} from "./registry.mjs";
const API="https://api.github.com";
const MAX_JSON=5*1024*1024;
const object=x=>x && typeof x==="object" && !Array.isArray(x);
export const approvalKey=route=>[route.workflowSha,route.gateSha,HELPER_SHA,...contractPaths(route.account).map(path=>CONTRACTS[path].digest)].join(":");
// Only exact explicitly reviewed historical v3 contracts may identify old confirmed comments.
// Current live pins, original exact run head, terminal failure and durable ledger are still mandatory.
export const LEGACY_APPROVAL_KEYS=Object.freeze({
  "nursing-carousel": "d317ddbae80e1934eca135d79ea2a3f128b920c3:643a2abe2df86a1afe2937fbca6a37a85fd200a0:3bca4a1c5655bd4aa0e86257f4f7789ac46c34f6:1d8eedc001726a029710d1feecafef399f307fbbf72fe2bdf63254775f15939c:95218988f743b16beb9245e39a12c507aa4dcd1ab55b8d00750f7d4372c8ff20:01e8ad04f8d6e25681ba5990985b88874b363db38fc6a9ff6539bae9261f0799",
  "nursing-reel": "26f20be2dc967ced1488ea504f79ba62ad19465a:eb95b96bfccbc8dc1621c90f9a7f897f3fc1c33a:3bca4a1c5655bd4aa0e86257f4f7789ac46c34f6:1d8eedc001726a029710d1feecafef399f307fbbf72fe2bdf63254775f15939c:95218988f743b16beb9245e39a12c507aa4dcd1ab55b8d00750f7d4372c8ff20:01e8ad04f8d6e25681ba5990985b88874b363db38fc6a9ff6539bae9261f0799",
  "exams": "b10cfefaf0b3be1dbe800fbd527f04ec584780c0:833b4e5ecbddb92f414170aa094ed088fcd231dc:3bca4a1c5655bd4aa0e86257f4f7789ac46c34f6:f447d0cf20e1d60c4690b02b16a9b1a5179c3df7207b6358803e9ed39f3416de:74cf870d44b0a946be3e2afb41c1a8e4ec6ed4b7b3c446c465c67fb303343749:05a0504b7dac16aafe88156d3354ccd5fce444dcc1631feec42d57712d422f0e"
});
// The 31-Dec profile can also have caught up an older nominal day before the new release.
export const MIDDLE_APPROVAL_KEYS=Object.freeze({
  "nursing-carousel": "74f3025c10dacf935589a43503cf27a19e883d66:3e415faf11ccae08b7d3657daee27b94c18a8c0f:3bca4a1c5655bd4aa0e86257f4f7789ac46c34f6:b3fceb84fe8d5319505d67d322885bb49ea72fcf2ca16b648112958754174ff1:b713ba946f1a719154e88ff25ce78565bb14827c83ff1462fc27745d70adc029:01e8ad04f8d6e25681ba5990985b88874b363db38fc6a9ff6539bae9261f0799:ca7ec18da012acce919f28e5c84068eb3d68f66fb56fa65cf3a4ea6f013b23cc",
  "nursing-reel": "de1f7830106627ce8f5cb7f921e1c014e8276135:1a13969334a91fea244fc00c2fab752be9a99bd2:3bca4a1c5655bd4aa0e86257f4f7789ac46c34f6:b3fceb84fe8d5319505d67d322885bb49ea72fcf2ca16b648112958754174ff1:b713ba946f1a719154e88ff25ce78565bb14827c83ff1462fc27745d70adc029:01e8ad04f8d6e25681ba5990985b88874b363db38fc6a9ff6539bae9261f0799:ca7ec18da012acce919f28e5c84068eb3d68f66fb56fa65cf3a4ea6f013b23cc",
  "exams": "c83032cce6dbd596cd8cccccd806328dde752e8e:85be67c571df685707fb515f91c7b6384d32272f:3bca4a1c5655bd4aa0e86257f4f7789ac46c34f6:7245826b234e13f68fb9077ad7c740736ddbde5eadf13cbd57f33af85c88b459:e0e072a2bc6310d584b72b735df9d1cd88e64951ca5613c1e0231f99d89ea429:05a0504b7dac16aafe88156d3354ccd5fce444dcc1631feec42d57712d422f0e"
});
// Exact Jan1 pre-hold approval keys permit reconciliation of already-confirmed
// comments only on older nominal dates. No new Reel will be dispatched in hold.
export const PRE_QUALITY_HOLD_APPROVAL_KEYS=Object.freeze({
 "nursing-carousel":"805a02be1de2ae81efdad40277215912fa5e7e69:9766cdc595d6df05359acd52243162776fd08dea:3bca4a1c5655bd4aa0e86257f4f7789ac46c34f6:852599c1f24904e1b6018edc472f93d7b3e60bd05921d8b1b31d666766c0e125:b713ba946f1a719154e88ff25ce78565bb14827c83ff1462fc27745d70adc029:01e8ad04f8d6e25681ba5990985b88874b363db38fc6a9ff6539bae9261f0799:a24e7a09ef3764b99286c6ca831013cb13170a79645e029c47e72c8f03d5f905",
 "nursing-reel":"ca01cd44849c069a45f0ac0b8dead453cb85712c:d4e4663c817e84deb4b3d5ab00c21fd5a203fc57:3bca4a1c5655bd4aa0e86257f4f7789ac46c34f6:852599c1f24904e1b6018edc472f93d7b3e60bd05921d8b1b31d666766c0e125:b713ba946f1a719154e88ff25ce78565bb14827c83ff1462fc27745d70adc029:01e8ad04f8d6e25681ba5990985b88874b363db38fc6a9ff6539bae9261f0799:a24e7a09ef3764b99286c6ca831013cb13170a79645e029c47e72c8f03d5f905",
 "exams":"e3b1adcbca003633b5247bf4af2f5161a7a211e7:753a1d9a4b4746426cd2af939a234bbb055bc57a:3bca4a1c5655bd4aa0e86257f4f7789ac46c34f6:7245826b234e13f68fb9077ad7c740736ddbde5eadf13cbd57f33af85c88b459:38df308e5c0cbcb8bcaab0f5603ee01d541bbf46dfda6b7721186db201b6337a:05a0504b7dac16aafe88156d3354ccd5fce444dcc1631feec42d57712d422f0e"
});
// Exact current-main quality-hold contract: legitimate existing carousel
// retry proof remains recognizable after this code-only held integration.
// The current source pins, exact original run/claim and actual quality hold
// still apply; this is not authorization to dispatch a held Reel.
export const QUALITY_HOLD_APPROVAL_KEYS=Object.freeze({
  "nursing-carousel": "805a02be1de2ae81efdad40277215912fa5e7e69:9766cdc595d6df05359acd52243162776fd08dea:3bca4a1c5655bd4aa0e86257f4f7789ac46c34f6:852599c1f24904e1b6018edc472f93d7b3e60bd05921d8b1b31d666766c0e125:b713ba946f1a719154e88ff25ce78565bb14827c83ff1462fc27745d70adc029:01e8ad04f8d6e25681ba5990985b88874b363db38fc6a9ff6539bae9261f0799:a24e7a09ef3764b99286c6ca831013cb13170a79645e029c47e72c8f03d5f905",
  "nursing-reel": "ca01cd44849c069a45f0ac0b8dead453cb85712c:48843f1e5ec83f3594c8955f5935327c740abfba:3bca4a1c5655bd4aa0e86257f4f7789ac46c34f6:852599c1f24904e1b6018edc472f93d7b3e60bd05921d8b1b31d666766c0e125:b713ba946f1a719154e88ff25ce78565bb14827c83ff1462fc27745d70adc029:01e8ad04f8d6e25681ba5990985b88874b363db38fc6a9ff6539bae9261f0799:a24e7a09ef3764b99286c6ca831013cb13170a79645e029c47e72c8f03d5f905",
  "exams": "e3b1adcbca003633b5247bf4af2f5161a7a211e7:bbd99f418025aae8160920e5de69cc6a8e593619:3bca4a1c5655bd4aa0e86257f4f7789ac46c34f6:f275112f3dbe64d5509430a34457b90e6792bd767beb2f9695d8a2b97c96e013:38df308e5c0cbcb8bcaab0f5603ee01d541bbf46dfda6b7721186db201b6337a:05a0504b7dac16aafe88156d3354ccd5fce444dcc1631feec42d57712d422f0e"
});
// Exact pre-rename v3 pins: reconciliation only, never authorize a new legacy Reel.
export const PRE_RENAME_APPROVAL_KEYS=Object.freeze({
  "nursing-carousel": "805a02be1de2ae81efdad40277215912fa5e7e69:9766cdc595d6df05359acd52243162776fd08dea:3bca4a1c5655bd4aa0e86257f4f7789ac46c34f6:852599c1f24904e1b6018edc472f93d7b3e60bd05921d8b1b31d666766c0e125:f36e687197de7a50c7233d322b0a677b4d8935437882b43289c0b5c717e359fc:01e8ad04f8d6e25681ba5990985b88874b363db38fc6a9ff6539bae9261f0799:817d0a411dcfac8d58ea85d47e9f76cec965005e2d660039531e26c36c534b01:1569c761dba7fcdf90439d2da47bf0908d18edefeaf044b5577e762cd56173da:9e20cda37284187090cf8dbcb60fda1172a0743dc17832da84bc90fa72c442bf",
  "nursing-reel": "5372392e93b73e96f8ac59796ee6145351621c6b:86093532a0fcd0052470825b8f540fcaae3f447e:3bca4a1c5655bd4aa0e86257f4f7789ac46c34f6:852599c1f24904e1b6018edc472f93d7b3e60bd05921d8b1b31d666766c0e125:f36e687197de7a50c7233d322b0a677b4d8935437882b43289c0b5c717e359fc:01e8ad04f8d6e25681ba5990985b88874b363db38fc6a9ff6539bae9261f0799:817d0a411dcfac8d58ea85d47e9f76cec965005e2d660039531e26c36c534b01:1569c761dba7fcdf90439d2da47bf0908d18edefeaf044b5577e762cd56173da:9e20cda37284187090cf8dbcb60fda1172a0743dc17832da84bc90fa72c442bf",
  "exams": "8292940dea6058556451fe6a6f62565e1dff12cd:12886b23be2b605ec1d1a4258aeeb43dccbf1fe7:3bca4a1c5655bd4aa0e86257f4f7789ac46c34f6:244e0976547f65b92f52767e7733d85e89c058dd598caf1c98fdee71914e91db:6d5aab7d3287abe7ee9b10683367dcd8f952b1320d858065db591ef5f394f641:05a0504b7dac16aafe88156d3354ccd5fce444dcc1631feec42d57712d422f0e:c7f0a5c071d56d9a479e5ab7fc0e28f60545b8fdf9eb40307713b3d12a2d6227:9e20cda37284187090cf8dbcb60fda1172a0743dc17832da84bc90fa72c442bf"
});
export const approvedPriorKey=(slot,key)=>key===approvalKey(slot.route)||key===PRE_RENAME_APPROVAL_KEYS[slot.route.id]||key===QUALITY_HOLD_APPROVAL_KEYS[slot.route.id]||(slot.day<QUALITY_HOLD_DAY&&key===PRE_QUALITY_HOLD_APPROVAL_KEYS[slot.route.id])||(slot.day<THREE_REELS_CUTOVER_DAY&&key===MIDDLE_APPROVAL_KEYS[slot.route.id])||(slot.day<SCHEDULE_CUTOVER_DAY&&key===LEGACY_APPROVAL_KEYS[slot.route.id]);
export class Closed extends Error {
  constructor(code) { super(code); this.code=code; }
}
const fail=code=>{throw new Closed(code);};
const enc=encodeURIComponent;
const repoPath="/repos/"+REPO;
const ts=x=>typeof x==="string" && Number.isFinite(Date.parse(x))?Date.parse(x):NaN;
export class GitHub {
  // Native Workers fetch requires the global receiver. A stored bare function
  // called as this.fetcher would receive the GitHub instance instead.
  constructor(token,fetcher=(...args)=>globalThis.fetch(...args)) {
    if(typeof token!=="string" || !token.trim() || /\s/.test(token)) fail("token-not-configured");
    this.token=token; this.fetcher=fetcher; this.calls=0;
  }
  async request(path,{method="GET",body,raw=false,plain=false}={}) {
    if (typeof path!=="string" || !path.startsWith("/") || path.startsWith("//")) fail("invalid-path");
    if(++this.calls>48)fail("github-request-budget");
    const controller=new AbortController();
    const timer=setTimeout(()=>controller.abort(),12_000);
    let stage="transport";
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
        if(response.status===404)fail("github-read-not-found");
        if(response.status>=500&&response.status<=599)fail("github-read-server-error");
        fail("github-read-unavailable");
      }
      stage="response";
      if(!response.body) fail("github-empty-response");
      const reader=response.body.getReader();
      const dec=new TextDecoder("utf-8",{fatal:true});
      let length=0, text="";
      for(;;) {
        const {value,done}=await reader.read();
        if(done)break;
        length+=value.byteLength;
        if(length>MAX_JSON) { await reader.cancel(); fail("response-too-large"); }
        stage="decode";text+=dec.decode(value,{stream:true});stage="response";
      }
      stage="decode";text+=dec.decode();
      stage="parse";const value=plain?text:JSON.parse(text);
      stage="response";return {value,next:/rel="next"/.test(response.headers.get("link")??"")};
    } catch(e) {
      if(e instanceof Closed) throw e;
      // Fixed classifications only; never log exception text, URL, body or token.
      fail(method==="POST"?"comment-response-unconfirmed":stage==="transport"?"github-read-transport":stage==="decode"?"github-read-invalid-utf8":stage==="parse"?"github-read-invalid-json":"github-read-response-failed");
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
  async variables(slot,now) {
    const route=slot.route;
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
    if(voiceRequired(slot,now)){
      const ready=route.account==="nursing"?vars.get("IG_VOICE_FREE_TIER_VERIFIED")==="true"&&vars.get("IG_VOICE_PROJECT_ISOLATED")==="true"&&vars.get("IG_API_VERSION")==="v27.0":
        vars.get("EXAMS_VOICE_ENABLED")==="true"&&vars.get("EXAMS_VOICE_FREE_TIER_VERIFIED")==="true"&&vars.get("EXAMS_VOICE_PROJECT_ISOLATED")==="true"&&(vars.get("EXAMS_IG_API_VERSION")||vars.get("IG_API_VERSION"))==="v27.0";
      if(!ready)fail("voice-config-pending");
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
  async comments(slot,prior=null,proof=null) {
    // Old nominal slots can accumulate a large history. Bound each read and
    // fail closed on truncation, never assume a missing comment.
    const since=new Date(slot.nominal-slot.hour*60*60_000).toISOString();
    const matching=[];
    const ids=prior?.commentIds??(prior?.commentId?[prior.commentId]:[]);
    let next=true;
    for(let page=1;next&&page<=3;page++){
      const res=await this.request(repoPath+"/issues/"+slot.route.issue+"/comments?per_page=100&page="+page+"&since="+enc(since));
      next=res.next;
      if(!Array.isArray(res.value)||res.value.length>100)fail("comment-history-invalid");
      for(const c of res.value) {
        if(!object(c)||!Number.isSafeInteger(c.id)||typeof c.body!=="string"||
           !Number.isFinite(ts(c.created_at))||!Number.isFinite(ts(c.updated_at))||!object(c.user))fail("comment-history-invalid");
        if(c.user.id!==OWNER_ID||c.user.login!==OWNER||c.author_association!=="OWNER")continue;
        if(c.updated_at!==c.created_at&&(c.body===slot.command||ids.includes(c.id)))fail("owner-comment-edited");
        if(c.body===slot.command)matching.push(c);
      }
    }
    if(next)fail("comment-history-incomplete");
    if(!matching.length){if(prior?.commentId)fail("owner-recovery-comment-missing");return null}
    // A confirmed previous POST may be retried only when its exact comment
    // ID and all earlier confirmed retry IDs match the authoritative history.
    // A manually created or pre-v3 comment is deliberately not auto-replayed.
    if(!ids.length)fail("owner-recovery-already-requested");
    if(matching.length!==ids.length||new Set(matching.map(c=>c.id)).size!==ids.length||
       matching.some(c=>!ids.includes(c.id)))fail("retry-comment-history-mismatch");
    const latest=matching.find(c=>c.id===prior.commentId);
    if(!latest)fail("owner-recovery-already-requested");
    if(proof){if(proof.commentId!==latest.id||proof.created!==latest.created_at)fail("owner-recovery-changed");return proof}
    return this.retryProof(slot,latest,prior);
  }
  async retryProof(slot,comment,prior){
    if(!isSha(prior?.approvedMain)||prior?.contractVersion!==3||!approvedPriorKey(slot,prior?.approvalKey))fail("retry-original-contract-unconfirmed");
    // The v3 run-name is generated from the immutable numeric GitHub comment
    // ID; do not infer linkage from creation time alone or a generic failure.
    const created=ts(comment.created_at);
    const range=new Date(created-60_000).toISOString()+".."+new Date(created+24*60*60_000).toISOString();
    const {value,next}=await this.request(repoPath+"/actions/workflows/"+enc(slot.route.workflow)+
      "/runs?branch=main&event=issue_comment&per_page=100&created="+enc(range));
    if(next||!object(value)||!Array.isArray(value.workflow_runs)||value.total_count!==value.workflow_runs.length)fail("retry-history-incomplete");
    const matches=value.workflow_runs.filter(run=>run.display_title==="Owner comment "+comment.id);
    if(matches.length!==1)fail("retry-run-unconfirmed");
    const run=matches[0];
    if(run.head_sha!==prior.approvedMain||run.event!=="issue_comment"||run.head_branch!=="main"||run.run_attempt!==1||run.status!=="completed"||
       !Number.isSafeInteger(run.id)||!Number.isSafeInteger(run.workflow_id)||ts(run.created_at)<created-60_000||
       !["failure","cancelled","timed_out","skipped"].includes(run.conclusion))fail("retry-run-not-proven-failed");
    const jobs=await this.request(repoPath+"/actions/runs/"+run.id+"/jobs?filter=latest&per_page=100");
    if(jobs.next||!object(jobs.value)||!Array.isArray(jobs.value.jobs)||jobs.value.total_count!==jobs.value.jobs.length)fail("retry-jobs-incomplete");
    const publish=jobs.value.jobs.filter(job=>job.name==="publish");
    if(publish.length!==1||publish[0].status!=="completed"||
       !["skipped","failure","cancelled","timed_out"].includes(publish[0].conclusion))fail("retry-publish-not-proven-failed");
    // The exact pinned publisher requires durable reservation and intent
    // before any Meta publication. Snapshot independently requires missing ledger.
    return {commentId:comment.id,created:comment.created_at,runId:run.id,workflowId:run.workflow_id,head:run.head_sha};
  }
  async activeRuns(workflowIds){
    // Query repository-wide active statuses without a creation-date cutoff.
    // This catches an older queued/waiting/requested publisher; filter only
    // exact pinned relevant workflow IDs, main, schedule/issue_comment.
    const statuses=["queued","in_progress","waiting","pending","requested"];
    await Promise.all(statuses.map(async status=>{
      let seen=0,total=null,next=true;
      for(let page=1;next&&page<=2;page++){
        const response=await this.request(repoPath+"/actions/runs?branch=main&status="+status+"&per_page=100&page="+page);
        const value=response.value;next=response.next;
        if(!object(value)||!Array.isArray(value.workflow_runs)||!Number.isSafeInteger(value.total_count)||
           value.total_count<0||value.total_count>200||value.workflow_runs.length>100||
           (total!==null&&total!==value.total_count))fail("active-workflow-history-incomplete");
        total=value.total_count;seen+=value.workflow_runs.length;
        for(const run of value.workflow_runs){
          if(!object(run)||!Number.isSafeInteger(run.workflow_id))fail("active-workflow-history-invalid");
          if(!workflowIds.includes(run.workflow_id))continue;
          if(!Number.isSafeInteger(run.id)||run.head_branch!=="main"||typeof run.event!=="string"||typeof run.status!=="string")
            fail("active-workflow-history-invalid");
          if(["schedule","issue_comment"].includes(run.event)&&run.status!=="completed")fail("publisher-active");
        }
      }
      if(next||seen!==total)fail("active-workflow-history-incomplete");
    }));
  }
  async runs(route,workflowId,slot){
    // Only the nominal interval can produce this slot via the unchanged
    // native cron gate. Active-run checks above are independent of this bound.
    const range=new Date(slot.nominal-60_000).toISOString()+".."+new Date(slot.nominal+(slot.publishWindow+20)*60_000).toISOString();
    const {value,next}=await this.request(repoPath+"/actions/workflows/"+enc(route.workflow)+
       "/runs?branch=main&event=schedule&per_page=100&created="+enc(range));
    if(next||!object(value)||!Array.isArray(value.workflow_runs)||value.total_count!==value.workflow_runs.length||value.workflow_runs.length>=100)
      fail("workflow-history-incomplete");
    const result=[];
    for(const run of value.workflow_runs){
      if(!object(run)||!Number.isSafeInteger(run.id)||run.workflow_id!==workflowId||run.head_branch!=="main"||
         run.event!=="schedule"||!Number.isFinite(ts(run.created_at))||!Number.isSafeInteger(run.run_attempt))fail("workflow-history-invalid");
      if(run.status!=="completed")fail("publisher-active");
      if(!["success","failure","cancelled","timed_out","skipped","neutral","action_required","stale"].includes(run.conclusion))
        fail("workflow-result-unknown");
      // Fail closed if provider returned a run outside the requested range.
      if(ts(run.created_at)<slot.nominal-60_000||ts(run.created_at)>slot.nominal+(slot.publishWindow+20)*60_000)fail("workflow-history-invalid");
      result.push(run);
    }
    return result;
  }
  async verifyContracts(account,head) {
    await this.pin("social_carousel/manual_publish_event.py",HELPER_SHA,head);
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
      return {route,id};
    }));
    await this.activeRuns(history.map(h=>h.id));
    const selected=history.find(h=>h.route.id===slot.route.id);
    const primary=await this.runs(selected.route,selected.id,slot);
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
  ensurePostBudget(){if(this.calls>46)fail("github-request-budget")}
  async postRecovery(slot,clock=Date.now) {
    this.ensurePostBudget();
    if(qualityHeld(slot,clock()))fail("legacy-reel-quality-hold");
    const {value}=await this.request(repoPath+"/issues/"+slot.route.issue+"/comments",
      {method:"POST",body:{body:slot.command}});
    const stamp=ts(value?.created_at), observed=clock();
    if(!object(value)||!Number.isSafeInteger(value.id)||value.id<=0||value.body!==slot.command||
       value.user?.id!==OWNER_ID||value.user?.login!==OWNER||value.author_association!=="OWNER"||
       value.issue_url!==API+repoPath+"/issues/"+slot.route.issue||
       !Number.isFinite(stamp)||stamp<slot.nominal||stamp>observed+2000||observed-stamp>10*60_000||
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
