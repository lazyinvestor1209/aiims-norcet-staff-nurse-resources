/* Compose exact reviewed Railway source JSON; no raw source routes. */
'use strict';
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const S=require('../../website/railway-catalog.js');
const sha=s=>crypto.createHash('sha256').update(s,'utf8').digest('hex');
const root=path.resolve(__dirname,'../..'),source=path.join(root,'content/railway'),target=path.join(root,'website/railway-catalog.json');
const need=(v,m)=>{if(!v)throw Error(m)};
function compose({read,hash=sha,validate=S.validate,review=null}){
 const index=JSON.parse(read('source-index.json'));need(index.schema===1&&index.exam==='railway'&&index.profilePath==='profile.json','Invalid Railway source index');
 const p=read('profile.json');need(hash(p)===index.profileSha256,'Railway profile digest mismatch');const evidence=JSON.parse(p);
 need(evidence.id===S.profile.id&&evidence.minutes===90&&evidence.questions===100&&evidence.timing==='overall'&&evidence.sectionalLock===false&&evidence.correctMarks.numerator===1&&evidence.correctMarks.denominator===1&&evidence.incorrectMarks.numerator===-1&&evidence.incorrectMarks.denominator===3&&JSON.stringify(evidence.supportedPracticeLanguages)===JSON.stringify(['en','hi']),'Railway official profile differs');
 const paths=new Set(['source-index.json','profile.json']),questions=[],mocks=[];
 for(const item of index.questionBatches){need(/^mocks\/rrb-level1-cen09-2025-cbt-mock-[0-9]{2}\/(science|quant|reasoning|general-awareness)\.json$/.test(item.path)&&!paths.has(item.path),'Invalid Railway question path');paths.add(item.path);const raw=read(item.path);need(hash(raw)===item.sha256,'Railway question digest mismatch');const batch=JSON.parse(raw);need(Array.isArray(batch)&&batch.length===item.count,'Railway source count mismatch');questions.push(...batch)}
 for(const item of index.mockManifests){need(/^mocks\/rrb-level1-cen09-2025-cbt-mock-[0-9]{2}\/manifest\.json$/.test(item.path)&&!paths.has(item.path),'Invalid Railway manifest path');paths.add(item.path);const raw=read(item.path);need(hash(raw)===item.sha256,'Railway manifest digest mismatch');mocks.push(JSON.parse(raw))}
 need(index.expectedCounts.questions===questions.length&&index.expectedCounts.mocks===mocks.length,'Railway expected counts mismatch');
 const catalog=validate({schema:1,exam:'railway',questionCount:questions.length,questions,mocks});
 if(review){
  const levels=require('../mock-difficulty.cjs').validateReviews(review);
  for(const r of levels){need(r.family==='railway','Unexpected Railway difficulty family');const m=mocks.find(x=>x.id===r.sourceId);need(m,'Reviewed Railway mock missing');const records=[...index.mockManifests.filter(x=>x.path===`mocks/${m.id}/manifest.json`),...index.questionBatches.filter(x=>x.path.startsWith(`mocks/${m.id}/`)),{path:index.profilePath,sha256:index.profileSha256}];
   need(JSON.stringify(r.sourceFiles)===JSON.stringify(records.map(x=>({path:'content/railway/'+x.path,sha256:x.sha256}))),'Railway difficulty review source pins mismatch');
   const mix={easy:0,medium:0,difficult:0};for(const q of questions.filter(q=>q.mockId===m.id))mix[q.difficulty]++;
   need(JSON.stringify(mix)===JSON.stringify(r.evidence.itemMix)&&r.evidence.items===m.questions,'Railway difficulty item mix mismatch');
   m.mockDifficulty={reviewed:true,level:r.level,confidence:r.confidence};
  }
 }
 return JSON.stringify(catalog,null,2)+'\n';
}
function readSource(p){const full=path.join(source,p);need(fs.statSync(full).isFile()&&!fs.lstatSync(full).isSymbolicLink(),'Unsafe Railway source path');return fs.readFileSync(full,'utf8')}
function normalized(s){return s.normalize('NFKC').toLowerCase().replace(/[^\p{L}\p{N}]/gu,'')}
function checkCrossBank(data,ssc){const stems=new Set;for(const q of ssc.questions){if(typeof q.text==='string')stems.add(normalized(q.text));if(typeof q.translations?.hi?.text==='string')stems.add(normalized(q.translations.hi.text));}for(const q of data.questions)need(!stems.has(normalized(q.text))&&!stems.has(normalized(q.translations.hi.text)),'Exact Railway/SSC duplicate: '+q.id)}
if(require.main===module){
 const raw=compose({read:readSource,review:JSON.parse(readSource('difficulty-reviewed.json'))}),d=JSON.parse(raw);
 checkCrossBank(d,JSON.parse(fs.readFileSync(path.join(root,'website/ssc-catalog.json'),'utf8')));
 const summary=S.validateSummary({schema:1,exam:'railway',profileId:S.profile.id,questionCount:d.questionCount,catalogDigest:sha(raw),catalogBytes:Buffer.byteLength(raw),mocks:d.mocks.map(({id,title,profileId,questions,minutes,languages,mockDifficulty})=>({id,title,profileId,questions,minutes,languages,mockDifficulty,stage:'Level 1 CBT',correctMarks:1,penalty:1/3,seriesHref:'./railway/mock-tests/'+id+'/'}))});
 fs.writeFileSync(target,raw,'utf8');fs.writeFileSync(path.join(root,'website/railway-manifest.json'),JSON.stringify(summary)+'\n','utf8');console.log('Validated Railway catalog:',d.questionCount,'questions');
}
module.exports={compose,checkCrossBank};
