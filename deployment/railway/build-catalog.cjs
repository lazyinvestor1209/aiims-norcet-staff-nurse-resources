/* Compose exact reviewed Railway source JSON; no raw source routes. */
'use strict';
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const S=require('../../website/railway-catalog.js');
const sha=s=>crypto.createHash('sha256').update(s,'utf8').digest('hex');
const root=path.resolve(__dirname,'../..'),source=path.join(root,'content/railway'),target=path.join(root,'website/railway-catalog.json');
const need=(v,m)=>{if(!v)throw Error(m)};
function compose({read,hash=sha,validate=S.validate}){
 const index=JSON.parse(read('source-index.json'));need(index.schema===1&&index.exam==='railway'&&index.profilePath==='profile.json','Invalid Railway source index');
 const p=read('profile.json');need(hash(p)===index.profileSha256,'Railway profile digest mismatch');const evidence=JSON.parse(p);
 need(evidence.id===S.profile.id&&evidence.minutes===90&&evidence.questions===100&&evidence.timing==='overall'&&evidence.sectionalLock===false&&evidence.correctMarks.numerator===1&&evidence.correctMarks.denominator===1&&evidence.incorrectMarks.numerator===-1&&evidence.incorrectMarks.denominator===3&&JSON.stringify(evidence.supportedPracticeLanguages)===JSON.stringify(['en','hi']),'Railway official profile differs');
 const paths=new Set(['source-index.json','profile.json']),questions=[],mocks=[];
 for(const item of index.questionBatches){need(/^mocks\/rrb-level1-cen09-2025-cbt-mock-[0-9]{2}\/(science|quant|reasoning|general-awareness)\.json$/.test(item.path)&&!paths.has(item.path),'Invalid Railway question path');paths.add(item.path);const raw=read(item.path);need(hash(raw)===item.sha256,'Railway question digest mismatch');const batch=JSON.parse(raw);need(Array.isArray(batch)&&batch.length===item.count,'Railway source count mismatch');questions.push(...batch)}
 for(const item of index.mockManifests){need(/^mocks\/rrb-level1-cen09-2025-cbt-mock-[0-9]{2}\/manifest\.json$/.test(item.path)&&!paths.has(item.path),'Invalid Railway manifest path');paths.add(item.path);const raw=read(item.path);need(hash(raw)===item.sha256,'Railway manifest digest mismatch');mocks.push(JSON.parse(raw))}
 need(index.expectedCounts.questions===questions.length&&index.expectedCounts.mocks===mocks.length,'Railway expected counts mismatch');
 return JSON.stringify(validate({schema:1,exam:'railway',questionCount:questions.length,questions,mocks}),null,2)+'\n';
}
if(require.main===module){const raw=compose({read:p=>{const full=path.join(source,p);need(fs.statSync(full).isFile()&&!fs.lstatSync(full).isSymbolicLink(),'Unsafe Railway source path');return fs.readFileSync(full,'utf8')}});fs.writeFileSync(target,raw,'utf8');const d=JSON.parse(raw),summary=S.validateSummary({schema:1,exam:'railway',profileId:S.profile.id,questionCount:d.questionCount,mocks:d.mocks.map(({id,title,profileId,questions,minutes,languages})=>({id,title,profileId,questions,minutes,languages}))});fs.writeFileSync(path.join(root,'website/railway-manifest.json'),JSON.stringify(summary)+'\n','utf8');console.log('Validated Railway catalog:',JSON.parse(raw).questionCount,'questions');}
module.exports={compose};
