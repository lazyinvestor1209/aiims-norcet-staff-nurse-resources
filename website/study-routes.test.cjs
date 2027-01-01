'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),routes=require('./study-routes.js');
const params=raw=>new URLSearchParams(raw);
const sample='Chapters/Nursing-Foundations/MCQs/04B-Patient-Identification-and-Procedure-Safety-28-MCQs.md';
const alias='Nursing-Foundations/MCQs/04B-Patient-Identification-and-Procedure-Safety-28-MCQs';
assert.equal(routes.aliasFor(sample),alias);
assert.equal(routes.sourceFor(alias),sample);
assert.equal(routes.sourceFor('Nursing-Foundations/MCQs/'),'Chapters/Nursing-Foundations/MCQs/');
assert.equal(routes.sourceFor('/'),'Chapters/');
assert.equal(routes.href(sample),'?study='+encodeURIComponent(alias));
assert.equal(routes.href(sample,'&question=Q%20one#section'),'?study='+encodeURIComponent(alias)+'&question=Q%20one#section');
assert.equal(routes.sourceFromParams(params('doc='+encodeURIComponent(sample)+'&study=Other/README')),sample);
assert.equal(routes.sourceFromParams(params('doc=../../Evidence&study='+encodeURIComponent(alias))),null);
assert.equal(routes.sourceFromParams(params('study='+encodeURIComponent(alias)+'&study=Other/README')),null);
assert.equal(routes.sourceFromParams(params('doc=')),null);
assert.equal(routes.isReaderRoute(params('doc=')),false);
assert.equal(routes.isReaderRoute(params('study=')),true);
for (const bad of ['', '../Evidence/Bank','/Nursing-Foundations/README','A//B','A/../B','A/./B','A/..','A/.','A\\B','A%2fB','A?B','A#B','A\u0000B']) {
  assert.equal(routes.sourceFor(bad),null,bad);
  assert.equal(routes.sourceFromParams(params('study='+encodeURIComponent(bad))),null,bad);
}
for (const bad of ['Evidence/Bank.md','Mock-Tests/Bank.md','Chapters/../Evidence/Bank.md','Chapters/A//B.md','Chapters/A/%2e%2e.md','Chapters/A/B.pdf','Chapters/.md','Chapters/A/..md','Chapters/A/...md','Chapters/./B.md','Chapters/A\\B.md']) {
  assert.equal(routes.aliasFor(bad),null,bad);
  assert.throws(()=>routes.href(bad),TypeError,bad);
}
const old=new URL('https://sarkaripe.pages.dev/?doc='+encodeURIComponent(sample)+'&question='+encodeURIComponent('Question 1: A + B?')+'&session=saved&build=fixture&extra=first&extra=second#legacy-anchor');
const clean=routes.normalizedLegacyURL(old);
assert.equal(clean.origin,old.origin);assert.equal(clean.pathname,old.pathname);assert.equal(clean.hash,old.hash);
for (const key of ['question','session','build','extra']) assert.deepEqual(clean.searchParams.getAll(key),old.searchParams.getAll(key),key);
assert.equal(clean.searchParams.has('doc'),false);assert.equal(routes.sourceFromParams(clean.searchParams),sample);
assert.equal(routes.normalizedLegacyURL(clean),null);
assert.equal(routes.normalizedLegacyURL('https://sarkaripe.pages.dev/?doc=../../Evidence/Bank.md'),null);
assert.equal(routes.normalizedLegacyURL('https://sarkaripe.pages.dev/?doc='+encodeURIComponent(sample)+'&doc='+encodeURIComponent(sample)),null);
// Exercise actual repository paths, including historical versions, without
// deriving storage IDs or modifying the file tree. Source cache excludes other roots.
const root=path.resolve(__dirname,'../Chapters');let checked=0;
function roundtrip(dir){
  for(const entry of fs.readdirSync(dir,{withFileTypes:true})){
    if(entry.isSymbolicLink())continue;
    const full=path.join(dir,entry.name);
    const source='Chapters/'+path.relative(root,full).split(path.sep).join('/')+(entry.isDirectory()?'/':'');
    if(entry.isDirectory()||entry.isFile()&&entry.name.endsWith('.md')){
      assert.equal(routes.sourceFor(routes.aliasFor(source)),source,source);
      assert.equal(routes.sourceFromParams(params(routes.href(source).slice(1))),source,source);
      checked++;
    }
    if(entry.isDirectory())roundtrip(full);
  }
}
roundtrip(root);assert(checked>1000,'Expected real chapter source inventory');
console.log('Study route roundtrips:',checked,'actual chapter paths; legacy query/hash preservation and rejection tests PASS');

