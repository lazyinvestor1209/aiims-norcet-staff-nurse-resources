'use strict';
// Real isolated synthetic Git objects verify path/commit/blob binding; no
// network, repository mutation, clinical material or learner state.
const fs=require('node:fs'),os=require('node:os'),path=require('node:path');
const {execFileSync}=require('node:child_process');
const assert=require('node:assert/strict');
const {verifyHistory}=require('./verify-reuse-source-history.cjs');
const {questionDigest,sha}=require('../../website/master-composite.cjs');
const {parseBank}=require('../../website/quiz.js');
const {practiceKey}=require('../../website/routine.js');
const cwd=fs.mkdtempSync(path.join(os.tmpdir(),'composite-provenance-'));
const git=(...args)=>execFileSync('git',args,{cwd,stdio:['ignore','pipe','pipe']}).toString().trim();
const write=(p,text)=>{const target=path.join(cwd,p);fs.mkdirSync(path.dirname(target),{recursive:true});fs.writeFileSync(target,text)};
try{
 git('init','-q');git('config','user.email','fixture@example.invalid');git('config','user.name','Synthetic Fixture');
 const sourcePath='Chapters/Fixture/MCQs/Original-Quiz.md',otherPath='Chapters/Fixture/MCQs/Other-Original-Quiz.md',heldPath='Chapters/Fixture/MCQs/Restricted-Quiz.md';
 const md='# Original synthetic practice\n\n## Q1. Fixture stem\nDifficulty: Medium\n\nA. Alpha\nB. Beta\nC. Gamma\nD. Delta\n\n<details><summary>Answer</summary>\nCorrect answer: A\n- A. Alpha.\n- B. Beta.\n- C. Gamma.\n- D. Delta.\n</details>\n';
 write(sourcePath,md);write(otherPath,md.replace('Fixture stem','Other fixture stem'));write(heldPath,md);write('deployment/publication-holds.json',JSON.stringify({schema:1,entries:[{path:heldPath}]}));
 git('add','.');git('commit','-qm','Original source');const sourceCommit=git('rev-parse','HEAD'),sourceBlob=git('rev-parse',sourceCommit+':'+sourcePath),q=parseBank(md).items[0];
 write('note.txt','later');git('add','.');git('commit','-qm','Later approved baseline');
 const row={sourcePath,sourceBlob,sourceFileDigest:sha(md),sourceId:q.id,sourceQuestionDigest:questionDigest(q),sourcePracticeKey:practiceKey(q),difficulty:'medium'};
 const packet=(r=row,commit=sourceCommit)=>({schema:1,papers:{fixture:{sourceCommit:commit,reused:Array.from({length:128},()=>r)}}});
 assert.deepEqual(verifyHistory(packet(),cwd),{papers:1,reused:128});
 assert.throws(()=>verifyHistory(packet({...row,sourcePath:otherPath}),cwd),/binding mismatch/);
 assert.throws(()=>verifyHistory(packet({...row,sourcePath:'Chapters/Fixture/MCQs/Missing.md'}),cwd),/path not found/);
 assert.throws(()=>verifyHistory(packet({...row,sourceBlob:'a'.repeat(40)}),cwd),/binding mismatch/);
 assert.throws(()=>verifyHistory(packet({...row,sourceId:'wrong'}),cwd),/ID missing/);
 assert.throws(()=>verifyHistory(packet({...row,sourcePracticeKey:'wrong'}),cwd),/practice key mismatch/);
 assert.throws(()=>verifyHistory(packet({...row,sourcePath:'Chapters/Fixture/Previous-Year-Questions/Original.md'}),cwd),/source path\/blob/);
 assert.throws(()=>verifyHistory(packet({...row,sourcePath:'Chapters/Fixture/Mock-Tests/Original.md'}),cwd),/source path\/blob/);
 for(const name of ['PYQ-Original.md','Previous-Year-Original.md','previous_year-original.md','Past-Paper-Original.md','Memory-Based-Original.md'])assert.throws(()=>verifyHistory(packet({...row,sourcePath:'Chapters/Fixture/MCQs/'+name}),cwd),/source path\/blob/);
 assert.throws(()=>verifyHistory(packet({...row,sourcePath:heldPath}),cwd),/Historical source was held/);
 assert.throws(()=>verifyHistory(packet(row,'f'.repeat(40)),cwd),/git|commit/i);
 const orphan=git('commit-tree',git('rev-parse','HEAD^{tree}'),'-m','Unrelated synthetic root');
 assert.throws(()=>verifyHistory(packet(row,orphan),cwd),/not ancestor/);
 const fakeSnapshot=path.join(cwd,'deployment/nursing/reuse-snapshots',sourceBlob+'.md');fs.mkdirSync(path.dirname(fakeSnapshot),{recursive:true});fs.writeFileSync(fakeSnapshot,md);
 assert.throws(()=>verifyHistory(packet({...row,sourcePath:'Chapters/Fixture/MCQs/Not-Source.md'}),cwd),/path not found/);
 console.log('Composite source history: exact commit ancestry, path, blob, ID and held/PYQ/mock/snapshot rejection passed.');
}finally{fs.rmSync(cwd,{recursive:true,force:true})}
