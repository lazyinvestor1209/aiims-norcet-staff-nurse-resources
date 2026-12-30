'use strict';
// Independent root master paper admission. Integration deliberately separate from existing chapter inventory.
// Structural checks do not establish clinical correctness or semantic uniqueness.
const PROFILE=Object.freeze({"id":"norcet-prelims-practice","questions":100,"nursing":80,"general":20,"minutes":90,"sections":5,"sectionQuestions":20,"sectionMinutes":18,"penalty":0.3333333333333333});
const MAINS_PROFILE=Object.freeze({id:"norcet-mains-practice",questions:160,nursing:160,general:0,minutes:180,sections:4,sectionQuestions:40,sectionMinutes:45,penalty:1/3});
const PROFILES=Object.freeze({[PROFILE.id]:PROFILE,[MAINS_PROFILE.id]:MAINS_PROFILE});
const GK="General-Knowledge-and-Aptitude";
const {validateComposite}=require('./master-composite.cjs');
// 28 Dec 2026 learner override: every new complete mock uses 40/40/20.
// Fixed migration pins: only the exact previous 11 published Mains and five
// archives may retain their old editorial mix. Never add new exceptions here.
// To rebalance a pinned paper, publish a versioned successor and preserve the old source.
const LEGACY_DIFFICULTY_DIGESTS=Object.freeze({
 "Mock-Tests/NORCET-Mains-Test-Series-001-160.md": "e2fc4b49df398d832a5f4095219aef1d77d7a05ce9ea9ac6cf45f1cf95e8b4be",
 "Mock-Tests/NORCET-Mains-Test-Series-002-160.md": "1aa732e57bb51d29565c373e85002352360841ebd866377289de05d6e767d680",
 "Mock-Tests/NORCET-Mains-Test-Series-003-160.md": "440b8ee387e9a45b3cba0d9a499d6aecbe4b98927e913001b057be6dffb1d4e7",
 "Mock-Tests/NORCET-Mains-Test-Series-004-160-v2.md": "2606dc9cdcb972e3b7d4b7e393876fdd3681f3b1123e5cccea320b49d27ef1f6",
 "Mock-Tests/NORCET-Mains-Test-Series-005-160.md": "b906a49c094552f948c327ddd48fb62cbe882655695a09b437fc5c2f0e9b0032",
 "Mock-Tests/NORCET-Mains-Test-Series-006-160-v2.md": "085373b1d82ee458d172479c18d35e158acb8533ec21e5877107a475656a356a",
 "Mock-Tests/NORCET-Mains-Test-Series-007-160-v2.md": "48124dccef9c19164b0f9566c6d17fc5623eada2e61684573eca9728ac97eb3e",
 "Mock-Tests/NORCET-Mains-Test-Series-008-160-v2.md": "2eab10cdd41d1adf473382d35795d4e4e3fa78524f3e9fe69eb67004c77dcea4",
 "Mock-Tests/NORCET-Mains-Test-Series-009-160-v2.md": "a2995141567e5a24c881cfca6475e8cfd404280ce9a12d48bb5f49dc97973354",
 "Mock-Tests/NORCET-Mains-Test-Series-010-160.md": "5c02a88fc28acae850823a91d10ba49a5235494025f6d6251503bf784b8c1c32",
 "Mock-Tests/NORCET-Mains-Test-Series-011-160.md": "1106dc4700d8fc66b256e496fa22bc382474364893d5dd71793b1bfe4d04eb2c",
 "Mock-Tests/NORCET-Mains-Test-Series-004-160.md": "e80bbb81952c897f7db99e71d15aa66c791b403cc6fb98e29be73931afdd12c7",
 "Mock-Tests/NORCET-Mains-Test-Series-006-160.md": "ede910139d7515257220b86dea80f4a1d7a638412db9fdc0b6e7f4349fe9b3a7",
 "Mock-Tests/NORCET-Mains-Test-Series-007-160.md": "996b8b6294609c56226a330b57f5ccfb5feb514f79b5da69f41fb666039d7863",
 "Mock-Tests/NORCET-Mains-Test-Series-008-160.md": "ab6ff78f3ae9ad769a80e8195fadbfcbc31d094688bf5db7819513f64e5455a4",
 "Mock-Tests/NORCET-Mains-Test-Series-009-160.md": "a21cf97a32e54aaf590e7636d541ae35a2871982902b0ab4b4a375d791291cdd"
});
const sameDifficulty=(actual,expected)=>Object.entries(expected).every(([kind,n])=>actual[kind]===n);
function masterPaperProfile(rel){
 if(masterPaperNumber(rel)!==null)return PROFILE;
 const match=mainsPaperParts(rel);
 return match?MAINS_PROFILE:null;
}
function mainsPaperParts(rel){
 const match=/^Mock-Tests\/NORCET-Mains-Test-Series-(\d{3})-160(?:-v([2-9]|[1-9]\d))?\.md$/.exec(rel);
 if(!match)return null;
 const n=Number(match[1]);return n>=1&&n<=100?{number:n,version:Number(match[2]||1)}:null;
}
function seriesNumber(rel){return masterPaperNumber(rel)??mainsPaperParts(rel)?.number??null;}
function paperVersion(rel){return masterPaperNumber(rel)!==null?1:mainsPaperParts(rel)?.version??null;}
function masterPaperNumber(rel){
 const match=/^Mock-Tests\/NORCET-12-Staff-Nurse-Test-Series-(\d{3})-100\.md$/.exec(rel);
 if(!match)return null;
 const n=Number(match[1]);return n>=1&&n<=100?n:null;
}

