'use strict';
// Reviewed JSON source admission only. The release index is separate from authoring drafts.
// All callers must provide the complete existing/held corpus stem set and reserved numbers.
// A successful structural validation is not independent clinical/semantic approval.
const {createHash}=require('node:crypto');
const J=require('./master-json-paper.js');
const {MAINS_PROFILE}=require('./master-mocks.cjs');
const {practiceKey}=require('./routine.js');
const sha=bytes=>createHash('sha256').update(bytes).digest('hex');
function fail(msg){throw Error('JSON master admission: '+msg)}
function exact(o,ks){return o!==null&&typeof o==='object'&&!Array.isArray(o)&&Object.keys(o).length===ks.length&&ks.every(k=>Object.hasOwn(o,k))}
const digest=s=>typeof s==='string'&&/^[a-f0-9]{64}$/.test(s);
const sha1=s=>typeof s==='string'&&/^[a-f0-9]{40}$/.test(s);
function decode(b){return JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(b))}
const rootPrefix=(id,v)=>'content/nursing/full-mocks/released/'+id+'/v'+v+'/';
function checkedRead(read,pin,expectedPath){
 if(!exact(pin,['path','sha256'])||pin.path!==expectedPath||!digest(pin.sha256))fail('invalid source pin');
 const bytes=read(pin.path);if(!Buffer.isBuffer(bytes)||bytes.length<1||bytes.length>2_000_000||sha(bytes)!==pin.sha256)fail('source digest mismatch: '+pin.path);
 return decode(bytes);
}
function reviewOk(r){
 if(!exact(r,['clinical','semantic','coaching','workflow','difficulty','sourceCommit'])||!sha1(r.sourceCommit))return false;
 // Human/independent review evidence is addressed by immutable Git blob IDs.
 if(!['clinical','semantic','coaching','workflow'].every(k=>sha1(r[k])))return false;
 const d=r.difficulty;
 if(!exact(d,['method','level','confidence','evidenceBlob'])||d.method!=='weighted-five-factor-v1'||!/^L[1-6]$/.test(d.level)||!['low','medium','high'].includes(d.confidence)||!sha1(d.evidenceBlob))return false;
 return true;
}
function buildJsonMasterCatalog(index,{read,chapterIds,reservedNumbers,existingStems,existingKeys,verifyReview}={}){
 if(!exact(index,['schema','releases'])||index.schema!==1||!Array.isArray(index.releases)||index.releases.length>100)fail('invalid release index');
 if(typeof read!=='function'||typeof verifyReview!=='function'||!(reservedNumbers instanceof Set)||!(existingStems instanceof Set)||!(existingKeys instanceof Set)||!Array.isArray(chapterIds)||chapterIds.length!==36||new Set(chapterIds).size!==36||!chapterIds.includes('General-Knowledge-and-Aptitude'))fail('missing complete admission context');
 const chapters=chapterIds.filter(c=>c!=='General-Knowledge-and-Aptitude').sort(),stems=new Set([...existingStems].map(J.norm)),keys=new Set(existingKeys),numbers=new Set(reservedNumbers),paperIds=new Set(),records=[],payloads=[];
 for(const row of index.releases){
  if(!exact(row,['paperId','version','manifest','sections','review'])||row.version!==1||!J.identity(row.paperId,row.version)||!Array.isArray(row.sections)||row.sections.length!==4||!reviewOk(row.review)||verifyReview(row)!==true)fail('unreviewed or invalid release row');
  const number=J.num(row.paperId),special=row.paperId===J.SPECIAL;if(paperIds.has(row.paperId)||!special&&numbers.has(number))fail('reserved or duplicate Mains number/identity');
  paperIds.add(row.paperId);if(!special)numbers.add(number);
  const prefix=rootPrefix(row.paperId,row.version),manifest=checkedRead(read,row.manifest,prefix+'manifest.json');
  if(!exact(manifest,['schema','kind','paperId','version','profile','sections','editorialDifficulty','state','origin'])||manifest.schema!==1||manifest.kind!=='nursing-json-master-release'||manifest.paperId!==row.paperId||manifest.version!==row.version||manifest.state!=='reviewed-release'||manifest.origin!=='original-practice'||!exact(manifest.profile,Object.keys(MAINS_PROFILE))||Object.keys(MAINS_PROFILE).some(k=>manifest.profile[k]!==MAINS_PROFILE[k])||!exact(manifest.editorialDifficulty,['easy','medium','difficult'])||manifest.editorialDifficulty.easy!==(special?64:48)||manifest.editorialDifficulty.medium!==(special?64:80)||manifest.editorialDifficulty.difficult!==32||!Array.isArray(manifest.sections)||manifest.sections.length!==4)fail('invalid published release manifest');
  const questions=[];
  for(let i=0;i<4;i++){
   const path=prefix+'section-'+String(i+1).padStart(2,'0')+'.json',pin=row.sections[i];
   if(manifest.sections[i]!==pin?.sha256)fail('manifest section digest mismatch');
   const s=checkedRead(read,pin,path);
   if(!exact(s,['schema','kind','paperId','version','section','minutes','state','questions'])||s.schema!==1||s.kind!=='nursing-json-master-section'||s.paperId!==row.paperId||s.version!==row.version||s.section!==i+1||s.minutes!==45||s.state!=='reviewed-release'||!Array.isArray(s.questions)||s.questions.length!==40)fail('invalid released section');
   questions.push(...s.questions);
  }
  const payload={schema:1,kind:'nursing-json-master-paper',paperId:row.paperId,version:row.version,profile:J.PROFILE,chapterIds:chapters,questions};
  const items=J.validatePayload(payload),questionKeys=items.map(practiceKey),coverage=Object.fromEntries(chapterIds.map(c=>[c,0]));
  for(const [i,q] of items.entries()){
   const s=J.norm(q.stem),k=questionKeys[i];
   if(stems.has(s)||keys.has(k))fail('duplicate published or held question: '+q.id);
   stems.add(s);keys.add(k);coverage[q.chapter]++;
  }
  const bytes=Buffer.from(JSON.stringify(payload)+'\n','utf8'),payloadDigest=sha(bytes);
  const record={format:'nursing-json-v1',path:J.identity(row.paperId,row.version),title:special?'NORCET Mains 2027 – New Year Special':'NORCET Mains — Full Mock '+String(number).padStart(3,'0'),number,...(special?{paperId:J.SPECIAL}:{}),category:'mock',slots:160,scoreable:160,questionKeys,signature:payloadDigest+'-160',profile:J.PROFILE,coverage,difficulty:J.tally(items),payloadDigest,payloadBytes:bytes.length,mockDifficulty:{reviewed:true,level:row.review.difficulty.level,confidence:row.review.difficulty.confidence}};
  records.push(record);payloads.push({path:'master-json-data/'+payloadDigest+'.json',bytes,record});
 }
 return {records,payloads,slots:records.length*160,banks:records.length}
}
module.exports={buildJsonMasterCatalog};
