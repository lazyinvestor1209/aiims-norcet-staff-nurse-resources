'use strict';
const assert=require('node:assert/strict');
const {createHash}=require('node:crypto');
const {PROFILE,MAINS_PROFILE,masterPaperNumber,masterPaperProfile,seriesNumber,normalizedStem,buildMasterCatalog,activeMasterSection}=require('./master-mocks.cjs');
const {parseBank,questionDifficulty,bankSignature}=require('./quiz.js');
const {countSlots}=require('./progress.js');
const {practiceKey}=require('./routine.js');
const digest=s=>createHash('sha256').update(s,'utf8').digest('hex');
const helpers={parseBank,countSlots,questionDifficulty,bankSignature,practiceKey,digest};
const GK='General-Knowledge-and-Aptitude';
const chapters=[...Array.from({length:35},(_,i)=>'Fixture-Chapter-'+(i+1)),GK];
const path='Mock-Tests/NORCET-12-Staff-Nurse-Test-Series-001-100.md';
const path2=path.replace('001','002');
function fixture(prefix='First',change=()=>null){
 const blocks=Array.from({length:100},(_,i)=>{
  const n=i+1,chapter=i<80?chapters[i%35]:GK,difficulty=i<35?'Easy':i<85?'Medium':'Difficult';
  return change(i)||[
   '## Q'+n+'. '+prefix+' synthetic fixture stem '+n,
   'Chapter: '+chapter,'Difficulty: '+difficulty,'',
   '- A. Fixture choice alpha','- B. Fixture choice beta','- C. Fixture choice gamma','- D. Fixture choice delta','',
   '<details><summary>Answer</summary>','', 'Correct answer: '+'ABCD'[i%4],
   '- A. Synthetic test rationale alpha.','- B. Synthetic test rationale beta.','- C. Synthetic test rationale gamma.','- D. Synthetic test rationale delta.','',
   '</details>',''
  ].join('\n');
 });
 return '# Non-clinical test fixture\n\n'+blocks.join('\n');
}
const md=fixture(), other=fixture('Second');
function run(files,approved={},stems=[]){return buildMasterCatalog(files,chapters,approved,helpers,stems)}
function admit(markdown){return run([{path,markdown}],{[path]:digest(markdown)})}
assert.equal(masterPaperNumber(path),1);
assert.equal(masterPaperNumber(path.replace('001','100')),100);
for(const p of ['Mock-Tests/README.md',path.replace('001','000'),path.replace('001','101'),path.replace('001','01'),path+'?x','../'+path])assert.equal(masterPaperNumber(p),null);
assert.equal(normalizedStem(' ABC! '),'abc');
assert.equal(run([{path,markdown:md}]).slots,0);
assert.equal(run([{path:'Mock-Tests/README.md',markdown:md}]).banks,0);
assert.equal(admit(md).records[0].slots,100);
assert.equal(admit(md).records[0].coverage[GK],20);
assert.deepEqual(admit(md).records[0].difficulty,{easy:35,medium:50,difficult:15});
assert.equal(run([{path:path2,markdown:other},{path,markdown:md}],{[path]:digest(md),[path2]:digest(other)}).records[0].path,path);
assert.throws(()=>run([{path,markdown:md+'changed'}],{[path]:digest(md)}),/digest mismatch/);
assert.throws(()=>run([],{[path]:digest(md)}),/missing or invalid/);
assert.throws(()=>run([{path,markdown:md},{path,markdown:md}]),/Duplicate paper path/);
assert.throws(()=>admit(md.replace('## Q100.','## Q101.')),/Nonsequential/);
assert.throws(()=>admit(md.replace('Chapter: '+GK,'Chapter: '+chapters[0])),/80 nursing/);
assert.throws(()=>admit(md.replace('Chapter: '+chapters[0],'Chapter: Unknown')),/primary chapter/);
assert.throws(()=>admit(md.replace('Difficulty: Easy','Difficulty: Difficult')),/35 easy/);
assert.throws(()=>admit(md.replace('- D. Synthetic test rationale delta.','')),/Four separate rationales/);
assert.throws(()=>admit(md.replace('First synthetic fixture stem 2\n','First synthetic fixture stem 1\n')),/Duplicate normalized stem/);
assert.throws(()=>run([{path,markdown:md}],{[path]:digest(md)},['FIRST synthetic fixture stem 1!']),/Duplicate normalized stem/);
assert.throws(()=>run([{path,markdown:md},{path:path2,markdown:md}],{[path]:digest(md),[path2]:digest(md)}),/Duplicate normalized stem/);
assert.equal(PROFILE.penalty,1/3);
assert.deepEqual(activeMasterSection(0,0),{index:0,first:0,lastExclusive:20,deadline:1080000});
assert.equal(activeMasterSection(0,1079999).index,0);
assert.equal(activeMasterSection(0,1080000).index,1);
assert.equal(activeMasterSection(0,5399999).index,4);
assert.equal(activeMasterSection(0,5400000),null);
assert.throws(()=>activeMasterSection(5,4),/clock/);
const mainsPath='Mock-Tests/NORCET-Mains-Test-Series-001-160.md';
const mainsMd='# Mains non-clinical fixture\n\n'+Array.from({length:160},(_,i)=>[
 '## Q'+(i+1)+'. Mains synthetic stem '+(i+1),'Chapter: '+chapters[i%35],'Difficulty: '+(i<48?'Easy':i<128?'Medium':'Difficult'),'',
 '- A. Alpha choice','- B. Beta choice','- C. Gamma choice','- D. Delta choice','',
 '<details><summary>Answer</summary>','', 'Correct answer: '+'ABCD'[i%4],
 '- A. Test explanation alpha.','- B. Test explanation beta.','- C. Test explanation gamma.','- D. Test explanation delta.','','</details>',''
].join('\n')).join('\n');
const admitMains=markdown=>run([{path:mainsPath,markdown}],{[mainsPath]:digest(markdown)});
assert.equal(masterPaperProfile(mainsPath),MAINS_PROFILE);
assert.equal(seriesNumber(mainsPath),1);
assert.equal(masterPaperNumber(mainsPath),null);
assert.equal(masterPaperProfile(mainsPath.replace('001','101')),null);
assert.equal(admitMains(mainsMd).slots,160);
assert.equal(admitMains(mainsMd).records[0].coverage[GK],0);
assert.deepEqual(admitMains(mainsMd).records[0].difficulty,{easy:48,medium:80,difficult:32});
assert.throws(()=>admitMains(mainsMd.replace('Chapter: '+chapters[0],'Chapter: '+GK)),/160 nursing/);
assert.throws(()=>admitMains(mainsMd.replace('Difficulty: Easy','Difficulty: Medium')),/48 easy/);
assert.equal(run([{path:mainsPath,markdown:mainsMd}]).slots,0);
assert.equal(run([{path,markdown:md},{path:mainsPath,markdown:mainsMd}],{[path]:digest(md),[mainsPath]:digest(mainsMd)}).slots,260);
assert.deepEqual(activeMasterSection(0,2699999,MAINS_PROFILE),{index:0,first:0,lastExclusive:40,deadline:2700000});
assert.deepEqual(activeMasterSection(0,2700000,MAINS_PROFILE),{index:1,first:40,lastExclusive:80,deadline:5400000});
assert.deepEqual(activeMasterSection(0,10799999,MAINS_PROFILE),{index:3,first:120,lastExclusive:160,deadline:10800000});
assert.equal(activeMasterSection(0,10800000,MAINS_PROFILE),null);
console.log('Master mock admission and section-boundary regression passed (synthetic fixtures only).');

