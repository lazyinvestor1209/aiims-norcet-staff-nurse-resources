'use strict';
// Build-only binding for the five reserved New Year originals. Nothing here
// authenticates a reviewer: exact source commits, immutable source pins and
// recorded review anchors complement (never replace) independent PR review.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),{createHash}=require('node:crypto'),{execFileSync}=require('node:child_process');
const SSC=require('../../website/ssc-catalog.js');
const IDs=Object.freeze({
 'norcet-mains-new-year-2027-special':{group:'norcet-mains-practice',title:'NORCET 12 Mains · New Year 2027 Special Mock',reviewPR:1066},
 'cgl-2026-tier1-mock-14':{group:'cgl-2026-tier1',title:'SSC CGL Tier I · New Year 2027 Special Mock',reviewPR:1064},
 'chsl-2026-tier1-mock-08':{group:'chsl-2026-tier1',title:'SSC CHSL Tier I · New Year 2027 Special Mock',reviewPR:1064},
 'mts-2025-cbe-new-year-2027':{group:'mts-2025-cbe',title:'SSC MTS CBE · New Year 2027 Special Mock',reviewPR:1068},
 'cpo-2026-paper1-new-year-2027':{group:'cpo-2026-paper1',title:'SSC CPO Paper I · New Year 2027 Special Mock',reviewPR:1068}
});
const NURSING='norcet-mains-new-year-2027-special',OLD_ID='norcet-mains-014',OLD_COMMIT='96f1c14ae56bfeb040df9c83c8b6b8c5823bf850';
const SSC_IDS=Object.keys(IDs).filter(x=>x!==NURSING);
const sha=b=>createHash('sha256').update(b).digest('hex'),sha1=b=>createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex');
const hex=(x,n)=>typeof x==='string'&&new RegExp('^[a-f0-9]{'+n+'}$').test(x);
const exact=(v,keys)=>v!==null&&typeof v==='object'&&!Array.isArray(v)&&Object.keys(v).length===keys.length&&keys.every(k=>Object.hasOwn(v,k));
const need=(ok,m)=>{if(!ok)throw Error('New Year release proof: '+m)};
function repoRead(root,rel){
 need(typeof rel==='string'&&/^[A-Za-z0-9._/-]+$/.test(rel)&&rel.split('/').every(x=>x&&x!=='.'&&x!=='..'),'unsafe source path');
 let target=root;for(const part of rel.split('/')){target=path.join(target,part);need(!fs.lstatSync(target).isSymbolicLink(),'source symlink')}
 const s=fs.statSync(target);need(s.isFile()&&s.size>0&&s.size<=2_000_000,'source size/type');return fs.readFileSync(target);
}
const parse=raw=>JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(raw));
function releaseFromSource(raw){
 const source=raw.toString('utf8'),matches=[...source.matchAll(/^\s*const SPECIAL_RELEASE=(null|\{[^\n]*\});\s*$/gm)];
 need(matches.length===1,'missing, duplicate or nonliteral schedule pointer');return JSON.parse(matches[0][1]);
}
function canonicalSSCManifest(d,id){
 const p=IDs[id];need(p&&id!==NURSING,'unknown SSC reserved identity');
 const keys=['id','version','title','profileId','seriesId','seriesTitle','stage','questions','minutes','correctMarks','penalty','seriesHref','questionIds','timedWindows','subjectPenalties'];
 const out=Object.fromEntries(keys.filter(k=>Object.hasOwn(d,k)).map(k=>[k,d[k]]));
 out.title=p.title;out.seriesHref='./exams.html?exam=ssc&mocks=1&series='+p.group;out.languages=['en','hi','bilingual_en_hi'];return out;
}
function pinsForSSC(index,id,profile){
 const prefix='mocks/'+id+'/',manifest=index.mockManifests.filter(r=>r.path===prefix+'manifest.json');
 need(manifest.length===1&&manifest[0].count===1,'SSC manifest reference missing or duplicate');
 const original=profile.subjects.map(s=>{const matches=index.questionBatches.filter(r=>r.path===prefix+s+'.json');need(matches.length===1,'SSC section reference missing or duplicate');return matches[0]});
 const locales=profile.subjects.filter(s=>SSC.hindiSubject(profile.id,s)).map(s=>{const matches=(index.localizationBatches??[]).filter(r=>r.path===prefix+'locales/hi/'+s+'.json'),source=original[profile.subjects.indexOf(s)];need(matches.length===1&&matches[0].sourcePath===source.path&&matches[0].sourceSha256===source.sha256&&matches[0].count===source.count,'SSC locale reference binding mismatch');return matches[0]});
 return {manifest:manifest[0],original,locales};
}
function checked(pin,read,rootPrefix=''){
 need(exact(pin,['path','sha256'])||exact(pin,['path','count','sha256'])||exact(pin,['path','count','sha256','sourcePath','sourceSha256']),'source pin schema');
 const raw=read(rootPrefix+pin.path);need(Buffer.isBuffer(raw)&&hex(pin.sha256,64)&&sha(raw)===pin.sha256,'source digest mismatch '+pin.path);return raw;
}
function requireAncestor(commit,isAncestor){need(hex(commit,40)&&isAncestor(commit),'reviewed commit must be a reachable exact ancestor: '+commit)}
function validateRetirement(retired,{read,gitRead,isAncestor,exists}){
 need(exact(retired,['schema','kind','previousPaperId','previousPR','previousCommit','replacementId','replacementCommit','status','sourcePins'])&&retired.schema===1&&retired.kind==='retired-nursing-original-allocation'&&retired.previousPaperId===OLD_ID&&retired.previousPR===1036&&retired.previousCommit===OLD_COMMIT&&retired.replacementId===NURSING&&retired.status==='retired-never-admit-old-candidate'&&Array.isArray(retired.sourcePins)&&retired.sourcePins.length===5,'missing or malformed exclusive allocation');
 requireAncestor(retired.previousCommit,isAncestor);requireAncestor(retired.replacementCommit,isAncestor);
 const prefix='content/nursing/full-mocks/drafts/'+OLD_ID+'/';
 need(!exists(prefix.slice(0,-1)),'retired candidate cannot re-enter current draft tree');
 const paths=['manifest.json',...Array.from({length:4},(_,i)=>'section-0'+(i+1)+'.json')].map(p=>prefix+p);
 for(let i=0;i<paths.length;i++){const pin=retired.sourcePins[i];need(exact(pin,['path','sha256','blob'])&&pin.path===paths[i]&&hex(pin.sha256,64)&&hex(pin.blob,40),'retired source pin identity');const raw=gitRead(retired.previousCommit,pin.path);need(sha(raw)===pin.sha256&&sha1(raw)===pin.blob,'retired source bytes changed');}
 return retired;
}
function verifyProof({release,sscIndex,nursingIndex,reviewEvidence,retired,read,gitRead,isAncestor,exists,chapterIds,validateCalendar}){
 const sscPresent=SSC_IDS.filter(id=>sscIndex.mockManifests.some(r=>r.path==='mocks/'+id+'/manifest.json'));
 const nursePresent=nursingIndex.releases.filter(r=>r.paperId===NURSING);
 if(release===null){need(sscPresent.length===0&&nursePresent.length===0,'special source inventory must remain held without all-five proof');return {active:false,reservedNumbers:[]};}
 need(validateCalendar(release)!==null&&sscPresent.length===4&&nursePresent.length===1,'all-five proof and exact source inventory required');
 requireAncestor(release.integrationCommit,isAncestor);
 need(exact(reviewEvidence,['schema','kind','records'])&&reviewEvidence.schema===1&&reviewEvidence.kind==='new-year-special-editorial-review-anchors'&&Array.isArray(reviewEvidence.records)&&reviewEvidence.records.length===5,'missing exact review evidence anchors');
 const rev=new Map(reviewEvidence.records.map(r=>[r.id,r]));need(rev.size===5&&Object.keys(IDs).every(id=>rev.has(id)),'missing/duplicated review anchor');
 const old=validateRetirement(retired,{read,gitRead,isAncestor,exists});need(old.replacementCommit===rev.get(NURSING).reviewCommit,'retirement replacement review mismatch');
 need(!nursingIndex.releases.some(r=>r.paperId===OLD_ID),'retired prior paper is not releasable');
 for(const item of release.admissions){
  const info=IDs[item.id],review=rev.get(item.id);need(info&&exact(review,['id','reviewCommit','reference'])&&review.reviewCommit===item.reviewCommit&&new RegExp('^https://github\\.com/lazyinvestor1209/aiims-norcet-staff-nurse-resources/pull/'+info.reviewPR+'#pullrequestreview-[1-9][0-9]*$').test(review.reference),'invalid exact review reference');
  requireAncestor(item.reviewCommit,isAncestor);
  if(item.id!==NURSING){
   const profile=SSC.profiles.find(p=>p.id===info.group),pins=pinsForSSC(sscIndex,item.id,profile),prefix='content/ssc/',draft='Drafts/SSC/New-Year-2027/'+item.id+'/';
   const manifestRaw=checked(pins.manifest,read,prefix),manifest=parse(manifestRaw),draftManifest=parse(gitRead(item.reviewCommit,draft+'manifest.json'));
   assert.deepEqual(manifest,canonicalSSCManifest(draftManifest,item.id),'SSC exact reviewed manifest projection changed');
   need(manifest.profileId===info.group&&manifest.questions===item.questions&&manifest.minutes===item.minutes&&manifest.questions*manifest.correctMarks===item.marks&&pins.manifest.sha256===item.manifestSha256,'SSC profile/manifest proof mismatch');
   const bodies=[];
   for(const pin of [...pins.original,...pins.locales]){
    const raw=checked(pin,read,prefix),rows=parse(raw),draftPath=draft+pin.path.slice(('mocks/'+item.id+'/').length),source=parse(gitRead(item.reviewCommit,draftPath));
    need(Array.isArray(rows)&&Array.isArray(source)&&rows.length===source.length&&rows.length===pin.count&&rows.every(q=>q.reviewed===true),'SSC exact reviewed source count/flag mismatch');
    assert.deepEqual(rows,source.map(q=>({...q,reviewed:true})),'SSC exact reviewed question or locale changed');
    bodies.push(raw);
   }
   // Exact ordered English section bytes, then eligible Hindi sidecars.
   need(sha(Buffer.concat(bodies))===item.paperSha256,'SSC paper proof digest mismatch');
  }else{
   const row=nursePresent[0];need(row.version===1&&row.review?.sourceCommit===item.reviewCommit&&row.review?.difficulty?.level==='L3'&&row.manifest.sha256===item.manifestSha256,'Nursing reviewed manifest/difficulty proof mismatch');checked(row.manifest,read);
   const qs=[];for(let i=0;i<4;i++){const pin=row.sections[i],section=parse(checked(pin,read)),draft=parse(gitRead(item.reviewCommit,'content/nursing/full-mocks/drafts/'+NURSING+'/section-0'+(i+1)+'.json'));assert.deepEqual(section.questions,draft.questions,'Nursing exact reviewed section changed');qs.push(...section.questions)}
   need(qs.length===160&&Array.isArray(chapterIds)&&chapterIds.length===35&&new Set(chapterIds).size===35,'Nursing exact payload scope mismatch');
   const payload={schema:1,kind:'nursing-json-master-paper',paperId:NURSING,version:1,profile:'norcet-mains-practice',chapterIds:chapterIds.slice().sort(),questions:qs};
   need(sha(Buffer.from(JSON.stringify(payload)+'\n'))===item.paperSha256,'Nursing exact payload proof digest mismatch');
  }
 }
 return {active:true,reservedNumbers:[14]};
}
function validateInventory(root){
 const read=p=>repoRead(root,p),release=releaseFromSource(read('website/practice-schedule.js')),calendar=require(path.join(root,'website/practice-schedule.js'));
 const sscIndex=parse(read('content/ssc/source-index.json')),nursingIndex=parse(read('deployment/nursing/json-master-releases.json'));
 const gitRead=(commit,p)=>execFileSync('git',['show',commit+':'+p],{cwd:root,maxBuffer:2_000_000});
 const isAncestor=commit=>{try{execFileSync('git',['merge-base','--is-ancestor',commit,'HEAD'],{cwd:root,stdio:'ignore'});return true}catch{return false}};
 const exists=p=>fs.existsSync(path.join(root,p));
 const chapterIds=fs.readdirSync(path.join(root,'Chapters'),{withFileTypes:true}).filter(e=>e.isDirectory()&&e.name!=='General-Knowledge-and-Aptitude').map(e=>e.name);
 return verifyProof({release,sscIndex,nursingIndex,reviewEvidence:release===null?null:parse(read('deployment/holiday-special/reviewed-sources.json')),retired:release===null?null:parse(read('deployment/holiday-special/retired-nursing-014.json')),read,gitRead,isAncestor,exists,chapterIds,validateCalendar:calendar.validateSpecialRelease});
}
function assertSpecialDifficulty(data,levels){
 for(const id of SSC_IDS)if(data.mocks.some(m=>m.id===id))need(levels.get(id)?.reviewed===true&&levels.get(id)?.level==='L3','special must have exact reviewed L3 difficulty evidence: '+id);
}
if(require.main===module){const status=validateInventory(path.resolve(__dirname,'../..'));console.log('NEW YEAR SPECIAL:',status.active?'exact all-five inventory proof validated':'held; no special inventory');}
module.exports={IDs,SSC_IDS,NURSING,OLD_ID,OLD_COMMIT,sha,sha1,releaseFromSource,canonicalSSCManifest,pinsForSSC,verifyProof,validateInventory,assertSpecialDifficulty};
