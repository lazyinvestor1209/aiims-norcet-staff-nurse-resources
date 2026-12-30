import {CONTRACTS,contractDigest,CONTRACT_VERSION} from "./contract.mjs";
import test from "node:test";
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {createHash} from "node:crypto";
import {ROUTES,HELPER_SHA} from "./registry.mjs";
const file=path=>readFileSync(new URL("../"+path,import.meta.url));
const blob=bytes=>createHash("sha1").update(Buffer.from("blob "+bytes.length+"\0")).update(bytes).digest("hex");
test("registry pins the exact existing workflow and event gate blobs, with schedule parity",()=>{
  assert.equal(blob(file("social_carousel/manual_publish_event.py")),HELPER_SHA);
  for(const r of ROUTES){
    const workflow=file(".github/workflows/"+r.workflow),gate=file(r.gate);
    assert.equal(blob(workflow),r.workflowSha,r.id+" workflow drift");
    assert.equal(blob(gate),r.gateSha,r.id+" gate drift");
    const crons=[...workflow.toString().matchAll(/^\s*- cron: '([^']+)'\s*$/gm)].map(m=>m[1]);
    const hours=crons.map(cron=>{
      const match=/^30 (\d{1,2}) \* \* \*$/.exec(cron);
      assert.ok(match,"Unexpected primary cron "+cron);
      return (Number(match[1])+6)%24;
    });
    assert.deepEqual(hours,r.hours);
  }
});
test("Worker configuration has one Cron, no public hostname, free SQLite object",()=>{
  const toml=file("social_recovery_worker/wrangler.toml").toString();
  assert.match(toml,/workers_dev = false/);
  assert.match(toml,/preview_urls = false/);
  assert.match(toml,/crons = \["\*\/5 \* \* \* \*"\]/);
  assert.match(toml,/new_sqlite_classes = \["RecoveryCoordinator"\]/);
  assert.doesNotMatch(toml,/RECOVERY_ARMED\s*=/);
});

test("versioned publisher recovery contracts match exact reviewed ledger/key/write-ahead logic",async()=>{
  assert.equal(CONTRACT_VERSION,3);
  for(const [path,contract] of Object.entries(CONTRACTS)){
    const source=file(path).toString("utf8");
    assert.equal(await contractDigest(path,source),contract.digest,path+" recovery contract drift");
    assert.equal(await contractDigest(path,source+"\n\ndef unrelated_content_renderer():\n    return 'new content'\n"),contract.digest,path+" unrelated content");
  }
});

test("identity contract pins immutable IDs, approved old/new aliases and direct verification logic",async()=>{
  for(const [path,from,to] of [
    ["social_carousel/nursing_brand.py",'ACCOUNT_ID = "17841425951616122"','ACCOUNT_ID = "999"'],
    ["social_exams/branding.py",'RENAMED_ACCOUNT="justmockai.exams"','RENAMED_ACCOUNT="justmockai.nursing"'],
    ["social_carousel/publisher.py",'name=nursing.confirmed_username(result.get("id",""),result.get("username"))','name=result.get("username")'],
    ["social_exams/publish.py",'if str(result.get("id",""))!=user or not permitted_username(user,name):','if False:']
  ]){
    const source=file(path).toString("utf8");assert.ok(source.includes(from),path);
    const changed=source.replace(from,to);
    // A changed pinned constant throws; a method change must yield a changed digest.
    let mismatch=false;
    try{ mismatch=await contractDigest(path,changed)!==CONTRACTS[path].digest; }
    catch { mismatch=true; }
    assert.ok(mismatch,path+" unsafe identity drift must fail closed");
  }
});
