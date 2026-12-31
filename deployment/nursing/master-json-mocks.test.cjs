'use strict';
// Synthetic fixture only. This code creates no repository or public files.
const test=require('node:test'),assert=require('node:assert/strict'),{createHash,webcrypto}=require('node:crypto');
const J=require('../../website/master-json-paper.js'),{buildJsonMasterCatalog}=require('../../website/master-json-mocks.cjs'),{MAINS_PROFILE,activeMasterSection}=require('../../website/master-mocks.cjs'),{practiceKey}=require('../../website/routine.js');
const hash=b=>createHash('sha256').update(b).digest('hex');
function fixture(id='norcet-mains-100'){
 const easy=id===J.SPECIAL?16:12,version=1,base='content/nursing/full-mocks/released/'+id+'/v1/',chapterIds=[...Array.from({length:35},(_,i)=>'FixtureScope-'+String(i+1).padStart(2,'0')),'General-Knowledge-and-Aptitude'];
 const files=new Map(),put=(path,body)=>{const b=Buffer.from(JSON.stringify(body)+'\n');files.set(path,b);return {path,sha256:hash(b)}};
 const questions=Array.from({length:160},(_,i)=>({id:id+'-q'+String(i+1).padStart(3,'0'),chapter:chapterIds[i%35],topic:'Synthetic test only',difficulty:i%40<easy?'Easy':i%40<32?'Medium':'Difficult',scenario:false,origin:'original-practice',stem:'Synthetic test fixture stem number '+(i+1),options:{A:'Placeholder alpha',B:'Placeholder beta',C:'Placeholder gamma',D:'Placeholder delta'},answer:'ABCD'[i%4],rationales:{A:'Fixture only alpha',B:'Fixture only beta',C:'Fixture only gamma',D:'Fixture only delta'},references:[{sourceId:'fixture-only',url:'https://www.who.int/',title:'Placeholder fixture only; not medical evidence',date:'2026',scope:'Test only',checked:'2026-12-31'}]}));
 const sections=Array.from({length:4},(_,i)=>put(base+'section-'+String(i+1).padStart(2,'0')+'.json',{schema:1,kind:'nursing-json-master-section',paperId:id,version,section:i+1,minutes:45,state:'reviewed-release',questions:questions.slice(i*40,i*40+40)}));
 const manifest=put(base+'manifest.json',{schema:1,kind:'nursing-json-master-release',paperId:id,version,profile:MAINS_PROFILE,sections:sections.map(s=>s.sha256),editorialDifficulty:{easy:easy*4,medium:128-easy*4,difficult:32},state:'reviewed-release',origin:'original-practice'});
 const review={clinical:'a'.repeat(40),semantic:'b'.repeat(40),coaching:'c'.repeat(40),workflow:'d'.repeat(40),sourceCommit:'e'.repeat(40),difficulty:{method:'weighted-five-factor-v1',level:'L3',confidence:'medium',evidenceBlob:'f'.repeat(40)}};
 const index={schema:1,releases:[{paperId:id,version,manifest,sections,review}]},ctx={read:p=>files.get(p),chapterIds,reservedNumbers:new Set([1,2,3,4,5,6,7,8,9,10,11,12,13,15]),existingStems:new Set(),existingKeys:new Set(),verifyReview:row=>row===index.releases[0]};
 return {id,version,base,files,questions,index,ctx,put}
}
test('empty index creates no catalog record or payload, even when a draft exists',()=>{
 const f=fixture();f.index.releases=[];f.ctx.read=()=>assert.fail('no release reads');assert.deepEqual(buildJsonMasterCatalog(f.index,f.ctx),{records:[],payloads:[],slots:0,banks:0})
});
test('exact typed reader returns same question order/IDs/options/key and all four rationales',async()=>{
 const f=fixture(),out=buildJsonMasterCatalog(f.index,f.ctx),{record,bytes}=out.payloads[0];
 assert.equal(out.slots,160);assert.equal(out.banks,1);assert.equal(record.path,'Mock-Tests/norcet-mains-100-v1.json');assert.equal(J.nativeAlias(record.path),'json-mains-100-v1');assert.equal(J.sourceFromAlias('json-mains-100-v1'),record.path);
 assert.equal(J.sourceFromAlias('json-mains-101-v1'),null);assert.equal(J.parseIdentity('../'+record.path),null);
 let count=0;const items=await J.load(record,{subtle:webcrypto.subtle,fetcher:async(p,o)=>{count++;assert.equal(p,'./master-json-data/'+hash(bytes)+'.json');assert.equal(o.redirect,'error');return new Response(bytes)}});
 assert.equal(count,1);assert.equal(items.length,160);for(const [i,q] of items.entries()){
  const source=f.questions[i];assert.equal(q.id,source.id);assert.equal(q.stem,source.stem);assert.deepEqual(q.options,Object.values(source.options));assert.equal(q.key,source.answer);assert.deepEqual(q.rationales,source.rationales);assert.deepEqual(q.references,source.references);assert.equal(record.questionKeys[i],practiceKey(q));assert.equal(Object.hasOwn(q,'extra'),false);assert.equal(Object.hasOwn(q,'explanation'),false)
 }
 for(let i=0;i<4;i++)assert.deepEqual(activeMasterSection(0,i*45*60000,MAINS_PROFILE),{index:i,first:i*40,lastExclusive:(i+1)*40,deadline:(i+1)*45*60000});
 assert.equal(activeMasterSection(0,180*60000,MAINS_PROFILE),null)
});
test('unreviewed, held, occupied, duplicate, malformed and altered input fails closed',()=>{
 for(const mutate of [
  f=>{f.ctx.verifyReview=()=>false},
  f=>{f.index.releases[0].version=2},
  f=>{f.ctx.reservedNumbers.add(100)},
  f=>{f.ctx.existingStems.add(f.questions[0].stem)},
  f=>{f.ctx.existingKeys.add(J.keyFor({stem:f.questions[0].stem,options:Object.values(f.questions[0].options),key:f.questions[0].answer}))},
  f=>{f.index.releases[0].manifest.path=f.index.releases[0].manifest.path.replace('/released/','/drafts/')},
  f=>{f.files.set(f.index.releases[0].sections[0].path,Buffer.from('{}'))},
  f=>{f.index.releases[0].review.coaching='pending'},
  f=>{f.index.releases[0].sections.reverse()},
 ]){const f=fixture();mutate(f);assert.throws(()=>buildJsonMasterCatalog(f.index,f.ctx),/JSON master/)}
});
test('runtime byte tamper, wrong order, missing and untrusted reference fail closed',async()=>{
 const f=fixture(),{record,bytes}=buildJsonMasterCatalog(f.index,f.ctx).payloads[0],fetcher=async()=>(new Response(bytes));
 const bad=Buffer.from(bytes);bad[10]^=1;
 await assert.rejects(()=>J.load(record,{subtle:webcrypto.subtle,fetcher:async()=>(new Response(bad))}),/digest mismatch/);
 await assert.rejects(()=>J.load({...record,questionKeys:[...record.questionKeys].reverse()},{subtle:webcrypto.subtle,fetcher}),/question key mismatch/);
 await assert.rejects(()=>J.load(record,{subtle:webcrypto.subtle,fetcher:async()=>({ok:false})}),/unavailable/);
 await assert.rejects(()=>J.load(record,{subtle:webcrypto.subtle,fetcher:async()=>new Response(Buffer.concat([bytes,Buffer.from('overflow')]))}),/length mismatch/);
 const p=JSON.parse(bytes);p.questions[0].references[0].url='https://www.who.int.example.org/';assert.throws(()=>J.validatePayload(p),/clinical references/)
});

