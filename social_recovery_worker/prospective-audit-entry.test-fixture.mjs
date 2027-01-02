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
let redirect=false,wrongOwner=false,smokePosts=0,smokeIntent=null;
Date.now=()=>Date.parse("2027-01-02T16:35:00Z");
globalThis.fetch=async (input,options)=>{
 const url=new URL(input),p=decodeURIComponent(url.pathname);calls.push([options.method,p]);
 assert.equal(url.origin,API);assert.equal(options.redirect,"manual");
 if(options.method==="POST"){assert.equal(p,base+"/actions/workflows/777/dispatches");const v=JSON.parse(options.body);assert.equal(v.ref,"main");smokeIntent=JSON.parse(v.inputs.intent);assert.equal(smokeIntent.scope,"prospective-dispatch-smoke");smokePosts++;return json({workflow_run_id:7777,run_url:API+base+"/actions/runs/7777"});}
 assert.equal(options.method,"GET");assert.equal(options.body,undefined);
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
 if(rest==="/actions/workflows/prospective-dispatch-smoke.yml")return json({path:".github/workflows/prospective-dispatch-smoke.yml",state:"active",id:777});
 if(rest==="/actions/runs/7777")return json({id:7777,workflow_id:777,event:"workflow_dispatch",head_branch:"main",repository:{id:REPO_ID},actor:{id:OWNER_ID},run_attempt:1,head_sha:main,display_title:"Prospective "+smokeIntent.request_id,status:"completed",conclusion:"success"});
 const route=ROUTES.find(r=>rest==="/actions/workflows/"+r.workflow);
 if(route)return json({path:".github/workflows/"+route.workflow,state:"active",id:ROUTES.indexOf(route)+1});
 if(rest.startsWith("/contents/")){
   const rel=rest.slice(10),bytes=readFileSync(join(root,rel));
   if(options.headers.accept==="application/vnd.github.raw+json")return new Response(bytes,{status:200});
   return json({type:"file",path:rel,sha:createHash("sha1").update("blob "+bytes.length+"\0").update(bytes).digest("hex")});
 }
 throw Error("unexpected synthetic route "+rest);
};
const badStorage=new Proxy({},{get(){throw Error("ordinary audit durable storage access forbidden");}});
class SmokeStorage{constructor(){this.data=new Map()}async get(k){return structuredClone(this.data.get(k))}async put(k,v){this.data.set(k,structuredClone(v))}async sync(){}async transaction(fn){return fn(this)}}
const smokeStore=new SmokeStorage(),coordinators=new Map(),env={GH_RECOVERY_TOKEN:"fake-read-only",RECOVERY_ARMED:"true"};
env.RECOVERY_COORDINATOR={idFromName:name=>name,get:name=>({fetch:(url,opts)=>{const ctx={storage:name.startsWith("dispatch-smoke-v1:")?smokeStore:badStorage};const c=coordinators.get(name)??new RecoveryCoordinator(ctx,env);coordinators.set(name,c);return c.fetch(new Request(url,opts));}})};
const natural=()=>worker.scheduled({cron:"*/5 * * * *",scheduledTime:Date.now()},env);
let results=await natural();assert.equal(results.length,3);
for(const row of results.slice(0,2)){assert.equal(row.mode,"audit-only");assert.equal(row.githubWrites,false);assert.equal(row.durableWrites,false);assert.equal(row.status,"audit-read-ok");}
assert.equal(results[2].status,"smoke-dispatch-accepted");assert.equal(smokePosts,1);assert.equal((await natural())[2].status,"smoke-verified");assert.equal((await natural())[2].status,"smoke-verified");assert.equal(smokePosts,1);
assert.equal(calls.filter(([method])=>method==="POST").length,1);
redirect=true;results=await natural();assert.ok(results.slice(0,2).every(r=>r.status==="github-read-unavailable"&&r.githubWrites===false&&r.durableWrites===false));
assert.equal(results[2].status,"smoke-verified");assert.equal(smokePosts,1);
assert.equal((await worker.fetch()).status,404);
console.log("Actual candidate scheduled entrypoint: ordinary audits GET-only and one harmless smoke POST, repeat ticks do not dispatch again.");
