/* Content-addressed SSC v2 loader; no storage, scoring or UI side effects. */
(function(g){
'use strict';
const MAX_SHARD_BYTES=256*1024,MAX_MANIFEST_BYTES=1024*1024,MAX_SHARD_ROWS=50;
const safeId=s=>typeof s==='string'&&/^[a-z0-9][a-z0-9-]{0,95}$/.test(s);
const qid=s=>typeof s==='string'&&/^ssc:[a-z0-9][a-z0-9-]{0,95}$/.test(s);
const hex=s=>typeof s==='string'&&/^[0-9a-f]{64}$/.test(s);
const count=n=>Number.isSafeInteger(n)&&n>=0;
const nonempty=s=>typeof s==='string'&&s.trim().length>0;
const need=(ok,msg)=>{if(!ok)throw Error(msg)};
const arr=(v,msg)=>{need(Array.isArray(v),msg);return v};
const sum=xs=>xs.reduce((a,b)=>a+b,0);
const byId=(xs,id)=>xs.find(x=>x.id===id);
const stripChapter=c=>({id:c.id,name:c.name,subject:c.subject,topics:c.topics.map(t=>({id:t.id,name:t.name}))});
function validateManifest(m,profiles){
 need(m&&m.schema===2&&m.exam==='ssc'&&hex(m.catalogSha256)&&!Object.hasOwn(m,'questions'),'Invalid SSC v2 manifest');
 const chapters=arr(m.chapters,'Missing SSC chapters'),mocks=arr(m.mocks,'Missing SSC mocks'),chapterIds=new Set,questionIds=new Set,mockIds=new Set,paths=new Set;
 const subjectIds=new Set(profiles.flatMap(p=>p.subjects));
 const claimIds=ids=>{for(const id of ids){need(qid(id)&&!questionIds.has(id),'Duplicate or invalid SSC manifest question ID');questionIds.add(id)}};
 function shard(ref){
  need(ref&&hex(ref.sha256)&&ref.path==='./ssc-data/v2/'+ref.sha256+'.json'&&count(ref.byteCount)&&ref.byteCount>0&&ref.byteCount<=MAX_SHARD_BYTES&&count(ref.count)&&ref.count>0&&ref.count<=MAX_SHARD_ROWS&&!paths.has(ref.path),'Invalid or duplicate SSC shard descriptor');paths.add(ref.path);return ref.count;
 }
 for(const c of chapters){
  need(c&&safeId(c.id)&&nonempty(c.name)&&subjectIds.has(c.subject)&&!chapterIds.has(c.id)&&count(c.practiceCount),'Invalid SSC manifest chapter');chapterIds.add(c.id);
  const topics=arr(c.topics,'Missing SSC topics'),topicIds=new Set;
  for(const t of topics){need(t&&safeId(t.id)&&nonempty(t.name)&&count(t.practiceCount)&&!topicIds.has(t.id),'Invalid SSC manifest topic');topicIds.add(t.id)}
  const ids=arr(c.practiceIds,'Missing SSC practice IDs'),refs=arr(c.practiceShards,'Missing SSC practice shards');
  need(ids.length===c.practiceCount&&sum(topics.map(t=>t.practiceCount))===c.practiceCount&&sum(refs.map(shard))===c.practiceCount,'SSC chapter counts disagree');claimIds(ids);
 }
 for(const mck of mocks){
  need(mck&&safeId(mck.id)&&!mockIds.has(mck.id)&&nonempty(mck.title)&&Number.isSafeInteger(mck.version)&&mck.version>=1,'Invalid SSC mock manifest identity');mockIds.add(mck.id);
  const p=byId(profiles,mck.profileId);need(p&&mck.seriesId===p.id&&nonempty(mck.seriesTitle)&&nonempty(mck.stage)&&mck.questions===p.questions&&mck.minutes===p.minutes&&mck.correctMarks===p.mark&&mck.penalty===p.penalty&&(p.timedWindows?JSON.stringify(mck.timedWindows)===JSON.stringify(p.timedWindows)&&JSON.stringify(mck.subjectPenalties)===JSON.stringify(p.subjectPenalties):mck.timedWindows===undefined&&mck.subjectPenalties===undefined)&&mck.seriesHref==='./exams.html?exam=ssc&mocks=1&series='+p.id,'Invalid SSC mock profile');
  if(mck.languages!==undefined)need(JSON.stringify(mck.languages)===JSON.stringify(['en'])||JSON.stringify(mck.languages)===JSON.stringify(['en','hi','bilingual_en_hi']),'Invalid SSC mock languages');
  const ids=arr(mck.questionIds,'Missing SSC mock IDs'),sections=arr(mck.sections,'Missing SSC mock sections');
  need(ids.length===p.questions&&sections.length===p.subjects.length,'Invalid SSC mock size');claimIds(ids);
  sections.forEach((ref,i)=>{need(ref.subject===p.subjects[i]&&shard(ref)===p.counts[i],'Invalid SSC fixed section descriptor')});
 }
 const practice=sum(chapters.map(c=>c.practiceCount)),mock=sum(mocks.map(m=>m.questionIds.length));
 need(count(m.questionCount)&&m.questionCount===practice+mock&&m.questionCount===questionIds.size&&m.practiceQuestionCount===practice&&m.mockQuestionCount===mock,'SSC manifest totals disagree');return m;
}
function createLoader({dataAPI,baseURL,fetchImpl,sha256,decode,timeoutMs=15000}){
 const base=new URL(baseURL),cache=new Map;
 need(dataAPI&&Array.isArray(dataAPI.profiles)&&typeof dataAPI.validate==='function'&&typeof fetchImpl==='function'&&typeof sha256==='function'&&typeof decode==='function','SSC loader unavailable');
 async function read(path,limit,immutable){
  const u=new URL(path,base);need(u.origin===base.origin&&!u.search&&!u.hash,'Invalid SSC data origin');
  const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),timeoutMs);
  try{
   const r=await fetchImpl(u.href,{cache:immutable?'force-cache':'no-cache',credentials:'same-origin',signal:controller.signal,redirect:'error'});need(r.ok,'SSC study resource unavailable');
   if(r.url)need(new URL(r.url).href===u.href,'Unexpected SSC data redirect');
   const length=Number(r.headers?.get('content-length'));need(!Number.isFinite(length)||length<=limit,'SSC data exceeds size limit');
   if(r.body?.getReader){const reader=r.body.getReader(),chunks=[];let total=0;try{while(true){const {done,value}=await reader.read();if(done)break;total+=value.byteLength;if(total>limit){await reader.cancel();throw Error('SSC data exceeds size limit')}chunks.push(value)}}finally{reader.releaseLock()}const bytes=new Uint8Array(total);let offset=0;for(const chunk of chunks){bytes.set(chunk,offset);offset+=chunk.byteLength}return bytes}
   const bytes=new Uint8Array(await r.arrayBuffer());need(bytes.byteLength<=limit,'SSC data exceeds size limit');return bytes;
  }finally{clearTimeout(timer)}
 }
 async function manifest(path='./ssc-data/v2/manifest.json'){
  need(path==='./ssc-data/v2/manifest.json','Invalid SSC manifest path');
  return validateManifest(JSON.parse(decode(await read(path,MAX_MANIFEST_BYTES,false))),dataAPI.profiles);
 }
 async function shard(ref){
  need(ref&&hex(ref.sha256)&&ref.path==='./ssc-data/v2/'+ref.sha256+'.json'&&count(ref.byteCount)&&ref.byteCount>0&&ref.byteCount<=MAX_SHARD_BYTES&&count(ref.count)&&ref.count>0&&ref.count<=MAX_SHARD_ROWS,'Invalid SSC shard descriptor');
  const key=ref.path+'|'+ref.byteCount+'|'+ref.count;
  if(!cache.has(key)){
   const load=(async()=>{const bytes=await read(ref.path,ref.byteCount,true);need(bytes.byteLength===ref.byteCount,'SSC shard size mismatch');need(await sha256(bytes)===ref.sha256,'SSC shard digest mismatch');const q=JSON.parse(decode(bytes));need(Array.isArray(q)&&q.length===ref.count,'SSC shard item count mismatch');return q})();
   cache.set(key,load);load.catch(()=>{if(cache.get(key)===load)cache.delete(key)})
  }
  return cache.get(key);
 }
 const makeData=(chapters,questions,mocks)=>dataAPI.validate({schema:1,exam:'ssc',questionCount:questions.length,chapters,questions,mocks,practiceQuestionCount:questions.filter(q=>q.purpose===undefined||q.purpose==='practice').length,mockQuestionCount:questions.filter(q=>q.purpose==='mock').length});
 const idsEqual=(rows,ids)=>rows.length===ids.length&&rows.every((q,i)=>q&&q.id===ids[i]);
 async function practice(m,chapterId){
  validateManifest(m,dataAPI.profiles);const c=byId(m.chapters,chapterId);need(c&&c.practiceCount>0,'SSC chapter is unavailable');
  const rows=(await Promise.all(c.practiceShards.map(shard))).flat();
  need(idsEqual(rows,c.practiceIds)&&rows.every(q=>q.chapterId===c.id&&(q.purpose===undefined||q.purpose==='practice')&&q.mockId===undefined),'SSC practice shard membership mismatch');
  for(const topic of c.topics)need(rows.filter(q=>q.topicId===topic.id).length===topic.practiceCount,'SSC practice topic count mismatch');
  return makeData([stripChapter(c)],rows,[]);
 }
 async function mock(m,mockId){
  validateManifest(m,dataAPI.profiles);const item=byId(m.mocks,mockId);need(item,'SSC mock unavailable');
  const p=byId(dataAPI.profiles,item.profileId),parts=await Promise.all(item.sections.map(shard));let offset=0;
  for(let i=0;i<parts.length;i++){const rows=parts[i],subject=p.subjects[i],ids=item.questionIds.slice(offset,offset+p.counts[i]);need(idsEqual(rows,ids)&&rows.every(q=>q.purpose==='mock'&&q.mockId===item.id&&byId(m.chapters,q.chapterId)?.subject===subject),'SSC mock section membership mismatch');offset+=p.counts[i]}
  const {sections,...original}=item;return makeData(m.chapters.map(stripChapter),parts.flat(),[original]);
 }
 return Object.freeze({manifest,practice,mock});
}
function browserLoader(){const api=g.SarkariPeSSCData;return createLoader({dataAPI:api,baseURL:g.document?.baseURI||g.location.href,fetchImpl:g.fetch.bind(g),sha256:async bytes=>Array.from(new Uint8Array(await g.crypto.subtle.digest('SHA-256',bytes)),b=>b.toString(16).padStart(2,'0')).join(''),decode:bytes=>new TextDecoder('utf-8',{fatal:true}).decode(bytes)})}
const api=Object.freeze({validateManifest,createLoader,browserLoader,MAX_SHARD_BYTES,MAX_MANIFEST_BYTES,MAX_SHARD_ROWS});
if(typeof module!=='undefined'&&module.exports)module.exports=api;else g.SarkariPeSSCSourceV2=api;
})(typeof window==='undefined'?globalThis:window);
