// Combined candidate: real inherited read-only entrypoint, entirely local synthetic API.
import assert from "node:assert/strict";
import {pathToFileURL} from "node:url";
import {readFileSync} from "node:fs";
import {join} from "node:path";
import {createHash} from "node:crypto";
const [dir,root]=process.argv.slice(2);
const {default:worker,RecoveryCoordinator}=await import(pathToFileURL(join(dir,"worker.mjs")));
const {AuditGitHub}=await import(pathToFileURL(join(dir,"audit.mjs")));
const {REPO,REPO_ID,OWNER,OWNER_ID,ASSET_IDS,ROUTES}=await import(pathToFileURL(join(dir,"registry.mjs")));
const API="https://api.github.com",base="/repos/"+REPO,main="a".repeat(40),nursing="b".repeat(40),exams="c".repeat(40);
assert.equal(REPO,"lazyinvestor1209/test-ai-platform");
const who={id:OWNER_ID,login:OWNER},calls=[];
const json=x=>new Response(JSON.stringify(x),{status:200});
let redirect=false,wrongOwner=false;
globalThis.fetch=async (input,options)=>{
 const url=new URL(input),p=decodeURIComponent(url.pathname);calls.push([options.method,p]);
 assert.equal(url.origin,API);assert.equal(options.method,"GET");assert.equal(options.redirect,"manual");assert.equal(options.body,undefined);
 if(p==="/user")return json(who);
 if(p===base)return redirect?new Response("",{status:301,headers:{location:API+"/repos/attacker/fake"}}):json({id:REPO_ID,full_name:REPO,owner:wrongOwner?{id:1}:who,default_branch:"main",archived:false,fork:false,disabled:false});
 assert.ok(p.startsWith(base+"/"));
 const rest=p.slice(base.length);
 if(rest.startsWith("/git/ref/heads/")){const branch=rest.slice(15);return json({ref:"refs/heads/"+branch,object:{type:"commit",sha:branch==="main"?main:branch.includes("exams")?exams:nursing}});}
 if(rest==="/contents/ledger.json")return json({version:1,slots:{},used_ids:[],used_stems:[],account:"sarkaripe.exams"});
 if(rest==="/actions/variables"){const values={IG_USER_ID:ASSET_IDS.nursing,IG_PUBLISH_ENABLED:"true",IG_REEL_PUBLISH_ENABLED:"true",EXAMS_IG_PUBLISH_ENABLED:"true",EXAMS_IG_TOKEN_SOURCE:"dedicated",EXAMS_IG_USER_ID:ASSET_IDS.exams};return json({total_count:Object.keys(values).length,variables:Object.entries(values).map(([name,value])=>({name,value}))});}
 const issue=/^\/issues\/(\d+)$/.exec(rest);if(issue)return json({number:Number(issue[1]),state:"open",locked:true,repository_url:API+base});
 if(/^\/issues\/\d+\/comments$/.test(rest))return json([]);
 if(/^\/actions\/workflows\/.+\/runs$/.test(rest))return json({total_count:0,workflow_runs:[]});
 const route=ROUTES.find(r=>rest==="/actions/workflows/"+r.workflow);
 if(route)return json({path:".github/workflows/"+route.workflow,state:"active",id:ROUTES.indexOf(route)+1});
 if(rest.startsWith("/contents/")){
   const rel=rest.slice(10),bytes=readFileSync(join(root,rel));
   if(options.headers.accept==="application/vnd.github.raw+json")return new Response(bytes,{status:200});
   return json({type:"file",path:rel,sha:createHash("sha1").update("blob "+bytes.length+"\0").update(bytes).digest("hex")});
 }
 throw Error("unexpected synthetic route "+rest);
};
const badStorage=new Proxy({},{get(){throw Error("durable storage access forbidden");}});
const coordinators=new Map(),env={GH_RECOVERY_TOKEN:"fake-read-only",RECOVERY_ARMED:"true"};
env.RECOVERY_COORDINATOR={idFromName:name=>name,get:name=>({fetch:(url,opts)=>{const c=coordinators.get(name)??new RecoveryCoordinator({storage:badStorage},env);coordinators.set(name,c);return c.fetch(new Request(url,opts));}})};
const natural=()=>worker.scheduled({cron:"*/5 * * * *",scheduledTime:Date.now()},env);
let results=await natural();assert.equal(results.length,2);
for(const row of results){assert.equal(row.mode,"audit-only");assert.equal(row.githubWrites,false);assert.equal(row.durableWrites,false);assert.equal(row.status,"audit-read-ok");}
assert.ok(calls.length>20);assert.ok(calls.every(([method])=>method==="GET"));
const gh=new AuditGitHub("fake",{});
await assert.rejects(()=>gh.request(base+"/issues/1148/comments",{method:"POST",body:{}}),/audit-http-write-disabled/);
await assert.rejects(()=>gh.postRecovery(),/audit-http-write-disabled/);
redirect=true;results=await natural();assert.ok(results.every(r=>r.status==="github-read-unavailable"&&r.githubWrites===false&&r.durableWrites===false));redirect=false;
wrongOwner=true;results=await natural();assert.ok(results.every(r=>r.status==="owner-or-repository-mismatch"&&r.githubWrites===false&&r.durableWrites===false));
assert.ok(calls.every(([method,p])=>method==="GET"&&!p.includes("attacker/")&&!p.includes("aiims-norcet-staff-nurse-resources")));
console.log("Read-only candidate natural cron fixture passed; no network/storage writes.");
