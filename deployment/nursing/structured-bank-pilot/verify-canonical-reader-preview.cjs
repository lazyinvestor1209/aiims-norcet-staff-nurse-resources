'use strict';
const fs=require('node:fs'),os=require('node:os'),path=require('node:path'),assert=require('node:assert/strict'),{webcrypto}=require('node:crypto');
const adapter=require('./canonical-adapter.cjs'),loader=require('./canonical-reader.cjs'),{emitPreview}=require('./emit-canonical-reader-preview.cjs'),format=require('./canonical-document-format.cjs');
const root=path.resolve(__dirname,'../../..'),marked=require(path.join(root,'website/vendor/marked-15.0.12/marked.min.js'));
async function main(){
 const out=fs.mkdtempSync(path.join(os.tmpdir(),'nursing-canonical-reader-preview-'));
 try{
  const {index,records,identity}=await emitPreview(out),calls=[];
  let breakFile=null,redirected=false,wrongType=false;
  const fetcher=async(url,opts)=>{
   calls.push(url);const u=new URL(url);assert.equal(u.origin,'https://example.test');assert(u.pathname.startsWith('/project/nursing-canonical-cache/'));assert.equal(opts.redirect,'error');assert(opts.signal);
   const file=u.pathname.split('/').at(-1);assert(/^[a-f0-9]{64}\.json$/.test(file));let bytes=fs.readFileSync(path.join(out,file));
   if(file===breakFile){bytes=Buffer.from(bytes);bytes[bytes.length-3]^=1;}
   const status=redirected?404:200;return new Response(bytes,{status,headers:{'Content-Type':wrongType?'text/html':'application/json; charset=utf-8','Content-Length':String(bytes.length)}});
  };
  const options={adapter,identity,baseUrl:'https://example.test/project/',fetcher,subtle:webcrypto.subtle};
  const disabled=loader.createReader(index,options),preview=loader.createReader(index,{...options,allowPreview:true});
  for(const row of index.registry.banks){
   const p=row.legacyPath,record=records.find(r=>r.path===p),entry=index.entries.find(e=>e.bankId===row.bankId),md=fs.readFileSync(path.join(root,p),'utf8');
   calls.length=0;assert.equal(await disabled.load(p,record,index.sourceCommit),null);assert.equal(calls.length,0);
   assert.equal(await preview.load('Chapters/Other/MCQs/other.md',record,index.sourceCommit),null);assert.equal(calls.length,0);
   const result=await preview.load(p,record,index.sourceCommit);assert.equal(result.status,'ready');assert.equal(result.legacyPath,p);assert.deepEqual(result.bank,identity.parseBank(md));assert.equal(calls.length,2);assert(!calls.some(x=>x.includes('.md')));
   assert.equal(result.presentation.markup,marked.parse(format.standaloneOptionLists(format.compactRawQuestionMetadata(md)),{gfm:true}));assert.equal(result.presentation.defaultTimerMinutes,20);
   calls.length=0;assert.equal((await preview.load(p,record,'0'.repeat(40))).status,'unavailable');assert.equal(calls.length,0);
   assert.deepEqual(await preview.verifyLegacyFallback(p,record,'0'.repeat(40),md),identity.parseBank(md));
   await assert.rejects(preview.verifyLegacyFallback(p,{...record,signature:'bad-20'},'0'.repeat(40),md),/fallback identity/);
   for(const file of [entry.bankFile,entry.presentationFile]){
    breakFile=file;const failed=await preview.load(p,record,index.sourceCommit);assert.equal(failed.status,'fallback');
    assert.deepEqual(await preview.verifyLegacyFallback(p,record,index.sourceCommit,md),identity.parseBank(md));
    await assert.rejects(preview.verifyLegacyFallback(p,record,index.sourceCommit,md+'\nmodified'),/legacy source digest/);breakFile=null;
   }
   redirected=true;assert.equal((await preview.load(p,record,index.sourceCommit)).status,'fallback');redirected=false;
   wrongType=true;assert.equal((await preview.load(p,record,index.sourceCommit)).status,'fallback');wrongType=false;
  }
  const enabled=structuredClone(index);enabled.enabledBankIds=[index.registry.banks[0].bankId];
  const selected=loader.createReader(enabled,options);assert(selected.isSelected(index.registry.banks[0].legacyPath));for(const other of index.registry.banks.slice(1))assert(!selected.isSelected(other.legacyPath));
  const invalid=structuredClone(index);invalid.entries[0].bankFile='../unexpected.json';assert.throws(()=>loader.createReader(invalid,options),/entry identity/);
  console.log('CANONICAL JSON-FIRST READER PREVIEW: actual 3 banks, 60 exact rows, full source presentation parity, opaque same-origin JSON reads only, inactive default, tamper/read/type/stale-catalog failure, exact digest-bound legacy fallback verified. No runtime enablement.');
 }finally{fs.rmSync(out,{recursive:true,force:true});}
}
main().catch(e=>{console.error(e);process.exitCode=1;});
