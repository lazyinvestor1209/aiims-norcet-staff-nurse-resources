'use strict';
// Mandatory offline admission check for the full-history CI checkout.
// No git fetch, credential, external request or checkout mutation is used.
const fs=require('node:fs'),path=require('node:path');
const {execFileSync}=require('node:child_process');
const assert=require('node:assert/strict');
const {createHash}=require('node:crypto');
const {sourcePathOK,questionDigest}=require('../../website/master-composite.cjs');
const {parseBank,questionDifficulty}=require('../../website/quiz.js');
const {practiceKey}=require('../../website/routine.js');
const digest=raw=>createHash('sha256').update(raw).digest('hex');
const isSha=s=>typeof s==='string'&&/^[a-f0-9]{40}$/.test(s);
function verifyHistory(manifest,cwd,git=(...args)=>execFileSync('git',args,{cwd,stdio:['ignore','pipe','pipe'],maxBuffer:8*1024*1024,env:{...process.env,GIT_NO_LAZY_FETCH:'1',GIT_NO_REPLACE_OBJECTS:'1'}})){
 assert(manifest?.schema===1&&manifest.papers&&typeof manifest.papers==='object'&&!Array.isArray(manifest.papers),'Invalid composite manifest');
 const papers=Object.entries(manifest.papers);
 if(!papers.length)return {papers:0,reused:0};
 const head=git('rev-parse','HEAD').toString().trim();assert(isSha(head),'Invalid HEAD');
 assert.equal(git('rev-parse','--is-shallow-repository').toString().trim(),'false','Composite admission requires full Git history');
 const commits=new Map(),sources=new Map();
 let total=0;
 for(const [paper,entry] of papers){
  const commit=entry?.sourceCommit;
  assert(isSha(commit),'Invalid historical source commit: '+paper);
  if(!commits.has(commit)){
   assert.equal(git('cat-file','-t',commit).toString().trim(),'commit','Historical source must be a Git commit');
   try{git('merge-base','--is-ancestor',commit,head)}catch{throw Error('Historical source commit is not ancestor of checked-out HEAD: '+commit)}
   const holds=JSON.parse(git('show',commit+':deployment/publication-holds.json').toString('utf8'));
   assert(holds.schema===1&&Array.isArray(holds.entries),'Missing exact historical publication hold policy');
   commits.set(commit,new Set(holds.entries.map(r=>r.path)));
  }
  assert(Array.isArray(entry.reused)&&entry.reused.length===128,'Expected 128 exact reuse source records');
  for(const row of entry.reused){
   assert(sourcePathOK(row.sourcePath)&&isSha(row.sourceBlob),'Invalid original practice source path/blob');
   assert(!commits.get(commit).has(row.sourcePath),'Historical source was held: '+row.sourcePath);
   const key=commit+':'+row.sourcePath;
   if(!sources.has(key)){
    // NUL-terminated ls-tree, exact file name and regular blob. Do not
    // accept an arbitrary historical blob or a Git pathspec expansion.
    const record=git('ls-tree','-z',commit,'--',row.sourcePath).toString('utf8');
    const match=/^100644 blob ([a-f0-9]{40})\t([^\0]+)\0$/.exec(record);
    assert(match&&match[2]===row.sourcePath,'Exact historical practice path not found: '+row.sourcePath);
    const raw=git('cat-file','blob',match[1]),md=raw.toString('utf8');
    assert(/\boriginal\b/i.test(md.slice(0,1600)),'Historical source is not marked original practice: '+row.sourcePath);
    sources.set(key,{blob:match[1],digest:digest(raw),items:parseBank(md).items});
   }
   const source=sources.get(key),matches=source.items.filter(q=>q.id===row.sourceId);
   assert.equal(source.blob,row.sourceBlob,'Exact source commit/path/blob binding mismatch');
   assert.equal(source.digest,row.sourceFileDigest,'Historical source file bytes mismatch');
   assert.equal(matches.length,1,'Historical source ID missing or ambiguous');
   assert.equal(questionDigest(matches[0]),row.sourceQuestionDigest,'Historical item digest mismatch');
   assert.equal(practiceKey(matches[0]),row.sourcePracticeKey,'Historical practice key mismatch');
   assert.equal(questionDifficulty(matches[0]),row.difficulty,'Historical difficulty mismatch');
   total++;
  }
 }
 return {papers:papers.length,reused:total};
}
if(require.main===module){
 const cwd=path.resolve(__dirname,'../..'),manifest=JSON.parse(fs.readFileSync(path.join(cwd,'deployment/master-mock-composites.json'),'utf8'));
 console.log('Reviewed composite historical provenance:',JSON.stringify(verifyHistory(manifest,cwd)));
}
module.exports={verifyHistory};