// Native routes are display aliases, not source IDs. The old query forms stay
// byte-for-byte reversible, and current shell sources must match the path.
const pathFor=routes.nativePath(sample);
assert.match(pathFor,/^\/nursing\/nursing-foundations\/study\/mcqs\/04b-patient-identification-and-procedure-safety-28-mcqs-[a-f0-9]{16}\/$/);
assert.ok(!pathFor.includes('.md')&&!pathFor.includes('?'));
assert.notEqual(routes.nativePath(sample.toLowerCase().replace('chapters/','Chapters/')),pathFor);
assert.equal(routes.nativeHref(sample,'&session=saved&question=Q%20one#section'),'.'+pathFor+'?session=saved&question=Q%20one#section');
assert.equal(routes.nativeRoute('/aiims-norcet-staff-nurse-resources'+pathFor),pathFor);
assert.equal(routes.nativeRoute('/wrong-prefix'+pathFor),null);
assert.equal(routes.nativeRoute(pathFor+'index.html'),pathFor);
const native=new URL('https://www.justmockai.com'+pathFor+'?session=saved#section');
const doc=source=>({querySelectorAll:()=>[{getAttribute:()=>source}]});
assert.equal(routes.nativeSourceFromDocument(native,doc(sample)),sample);
assert.equal(routes.nativeSourceFromDocument(native,doc('Chapters/Other/README.md')),null);
assert.equal(routes.nativeSourceFromDocument(native,{querySelectorAll:()=>[]}),null);
assert.equal(routes.sourceFromURL(native),sample); // Link emission registered its exact source identity.
assert.equal(routes.sourceFromURL(new URL('https://www.justmockai.com'+routes.nativePath('Chapters/Unknown/README.md'))),null);
assert.equal(routes.registerSourcePaths([sample,'Chapters/']),2);
assert.equal(routes.sourceFromURL(native),sample);
assert.equal(routes.sourceFromURL(native,doc('Chapters/Other/README.md')),null);
assert.equal(routes.sourceFromURL(new URL(native.href+'&doc=wrong')),sample); // hash is not a query parameter
assert.equal(routes.sourceFromURL(new URL('https://www.justmockai.com'+pathFor+'?doc='+encodeURIComponent(sample))),null);
assert.equal(routes.sourceFromURL(new URL('https://www.justmockai.com/nursing/nursing-foundations/study/unknown/?doc='+encodeURIComponent(sample))),null);
assert.throws(()=>routes.nativeHref(sample,'&doc=other'),TypeError);
assert.throws(()=>routes.nativeHref(sample,'&study=other'),TypeError);
assert.equal(routes.sourceFromURL(old),sample);
const manifest={schema:1,routes:{[pathFor]:sample}};
const published=routes.publishedLegacyDestination(old,manifest,'https://sarkaripe.pages.dev/');
assert.equal(published.pathname,pathFor);assert.equal(published.hash,old.hash);
assert.equal(published.searchParams.has('doc'),false);assert.equal(published.searchParams.has('study'),false);
for(const key of ['question','session','build','extra'])assert.deepEqual(published.searchParams.getAll(key),old.searchParams.getAll(key),key);
assert.equal(routes.publishedLegacyDestination(clean,manifest,'https://sarkaripe.pages.dev/').href,published.href);
assert.equal(routes.publishedLegacyDestination(old,{schema:1,routes:{}},old.origin+'/'),null);
assert.equal(routes.publishedLegacyDestination(old,{schema:1,routes:{[pathFor]:'Chapters/Other/README.md'}},old.origin+'/'),null);
assert.equal(routes.publishedLegacyDestination(old,manifest,'https://unrelated.example/'),null);
assert.equal(routes.publishedLegacyDestination(published,manifest,old.origin+'/'),null);
const ambiguous=new URL(old);ambiguous.searchParams.append('doc',sample);
assert.equal(routes.publishedLegacyDestination(ambiguous,manifest,old.origin+'/'),null);
const project=new URL('https://lazyinvestor1209.github.io/aiims-norcet-staff-nurse-resources/');const legacyProject=new URL(project);legacyProject.search=old.search;legacyProject.hash=old.hash;
assert.equal(routes.publishedLegacyDestination(legacyProject,manifest,project).pathname,project.pathname.replace(/\/$/,'')+pathFor);
const nativeSet=new Map();
function nativeRoundtrip(dir){
  for(const entry of fs.readdirSync(dir,{withFileTypes:true})){
    if(entry.isSymbolicLink())continue;
    const full=path.join(dir,entry.name);
    if(entry.isDirectory()||entry.isFile()&&entry.name.endsWith('.md')){
      const source='Chapters/'+path.relative(root,full).split(path.sep).join('/')+(entry.isDirectory()?'/':'');
      const route=routes.nativePath(source);assert.ok(route,source);
      assert.ok(!nativeSet.has(route),'Native route collision '+source);
      nativeSet.set(route,source);
      if(entry.isDirectory())nativeRoundtrip(full);
    }
  }
}
nativeRoundtrip(root);
assert.equal(nativeSet.size,checked);
assert.equal(routes.registerSourcePaths(nativeSet.values()),nativeSet.size);
for(const [route,source] of nativeSet)assert.equal(routes.sourceFromURL(new URL('https://www.justmockai.com'+route)),source);
console.log('Native route aliases:',nativeSet.size,'exact source paths; no identity mutation or legacy loss');

