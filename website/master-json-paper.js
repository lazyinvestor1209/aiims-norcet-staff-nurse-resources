/* Typed NORCET Mains question payload. No Markdown projection, DOM, storage or request at import. */
(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.JustMockNursingJsonMaster=api})(globalThis,function(){
'use strict';
const LABELS=['A','B','C','D'],SCOPES=35,PROFILE='norcet-mains-practice',DIFFICULTIES=['Easy','Medium','Difficult'];
const SOURCE_HOSTS=new Set(['archive.cdc.gov','cdc.gov','cdn.who.int','dailymed.nlm.nih.gov','doclibrary-rcht.cornwall.nhs.uk','extranet.who.int','hlh.who.int','iris.who.int','ncdc.mohfw.gov.in','nhm.gov.in','openstax.org','pmc.ncbi.nlm.nih.gov','stacks.cdc.gov','tbcindia.mohfw.gov.in','tbksp.who.int','trauma.reach.vic.gov.au','www.cdc.gov','www.dailymed.nlm.nih.gov','www.england.nhs.uk','www.fao.org','www.heart.org','www.hsa.gov.sg','www.icn.ch','www.ipc.gov.in','www.ncbi.nlm.nih.gov','www.nhm.gov.in','www.nice.org.uk','www.niddk.nih.gov','www.who.int','www2.cdc.gov']);
function fail(msg){throw new Error('JSON master: '+msg)}
function exact(obj,keys){return obj!==null&&typeof obj==='object'&&!Array.isArray(obj)&&Object.keys(obj).length===keys.length&&keys.every(k=>Object.hasOwn(obj,k))}
function str(s,max){return typeof s==='string'&&s.length>0&&s.length<=max&&s===s.trim()&&!/[\u0000-\u001f\u007f]/.test(s)}
const optionNorm=s=>s.normalize('NFKC').toLowerCase().replace(/[−–]/g,'-').replace(/[^a-z0-9+\-\.]+/g,' ').replace(/(?<!\d)\.|\.(?!\d)/g,' ').replace(/[-+](?!\d)/g,' ').replace(/\s+/g,' ').trim();
const norm=s=>s.normalize('NFKC').toLowerCase().replace(/[^\p{L}\p{N}]+/gu,' ').trim();
const digest=s=>typeof s==='string'&&/^[a-f0-9]{64}$/.test(s);
const num=s=>typeof s==='string'&&/^norcet-mains-(?:00[1-9]|0[1-9][0-9]|100)$/.test(s)?Number(s.slice(-3)):null;
const SPECIAL='norcet-mains-new-year-2027-special';
const validPaperId=s=>num(s)!==null||s===SPECIAL;
const version=v=>Number.isSafeInteger(v)&&v>=1&&v<=999;
function identity(paperId,v){return validPaperId(paperId)&&version(v)&&(paperId!==SPECIAL||v===1)?'Mock-Tests/'+paperId+'-v'+v+'.json':null}
function parseIdentity(path){if(typeof path!=='string')return null;const m=/^Mock-Tests\/(norcet-mains-(?:\d{3}|new-year-2027-special))-v([1-9]\d{0,2})\.json$/.exec(path);return m&&identity(m[1],Number(m[2]))===path?{paperId:m[1],version:Number(m[2]),number:num(m[1])}:null}
function nativeAlias(path){const p=parseIdentity(path);return p&&p.version===1?(p.paperId===SPECIAL?'json-mains-new-year-2027-special-v1':'json-mains-'+String(p.number).padStart(3,'0')+'-v'+p.version):null}
function sourceFromAlias(alias){if(typeof alias!=='string')return null;if(alias==='json-mains-new-year-2027-special-v1')return identity(SPECIAL,1);const a=/^json-mains-(\d{3})-v([1-9]\d{0,2})$/.exec(alias);return a&&a[2]==='1'?identity('norcet-mains-'+a[1],1):null}
function recordIdentity(r){const p=parseIdentity(r?.path);return p&&p.version===1&&r.format==='nursing-json-v1'&&r.profile===PROFILE&&r.number===p.number&&(p.paperId!==SPECIAL||r.paperId===SPECIAL)&&r.archived!==true&&digest(r.payloadDigest)&&r.payloadBytes>0&&Number.isSafeInteger(r.payloadBytes)&&r.payloadBytes<=2_000_000&&r.signature===r.payloadDigest+'-160'&&Array.isArray(r.questionKeys)&&r.questionKeys.length===160&&new Set(r.questionKeys).size===160&&r.scoreable===160&&r.slots===160?p:null}
function sourceUrl(r){return recordIdentity(r)?'./master-json-data/'+r.payloadDigest+'.json':null}
function referenceURL(raw){try{const u=new URL(raw);return u.protocol==='https:'&&!u.username&&!u.password&&!u.port&&SOURCE_HOSTS.has(u.hostname)&&u.href===raw?u.href:null}catch{return null}}
function validateItem(q,paperId,i,chapters){
 if(!exact(q,['id','chapter','topic','difficulty','scenario','origin','stem','options','answer','rationales','references'])||q.id!==paperId+'-q'+String(i+1).padStart(3,'0')||!chapters.has(q.chapter)||!str(q.topic,240)||!DIFFICULTIES.includes(q.difficulty)||typeof q.scenario!=='boolean'||q.origin!=='original-practice'||!str(q.stem,1800)||!exact(q.options,LABELS)||!exact(q.rationales,LABELS)||!LABELS.includes(q.answer))fail('invalid question '+(i+1));
 if(LABELS.some(k=>!str(q.options[k],800)||!str(q.rationales[k],1600))||new Set(LABELS.map(k=>optionNorm(q.options[k]))).size!==4||!norm(q.stem))fail('invalid choices/rationales '+(i+1));
 if(!Array.isArray(q.references)||q.references.length<1||q.references.length>8||q.references.some(ref=>!exact(ref,['sourceId','url','title','date','scope','checked'])||!str(ref.sourceId,100)||!referenceURL(ref.url)||!str(ref.title,300)||!str(ref.date,120)||!str(ref.scope,400)||!/^20\d\d-\d\d-\d\d$/.test(ref.checked)))fail('invalid clinical references '+(i+1));
 return {id:q.id,stem:q.stem,options:LABELS.map(k=>q.options[k]),key:q.answer,chapter:q.chapter,topic:q.topic,difficulty:q.difficulty,scenario:q.scenario,rationales:{...q.rationales},references:q.references.map(ref=>({...ref}))}
}
function keyFor(q){let h=2166136261;const s=JSON.stringify([q.stem,q.options,q.key]);for(let i=0;i<s.length;i++){h^=s.charCodeAt(i);h=Math.imul(h,16777619)}return (h>>>0).toString(16)+'-'+s.length}
function tally(items){const result={easy:0,medium:0,difficult:0};for(const q of items)result[q.difficulty.toLowerCase()]++;return result}
function validatePayload(payload){
 if(!exact(payload,['schema','kind','paperId','version','profile','chapterIds','questions'])||payload.schema!==1||payload.kind!=='nursing-json-master-paper'||!identity(payload.paperId,payload.version)||payload.profile!==PROFILE||!Array.isArray(payload.chapterIds)||payload.chapterIds.length!==SCOPES||new Set(payload.chapterIds).size!==SCOPES||payload.chapterIds.some(c=>typeof c!=='string'||!/^[-A-Za-z0-9]+$/.test(c)||c==='General-Knowledge-and-Aptitude')||!Array.isArray(payload.questions)||payload.questions.length!==160)fail('invalid paper metadata');
 const chapters=new Set(payload.chapterIds),items=payload.questions.map((q,i)=>validateItem(q,payload.paperId,i,chapters));
 if(new Set(items.map(q=>norm(q.stem))).size!==160||new Set(items.map(q=>q.chapter)).size!==SCOPES)fail('duplicate stems or missing chapter');
 for(let i=0;i<160;i+=40){const d=tally(items.slice(i,i+40));const easy=payload.paperId===SPECIAL?16:12;if(d.easy!==easy||d.medium!==32-easy||d.difficult!==8)fail('editorial section difficulty mismatch')}
 return items
}
async function load(record,{fetcher=globalThis.fetch,subtle=globalThis.crypto?.subtle}={}){
 if(!recordIdentity(record)||!subtle||typeof fetcher!=='function')fail('unavailable or invalid record');
 const res=await fetcher(sourceUrl(record),{cache:'no-cache',credentials:'same-origin',redirect:'error'});
 if(!res.ok)fail('approved paper unavailable');
 const reader=res.body?.getReader?.();if(!reader)fail('bounded response body unavailable');
 const raw=new Uint8Array(record.payloadBytes);let size=0;
 try{
  for(;;){const {done,value}=await reader.read();if(done)break;
   if(!(value instanceof Uint8Array)||size+value.byteLength>raw.byteLength){await reader.cancel();fail('payload length mismatch')}
   raw.set(value,size);size+=value.byteLength
  }
 }finally{reader.releaseLock()}
 if(size!==record.payloadBytes)fail('payload length mismatch');
 const got=Array.from(new Uint8Array(await subtle.digest('SHA-256',raw)),n=>n.toString(16).padStart(2,'0')).join('');
 if(got!==record.payloadDigest)fail('payload digest mismatch');
 const payload=JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(raw)),p=recordIdentity(record);
 if(payload.paperId!==p.paperId||payload.version!==p.version)fail('payload identity mismatch');
 const items=validatePayload(payload);if(items.some((q,i)=>keyFor(q)!==record.questionKeys[i]))fail('question key mismatch');return items
}
return Object.freeze({PROFILE,SPECIAL,validPaperId,num,identity,parseIdentity,nativeAlias,sourceFromAlias,recordIdentity,sourceUrl,referenceURL,validatePayload,norm,tally,keyFor,load})
});