function normalizedStem(s){
 return String(s).normalize("NFKC").toLowerCase().replace(/[^\p{L}\p{N}]+/gu," ").trim();
}

function buildMasterCatalog(files,chapterIds,reviewedDigests,helpers,existingStems=[],archiveManifest={},compositeManifest={}){
 // Approved digest must come from a separate reviewed release manifest, never from paper text.
 const {parseBank,countSlots,questionDifficulty,practiceKey,bankSignature,digest}=helpers;
 if(chapterIds.length!==36||new Set(chapterIds).size!==36||!chapterIds.includes(GK))throw Error("Expected existing 36 curriculum scopes");
 const known=new Set(chapterIds),seen=new Set(existingStems.map(normalizedStem)),masterSeen=new Set(),records=[],archives=[],held=[];
 if(!compositeManifest||typeof compositeManifest!=='object'||Array.isArray(compositeManifest))throw Error('Invalid reviewed composite manifest');
 for(const p of Object.keys(compositeManifest))if(!Object.hasOwn(reviewedDigests,p)||masterPaperProfile(p)!==MAINS_PROFILE||Object.hasOwn(LEGACY_DIFFICULTY_DIGESTS,p))throw Error('Composite entries require an approved nonlegacy Mains paper: '+p);
 if(!reviewedDigests||typeof reviewedDigests!=="object"||Array.isArray(reviewedDigests)||!archiveManifest||typeof archiveManifest!=="object"||Array.isArray(archiveManifest))throw Error("Invalid master release or archive manifest");
 const approved=Object.keys(reviewedDigests);
 const eligible=files.filter(f=>masterPaperProfile(f.path)!==null);
 if(new Set(eligible.map(f=>f.path)).size!==eligible.length)throw Error("Duplicate paper path");
 const logical=new Set();
 for(const rel of approved){
  if(!eligible.some(f=>f.path===rel))throw Error("Approved paper missing or invalid: "+rel);
  const key=masterPaperProfile(rel).id+":"+seriesNumber(rel);
  if(logical.has(key))throw Error("Multiple active versions of the same master paper: "+rel);
  logical.add(key);
  if(paperVersion(rel)>1&&!Object.keys(archiveManifest).some(old=>archiveManifest[old]?.successor===rel&&paperVersion(old)===1))throw Error("Versioned active paper requires its archived original: "+rel);
 }
 for(const [old,entry] of Object.entries(archiveManifest)){
  if(!entry||typeof entry!=="object"||Array.isArray(entry)||Object.keys(entry).sort().join(",")!=="digest,signature,successor")throw Error("Invalid archive entry: "+old);
  if(Object.hasOwn(reviewedDigests,old)||!eligible.some(f=>f.path===old)||!mainsPaperParts(old)||!Object.hasOwn(reviewedDigests,entry.successor)||masterPaperProfile(entry.successor)!==masterPaperProfile(old)||seriesNumber(entry.successor)!==seriesNumber(old)||paperVersion(entry.successor)<=paperVersion(old))throw Error("Archive requires an older immutable paper and an active same-number successor: "+old);
  if(typeof entry.digest!=="string"||!/^[a-f0-9]{64}$/.test(entry.digest)||typeof entry.signature!=="string"||!/^[a-f0-9]+-160$/.test(entry.signature))throw Error("Archive digest or signature missing: "+old);
 }
 for(const {path,markdown} of eligible.sort((a,b)=>masterPaperProfile(a.path).id.localeCompare(masterPaperProfile(b.path).id)||seriesNumber(a.path)-seriesNumber(b.path)||paperVersion(a.path)-paperVersion(b.path))){
  const archive=Object.hasOwn(archiveManifest,path)?archiveManifest[path]:null,approvedDigest=archive?archive.digest:reviewedDigests[path];
  if(!archive&&!Object.hasOwn(reviewedDigests,path)){held.push({path,reason:"Not released"});continue}
  const fail=reason=>{throw Error(path+": "+reason)};
  if(typeof approvedDigest!=="string"||!/^[a-f0-9]{64}$/.test(approvedDigest)||digest(markdown)!==approvedDigest)fail("Reviewed digest mismatch");
  const profile=masterPaperProfile(path),isMains=profile===MAINS_PROFILE;
  const legacy=Object.hasOwn(LEGACY_DIFFICULTY_DIGESTS,path);
  if(legacy&&approvedDigest!==LEGACY_DIFFICULTY_DIGESTS[path])fail("Immutable legacy difficulty pin differs; use a versioned successor");
  const bank=parseBank(markdown);
  const composite=Object.hasOwn(compositeManifest,path)?validateComposite(compositeManifest[path],path,approvedDigest,bank,helpers.sourceLookup,helpers.chapterMockStems):null;
  if(bank.total!==profile.questions||bank.items.length!==profile.questions||bank.rejected.length||countSlots(markdown)!==profile.questions)fail("Expected "+profile.questions+" scoreable questions");
  const coverage=Object.fromEntries(chapterIds.map(id=>[id,0])),difficulty={easy:0,medium:0,difficult:0};
  const keys=[],paperStems=new Set(),sectionDifficulty=Array.from({length:profile.sections},()=>({easy:0,medium:0,difficult:0}));
  for(const [i,q] of bank.items.entries()){
   if(Number(q.id.split("-")[0])!==i+1)fail("Nonsequential question number");
   if(q.options.length!==4||q.options.some(o=>!String(o).trim())||new Set(q.options.map(normalizedStem)).size!==4||!["A","B","C","D"].includes(q.key))fail("Invalid answer choices");
   const matches=[...q.extra.matchAll(/^\s*(?:\*\*)?Chapter(?:\*\*)?\s*:\s*(?:\*\*)?\s*([A-Za-z0-9-]+)\s*$/gm)];
   if(matches.length!==1||!known.has(matches[0][1]))fail("Missing or unknown primary chapter");
   coverage[matches[0][1]]++;
   const d=questionDifficulty(q);if(!Object.hasOwn(difficulty,d))fail("Missing difficulty");difficulty[d]++;sectionDifficulty[Math.floor(i/profile.sectionQuestions)][d]++;
   const rationale=[...q.explanation.matchAll(/^\s*[-*]\s+(?:\*\*)?([A-D])[.)](?:\*\*)?\s+\S/gm)];
   if(rationale.map(m=>m[1]).join("")!=="ABCD")fail("Four separate rationales required");
   const stem=normalizedStem(q.stem),reuse=composite?.positions.get(i+1)?.reused===true;
   if(!stem||(!archive&&(masterSeen.has(stem)||(seen.has(stem)&&!reuse)))||paperStems.has(stem))fail("Duplicate normalized stem");
   paperStems.add(stem);keys.push(practiceKey(q));
  }
  if(coverage[GK]!==profile.general||Object.entries(coverage).some(([id,n])=>id!==GK&&n===0))fail(isMains?"Expected 160 nursing, no general and every nursing chapter":"Expected 80 nursing, 20 general and every chapter");
  const expected=legacy?{easy:48,medium:80,difficult:32}:isMains?{easy:64,medium:64,difficult:32}:{easy:40,medium:40,difficult:20};
  if(!sameDifficulty(difficulty,expected))fail("Expected "+expected.easy+" easy, "+expected.medium+" medium, "+expected.difficult+" difficult");
  if(isMains&&!legacy&&sectionDifficulty.some(section=>!sameDifficulty(section,{easy:16,medium:16,difficult:8})))fail("Expected 16 easy, 16 medium, 8 difficult in each 40-question section");
  if(new Set(keys).size!==profile.questions)fail("Duplicate question fingerprint");
  const record={path,title:(isMains?"NORCET Mains — Full Mock ":"NORCET 12 / Staff Nurse — Test Series ")+String(seriesNumber(path)).padStart(3,"0"),number:seriesNumber(path),category:"mock",slots:profile.questions,scoreable:profile.questions,questionKeys:keys,signature:bankSignature(bank.items),profile:profile.id,coverage,difficulty};
  if(archive){
   if(record.signature!==archive.signature)fail("Archived parser signature mismatch");
   archives.push({...record,title:record.title+" (Previous version)",archived:true,successor:archive.successor,sourceDigest:archive.digest});
  }else{
   for(const stem of paperStems){seen.add(stem);masterSeen.add(stem)}
   if(composite)record.composition={reusedQuestions:composite.reused,newQuestions:composite.newQuestions,activeReusedQuestions:composite.activeReuse};
   records.push(record);
  }
 }
 return {profile:PROFILE,profiles:PROFILES,records,archives,held,slots:records.reduce((n,r)=>n+r.slots,0),banks:records.length};
}

function activeMasterSection(startMs,nowMs,profile=PROFILE){
 if(!Object.values(PROFILES).includes(profile))throw Error("Unknown exam profile");
 if(!Number.isFinite(startMs)||!Number.isFinite(nowMs)||nowMs<startMs)throw Error("Invalid clock");
 const n=Math.floor((nowMs-startMs)/(profile.sectionMinutes*60000));
 if(n>=profile.sections)return null;
 return {index:n,first:n*profile.sectionQuestions,lastExclusive:(n+1)*profile.sectionQuestions,deadline:startMs+(n+1)*profile.sectionMinutes*60000};
}
module.exports={PROFILE,MAINS_PROFILE,PROFILES,masterPaperNumber,masterPaperProfile,seriesNumber,normalizedStem,buildMasterCatalog,activeMasterSection};
