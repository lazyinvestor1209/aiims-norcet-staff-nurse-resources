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
