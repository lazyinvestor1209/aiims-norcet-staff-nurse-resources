import test from "node:test";
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {join} from "node:path";
import {gate,TailSession,tailUrl,safeRow,safeSmokeRow,projectEvent,paired,verifyCf,verifyModulePins,auditReceiptOk,exitAfterFlush,ACCOUNT,WORKER,VERSION,DEPLOYMENT,MODULE_PINS} from "./observe_harmless_dispatch_smoke_cron.mjs";
const NOW=Date.parse("2027-01-02T02:35:00Z"), ID="a".repeat(32), URL="wss://tail.developers.workers.dev/"+ID;
const OWNER={id:360935507,login:"lazyinvestor1209"};
const REPO="lazyinvestor1209/test-ai-platform";
const env={GITHUB_EVENT_NAME:"issue_comment",GITHUB_REPOSITORY:REPO,GITHUB_REPOSITORY_ID:"1471139370",GITHUB_REPOSITORY_OWNER_ID:"360935507",GITHUB_REF:"refs/heads/main",GITHUB_ACTOR:OWNER.login,GITHUB_ACTOR_ID:String(OWNER.id),GITHUB_TRIGGERING_ACTOR:OWNER.login,GITHUB_RUN_ATTEMPT:"1",GITHUB_WORKFLOW_REF:REPO+"/.github/workflows/observe-harmless-dispatch-smoke-cron.yml@refs/heads/main",GITHUB_SHA:"b".repeat(40)};
const event={action:"created",repository:{id:1471139370,full_name:REPO,default_branch:"main",owner:OWNER},sender:OWNER,issue:{number:1148,id:7441028952,locked:true,state:"open",user:OWNER},comment:{id:10,body:"observe-harmless-dispatch-smoke-d0bc93d9-cron-once",user:OWNER,author_association:"OWNER",created_at:"2027-01-02T02:34:00Z",updated_at:"2027-01-02T02:34:00Z"}};
const response=(url,value,status=200)=>({url,status,body:new Response(JSON.stringify(value)).body});
const row=(account,status="audit-read-ok")=>({account,mode:"audit-only",githubWrites:false,durableWrites:false,status,githubReadsTotal:12,audit:{checkedRoutes:account==="nursing"?2:1}});
test("exact owner locked event first attempt",()=>{
 assert.equal(gate(env,event,NOW).id,10);
 for(const k of Object.keys(env))assert.throws(()=>gate({...env,[k]:"invalid"},event,NOW));
 assert.throws(()=>gate(env,{...event,issue:{...event.issue,locked:false}},NOW));
 assert.throws(()=>gate(env,{...event,comment:{...event.comment,body:"activate-staged-readonly-watchdog-99100870-once"}},NOW));
 assert.throws(()=>gate(env,event,NOW+31*60000));
});
test("one fixed tail creation, exact cleanup, no replay or broad delete",async()=>{
 const calls=[],cf="https://api.cloudflare.com/client/v4/accounts/"+ACCOUNT+"/workers/scripts/"+WORKER+"/tails";
 const fake=async(url,options)=>{calls.push([url,options.method,options.body]);if(options.method==="POST")return response(url,{success:true,result:{id:ID,url:URL,expires_at:new Date(Date.now()+400000).toISOString()}});return response(url,{success:true})};
 const session=new TailSession("fixture-only-token",fake);
 assert.equal((await session.start()).url,URL);
 await assert.rejects(()=>session.start());
 assert.equal(await session.cleanup(),true);assert.equal(await session.cleanup(),false);
 assert.deepEqual(calls,[[cf,"POST",JSON.stringify({filters:[{scriptVersion:VERSION}]})],[cf+"/"+ID,"DELETE",undefined]]);
});
test("invalid returned URL still deletes only confirmed own ID",async()=>{
 const methods=[];const fake=async(url,opt)=>{methods.push([opt.method,url]);return response(url,opt.method==="POST"?{success:true,result:{id:ID,url:"wss://untrusted.invalid/"+ID,expires_at:new Date(Date.now()+100000).toISOString()}}:{success:true})};
 const s=new TailSession("fixture-only-token",fake);
 await assert.rejects(()=>s.start());assert.equal(await s.cleanup(),true);
 assert.deepEqual(methods.map(x=>x[0]),["POST","DELETE"]);
 assert.ok(methods[1][1].endsWith("/tails/"+ID));
 for(const bad of ["wss://tail.developers.workers.dev/"+ID+"?secret=1","https://tail.developers.workers.dev/"+ID,"wss://tail.developers.workers.dev.evil.invalid/"+ID])assert.throws(()=>tailUrl(ID,bad));
});
test("uncertain create never repeats or deletes unconfirmed ID",async()=>{
 let calls=0;const s=new TailSession("fixture-only-token",async()=>{calls++;throw Error("private-token-like-data")});
 await assert.rejects(()=>s.start());await assert.rejects(()=>s.start());assert.equal(await s.cleanup(),false);assert.equal(calls,1);
});
test("strict audit row projection never exposes arbitrary keys or values",()=>{
 const raw={...row("exams","github-permission-or-rate-limit"),diagnostic:{target:"repository-variables",stage:"http",httpStatus:403,rateLimitHint:"not-reported",secret:"sensitive"},unknown:"private-value",audit:{source:"hidden",checkedRoutes:1}};
 const a=safeRow(JSON.stringify(raw),NOW);
 assert.deepEqual(a.diagnostic,{target:"repository-variables",stage:"http",httpStatus:403,rateLimitHint:"not-reported"});
 assert.ok(!JSON.stringify(a).includes("sensitive")&&!JSON.stringify(a).includes("private-value")&&!JSON.stringify(a).includes("hidden"));
 assert.equal(safeRow({...raw,githubWrites:true},NOW),null);
 assert.equal(safeRow({...raw,account:"other"},NOW),null);
 const u=safeRow({...raw,status:"private-status",diagnostic:{target:"private-target",stage:"http",httpStatus:403,rateLimitHint:"not-reported"}},NOW);
 assert.equal(u.status,"unrecognized-status");assert.equal(u.diagnostic,undefined);
});
test("natural same-cycle cron and two safe private coordinator events",()=>{
 const cron=projectEvent(JSON.stringify({scriptName:WORKER,outcome:"ok",event:{cron:"*/5 * * * *",scheduledTime:NOW},logs:[]}),NOW-1000,NOW+300000);
 const make=(account,t)=>JSON.stringify({scriptName:WORKER,outcome:"ok",event:{request:{method:"POST",url:"https://recovery.internal/scan",headers:{secret:"never-output"}}},logs:[{timestamp:t,message:[JSON.stringify(row(account))]}]});
 const n=projectEvent(make("nursing",NOW+1000),NOW-1000,NOW+300000),e=projectEvent(make("exams",NOW+2000),NOW-1000,NOW+300000),smoke=[{account:"smoke",mode:"harmless-dispatch-smoke",publication:false,status:"dispatch-config-denied",time:NOW+2000}];
 assert.equal(paired(cron.cron,[...n.rows,...e.rows,...smoke]).bothAccountResults,true);
 assert.equal(paired(cron.cron,n.rows),null);
 assert.equal(paired([], [...n.rows,...e.rows]),null);
 assert.equal(paired(cron.cron,[...n.rows,{...e.rows[0],time:NOW+300000}]),null);
 assert.equal(projectEvent(make("exams",NOW+2000).replace("recovery.internal","untrusted.invalid"),NOW-1000,NOW+300000).rows.length,0);
 assert.equal(projectEvent(make("exams",NOW+2000).replace(WORKER,"other-worker"),NOW-1000,NOW+300000).rows.length,0);
 for(const version of [{scriptVersion:"other"},{scriptVersion:{id:"other"}},{scriptVersionId:"other"},{versionId:"other"}])assert.equal(projectEvent(JSON.stringify({...JSON.parse(make("exams",NOW+2000)),...version}),NOW-1000,NOW+300000).rows.length,0);
 assert.equal(projectEvent(JSON.stringify({...JSON.parse(make("exams",NOW+2000)),scriptVersion:{id:VERSION}}),NOW-1000,NOW+300000).rows.length,1);
});
test("exact CF runtime preflight only GET and no-arm check",async()=>{
 const methods=[];const fixtureModules=Object.keys(MODULE_PINS).map(name=>{let raw=readFileSync(join(["registry.mjs","contract.mjs","worker.mjs","prospective-worker.mjs"].includes(name)?process.env.RENAME_SOURCE_DIR:process.env.DIAGNOSTIC_SOURCE_DIR,name==="worker.mjs"?"prospective-audit-entry.mjs":name));if(name==="github.mjs")raw=Buffer.from(raw.toString("utf8").replace('method,redirect:"error",signal:','method,redirect:"manual",signal:'));return {name,content_type:"application/javascript+module",content_base64:raw.toString("base64")}});let bad=false;const fake=async(url,opt)=>{methods.push(opt.method);let result;
 if(url.endsWith("/deployments"))result={deployments:[{id:DEPLOYMENT,versions:[{version_id:VERSION,percentage:100}]}]};
 else if(url.endsWith("/schedules"))result={schedules:[{cron:"*/5 * * * *"}]};
 else if(url.endsWith("/versions/"+VERSION+"?include=modules"))result={id:VERSION,migration_tag:"v1",compatibility_date:"2026-01-01",main_module:"worker.mjs",modules:bad?fixtureModules.map((m,i)=>i===0?{...m,content_base64:Buffer.from("wrong").toString("base64")}:m):fixtureModules,env:{GH_RECOVERY_TOKEN:{type:"secret_text"},RECOVERY_COORDINATOR:{type:"durable_object_namespace",class_name:"RecoveryCoordinator",namespace_id:"fixture-ns"}}};
 else if(url.endsWith("/secrets/GH_RECOVERY_TOKEN"))result={name:"GH_RECOVERY_TOKEN",type:"secret_text"};
 else result={name:WORKER,subdomain:{enabled:false,previews_enabled:false},references:{domains:[]}};
 return response(url,{success:true,result})};
 await verifyCf("fixture-only-token",fake);assert.deepEqual(methods,["GET","GET","GET","GET","GET"]);
 bad=true;await assert.rejects(()=>verifyCf("fixture-only-token",fake),/module-byte-pin-drift/);
 assert.throws(()=>verifyModulePins({main_module:"worker.mjs",modules:fixtureModules.slice(1)}),/module-count-drift/);
});
test("exit waits for already emitted receipt flush",()=>{let done=false,callback;exitAfterFlush(7,(text,cb)=>{assert.equal(text,"");callback=cb},code=>{assert.equal(code,7);done=true});assert.equal(done,false);callback();assert.equal(done,true)});