test('exact immutable review evidence ties every decision to source and rejects mismatches',()=>{
 const {gitBlob,verifyReview}=require('./verify-json-master-reviews.cjs'),f=fixture(),row=f.index.releases[0],prefix=f.base+'reviews/';
 for(const gate of ['clinical','semantic','coaching','workflow','difficulty']){
  const e={schema:1,kind:'nursing-json-master-review',paperId:row.paperId,version:1,sourceCommit:row.review.sourceCommit,manifestSha256:row.manifest.sha256,sectionSha256:row.sections.map(s=>s.sha256),gate,decision:'pass',reviewer:'Synthetic fixture only',reference:'https://github.com/lazyinvestor1209/aiims-norcet-staff-nurse-resources/pull/1#issuecomment-1',notes:'Synthetic validation fixture, never a real review decision.'};
  if(gate==='difficulty')Object.assign(e,{level:row.review.difficulty.level,confidence:row.review.difficulty.confidence,method:row.review.difficulty.method});
  const b=Buffer.from(JSON.stringify(e));f.files.set(prefix+gate+'.json',b);
  if(gate==='difficulty')row.review.difficulty.evidenceBlob=gitBlob(b);else row.review[gate]=gitBlob(b)
 }
 assert.equal(verifyReview(row,f.ctx.read),true);
 const raw=f.files.get(prefix+'clinical.json'),e=JSON.parse(raw);e.sectionSha256.reverse();const bad=Buffer.from(JSON.stringify(e));f.files.set(prefix+'clinical.json',bad);row.review.clinical=gitBlob(bad);
 assert.equal(verifyReview(row,f.ctx.read),false);
});
test('release source must match a reachable reviewed Git tree and every tracked proof path',()=>{
 const {sourceTreeMatch}=require('./verify-json-master-reviews.cjs'),f=fixture(),row=f.index.releases[0],draft='content/nursing/full-mocks/drafts/'+row.paperId+'/',source=new Map(),tracked=new Set(f.files.keys());
 const profile={...MAINS_PROFILE,lockedSections:true,automaticSubmission:true,marks:{correct:{numerator:1,denominator:1},incorrect:{numerator:-1,denominator:3},unanswered:{numerator:0,denominator:1}}};
 source.set(draft+'manifest.json',{paperId:row.paperId,state:'draft-review-required',gates:{allSectionsComplete:true},examProfile:profile,sections:row.sections.map((_,i)=>({file:'section-'+String(i+1).padStart(2,'0')+'.json'}))});
 for(let i=0;i<4;i++)source.set(draft+'section-'+String(i+1).padStart(2,'0')+'.json',{paperId:row.paperId,section:i+1,questions:f.questions.slice(i*40,i*40+40)});
 for(const gate of ['clinical','semantic','coaching','workflow','difficulty'])tracked.add(f.base+'reviews/'+gate+'.json');
 let reachable=true;
 const git=(cmd,args)=>{assert.equal(cmd,'git');if(args[0]==='cat-file')return 'commit\n';if(args[0]==='merge-base'){if(!reachable)throw Error('not ancestor');return ''}assert.equal(args[0],'show');return JSON.stringify(source.get(args[1].split(':').slice(1).join(':')))};
 assert.equal(sourceTreeMatch('/synthetic',row,tracked,f.ctx.read,git),true);
 reachable=false;assert.equal(sourceTreeMatch('/synthetic',row,tracked,f.ctx.read,git),false);reachable=true;
 tracked.delete(f.base+'reviews/semantic.json');assert.equal(sourceTreeMatch('/synthetic',row,tracked,f.ctx.read,git),false);tracked.add(f.base+'reviews/semantic.json');
 source.get(draft+'section-01.json').questions[0]={...f.questions[0],stem:'Changed after review'};
 assert.equal(sourceTreeMatch('/synthetic',row,tracked,f.ctx.read,git),false);
});
test('named special holds its exact nonnumeric identity and authentic section profile independently of numeric papers',async()=>{
 const f=fixture(J.SPECIAL),out=buildJsonMasterCatalog(f.index,f.ctx),{record,bytes}=out.payloads[0];
 assert.equal(record.number,null);assert.equal(record.paperId,J.SPECIAL);assert.equal(record.slots,160);
 assert.equal(J.nativeAlias(record.path),'json-mains-new-year-2027-special-v1');assert.equal(J.sourceFromAlias('json-mains-new-year-2027-special-v1'),record.path);
 assert.equal(J.identity(J.SPECIAL,2),null);assert.equal(J.identity('norcet-mains-new-year-2028-special',1),null);
 const items=await J.load(record,{subtle:webcrypto.subtle,fetcher:async()=>new Response(bytes)});
 assert.deepEqual(J.tally(items),{easy:64,medium:64,difficult:32});assert.equal(items[159].id,J.SPECIAL+'-q160');
 require('../../website/exam-registry.js');const registry=globalThis.SarkariPeExams;
 assert.equal(registry.masterPublicId(record),J.SPECIAL);assert.equal(registry.masterPublicHref(record,true),'./norcet/mock-tests/'+J.SPECIAL+'/result/');
 assert.equal(registry.masterAliasSource(registry.masterPathAlias(record.path)),record.path);
 assert.equal(registry.resolve(new URL('https://www.justmockai.com/norcet/mock-tests/'+J.SPECIAL+'/result/'),'nursing').native.paperId,J.SPECIAL);
 assert.equal(registry.masterPublicId({...record,number:14}),null);assert.equal(J.recordIdentity({...record,number:14}),null);assert.equal(J.recordIdentity({...record,paperId:'norcet-mains-014'}),null);
 assert.throws(()=>require('./verify-json-master-reviews.cjs').buildReviewedJsonMasters('/synthetic',f.index,f.ctx),/intentionally held/);
 f.ctx.verifyReview=()=>false;assert.throws(()=>buildJsonMasterCatalog(f.index,f.ctx),/unreviewed/);
});

