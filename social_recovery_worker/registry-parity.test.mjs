import {CONTRACTS,contractDigest,CONTRACT_VERSION} from "./contract.mjs";
import test from "node:test";
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {createHash} from "node:crypto";
import {ROUTES} from "./registry.mjs";
const file=path=>readFileSync(new URL("../"+path,import.meta.url));
const blob=bytes=>createHash("sha1").update(Buffer.from("blob "+bytes.length+"\0")).update(bytes).digest("hex");
test("registry pins the exact existing workflow and event gate blobs, with schedule parity",()=>{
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
  assert.equal(CONTRACT_VERSION,1);
  for(const [path,contract] of Object.entries(CONTRACTS)){
    const source=file(path).toString("utf8");
    assert.equal(await contractDigest(path,source),contract.digest,path+" recovery contract drift");
    assert.equal(await contractDigest(path,source+"\n\ndef unrelated_content_renderer():\n    return 'new content'\n"),contract.digest,path+" unrelated content");
  }
});
