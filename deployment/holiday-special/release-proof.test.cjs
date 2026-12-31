'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),p=require('./release-proof.cjs'),C=require('../../website/practice-schedule.js'),SSC=require('../../website/ssc-catalog.js');
const raw=o=>Buffer.from(JSON.stringify(o)+'\n');
const c='c'.repeat(40),n='d'.repeat(40),i='e'.repeat(40),refs={1064:'11',1066:'22',1068:'33'};
function fixture(){
 const files=new Map(),gitFiles=new Map(),put=(path,value)=>{let b=raw(value);files.set(path,b);return {path,sha256:p.sha(b)}},gitPut=(commit,path,value)=>gitFiles.set(commit+':'+path,raw(value));
 const sscIndex={mockManifests:[],questionBatches:[],localizationBatches:[]},nursingIndex={releases:[]},admissions=[],records=[],chapterIds=Array.from({length:35},(_,j)=>'chapter-'+j);
 for(const [id,info] of Object.entries(p.IDs)){
  const reviewCommit=id===p.NURSING?n:c;
  records.push({id,reviewCommit,reference:'https://github.com/lazyinvestor1209/aiims-norcet-staff-nurse-resources/pull/'+info.reviewPR+'#pullrequestreview-'+refs[info.reviewPR]});
  let manifestSha256,paperSha256,questions,minutes,marks;
  if(id===p.NURSING){
   const base='fixture/nursing/',draft='content/nursing/full-mocks/drafts/'+id+'/',rows=Array.from({length:160},(_,j)=>({id:'n'+j})),sections=[];
   for(let j=0;j<4;j++){const value={questions:rows.slice(j*40,j*40+40)};sections.push(put(base+'section-'+j+'.json',value));gitPut(reviewCommit,draft+'section-0'+(j+1)+'.json',value);}
   const manifest=put(base+'manifest.json',{id});manifestSha256=manifest.sha256;
   paperSha256=p.sha(raw({schema:1,kind:'nursing-json-master-paper',paperId:id,version:1,profile:'norcet-mains-practice',chapterIds:chapterIds.slice().sort(),questions:rows}));
   nursingIndex.releases.push({paperId:id,version:1,review:{sourceCommit:reviewCommit,difficulty:{level:'L3'}},manifest,sections});questions=160;minutes=180;marks=160;
  }else{
   const profile=SSC.profiles.find(v=>v.id===info.group),pre='mocks/'+id+'/',draft='Drafts/SSC/New-Year-2027/'+id+'/';
   questions=profile.id.startsWith('mts')?90:100;minutes=questions===90?90:60;marks=profile.id.startsWith('cpo')?100:questions===90?270:200;
   const d={id,version:1,title:'draft',profileId:info.group,questions,minutes,correctMarks:marks/questions};gitPut(reviewCommit,draft+'manifest.json',d);
   const m=put('content/ssc/'+pre+'manifest.json',p.canonicalSSCManifest(d,id));manifestSha256=m.sha256;sscIndex.mockManifests.push({path:pre+'manifest.json',sha256:m.sha256,count:1});
   const originals=[],locales=[];
   for(const subject of profile.subjects){const old=[{id:subject,reviewed:false,text:'question'}],file=subject+'.json',rows=old.map(q=>({...q,reviewed:true})),pin=put('content/ssc/'+pre+file,rows);gitPut(reviewCommit,draft+file,old);sscIndex.questionBatches.push({path:pre+file,sha256:pin.sha256,count:1});originals.push(files.get(pin.path));if(SSC.hindiSubject(profile.id,subject)){const file2='locales/hi/'+file,old2=[{id:subject,reviewed:false,text:'question Hindi'}],r=put('content/ssc/'+pre+file2,old2.map(q=>({...q,reviewed:true})));gitPut(reviewCommit,draft+file2,old2);sscIndex.localizationBatches.push({path:pre+file2,sha256:r.sha256,count:1,sourcePath:pre+file,sourceSha256:pin.sha256});locales.push(files.get(r.path));}}
   paperSha256=p.sha(Buffer.concat([...originals,...locales]));
  }
  const route='/'+(id===p.NURSING?'norcet':'ssc')+'/mock-tests/'+id+'/';
  admissions.push({group:info.group,id,route,resultRoute:route+'result/',questions,minutes,marks,manifestSha256,paperSha256,reviewCommit,reviewed:true,nativeVerified:true,languageVerified:true,scoringVerified:true,releaseVerified:true});
 }
 const oldPrefix='content/nursing/full-mocks/drafts/'+p.OLD_ID+'/',sourcePins=['manifest.json','section-01.json','section-02.json','section-03.json','section-04.json'].map(name=>{const path=oldPrefix+name,b=raw({name});gitFiles.set(p.OLD_COMMIT+':'+path,b);return {path,sha256:p.sha(b),blob:p.sha1(b)}});
 return {release:{eventId:'new-year-special-2027',start:'2027-01-01T11:00:00+05:30',end:'2027-01-06T11:00:00+05:30',approvedAt:'2027-01-01T05:00:00+05:30',verifiedAt:'2027-01-01T06:00:00+05:30',integrationCommit:i,admissions},sscIndex,nursingIndex,reviewEvidence:{schema:1,kind:'new-year-special-editorial-review-anchors',records},retired:{schema:1,kind:'retired-nursing-original-allocation',previousPaperId:p.OLD_ID,previousPR:1036,previousCommit:p.OLD_COMMIT,replacementId:p.NURSING,replacementCommit:n,status:'retired-never-admit-old-candidate',sourcePins},read:path=>files.get(path),gitRead:(commit,path)=>gitFiles.get(commit+':'+path),isAncestor:commit=>[i,n,c,p.OLD_COMMIT].includes(commit),exists:()=>false,chapterIds,validateCalendar:C.validateSpecialRelease,files};
}
test('held default cannot admit reserved special sources',()=>{const v=fixture();v.release=null;assert.throws(()=>p.verifyProof(v),/inventory must remain held/);v.sscIndex.mockManifests=[];v.nursingIndex.releases=[];assert.deepEqual(p.verifyProof(v),{active:false,reservedNumbers:[]});});
test('all-five exact synthetic proof admits only scoped identities and reserves retired 014',()=>assert.deepEqual(p.verifyProof(fixture()),{active:true,reservedNumbers:[14]}));
test('tampered material, missing review and malformed count each fail closed',()=>{for(const mutate of [v=>v.release.admissions[1].paperSha256='f'.repeat(64),v=>v.reviewEvidence.records.pop(),v=>v.release.admissions.pop(),v=>v.release.admissions[0].releaseVerified=false,v=>v.isAncestor=()=>false,v=>v.exists=()=>true,v=>v.retired.sourcePins[0].sha256='f'.repeat(64),v=>v.files.set('content/ssc/'+v.sscIndex.localizationBatches[0].path,raw([{id:'bad'}]))]){const v=fixture();mutate(v);assert.throws(()=>p.verifyProof(v));}});
test('only exact single literal calendar pointer accepted',()=>{assert.equal(p.releaseFromSource(Buffer.from(' const SPECIAL_RELEASE=null;\n')),null);for(const s of ['const SPECIAL_RELEASE=foo;','const SPECIAL_RELEASE=null;\nconst SPECIAL_RELEASE=null;'])assert.throws(()=>p.releaseFromSource(Buffer.from(s)));});