test('exact new authoritative reference hosts admit HTTPS only without wildcard, credentials or port',()=>{
 const hosts=["archive.cdc.gov","cdc.gov","dailymed.nlm.nih.gov","doclibrary-rcht.cornwall.nhs.uk","ncdc.mohfw.gov.in","tbcindia.mohfw.gov.in","trauma.reach.vic.gov.au","www.fao.org","www.heart.org","www.icn.ch","www.ipc.gov.in","www.niddk.nih.gov","www2.cdc.gov"];
 for(const host of hosts){
  const url='https://'+host+'/source#page=9';
  assert.equal(J.referenceURL(url),url);
  for(const invalid of ['http://'+host+'/source','https://'+host+'.example.org/source','https://sub.'+host+'/source','https://user@'+host+'/source','https://'+host+':8443/source','https://'+host+':443/source'])assert.equal(J.referenceURL(invalid),null);
 }
});

// Synthetic held DSSSB proof tests. No draft JS execution or release record.
const D=require('./dsssb-held-evidence.cjs');
function dsssbFixture(){
 const files=new Map(),prefix=D.PREFIX,put=(n,o)=>files.set(prefix+n,Buffer.from(JSON.stringify(o))),get=p=>JSON.parse(files.get(p)),read=p=>files.get(p),tracked=new Set();
 const keySequence=[...'2312230133123121012301210121322110223322300302103301001013020231010100330221203323230132101033210312'].map(Number);
 const oldSwapped=[0,0,0,0],records=[],ids=[],sections=[];let pos=0;
 for(const [id,n,policy] of D.SECTIONS){
  const code={'general-awareness':'g',reasoning:'r',quant:'q','hindi-language':'h','english-language':'e',nursing:'n'}[id],rows=[];
  for(let i=0;i<n;i++){
   const qid='dsssb:70-26:m001:'+code+String(i+1).padStart(id==='nursing'?3:2,'0'),answer=id==='nursing'?keySequence[i]:i%4;
   ids.push(qid);
   const difficulty=pos<52?'easy':pos<182?'medium':'difficult';pos++;
   const locales={};
   for(const l of policy==='en_hi'?['en','hi']:policy==='en_only'?['en']:['hi']){
    const options=['Alpha','Beta','Gamma','Delta'].map(x=>l==='en'?x:'प्रतीक '+x),optionRationales=options.map(x=>l==='en'?'Synthetic '+x:'काल्पनिक '+x);
    locales[l]={text:l==='en'?'Synthetic stem '+pos:'काल्पनिक प्रश्न '+pos,options,optionRationales,rationale:optionRationales.map((x,j)=>'ABCD'[j]+'. '+(l==='en'?(j===answer?'Correct':'Incorrect'):(j===answer?'सही':'गलत'))+(l==='en'?': ':'। ')+x).join('\n\n')};
   }
   const q={id:qid,section:id,origin:'original',reviewStatus:'held-independent-review-pending',languagePolicy:policy,difficulty,answer,locales};rows.push(q);
   if(id==='nursing'){
    const oldKey=oldSwapped[answer]++<18?(answer+1)%4:answer,newToOld=[0,1,2,3];[newToOld[answer],newToOld[oldKey]]=[newToOld[oldKey],newToOld[answer]];
    records.push({id:qid,oldKey,newKey:answer,newToOld,semanticSha256:D.semanticSha(q),...(i===55?{numericStyleOnly:'सात → 7 (same age)'}:i===57?{numericStyleOnly:'दस → 10 (same age)'}:{})});
   }
  }
  put(id+'.json',rows);sections.push({id,required:n,authored:n,languagePolicy:policy,file:id+'.json'});
 }
 const manifest={kind:'held-original-exam-practice',releaseState:'held',complete:false,profileId:'dsssb-2026-70-26',id:'dsssb-2026-70-26-mock-001',questionsAuthored:200,questionsRequired:200,minutes:120,correctMarks:1,penalty:0.25,blankMarks:0,languageModes:['en','hi','bilingual_en_hi'],sections,questionIds:ids,reviewEvidence:D.REVIEW};
 put('manifest.json',manifest);put(D.ORDER,{schema:1,state:'held',seedLabel:'dsssb:70-26:m001:nursing:balanced-answer-order:v1',count:100,keyCounts:[25,25,25,25],changedKeyCount:72,records});
 files.set(prefix+D.VERIFIER,Buffer.from('throw Error("Draft code must never execute")'));
 const review={schema:1,state:'held',date:'2027-01-01',independentReview:'Synthetic editorial review; not an external human',reviewedAgainstMain:'a'.repeat(40),priorHeldSourceCommit:'b'.repeat(40),officialPattern:{},officialPreviousPapers:{},corpusScreen:{},questionRevisions:{},numericStyleOnly:[],answerOrder:{},reviewCoverage:{},releaseGates:['Held fixture'],sha256Pins:{}};
 const repin=()=>{review.sha256Pins=Object.fromEntries(D.PIN_NAMES.map(n=>[n,hash(read(prefix+n))]));put(D.REVIEW,review);};repin();
 for(const p of files.keys())tracked.add(p);
 const verify=()=>D.verifyHeldDsssbEvidence(prefix,get(prefix+'manifest.json'),tracked,get,read);
 return {prefix,files,tracked,get,read,put,repin,verify};
}
test('exact held DSSSB evidence is classified without executing draft code or admitting questions',()=>{
 const f=dsssbFixture();assert.equal(f.verify(),true);
 const manifest=f.get(f.prefix+'manifest.json');delete manifest.reviewEvidence;
 assert.throws(()=>D.verifyHeldDsssbEvidence(f.prefix,manifest,f.tracked,f.get,f.read),/unbound evidence/);
 f.tracked.delete(f.prefix+D.REVIEW);f.tracked.delete(f.prefix+D.ORDER);
 assert.equal(D.verifyHeldDsssbEvidence(f.prefix,manifest,f.tracked,f.get,f.read),false);
});
test('held DSSSB evidence rejects mismatched manifest, untracked proof, bad pins and unexpected receipts',()=>{
 let f=dsssbFixture(),m=f.get(f.prefix+'manifest.json');m.releaseState='released';f.put('manifest.json',m);f.repin();assert.throws(f.verify,/manifest identity/);
 f=dsssbFixture();f.tracked.delete(f.prefix+D.ORDER);assert.throws(f.verify,/missing tracked receipt/);
 f=dsssbFixture();f.files.set(f.prefix+D.VERIFIER,Buffer.from('tampered'));assert.throws(f.verify,/source pin verify-held/);
 f=dsssbFixture();const review=f.get(f.prefix+D.REVIEW);review.questions=[];f.put(D.REVIEW,review);assert.throws(f.verify,/review receipt schema/);
 f=dsssbFixture();m=f.get(f.prefix+'manifest.json');m.reviewEvidence='unlisted.json';f.put('manifest.json',m);f.repin();assert.throws(f.verify,/manifest identity/);
});
test('held DSSSB evidence rejects repinned changed semantic answer, bad permutation or bilingual numeral',()=>{
 let f=dsssbFixture(),rows=f.get(f.prefix+'nursing.json');rows[0].locales.en.options[rows[0].answer]='Changed correct meaning';f.put('nursing.json',rows);f.repin();assert.throws(f.verify,/order semantic mapping/);
 f=dsssbFixture();let proof=f.get(f.prefix+D.ORDER);proof.records[0].newToOld=[0,0,1,2];f.put(D.ORDER,proof);f.repin();assert.throws(f.verify,/order semantic mapping/);
 f=dsssbFixture();rows=f.get(f.prefix+'quant.json');rows[0].locales.hi.text+=' 999';f.put('quant.json',rows);f.repin();assert.throws(f.verify,/numeric parity/);
});
