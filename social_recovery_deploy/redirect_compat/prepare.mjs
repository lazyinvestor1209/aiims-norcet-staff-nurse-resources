// Evidence-only. No Cloudflare/GitHub API, no credentials or deployment.
import assert from "node:assert/strict";
import {createHash} from "node:crypto";
import {readFileSync,writeFileSync,copyFileSync,mkdirSync,existsSync} from "node:fs";
import {resolve,join,dirname} from "node:path";
import {fileURLToPath} from "node:url";
import {execFileSync} from "node:child_process";
const ROOT="2d35d1fe0d164ee6d0bf615fefc46342c7b43c0c";
const ROOT_FILES=Object.freeze({
 "audit.mjs":"c5a6788bd401e17e1b0a5a8112893f55c5a6b376",
 "contract.mjs":"fe24280720cca2f72dac2858733a2d4d1977c19d",
 "github.mjs":"7c479c04d8dc39342296c88f4e3a836e74159603",
 "ledger.mjs":"a14739662969c096f9c41e66fffc671b98d14592",
 "registry.mjs":"9e0b0e0cc3bdea2cd49c2d5701de04a057167bb1",
 "worker.mjs":"68f536f0e811c53221d61d117aa455551b8ea99f",
 "wrangler.toml":"6778f8cf11dfd3f2c33d0e8c04425b61cb137c0d",
 "worker.test.mjs":"e012d73fb70f81c707bb222ffc3a1bded8dbce10"
});
function hash(b){return createHash("sha1").update("blob "+b.length+"\0").update(b).digest("hex")}
function one(s,from,to){assert.equal(s.split(from).length,2,"exact single patch location");return s.replace(from,to)}
const [baseArg,outputArg]=process.argv.slice(2);
assert(baseArg&&outputArg,"historical checkout and fresh output path required");
const base=resolve(baseArg),output=resolve(outputArg),src=join(base,"social_recovery_worker"),self=dirname(fileURLToPath(import.meta.url));
assert.equal(execFileSync("git",["-C",base,"rev-parse","HEAD"],{encoding:"utf8"}).trim(),ROOT);
assert(!existsSync(output),"fresh output path required");
const files=Object.fromEntries(Object.entries(ROOT_FILES).map(([name,sha])=>{const bytes=readFileSync(join(src,name));assert.equal(hash(bytes),sha,name+" historical blob pin");return [name,bytes]}));
const raw=files["github.mjs"].toString("utf8");
const fixed=Buffer.from(one(raw,'method,redirect:"error",signal:', 'method,redirect:"manual",signal:'),"utf8");
assert.equal(one(fixed.toString("utf8"),'method,redirect:"manual",signal:', 'method,redirect:"error",signal:'),raw,"reversible single-token replacement");
const config=files["wrangler.toml"].toString("utf8");
assert.match(config,/^compatibility_date = "2026-01-01"$/m);
assert.doesNotMatch(config,/compatibility_flags|RECOVERY_ARMED|fetch_redirect_error/);
assert.match(files["audit.mjs"].toString("utf8"),/async postRecovery\(\)\{throw new Closed\("audit-http-write-disabled"\)\}/);
assert.match(files["worker.mjs"].toString("utf8"),/github=new AuditGitHub\(this.env.GH_RECOVERY_TOKEN\)/);
mkdirSync(output,{recursive:true});
for(const [name,bytes] of Object.entries(files))if(name!=="worker.test.mjs")writeFileSync(join(output,name),name==="github.mjs"?fixed:bytes,{flag:"wx"});
// Test-only original and fixture copies never belong to deployed module set.
writeFileSync(join(output,"github-original.mjs"),files["github.mjs"],{flag:"wx"});
for(const name of ["runtime-test.mjs","fixture-origin.mjs","runtime.capnp"])copyFileSync(join(self,name),join(output,name));
const tests=one(files["worker.test.mjs"].toString("utf8"),'assert.equal(init.redirect,"error");','assert.equal(init.redirect,"manual");');
// Run the complete old fixture in disposable checkout to preserve its relative source reads.
writeFileSync(join(src,"github.mjs"),fixed);
writeFileSync(join(src,"worker.test.mjs"),tests);
const pins=Object.fromEntries(Object.keys(files).filter(x=>x!=="worker.test.mjs").map(name=>[name,name==="github.mjs"?hash(fixed):hash(files[name])]));
console.log(JSON.stringify({historicalSource:ROOT,compatibilityDate:"2026-01-01",redirectMode:"manual",changedProductionFiles:["github.mjs"],pins,held:true,deployAuthorized:false}));
