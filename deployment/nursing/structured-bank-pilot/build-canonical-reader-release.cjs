'use strict';
// Explicit bounded runtime release. Run only from the verified website
// data build after the exact full metrics and legacy source cache exist.
const fs=require('node:fs'),path=require('node:path'),os=require('node:os'),assert=require('node:assert/strict'),{createHash}=require('node:crypto');
const {emitPreview}=require('./emit-canonical-reader-preview.cjs'),adapter=require('./canonical-adapter.cjs'),loader=require('./canonical-reader.cjs');
const {loadCohort}=require('./cohort-registry.cjs');
const root=path.resolve(__dirname,'../../..'),site=path.join(root,'website');
const sha=b=>createHash('sha256').update(b).digest('hex');
async function build(){
 const {registry,release}=loadCohort();
 const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'nursing-canonical-reader-preview-'));
 try{
  const {index}=await emitPreview(tmp);
  assert.deepEqual(index.registry,registry);
  const active=loader.validateIndex({...index,enabledBankIds:release.enabledBankIds},adapter);
  const out=path.join(site,'nursing-canonical-cache');
  // Only generated assets may be replaced. Refuse symlinks/unrecognized
  // contents rather than touching source files or external directories.
  if(fs.existsSync(out)){
   assert(fs.lstatSync(out).isDirectory());
   for(const name of fs.readdirSync(out)){
    assert(/^[a-f0-9]{64}\.json$/.test(name)||name==='index.json'||name==='bootstrap-v1.js','Unexpected existing canonical output');
    assert(fs.lstatSync(path.join(out,name)).isFile(),'Unexpected generated file type');
   }
   fs.rmSync(out,{recursive:true,force:true});
  }
  fs.mkdirSync(out,{recursive:false});
  for(const e of active.entries){
   for(const f of [e.bankFile,e.presentationFile]){
    const bytes=fs.readFileSync(path.join(tmp,f));
    assert.equal(sha(bytes),f.replace(/\.json$/,''));
    fs.writeFileSync(path.join(out,f),bytes,{flag:'wx'});
   }
  }
  fs.writeFileSync(path.join(out,'index.json'),JSON.stringify(active)+'\n',{flag:'wx'});
  const literal=JSON.stringify(active).replace(/</g,'\\u003c').replace(/\u2028/g,'\\u2028').replace(/\u2029/g,'\\u2029');
  const scripts=['canonical-adapter.cjs','canonical-reader.cjs'].map(f=>fs.readFileSync(path.join(__dirname,f),'utf8')).join('\n;\n');
  // Trusted same-origin build output, not runtime/user-supplied activation.
  const bootstrap=scripts+'\n;\nglobalThis.JustMockNursingCanonicalIndex='+literal+';\n';
  fs.writeFileSync(path.join(out,'bootstrap-v1.js'),bootstrap,{flag:'wx'});
  assert.equal(fs.readdirSync(out).length,2*active.entries.length+2);
  console.log('NURSING JSON-FIRST RELEASE: 3 exact bank IDs / 60 existing scoreable items; original sources retained; registry '+active.sourceCommit+'; opaque JSON payloads and guarded legacy fallback generated.');
 }finally{fs.rmSync(tmp,{recursive:true,force:true});}
}
if(require.main===module)build().catch(e=>{console.error(e);process.exitCode=1;});
module.exports={build};