// The reviewed canonical overview pilot aliases one exact legacy source.
// The old hash and all persisted source identities remain unchanged.
const anatomy='Chapters/Anatomy-and-Physiology/README.md';
const anatomyRoute='/nursing/anatomy-and-physiology/';
const anatomyHash=routes.nativePath(anatomy);
assert.notEqual(anatomyHash,anatomyRoute);
assert.equal(routes.nativeHref(anatomy),'.'+anatomyRoute);
assert.equal(routes.nativePath(anatomy),anatomyHash);
assert.equal(routes.nativeSourceFromDocument(new URL('https://www.justmockai.com'+anatomyRoute),doc(anatomy)),anatomy);
assert.equal(routes.nativeSourceFromDocument(new URL('https://www.justmockai.com'+anatomyRoute),doc(sample)),null);
assert.equal(routes.nativeSourceFromDocument(new URL('https://www.justmockai.com'+anatomyRoute+'?doc='+encodeURIComponent(anatomy)),doc(anatomy)),null);
assert.equal(routes.sourceFromURL(new URL('https://www.justmockai.com'+anatomyHash)),anatomy);
const anatomyLegacy=new URL('https://www.justmockai.com/?doc='+encodeURIComponent(anatomy)+'&session=saved#section');
const anatomyManifest={schema:1,routes:{[anatomyHash]:anatomy}};
assert.equal(routes.publishedLegacyDestination(anatomyLegacy,anatomyManifest,'https://www.justmockai.com/').href,'https://www.justmockai.com'+anatomyRoute+'?session=saved#section');
assert.equal(routes.publishedLegacyDestination(anatomyLegacy,{schema:1,routes:{}},'https://www.justmockai.com/'),null);

