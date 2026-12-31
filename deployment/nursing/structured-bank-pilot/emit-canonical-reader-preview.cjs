'use strict';
// Create the real hashed JSON reader payload in a temporary test directory.
// This script is not called by the production build and cannot enable a bank.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),{createHash,webcrypto}=require('node:crypto'),{execFileSync}=require('node:child_process');
const adapter=require('./canonical-adapter.cjs'),loader=require('./canonical-reader.cjs'),format=require('./canonical-document-format.cjs');
const root=path.resolve(__dirname,'../../..'),site=path.join(root,'website'),dir=path.join(root,'content/nursing');
const marked=require(path.join(site,'vendor/marked-15.0.12/marked.min.js'));
const quiz=require(path.join(site,'quiz.js')),routine=require(path.join(site,'routine.js')),progress=require(path.join(site,'progress.js'));
const identity={bankSignature:quiz.bankSignature,practiceKey:routine.practiceKey,questionDifficulty:quiz.questionDifficulty,parseBank:quiz.parseBank,sourceFingerprint:quiz.sourceFingerprint,countSlots:progress.countSlots};
const sha=b=>createHash('sha256').update(b).digest('hex'),json=p=>JSON.parse(fs.readFileSync(p,'utf8'));
async function emitPreview(out){
 // A dedicated caller-created temporary directory only. The website, source
 // directories and any pre-existing file remain untouched.
 assert(fs.lstatSync(out).isDirectory());assert.equal(fs.readdirSync(out).length,0);
 const tmp=fs.realpathSync(require('node:os').tmpdir()),real=fs.realpathSync(out);
 assert(real.startsWith(tmp+path.sep)&&path.basename(real).startsWith('nursing-canonical-reader-preview-'),'private preview directory required');
 assert(!real.startsWith(root+path.sep),'refuse repository output');
 const metrics=json(path.join(site,'study-metrics.json')),sourceCommit=execFileSync('git',['rev-parse','HEAD'],{cwd:root,encoding:'utf8'}).trim();
 assert.equal(metrics.sourceCommit,sourceCommit);
 const {registry,third}=require('./cohort-registry.cjs').loadCohort(),entries=[];
 const records=metrics.chapters.flatMap(c=>c.records);
 for(const entry of registry.banks){
  const bytes=fs.readFileSync(path.join(dir,entry.path)),decoded=await adapter.decodeCanonicalBank(registry,entry.bankId,bytes,identity,webcrypto.subtle),v=decoded.candidate;
  if(entry.bankId===third.bankId){
   assert.equal(v.source.commit,third.commit);assert.equal(v.source.blob,third.blob);assert.equal(v.source.sourceSha256,third.sourceSha256);
   // Full-history CI independently verifies the pinned Git object. The
   // production compiler also supports shallow checkout; it verifies exact
   // current raw/projected bytes and every parsed field below.
  }
  const record=records.find(r=>r.path===entry.legacyPath);assert(record&&record.category==='mcq');
  assert.equal(record.slots,entry.slots);assert.equal(record.scoreable,entry.scoreable);assert.equal(record.signature,entry.signature);assert.deepEqual(record.questionKeys,v.legacy.practiceKeys);
  const src=fs.readFileSync(path.join(root,entry.legacyPath)),projected=fs.readFileSync(path.join(site,'source-cache',entry.legacyPath));
  assert.equal(sha(src),v.source.sourceSha256);assert.deepEqual(projected,src,'Only exact unprojected pilot banks eligible');
  const md=projected.toString('utf8'),legacy=quiz.parseBank(md);assert.deepEqual(decoded.bank,legacy);
  assert.deepEqual(json(path.join(site,'question-bank-cache',entry.legacyPath+'.json')),quiz.compileQuestionBank(md,entry.legacyPath,decoded.bank));
  // Preserve the existing full original document presentation, including
  // introductory notes, sources, anchors and answer detail blocks. Use the same
  // Marked version and deterministic metadata/list transforms. The output is
  // inert JSON, not a public HTML file; the app must still sanitize/decorate.
  const markup=marked.parse(format.standaloneOptionLists(format.compactRawQuestionMetadata(md)),{gfm:true});
  assert(typeof markup==='string'&&markup.includes('<h1>')&&markup.includes('<details'));
  const presentation=Buffer.from(JSON.stringify({schema:1,kind:'nursing-reviewed-document-presentation',bankId:entry.bankId,sourceSha256:v.source.sourceSha256,markup})+'\n');
  const bankFile=entry.sha256+'.json',presentationSha256=sha(presentation),presentationFile=presentationSha256+'.json';
  fs.writeFileSync(path.join(out,bankFile),bytes,{flag:'wx',mode:0o600});
  fs.writeFileSync(path.join(out,presentationFile),presentation,{flag:'wx',mode:0o600});
  assert.equal(sha(fs.readFileSync(path.join(out,bankFile))),entry.sha256);assert.equal(sha(fs.readFileSync(path.join(out,presentationFile))),presentationSha256);
  entries.push({bankId:entry.bankId,bankFile,presentationFile,presentationBytes:presentation.length,presentationSha256,sourceSha256:v.source.sourceSha256});
 }
 const index=loader.validateIndex({schema:1,kind:'nursing-canonical-reader-index',sourceCommit,registry,enabledBankIds:[],entries},adapter);
 fs.writeFileSync(path.join(out,'index.json'),JSON.stringify(index)+'\n',{flag:'wx',mode:0o600});
 return {index,records,identity};
}
module.exports={emitPreview,identity};