const mainsV2=mainsPath.replace('.md','-v2.md'),replacement=mainsMd.replace('Mains synthetic stem 1\n','Replacement unique synthetic stem 1\n');
const firstSignature=bankSignature(parseBank(mainsMd).items),archiveEntry={digest:digest(mainsMd),signature:firstSignature,successor:mainsV2};
const versions=[{path:mainsPath,markdown:mainsMd},{path:mainsV2,markdown:replacement}],releaseV2={[mainsV2]:digest(replacement)},archiveV1={[mainsPath]:archiveEntry};
const versionCatalog=(files=versions,release=releaseV2,archive=archiveV1,stems=['Mains synthetic stem 1'])=>buildMasterCatalog(files,chapters,release,helpers,stems,archive);
assert.equal(masterPaperProfile(mainsV2),MAINS_PROFILE);
assert.equal(seriesNumber(mainsV2),1);
assert.equal(masterPaperProfile(mainsPath.replace('.md','-v1.md')),null);
assert.equal(masterPaperProfile(mainsPath.replace('.md','-v02.md')),null);
const versioned=versionCatalog();
assert.equal(versioned.slots,160);assert.equal(versioned.banks,1);
assert.equal(versioned.records.length,1);assert.equal(versioned.records[0].path,mainsV2);
assert.equal(versioned.archives.length,1);assert.equal(versioned.archives[0].path,mainsPath);
assert.equal(versioned.archives[0].signature,firstSignature);
assert.equal(versioned.archives[0].sourceDigest,digest(mainsMd));
assert.equal(versioned.archives[0].successor,mainsV2);
assert.equal(versioned.archives[0].archived,true);assert.equal(versioned.held.length,0);
assert.deepEqual(versioned.archives[0].questionKeys,parseBank(mainsMd).items.map(practiceKey));
assert.throws(()=>versionCatalog(versions,releaseV2,{}),/requires its archived original/);
assert.throws(()=>versionCatalog(versions,{...releaseV2,[mainsPath]:digest(mainsMd)},archiveV1),/Multiple active versions/);
assert.throws(()=>versionCatalog([{path:mainsV2,markdown:replacement}],releaseV2,archiveV1),/Archive requires/);
assert.throws(()=>versionCatalog(versions,releaseV2,{[mainsPath]:{...archiveEntry,digest:digest(replacement)}}),/digest mismatch/);
assert.throws(()=>versionCatalog(versions,releaseV2,{[mainsPath]:{...archiveEntry,signature:'bad-160'}}),/Archived parser signature mismatch/);
assert.throws(()=>versionCatalog(versions,releaseV2,{[mainsPath]:{...archiveEntry,successor:mainsPath}}),/requires its archived original|Archive requires/);
assert.throws(()=>versionCatalog(versions,releaseV2,archiveV1,['Replacement unique synthetic stem 1']),/Duplicate normalized stem/);
console.log('Versioned master paper: archived immutable source, active-only count and duplicate gate passed.');