// Every published exact chapter overview has one native canonical reader,
// while the old hashed source identity and manifest remain authoritative.
let overviewCount=0;
for(const [hashed,source] of nativeSet){
  const canonical=routes.overviewPath(source);
  if(!canonical)continue;
  overviewCount++;
  assert.notEqual(hashed,canonical);
  assert.equal(routes.nativePath(source),hashed);
  assert.equal(routes.nativeHref(source),'.'+canonical);
  assert.equal(routes.sourceFromURL(new URL('https://www.justmockai.com'+canonical),doc(source)),source);
  assert.equal(routes.sourceFromURL(new URL('https://www.justmockai.com'+hashed),doc(source)),source);
  const u=new URL('https://www.justmockai.com/?doc='+encodeURIComponent(source)+'&question=example#part');
  assert.equal(routes.publishedLegacyDestination(u,{schema:1,routes:{[hashed]:source}},u.origin+'/').href,u.origin+canonical+'?question=example#part');
}
assert.equal(overviewCount,36);
const chapter='Nursing-Foundations',rootPath='Chapters/'+chapter,categoryCatalog={directories:{[rootPath+'/MCQs']:[],[rootPath+'/Mock-Tests']:[],[rootPath+'/Previous-Year-Questions']:[],[rootPath+'/Concepts']:[]}};
for(const [kind,folder] of [['mcq','MCQs/'],['mock','Mock-Tests/'],['pyq','Previous-Year-Questions/'],['theory','Concepts/']]){
 const source=rootPath+'/'+folder;assert.equal(routes.chapterCategorySource(chapter,kind,categoryCatalog),source);assert.equal(routes.chapterCategoryHref(chapter,kind,categoryCatalog),routes.nativeHref(source));
}
assert.equal(routes.chapterCategoryHref(chapter,'videos',null),'./nursing/nursing-foundations/#chapter-videos');
assert.equal(routes.chapterCategoryHref(chapter,'videos',null,'?videoStatus=pending#chapter-videos'),'./nursing/nursing-foundations/?videoStatus=pending#chapter-videos');
assert.equal(routes.chapterCategorySource(chapter,'external',categoryCatalog),null);
assert.equal(routes.chapterCategorySource('unknown','mcq',categoryCatalog),null);
assert.equal(routes.chapterCategorySource(chapter,'mcq',{directories:Object.create(categoryCatalog.directories)}),null);
assert.equal(routes.chapterCategorySource(chapter,'__proto__',categoryCatalog),null);
assert.equal(routes.overviewPath('Chapters/Unknown/README.md'),null);

