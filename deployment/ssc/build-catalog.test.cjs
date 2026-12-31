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
if(data.questionCount===620){assert.equal(sha(raw),'dd02e6ae0ae32f781ed2d174117f9122a4e3fef14eaa39db2349ff1913e427ce');assert.deepEqual(S.catalogCounts(data),{total:620,practice:220,mock:400,chapters:19,practiceChapters:19,mocks:4});assert.equal(index.questionBatches.length,27);assert.equal(index.mockManifests.length,4);}
if(data.questionCount===720){assert.equal(sha(raw),'ace1fac4c3e3c2fc2fb238bde9d54da9b2ee140b25601abec839c20664a7a565');assert.deepEqual(S.catalogCounts(data),{total:720,practice:220,mock:500,chapters:19,practiceChapters:19,mocks:5});assert.equal(index.questionBatches.length,31);assert.equal(index.mockManifests.length,5);}
if(data.questionCount===940){assert.equal(sha(raw),'a4b8baa8624c4b0486b0ecc670d8714aaf040eee7993562cdfdaf588616c2e5c');assert.deepEqual(S.catalogCounts(data),{total:940,practice:240,mock:700,chapters:19,practiceChapters:19,mocks:7});assert.equal(index.questionBatches.length,40);assert.equal(index.mockManifests.length,7);}
if(data.questionCount===1140){assert.equal(sha(raw),'81a58fc3fc646b311ff5e02acde6160c79e72bdfb635a391420535fbc5153d57');assert.deepEqual(S.catalogCounts(data),{total:1140,practice:240,mock:900,chapters:19,practiceChapters:19,mocks:9});assert.equal(index.questionBatches.length,48);assert.equal(index.mockManifests.length,9);}
if(data.questionCount===1230){assert.equal(sha(raw),'4d7f858ddef8ea2e3e70818ea0e173a6bb82584ead97fc829cfaa684c8cf877d');assert.deepEqual(S.catalogCounts(data),{total:1230,practice:240,mock:990,chapters:19,practiceChapters:19,mocks:10});assert.equal(index.questionBatches.length,52);assert.equal(index.mockManifests.length,10);}
if(data.questionCount===1420){assert.equal(sha(raw),'3bee816101ed89f6fde51a666ebf3e2a06e8e81e690b556afd4aef8066ca9e74');assert.deepEqual(S.catalogCounts(data),{total:1420,practice:240,mock:1180,chapters:19,practiceChapters:19,mocks:12});assert.equal(index.questionBatches.length,60);assert.equal(index.mockManifests.length,12);}
if(data.questionCount===1520){assert.equal(sha(raw),'f8dba26ccf5d8223d48c71e71355855de54187173a084ac37d600f51a2c46c8a');assert.deepEqual(S.catalogCounts(data),{total:1520,practice:240,mock:1280,chapters:19,practiceChapters:19,mocks:13});assert.equal(index.questionBatches.length,64);assert.equal(index.mockManifests.length,13);}
if(data.questionCount===1620){assert.equal(sha(raw),'4dee688a89319d0ae90ab347ed1e8d66c1ec2118532a219e661eb030c12fdf8a');assert.deepEqual(S.catalogCounts(data),{total:1620,practice:240,mock:1380,chapters:19,practiceChapters:19,mocks:14});assert.equal(index.questionBatches.length,68);assert.equal(index.mockManifests.length,14);}
if(data.questionCount===1720){assert.equal(sha(raw),'8e8056bc0fa8ef00b1125ffc6eed6f7beed619f696b90ff069e5432fed229bdf');assert.deepEqual(S.catalogCounts(data),{total:1720,practice:240,mock:1480,chapters:19,practiceChapters:19,mocks:15});assert.equal(index.questionBatches.length,72);assert.equal(index.mockManifests.length,15);}
if(data.questionCount===2010){assert.equal(sha(raw),'d7e1da1b30fd4360e247df75794ae1902bc9a1a1579519281a81e47b201e1147');assert.deepEqual(S.catalogCounts(data),{total:2010,practice:240,mock:1770,chapters:19,practiceChapters:19,mocks:18});assert.equal(index.questionBatches.length,84);assert.equal(index.mockManifests.length,18);}
if(data.questionCount===2210){assert.equal(sha(raw),'96d5225403f815979ef27f47a21bf7a4c6e8fdcb919f7f04572c4a87ee7ba2ba');assert.deepEqual(S.catalogCounts(data),{total:2210,practice:240,mock:1970,chapters:19,practiceChapters:19,mocks:20});assert.equal(index.questionBatches.length,92);assert.equal(index.mockManifests.length,20);}
if(data.questionCount===2410){assert.equal(sha(raw),'4d6b48aaacc5fc062b6eecc80b4ac9ff42d957570f1f33b512de59f3ee2aab8f');assert.deepEqual(S.catalogCounts(data),{total:2410,practice:240,mock:2170,chapters:19,practiceChapters:19,mocks:22});assert.equal(index.questionBatches.length,100);assert.equal(index.mockManifests.length,22);}
if(data.questionCount===2510){assert.equal(sha(raw),'23d7e2c20ebc4d66b6b462f0469d98845a4a6e116dc5340c185a786156635b7a');assert.deepEqual(S.catalogCounts(data),{total:2510,practice:240,mock:2270,chapters:19,practiceChapters:19,mocks:23});assert.equal(index.questionBatches.length,104);assert.equal(index.mockManifests.length,23);}
// Explicit explanation-only revision: keep the original practice identity, answer keys,
// exam/source metadata and distractors pinned, without rewriting saved mock snapshots.
const revisedArithmetic=JSON.parse(files['practice/arith-p02.json']);
assert.equal(revisedArithmetic.length,20);
const frozenArithmetic=revisedArithmetic.map(q=>{const {rationale,optionRationales,...rest}=q;return {...rest,distractors:optionRationales.map((r,j)=>j===q.answer?null:r)}});
assert.equal(sha(JSON.stringify(frozenArithmetic)),'68c1a58f24323944cfb6a22028e583ce19e5a749bc5c419b093fab77b7568af6');
for(const q of revisedArithmetic){
 assert.equal(q.optionRationales.length,4);
 assert.equal(q.rationale,q.optionRationales.map((r,j)=>'ABCD'[j]+'. '+(j===q.answer?'Correct.':'Incorrect.')+' '+r).join('\n\n'));
}
const arithmeticById=new Map(revisedArithmetic.map(q=>[q.id,q.optionRationales[q.answer]]));
assert.match(arithmeticById.get('ssc:arith-p02-009'),/1\/12 \+ 1\/20 − 1\/15[\s\S]*1 ÷ \(1\/30\) = 30 days/);
assert.match(arithmeticById.get('ssc:arith-p02-017'),/first half[\s\S]*8 hours[\s\S]*second half[\s\S]*4 hours[\s\S]*12 hours/);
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
// Public v2 is additive: exact records, order, digest, counts and coverage.
const {composePublic,writePublic,MAX_PUBLIC_SHARD_BYTES,MAX_PRACTICE_SHARD_QUESTIONS}=require('./build-public-catalog.cjs');
const publicOpts={validate:S.validate,profiles:S.profiles,catalogCounts:S.catalogCounts,bytes:s=>Buffer.byteLength(s,'utf8'),sha256:sha};
const bundle=composePublic(raw,publicOpts),manifest=JSON.parse(bundle.manifest);
assert.equal(manifest.schema,2);assert.equal(manifest.exam,'ssc');assert.equal(manifest.catalogSha256,sha(raw));
assert.equal(manifest.questionCount,data.questionCount);assert.equal(manifest.practiceQuestionCount,S.catalogCounts(data).practice);assert.equal(manifest.mockQuestionCount,S.catalogCounts(data).mock);
assert.deepEqual(composePublic(raw,publicOpts),bundle);
const publicDir=path.join(root,'website','ssc-data','v2'),seenIds=new Set,seenRefs=new Set,byId=new Map(data.questions.map(q=>[q.id,q]));
// Difficulty metadata is an exact additive public-manifest projection only.
const reviewAPI=require('../mock-difficulty.cjs'),reviewedLevels=reviewAPI.sscReviewLevels(root,data,S.profiles),labelledBundle=composePublic(raw,{...publicOpts,mockDifficulty:reviewedLevels});
assert.equal(fs.readFileSync(path.join(publicDir,'manifest.json'),'utf8'),labelledBundle.manifest);
assert.deepEqual(labelledBundle.files,bundle.files,'Mock reviews cannot alter question shard bytes');
const labelledManifest=JSON.parse(labelledBundle.manifest);
for(const mock of labelledManifest.mocks){if(reviewedLevels.has(mock.id))assert.deepEqual(mock.mockDifficulty,reviewedLevels.get(mock.id));else assert(!Object.hasOwn(mock,'mockDifficulty'));delete mock.mockDifficulty}
assert.equal(JSON.stringify(labelledManifest)+'\n',bundle.manifest,'Removing only rating metadata must recover the original manifest');
const registered=reviewAPI.loadReviews(root);
if(registered.some(r=>r.family==='ssc'&&r.sourceId==='cgl-2026-tier1-mock-01')&&data.mocks.some(m=>m.id==='cgl-2026-tier1-mock-01')){
 assert.deepEqual(reviewedLevels.get('cgl-2026-tier1-mock-01'),{reviewed:true,level:'L3',confidence:'medium'});
 const registry=JSON.parse(fs.readFileSync(path.join(root,'content/mock-difficulty/reviewed-v1.json'),'utf8'));
 const invalid=structuredClone(registry);invalid.reviews[0].level='L6';assert.throws(()=>reviewAPI.validateReviews(invalid),/level mismatch/);
 const duplicate=structuredClone(registry);duplicate.reviews.push(duplicate.reviews[0]);assert.throws(()=>reviewAPI.validateReviews(duplicate),/Duplicate/);
}
assert.deepEqual(fs.readdirSync(publicDir).sort(),[...bundle.files.keys(),'manifest.json'].sort());
const readPublic=ref=>{
 assert.match(ref.path,/^\.\/ssc-data\/v2\/[0-9a-f]{64}\.json$/);
 assert.equal(ref.path,'./ssc-data/v2/'+ref.sha256+'.json');assert.ok(!seenRefs.has(ref.path));seenRefs.add(ref.path);
 const content=bundle.files.get(ref.sha256+'.json');assert.equal(fs.readFileSync(path.join(publicDir,ref.sha256+'.json'),'utf8'),content);
 assert.equal(sha(content),ref.sha256);assert.equal(publicOpts.bytes(content),ref.byteCount);assert.ok(ref.byteCount<=MAX_PUBLIC_SHARD_BYTES);
 const rows=JSON.parse(content);assert.equal(rows.length,ref.count);assert.ok(rows.length>0&&rows.length<=MAX_PRACTICE_SHARD_QUESTIONS);
 for(const row of rows){assert.ok(!seenIds.has(row.id));seenIds.add(row.id);assert.deepEqual(row,byId.get(row.id))}
 return rows;
};
for(const ch of manifest.chapters){
 const {practiceCount,practiceIds,practiceShards,topics,...meta}=ch,source=data.chapters.find(c=>c.id===ch.id);
 assert.deepEqual({...meta,topics:topics.map(({practiceCount,...t})=>t)},source);
 const rows=practiceShards.flatMap(readPublic),expected=S.practiceQuestions(data).filter(q=>q.chapterId===ch.id);
 assert.deepEqual(rows,expected);assert.deepEqual(practiceIds,expected.map(q=>q.id));assert.equal(practiceCount,rows.length);
 for(const topic of topics)assert.equal(topic.practiceCount,expected.filter(q=>q.topicId===topic.id).length);
}
for(const mock of manifest.mocks){
 const {sections,...meta}=mock,source=data.mocks.find(m=>m.id===mock.id),profile=S.profiles.find(p=>p.id===mock.profileId);
 assert.deepEqual(meta,source);assert.deepEqual(sections.map(s=>s.subject),profile.subjects);assert.deepEqual(sections.map(s=>s.count),profile.counts);
 assert.deepEqual(sections.flatMap(readPublic).map(q=>q.id),source.questionIds);
}
assert.equal(seenIds.size,data.questionCount);assert.equal(seenRefs.size,bundle.files.size);
assert.ok(!/"(?:text|options|answer|rationale|optionRationales|source|objective)":/.test(bundle.manifest),'Public manifest must not carry question bodies or source');
console.log('SSC public v2 artifacts verified: '+publicOpts.bytes(bundle.manifest)+' manifest bytes, '+bundle.files.size+' hashed shards.');
// Verify byte bounds and split behavior without adding any synthetic content to output.
{
 const grown=structuredClone(data),sample=grown.questions.find(q=>q.id==='ssc:arith-p01-001');
 for(let i=0;i<11;i++)grown.questions.push({...sample,id:'ssc:public-split-fixture-'+i,text:'Synthetic in-memory public shard boundary '+i,objective:'Synthetic public shard objective '+i});
 grown.questionCount+=11;grown.practiceQuestionCount+=11;
 const split=composePublic(json(grown),publicOpts),m=JSON.parse(split.manifest),arith=m.chapters.find(c=>c.id==='quant-arithmetic');
 assert.deepEqual(arith.practiceShards.map(r=>r.count),[50,1]);
 assert.equal(arith.practiceCount,51);assert.equal(arith.practiceIds.length,51);
 assert.ok([...split.files.values()].every(s=>publicOpts.bytes(s)<=MAX_PUBLIC_SHARD_BYTES));
 const huge=structuredClone(grown);huge.questions.at(-1).text='x'.repeat(MAX_PUBLIC_SHARD_BYTES+1);
 assert.throws(()=>composePublic(json(huge),publicOpts),/byte limit/);
 const invalid=structuredClone(data);invalid.questions[0].reviewed=false;
 assert.throws(()=>composePublic(json(invalid),publicOpts),/Unreviewed/);
}
if(data.questionCount===580){
 assert.equal(publicOpts.bytes(bundle.manifest),43189);
 assert.equal(sha(bundle.manifest),'439bb9a44e20c421f55a8c9c78f4d360d0bc7ab37e009844b2e2a63487ff649a');
 assert.equal(bundle.files.size,35);
}
if(data.questionCount===620){
 assert.equal(publicOpts.bytes(bundle.manifest),45468);
 assert.equal(sha(bundle.manifest),'4b6ed8b60b192df83bb7c5cc86b756a39ffef39dbc0ccd1d4a745f1e71187c2f');
 assert.equal(bundle.files.size,35);
}
if(data.questionCount===720){
 assert.equal(publicOpts.bytes(bundle.manifest),50491);
 assert.equal(sha(bundle.manifest),'f0fe651f9cf6ba1e813486f5aba1d4bd834051042906b5a6ab69052b504600ee');
 assert.equal(bundle.files.size,39);
}
if(data.questionCount===940){
 assert.equal(publicOpts.bytes(bundle.manifest),60026);
 assert.equal(sha(bundle.manifest),'2f5d08ec8a5c7617013e342a19e3a2dc489fa379bc42d2e7d7b5f9b84ff2059a');
 assert.equal(bundle.files.size,47);
}
if(data.questionCount===1140){
 assert.equal(publicOpts.bytes(bundle.manifest),67143);
 assert.equal(sha(bundle.manifest),'03c0c7cbff294e3a5e8463a7b6d3bb470143c8b4d70330a83f512c928904ffec');
 assert.equal(bundle.files.size,55);
}
if(data.questionCount===1230){assert.equal(publicOpts.bytes(bundle.manifest),70719);assert.equal(sha(bundle.manifest),'ff90f1ad95f57a781f62ccf27e35afbd285c2713acc119984ec0051d5eeae5d9');assert.equal(bundle.files.size,59);}
if(data.questionCount===1420){assert.equal(publicOpts.bytes(bundle.manifest),78178);assert.equal(sha(bundle.manifest),'d0c0bf0f24db63554f32d78bee554cee04817eceab0a561fbea9cb9fb41228f8');assert.equal(bundle.files.size,67);}
if(data.questionCount===1520){assert.equal(publicOpts.bytes(bundle.manifest),82024);assert.equal(sha(bundle.manifest),'cabd6d2ad80f0605dc05ff557d389b113f792d30fc816ed93c3ce9a970f0884e');assert.equal(bundle.files.size,71);}
if(data.questionCount===1620){assert.equal(publicOpts.bytes(bundle.manifest),85417);assert.equal(sha(bundle.manifest),'fd65a2a2930f0fd65c706b47db1b122e8b1b2e6adb2bb2bc030b5061cebd4be1');assert.equal(bundle.files.size,75);}
if(data.questionCount===1720){assert.equal(publicOpts.bytes(bundle.manifest),89198);assert.equal(sha(bundle.manifest),'9d90d6a12af7d0d35814f4113c4489d3992e9cdb8f503bbd1814c6ac1c4f763e');assert.equal(bundle.files.size,79);}
if(data.questionCount===2010){assert.equal(publicOpts.bytes(bundle.manifest),99596);assert.equal(sha(bundle.manifest),'e7f2177c0b2ab4746874283cb7f552ec0b5a561cc5aaaa356b2514adb9584e65');assert.equal(bundle.files.size,91);}
if(data.questionCount===2210){assert.equal(publicOpts.bytes(bundle.manifest),106358);assert.equal(sha(bundle.manifest),'7cab7ecd29d5b56098bcc471653448e05ec56e0e65aac2b75a7cd65bc29f1d30');assert.equal(bundle.files.size,99);}
if(data.questionCount===2410){assert.equal(publicOpts.bytes(bundle.manifest),113400);assert.equal(sha(bundle.manifest),'d67d7ef21c92a2a577b1344785e03b2093d1ee8fb364abbd24c4ff1639b48c84');assert.equal(bundle.files.size,107);}
if(data.questionCount===2510){assert.equal(publicOpts.bytes(bundle.manifest),117134);assert.equal(sha(bundle.manifest),'34af962e8192354a17634b3829b0c853a7ce0ccef6b329c1038480d691b0092f');assert.equal(bundle.files.size,111);}
 // Actual filesystem checks in an isolated temporary root: idempotence, stale cleanup,