test("success requires both read-only audits of exact current main and a healthy normal cron",()=>{
 const head="b".repeat(40),rows=[row("nursing"),row("exams")].map(x=>safeRow({...x,audit:{...x.audit,reviewedMain:head}},NOW));
 const receipt={bothAccountResults:true,cronOutcome:"ok",accounts:rows,smoke:{status:"dispatch-config-denied",publication:false}};assert.equal(auditReceiptOk(receipt,head),true);
 assert.equal(auditReceiptOk(receipt,"c".repeat(40)),false);assert.equal(auditReceiptOk({...receipt,cronOutcome:"not-ok-or-unconfirmed"},head),false);
 assert.equal(auditReceiptOk({...receipt,accounts:[rows[0],rows[0]]},head),false);
 assert.equal(auditReceiptOk({...receipt,accounts:[rows[0],{...rows[1],status:"audit-pin-drift"}]},head),false);
});

test("smoke receipt projection is bounded and distinct from normal zero-write account audit",()=>{const v=safeSmokeRow({mode:"harmless-dispatch-smoke",publication:false,status:"dispatch-config-denied",secret:"hidden"},NOW);assert.equal(v.status,"dispatch-config-denied");assert.equal(v.publication,false);assert.equal(v.secret,undefined);assert.equal(safeSmokeRow({mode:"harmless-dispatch-smoke",publication:true,status:"smoke-verified"},NOW),null);});
