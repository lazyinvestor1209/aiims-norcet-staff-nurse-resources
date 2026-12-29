'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const {compose,build,MAX_BYTES,MAX_QUESTIONS}=require('./build-catalog.cjs'),S=require('../../website/ssc-catalog.js');
const root=path.resolve(__dirname,'../..'),base=path.join(root,'content','ssc');
const sha=s=>crypto.createHash('sha256').update(s,'utf8').digest('hex'),json=o=>JSON.stringify(o,null,2)+'\n';
const files={};function walk(d,r=''){for(const item of fs.readdirSync(d,{withFileTypes:true})){const rel=r?r+'/'+item.name:item.name,full=path.join(d,item.name);if(item.isDirectory())walk(full,rel);else files[rel]=fs.readFileSync(full,'utf8')}}walk(base);
const compile=f=>compose({read:p=>f[p],list:()=>Object.keys(f),bytes:s=>Buffer.byteLength(s,'utf8'),sha256:sha,validate:S.validate,catalogCounts:S.catalogCounts});
const raw=compile(files),data=JSON.parse(raw),index=JSON.parse(files['source-index.json']);
assert.equal(compile(files),raw);assert.equal(build(root),raw);assert.equal(fs.readFileSync(path.join(root,'website','ssc-catalog.json'),'utf8'),raw);
if(data.questionCount===340){assert.equal(sha(raw),'befb8ac8dc595b4915957a236fa57ac0d7536f7183680d46f3bc3aa2f4c0d5ad');assert.deepEqual(S.catalogCounts(data),{total:340,practice:140,mock:200,chapters:19,practiceChapters:17,mocks:2});assert.equal(index.questionBatches.length,15);}
if(data.questionCount===440){assert.equal(sha(raw),'9038c2e08465a0e00442a4816f1fd758db2db79e943f5fb16cccaaa9e070b72b');assert.deepEqual(S.catalogCounts(data),{total:440,practice:140,mock:300,chapters:19,practiceChapters:17,mocks:3});assert.equal(index.questionBatches.length,19);assert.equal(index.mockManifests.length,3);}
if(data.questionCount===480){assert.equal(sha(raw),'99cfadd738f0f12507cedfd3f6870733e389146fe4a4bd4f814eea91e2c9d4ae');assert.deepEqual(S.catalogCounts(data),{total:480,practice:180,mock:300,chapters:19,practiceChapters:19,mocks:3});assert.equal(index.questionBatches.length,21);assert.equal(index.mockManifests.length,3);}
if(data.questionCount===580){assert.equal(sha(raw),'e1942c938a1d16026aa49c5b5593cda6b293520cea9b83659810c91c0c3d4e69');assert.deepEqual(S.catalogCounts(data),{total:580,practice:180,mock:400,chapters:19,practiceChapters:19,mocks:4});assert.equal(index.questionBatches.length,25);assert.equal(index.mockManifests.length,4);}
assert.ok(Object.values(files).every(s=>Buffer.byteLength(s,'utf8')<=MAX_BYTES));assert.ok(index.questionBatches.every(ref=>ref.count<=MAX_QUESTIONS));
const broken=(fn,re)=>{const f={...files},i=JSON.parse(f['source-index.json']);fn(f,i);f['source-index.json']=json(i);assert.throws(()=>compile(f),re)};
const replace=(f,ref,fn)=>{const a=JSON.parse(f[ref.path]);fn(a);f[ref.path]=json(a);ref.sha256=sha(f[ref.path])};
const practice=i=>i.questionBatches.filter(r=>r.path.startsWith('practice/')),mocks=i=>i.questionBatches.filter(r=>r.path.startsWith('mocks/'));
broken((f,i)=>{i.questionBatches.push({...i.questionBatches[0]})},/repeated/);
broken((f,i)=>{i.questionBatches[0].path='../website/ssc-catalog.json'},/reference/);
broken((f,i)=>{f['practice/unlisted.json']='[]'},/Unlisted/);
broken((f,i)=>{delete f[i.questionBatches[0].path]},/size limit|Missing/);
broken((f,i)=>{f[i.questionBatches[0].path]+=' '},/digest mismatch/);
broken((f,i)=>{f[i.questionBatches[0].path]=' '.repeat(MAX_BYTES+1)},/size limit/);
broken((f,i)=>{i.expectedCounts.questionCount++},/count mismatch/);
broken((f,i)=>{i.questionBatches[0].count++},/Invalid SSC question batch/);
broken((f,i)=>{const [a,b]=practice(i);const first=JSON.parse(f[a.path])[0];replace(f,b,x=>{x[0].id=first.id})},/duplicate question/i);
broken((f,i)=>{const [a,b]=practice(i);const first=JSON.parse(f[a.path])[0];replace(f,b,x=>{x[0].text=first.text.toUpperCase()})},/duplicate question/i);
broken((f,i)=>{const [a,b]=practice(i);const first=JSON.parse(f[a.path])[0];replace(f,b,x=>{x[0].objective=first.objective})},/learning objective/);
broken((f,i)=>{replace(f,practice(i)[0],x=>{x[0].reviewed=false})},/Unreviewed/);
broken((f,i)=>{replace(f,mocks(i)[0],x=>{x[0].mockId='wrong-owner'})},/ownership/);
broken((f,i)=>{const a=mocks(i)[0];const q=JSON.parse(f[mocks(i)[1].path])[0];replace(f,a,x=>{x[0].chapterId=q.chapterId;x[0].topicId=q.topicId})},/subject/);
broken((f,i)=>{replace(f,mocks(i)[0],x=>{x[0].difficulty=x[0].difficulty==='easy'?'medium':'easy'})},/difficulty mix/);
broken((f,i)=>{replace(f,i.mockManifests[0],m=>{m.questionIds[0]=m.questionIds[1]})},/Incorrect mock size/);
console.log('SSC source composition and failure-closed checks passed.');