// immutable hash mismatch, and unrecognised/symlink output refusal.
const temporary=fs.mkdtempSync(path.join(require('node:os').tmpdir(),'ssc-public-test-'));
try{
 fs.mkdirSync(path.join(temporary,'website'));
 writePublic(temporary,bundle);
 const dir=path.join(temporary,'website','ssc-data','v2'),manifestPath=path.join(dir,'manifest.json');
 assert.equal(fs.readFileSync(manifestPath,'utf8'),bundle.manifest);
 writePublic(temporary,bundle);
 assert.deepEqual(fs.readdirSync(dir).sort(),[...bundle.files.keys(),'manifest.json'].sort());
 const [firstName,firstContent]=[...bundle.files][0],firstPath=path.join(dir,firstName);
 fs.writeFileSync(firstPath,'corrupt','utf8');
 assert.throws(()=>writePublic(temporary,bundle),/content-addressed shard mismatch/);
 assert.equal(fs.readFileSync(manifestPath,'utf8'),bundle.manifest);
 fs.writeFileSync(firstPath,firstContent,'utf8');
 const stale='Old generated shard\n',stalePath=path.join(dir,sha(stale)+'.json');
 assert.equal(fs.existsSync(stalePath),false);fs.writeFileSync(stalePath,stale,'utf8');
 writePublic(temporary,bundle);assert.equal(fs.existsSync(stalePath),false);
 const foreign=path.join(dir,'unrecognised.txt');fs.writeFileSync(foreign,'leave me','utf8');
 assert.throws(()=>writePublic(temporary,bundle),/Unexpected public SSC output file/);
 assert.equal(fs.readFileSync(foreign,'utf8'),'leave me');fs.unlinkSync(foreign);
 if(process.platform!=='win32'){
  const outside=path.join(temporary,'outside.json'),linkPath=path.join(dir,'0'.repeat(64)+'.json');
  fs.writeFileSync(outside,'outside data','utf8');fs.symlinkSync(outside,linkPath);
  assert.throws(()=>writePublic(temporary,bundle),/Unexpected public SSC output file/);
  assert.equal(fs.readFileSync(outside,'utf8'),'outside data');
 }
}finally{fs.rmSync(temporary,{recursive:true,force:true})}
console.log('SSC source composition and failure-closed checks passed.');
