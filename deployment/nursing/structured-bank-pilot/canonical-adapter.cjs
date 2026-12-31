'use strict';
// Pure canonical bank decoder (no network, storage or DOM writes). Candidate
// registry is intentionally inactive. Browser runtime wiring is a later release.
(function(root,factory){
 if(typeof module==='object'&&module.exports)module.exports=factory();
 else root.JustMockCanonicalBank=factory();
})(typeof globalThis!=='undefined'?globalThis:this,function(){
 const fail=message=>{throw Error('Canonical Nursing bank: '+message)};
 const check=(condition,message)=>{if(!condition)fail(message)};
 const object=x=>x&&typeof x==='object'&&!Array.isArray(x);
 const fields=(v,keys)=>object(v)&&Object.keys(v).sort().join('|')===keys.split('|').sort().join('|');
 const hex=(v,n)=>typeof v==='string'&&new RegExp('^[a-f0-9]{'+n+'}$').test(v);
 const integer=(v,min,max)=>Number.isSafeInteger(v)&&v>=min&&v<=max;
 const string=(v,max)=>typeof v==='string'&&v.trim().length>0&&v.length<=max;
 const legacyPath=p=>typeof p==='string'&&/^Chapters\/[^/]+\/MCQs\/[^/]+\.md$/i.test(p)&&!/[?#%\\\x00-\x1f]/.test(p)&&!p.split('/').some(x=>x==='.'||x==='..');
 const bankId=v=>typeof v==='string'&&/^nursing:[a-z0-9][a-z0-9:-]{1,150}:v[1-9][0-9]*$/.test(v);
 const fingerprint=v=>typeof v==='string'&&/^[a-f0-9]+-\d+$/.test(v);
 function validateRegistry(registry){
  check(fields(registry,'schema|kind|state|activeBankIds|candidateBankIds|banks'),'registry fields');
  check(registry.schema===1&&registry.kind==='nursing-canonical-practice-registry'&&registry.state==='candidate-not-active','registry version/state');
  check(Array.isArray(registry.activeBankIds)&&registry.activeBankIds.length===0,'inactive registry required');
  check(Array.isArray(registry.candidateBankIds)&&Array.isArray(registry.banks)&&registry.banks.length>0&&registry.banks.length<=20,'registry bounds');
  const ids=new Set(),paths=new Set(),files=new Set();
  for(const e of registry.banks){
   check(fields(e,'bankId|legacyPath|path|sha256|bytes|signature|scoreable|slots'),'entry fields');
   check(bankId(e.bankId)&&legacyPath(e.legacyPath)&&/^banks\/[a-f0-9]{64}\.json$/.test(e.path)&&hex(e.sha256,64)&&fingerprint(e.signature),'entry identity');
   check(integer(e.bytes,1,1024*1024)&&integer(e.scoreable,1,200)&&e.scoreable===e.slots,'complete bounded practice bank required');
   check(!ids.has(e.bankId)&&!paths.has(e.legacyPath)&&!files.has(e.path),'duplicate registry identity');
   ids.add(e.bankId);paths.add(e.legacyPath);files.add(e.path);
  }
  check(JSON.stringify([...ids])===JSON.stringify(registry.candidateBankIds),'candidate order mismatch');
  return registry;
 }
 async function sha256(bytes,subtle=globalThis.crypto?.subtle){
  check(subtle&&typeof subtle.digest==='function','SHA-256 unavailable');
  return Array.from(new Uint8Array(await subtle.digest('SHA-256',bytes)),v=>v.toString(16).padStart(2,'0')).join('');
 }
 // The registry itself is created by the reviewed, pinned build. Do not
 // accept a registry supplied by query parameters, user input or another host.
 async function decodeCanonicalBank(registry,bankIdentity,raw,identity,subtle){
  validateRegistry(registry);
  const e=registry.banks.find(b=>b.bankId===bankIdentity);check(e,'unregistered bank');
  const bytes=raw instanceof Uint8Array?raw:raw instanceof ArrayBuffer?new Uint8Array(raw):null;
  check(bytes&&bytes.byteLength===e.bytes,'byte count mismatch');
  check(await sha256(bytes,subtle)===e.sha256,'SHA-256 mismatch');
  let v;try{v=JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(bytes));}catch{fail('invalid UTF-8/JSON')}
  check(fields(v,'schema|kind|state|bankId|exam|chapterId|purpose|locale|presentation|source|legacy|questions'),'bank fields');
  check(v.schema===1&&v.kind==='nursing-canonical-practice-bank'&&v.state==='candidate-not-active'&&v.bankId===e.bankId&&v.exam==='nursing'&&v.purpose==='practice'&&v.locale==='und','bank identity or unsupported profile');
  check(v.chapterId===e.legacyPath.split('/')[1],'chapter mismatch');
  check(fields(v.presentation,'title|defaultTimerMinutes')&&string(v.presentation.title,300)&&integer(v.presentation.defaultTimerMinutes,1,300),'presentation metadata');
  check(fields(v.source,'kind|commit|path|blob|sourceSha256|review')&&v.source.kind==='legacy-markdown'&&hex(v.source.commit,40)&&hex(v.source.blob,40)&&hex(v.source.sourceSha256,64)&&v.source.path===e.legacyPath&&v.source.review==='inherit-existing-publication-only','source record');
  const l=v.legacy;
  check(fields(l,'path|slots|total|rejected|signature|sourceFingerprint|practiceKeys')&&l.path===e.legacyPath&&l.slots===e.slots&&l.total===e.scoreable&&Array.isArray(l.rejected)&&l.rejected.length===0&&l.signature===e.signature&&fingerprint(l.sourceFingerprint)&&Array.isArray(l.practiceKeys)&&l.practiceKeys.length===e.scoreable,'legacy identity');
  check(Array.isArray(v.questions)&&v.questions.length===e.scoreable,'question count');
  const seen=new Set();
  const items=v.questions.map(q=>{
   check(fields(q,'id|legacyId|stem|extra|options|key|explanation|optionRationales|difficulty'),'question fields');
   check(typeof q.legacyId==='string'&&/^\d+-\d+$/.test(q.legacyId)&&!seen.has(q.legacyId)&&q.id===v.bankId+':'+q.legacyId,'question identity');
   seen.add(q.legacyId);
   check(string(q.stem,5000)&&typeof q.extra==='string'&&q.extra.length<=20000&&typeof q.explanation==='string'&&q.explanation.length<=30000&&Array.isArray(q.options)&&q.options.length===4&&q.options.every(x=>string(x,3000))&&['A','B','C','D'].includes(q.key),'question data');
   check(['easy','medium','difficult','unknown'].includes(q.difficulty),'difficulty');
   check(q.optionRationales===null||Array.isArray(q.optionRationales)&&q.optionRationales.length===4&&q.optionRationales.every(x=>string(x,10000)),'option rationale shape');
   const row={id:q.legacyId,stem:q.stem,extra:q.extra,options:q.options.slice(),key:q.key,explanation:q.explanation};
   check(identity.questionDifficulty(row)===q.difficulty,'difficulty mismatch');return row;
  });
  const bank={items,rejected:[],total:l.total};
  check(identity.bankSignature(items)===l.signature,'legacy grading signature mismatch');
  check(JSON.stringify(items.map(identity.practiceKey))===JSON.stringify(l.practiceKeys),'legacy practice keys mismatch');
  return {bank,legacyPath:l.path,bankId:v.bankId,presentation:{...v.presentation},source:{...v.source},candidate:v};
 }
 return {validateRegistry,decodeCanonicalBank,sha256};
});
