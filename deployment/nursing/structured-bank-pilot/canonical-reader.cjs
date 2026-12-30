'use strict';
// Future runtime reader. Inactive until an explicitly reviewed build registry
// enables specific bank IDs. No storage, no navigation, no implicit activation.
(function(root,factory){
 if(typeof module==='object'&&module.exports)module.exports=factory();
 else root.JustMockNursingCanonicalReader=factory();
})(typeof globalThis!=='undefined'?globalThis:this,function(){
 const assert=(v,reason)=>{if(!v)throw Error('Canonical reader: '+reason)};
 const obj=v=>v&&typeof v==='object'&&!Array.isArray(v);
 const fields=(v,keys)=>obj(v)&&Object.keys(v).sort().join('|')===keys.split('|').sort().join('|');
 const hex=(v,n)=>typeof v==='string'&&new RegExp('^[a-f0-9]{'+n+'}$').test(v);
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const bounded=(v,max)=>Number.isSafeInteger(v)&&v>0&&v<=max;
 const safeFile=v=>typeof v==='string'&&/^[a-f0-9]{64}\.json$/.test(v);
 function validateIndex(index,adapter){
  assert(fields(index,'schema|kind|sourceCommit|registry|enabledBankIds|entries')&&index.schema===1&&index.kind==='nursing-canonical-reader-index'&&hex(index.sourceCommit,40),'index version');
  adapter.validateRegistry(index.registry);
  assert(Array.isArray(index.enabledBankIds)&&new Set(index.enabledBankIds).size===index.enabledBankIds.length&&index.enabledBankIds.every(id=>index.registry.candidateBankIds.includes(id)),'explicit rollout list');
  assert(Array.isArray(index.entries)&&index.entries.length===index.registry.banks.length,'entry count');
  const ids=new Set(),files=new Set();
  for(const e of index.entries){
   assert(fields(e,'bankId|bankFile|presentationFile|presentationBytes|presentationSha256|sourceSha256'),'entry fields');
   const row=index.registry.banks.find(x=>x.bankId===e.bankId);
   assert(row&&!ids.has(e.bankId)&&safeFile(e.bankFile)&&safeFile(e.presentationFile)&&e.bankFile===row.sha256+'.json'&&e.presentationFile===e.presentationSha256+'.json'&&hex(e.presentationSha256,64)&&hex(e.sourceSha256,64)&&bounded(e.presentationBytes,1024*1024)&&e.bankFile!==e.presentationFile&&!files.has(e.bankFile)&&!files.has(e.presentationFile),'entry identity');
   ids.add(e.bankId);files.add(e.bankFile);files.add(e.presentationFile);
  }
  assert(ids.size===index.registry.banks.length,'entry coverage');
  return index;
 }
 async function readBytes(response,expected,max=1024*1024){
  assert(response?.ok&&bounded(expected,max),'missing or invalid response');
  // Same-origin cache routes only. Refuse HTML error pages and redirects.
  assert(!response.redirected&&/^application\/json(?:;|$)/i.test(response.headers?.get('Content-Type')||''),'unexpected response type');
  const declared=response.headers?.get('Content-Length');
  const encoding=response.headers?.get('Content-Encoding');
  if((!encoding||encoding==='identity')&&declared!==null&&declared!==undefined&&declared!=='')assert(Number(declared)===expected,'declared byte count');
  if(!response.body?.getReader){const bytes=new Uint8Array(await response.arrayBuffer());assert(bytes.byteLength===expected,'byte count');return bytes;}
  const reader=response.body.getReader(),out=new Uint8Array(expected);let at=0;
  try{while(true){const {value,done}=await reader.read();if(done)break;assert(value instanceof Uint8Array&&at+value.byteLength<=expected,'oversized response');out.set(value,at);at+=value.byteLength;}assert(at===expected,'byte count');return out;}
  finally{try{await reader.cancel()}catch{}reader.releaseLock();}
 }
 function createReader(index,{adapter,identity,baseUrl,fetcher,subtle,allowPreview=false}={}){
  validateIndex(index,adapter);
  assert(identity&&typeof identity.bankSignature==='function'&&typeof identity.practiceKey==='function'&&typeof identity.questionDifficulty==='function'&&typeof identity.parseBank==='function'&&typeof identity.sourceFingerprint==='function'&&typeof identity.countSlots==='function','identity adapter');
  const base=new URL('./nursing-canonical-cache/',baseUrl);
  assert(/^https?:$/.test(base.protocol)&&typeof fetcher==='function','same-origin reader base');
  const enabled=new Set(index.enabledBankIds);
  // Explicit preview capability only passed by offline fixture; never query
  // parameters, localStorage, cookies, user input or remote source content.
  const entryFor=p=>{const row=index.registry.banks.find(x=>x.legacyPath===p);return row&&(enabled.has(row.bankId)||allowPreview===true)?{row,entry:index.entries.find(e=>e.bankId===row.bankId)}:null};
  const matchLegacyRecord=(row,record)=>record&&record.path===row.legacyPath&&(record.category==='mcq'||record.kind==='mcq')&&record.slots===row.slots&&record.scoreable===row.scoreable&&record.signature===row.signature&&Array.isArray(record.questionKeys)&&record.questionKeys.length===row.scoreable;
  const matchRecord=(row,record,sourceCommit)=>sourceCommit===index.sourceCommit&&matchLegacyRecord(row,record);
  const request=async(file,expected)=>{
   assert(safeFile(file),'unsafe file');
   const url=new URL(file,base);assert(url.origin===base.origin&&url.pathname.startsWith(base.pathname),'external resource');
   const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),8000);
   try{const result=await fetcher(url.href,{cache:'no-cache',credentials:'omit',redirect:'error',signal:controller.signal});
    return await readBytes(result,expected);
   }finally{clearTimeout(timer)}
  };
  async function load(p,record,sourceCommit){
   const found=entryFor(p);if(!found)return null;
   const {row,entry}=found;
   if(!matchRecord(row,record,sourceCommit))return {status:'unavailable',reason:'Catalog identity mismatch'};
   try{
    const [bankBytes,presentationBytes]=await Promise.all([request(entry.bankFile,row.bytes),request(entry.presentationFile,entry.presentationBytes)]);
    const decoded=await adapter.decodeCanonicalBank(index.registry,row.bankId,bankBytes,identity,subtle);
    assert(decoded.legacyPath===p&&decoded.source.sourceSha256===entry.sourceSha256&&same(decoded.candidate.legacy.practiceKeys,record.questionKeys),'catalog/source mismatch');
    assert(await adapter.sha256(presentationBytes,subtle)===entry.presentationSha256,'presentation digest');
    const presentation=JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(presentationBytes));
    assert(fields(presentation,'schema|kind|bankId|sourceSha256|markup')&&presentation.schema===1&&presentation.kind==='nursing-reviewed-document-presentation'&&presentation.bankId===row.bankId&&presentation.sourceSha256===entry.sourceSha256&&typeof presentation.markup==='string'&&presentation.markup.length>0,'presentation data');
    // The app must use its existing DOMPurify and link/image safety decorator on
    // markup before insertion. This loader never writes innerHTML.
    return {status:'ready',legacyPath:p,bank:decoded.bank,presentation:{...decoded.presentation,markup:presentation.markup}};
   }catch{return {status:'fallback',reason:'Canonical content verification failed'};}
  }
  async function verifyLegacyFallback(p,record,sourceCommit,md){
   const found=entryFor(p);// A stale registry must never serve canonical bytes. It can only permit
   // the exact immutable legacy source if current metadata and source digest
   // still independently match (ordinary rolling deployment/cache recovery).
   assert(found&&hex(sourceCommit,40)&&matchLegacyRecord(found.row,record)&&typeof md==='string','fallback identity');
   const bytes=new TextEncoder().encode(md);assert(await adapter.sha256(bytes,subtle)===found.entry.sourceSha256,'legacy source digest');
   const bank=identity.parseBank(md),row=found.row;
   assert(bank.total===row.scoreable&&bank.items.length===row.scoreable&&bank.rejected.length===0&&identity.countSlots(md)===row.slots&&identity.bankSignature(bank.items)===row.signature&&same(bank.items.map(identity.practiceKey),record.questionKeys),'legacy fallback parity');
   return bank;
  }
  return {load,verifyLegacyFallback,isSelected:p=>Boolean(entryFor(p))};
 }
 return {validateIndex,createReader};
});
