'use strict';
// The first reviewed release stays immutable. The next registry is an
// append-only bounded cohort, not a rewrite of the first two proof banks.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),{createHash}=require('node:crypto');
const adapter=require('./canonical-adapter.cjs');
const dir=path.resolve(__dirname,'../../../content/nursing');
const sha=b=>createHash('sha256').update(b).digest('hex');
const read=name=>{const bytes=fs.readFileSync(path.join(dir,name));return {bytes,value:JSON.parse(bytes.toString('utf8'))}};
const firstIds=Object.freeze([
 'nursing:anatomy-physiology:body-organization-homeostasis:v1',
 'nursing:endocrine:medullary-anaplastic-thyroid:v1'
]);
const third=Object.freeze({
 bankId:'nursing:anatomy-physiology:cell-biology-membrane-transport:v1',
 path:'Chapters/Anatomy-and-Physiology/MCQs/02-Cell-Biology-and-Membrane-Transport-20-MCQs.md',
 commit:'778af9d226a92f75b217cf72137d1d9548edcb57',
 blob:'1492aa7d0ac0645f221086aef616fda2f6d0bfd1',
 sourceSha256:'0faba2a8c6d32fd6b586f3762823d868f7a3be0b0fa1e54bb26a5872194e1592',
 bankSha256:'817ee0b2d798215a837a47af335595efa8161998d5eed485ec5e61f514309456',
 signature:'3437ec23-20'
});
const ids=Object.freeze([...firstIds,third.bankId]);
function validateRelease(release,manifestBytes,expected){
 assert.deepEqual(Object.keys(release).sort(),['enabledBankIds','kind','legacyFallback','manifestSha256','schema','state']);
 assert.equal(release.schema,1);assert.equal(release.kind,'nursing-json-first-release');assert.equal(release.state,'enabled-after-reviewed-runtime-build');
 assert.equal(release.legacyFallback,'exact-reviewed-source-digest');assert.deepEqual(release.enabledBankIds,expected);
 assert.equal(release.manifestSha256,sha(manifestBytes));
}
function loadCohort(){
 const old=read('manifest.json'),oldRelease=read('release-v1.json');
 assert.equal(sha(old.bytes),'80fa1e6b4c21471cb132d389df8394c2a7e86c26365714f8a003ee8e14e64443','Previous candidate proof bytes changed');
 assert.equal(sha(oldRelease.bytes),'e7435d91cebcc90c271c57772984eba27fd27870ea2dea83b1945ce4b4c61d9b','Previous release bytes changed');
 adapter.validateRegistry(old.value);validateRelease(oldRelease.value,old.bytes,firstIds);
 assert.deepEqual(old.value.candidateBankIds,firstIds);
 const current=read('manifest-v2.json'),nextRelease=read('release-v2.json');
 const registry=adapter.validateRegistry(current.value),release=nextRelease.value;
 validateRelease(release,current.bytes,ids);
 assert.deepEqual(registry.candidateBankIds,ids);
 assert.deepEqual(registry.banks.slice(0,firstIds.length),old.value.banks,'Previous bank pins changed');
 const row=registry.banks[firstIds.length];
 assert.equal(row.bankId,third.bankId);assert.equal(row.legacyPath,third.path);assert.equal(row.sha256,third.bankSha256);
 assert.equal(row.signature,third.signature);assert.equal(row.scoreable,20);assert.equal(row.slots,20);
 return {registry,release,third};
}
module.exports={loadCohort};