// Learner links must pass query tails into the adapter, never append an old
// &session or &question directly to a native directory URL.
for(const file of ['app.js','routine.js','study-ui.js','quiz.js','learning-insights.js','media.js','progress.js']){
  const source=fs.readFileSync(path.join(__dirname,file),'utf8');
  assert.doesNotMatch(source,/\broute\([^,;\n]*?\)\s*\+\s*['"`][?&]/,file);
  assert.doesNotMatch(source,/\broute\([^,;\n]*?\)\s*\+\s*\([^;\n]*?['"`][?&]/,file);
}

// Preparation labels never determine profile identity or availability.
require('./exam-registry.js');
const cycles=globalThis.SarkariPeExams;
assert.equal(cycles.preparationLabel('nursing'),'NORCET 12 2027 preparation');
for (const exam of ['cgl','chsl','gd','mts','cpo']) assert.equal(cycles.preparationLabel('ssc',exam+'-2026-tier1'),'SSC '+exam.toUpperCase()+' 2027 preparation');
assert.equal(cycles.preparationLabel('railway'),'RRB Group D 2027 preparation');
assert.equal(cycles.norcetPrelimsDays(new Date('2027-04-09T18:29:59Z')),1);
assert.equal(cycles.norcetPrelimsDays(new Date('2027-04-09T18:30:00Z')),0);
assert.equal(cycles.norcetPrelimsDays(new Date('2027-04-10T18:30:00Z')),null);
assert.equal(cycles.norcetPrelimsDays(new Date(NaN)),null);

// Exact readable chapter mock pilot. Keep v1 and the original v2 hash identities separate.
for(let i=1;i<=5;i++){
 const id=String(i).padStart(2,'0'),source='Chapters/Anatomy-and-Physiology/Mock-Tests/Anatomy-and-Physiology-Mock-'+id+'-120-v2.md',archive=source.replace('-v2.md','.md');
 const readable='/nursing/anatomy-and-physiology/mock-tests/mock-'+id+'/',hashed=routes.nativePath(source),archivePath=routes.nativePath(archive);
 assert.notEqual(readable,hashed);assert.notEqual(hashed,archivePath);assert.equal(routes.preferredPath(source),readable);assert.equal(routes.preferredPath(archive),archivePath);
 assert.equal(routes.nativeHref(source,'&session=saved#question-one'),'.'+readable+'?session=saved#question-one');
 for(const pathname of [readable,hashed,readable+'index.html'])assert.equal(routes.nativeSourceFromDocument(new URL('https://www.justmockai.com'+pathname),doc(source)),source);
 assert.equal(routes.nativeSourceFromDocument(new URL('https://www.justmockai.com'+readable),doc(archive)),null);
 assert.equal(routes.sourceFromURL(new URL('https://www.justmockai.com'+readable)),source);assert.equal(routes.sourceFromURL(new URL('https://www.justmockai.com'+archivePath),doc(archive)),archive);
 const legacy=new URL('https://www.justmockai.com/?doc='+encodeURIComponent(source)+'&session=saved#question-one');
 assert.equal(routes.publishedLegacyDestination(legacy,{schema:1,routes:{[hashed]:source,[readable]:source}},legacy.origin+'/').href,legacy.origin+readable+'?session=saved#question-one');
 assert.equal(routes.publishedLegacyDestination(legacy,{schema:1,routes:{[hashed]:source,[readable]:archive}},legacy.origin+'/').pathname,hashed);
}
const unknownMock='/nursing/anatomy-and-physiology/mock-tests/mock-06/';assert.equal(routes.nativeRoute(unknownMock),null);assert.equal(routes.nativeNamespace(unknownMock),true);assert.equal(routes.sourceFromURL(new URL('https://www.justmockai.com'+unknownMock+'?doc='+encodeURIComponent(sample)),doc(sample)),null);

const shortSource='Chapters/Anatomy-and-Physiology/Mock-Tests/Anatomy-and-Physiology-Mock-01-120-v2.md',shortPath=routes.preferredPath(shortSource),shortHash=routes.nativePath(shortSource),shortArchive=shortSource.replace('-v2.md','.md');
const retainedURL=new URL('https://www.justmockai.com'+shortHash+'?session=saved&question=Q%20one&extra=1&extra=2#section');
const completeManifest={schema:1,routes:{[shortHash]:shortSource,[shortPath]:shortSource}};
assert.equal(routes.publishedNativeMockDestination(retainedURL,shortSource,completeManifest,retainedURL.origin+'/').href,retainedURL.origin+shortPath+retainedURL.search+retainedURL.hash);
for(const manifest of [null,{schema:1,routes:{[shortHash]:shortSource}},{schema:1,routes:{[shortPath]:shortSource}},{schema:1,routes:{[shortHash]:shortSource,[shortPath]:shortArchive}},{schema:1,routes:{[shortHash]:shortArchive,[shortPath]:shortSource}}])assert.equal(routes.publishedNativeMockDestination(retainedURL,shortSource,manifest,retainedURL.origin+'/'),null);
assert.equal(routes.publishedNativeMockDestination(retainedURL,shortArchive,completeManifest,retainedURL.origin+'/'),null);
assert.equal(routes.publishedNativeMockDestination(retainedURL,shortSource,completeManifest,'https://invalid.example/'),null);
