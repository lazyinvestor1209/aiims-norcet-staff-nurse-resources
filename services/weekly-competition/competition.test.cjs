'use strict';
const assert=require('node:assert/strict'),{createCompetition,SECTION_MS}=require('./competition.cjs');
let time=1000000000000;
const questions=Array.from({length:160},(_,i)=>({id:'Q'+(i+1),stem:'Synthetic test fixture '+i,options:{A:'Alpha',B:'Beta',C:'Gamma',D:'Delta'},key:'A'}));
const schedule=[{id:'fixture-week',opensAt:time,closesAt:time+8*SECTION_MS,paperPath:'Mock-Tests/Test-fixture.md',signature:'fixture-160',questions}];
const api=createCompetition({storagePath:':memory:',schedule,now:()=>time});
assert.throws(()=>api.start({consent:false,shareScore:true}),/consent/);
const a=api.start({consent:true,shareScore:true}),b=api.start({consent:true,shareScore:true}),c=api.start({consent:true,shareScore:false});
assert.equal(api.state(a.token).questions.length,40);assert.equal(api.state(a.token).questions[0].key,undefined);
assert.throws(()=>api.answer(a.token,{questionId:'Q41',option:'A'}),/locked/);
api.answer(a.token,{questionId:'Q1',option:'A'});api.answer(a.token,{questionId:'Q2',option:'B'});api.answer(b.token,{questionId:'Q1',option:'B'});
time+=SECTION_MS;assert.equal(api.state(a.token).section,2);
assert.throws(()=>api.answer(a.token,{questionId:'Q1',option:'B'}),/locked/);
api.answer(a.token,{questionId:'Q41',option:'A'});
assert.equal(api.submit(a.token).score,5/3);
assert.equal(api.submit(a.token).ranking.percentile,null);
assert.equal(api.submit(b.token).ranking.percentile,0);
assert.equal(api.submit(c.token).ranking,null);
assert.equal(api.submit(a.token).ranking.percentile,100);
assert.equal(api.leaderboard('fixture-week').participants,2);
assert.equal(api.leaderboard('fixture-week').entries[0].rank,1);
api.remove(a.token);assert.equal(api.leaderboard('fixture-week').participants,1);
assert.throws(()=>api.state(a.token),/unavailable/);
const d=api.start({consent:true,shareScore:true});time+=4*SECTION_MS;
assert.equal(api.state(d.token).completed,true);assert.equal(api.state(d.token).skipped,160);
assert.throws(()=>api.answer(d.token,{questionId:'Q1',option:'A'}),/closed/);
api.close();console.log('Weekly competition tests passed');

let verifiedTime=1000000000000;const verifiedApi=createCompetition({storagePath:':memory:',schedule,now:()=>verifiedTime,verifiedIdentitySecret:'a'.repeat(32)});
assert.throws(()=>verifiedApi.start({consent:true,shareScore:true,subject:'forged'}),/Verified participant/);
const v=verifiedApi.start({consent:true,shareScore:true},'verified-account');
assert.throws(()=>verifiedApi.start({consent:true,shareScore:false},'verified-account'),/already entered/);
verifiedApi.answer(v.token,{questionId:'Q1',option:'A'});verifiedTime+=SECTION_MS;
assert.equal(verifiedApi.state(v.token).serverNow,verifiedTime);assert.equal(verifiedApi.state(v.token).section,2);
verifiedTime-=SECTION_MS;assert.equal(verifiedApi.state(v.token).section,2);assert.throws(()=>verifiedApi.answer(v.token,{questionId:'Q1',option:'D'}),/locked/);
assert.equal(verifiedApi.submit(v.token).score,1);assert.equal(verifiedApi.leaderboard('fixture-week').identityVerified,true);
verifiedApi.remove(v.token);assert.equal(verifiedApi.leaderboard('fixture-week').participants,0);
assert.throws(()=>verifiedApi.start({consent:true,shareScore:true},'verified-account'),/already entered/);
verifiedApi.close();console.log('Verified weekly identity and clock tests passed');

// Verify expired anti-repeat identities are pruned even after the exam is removed from configured schedule.
const fs=require('node:fs'),os=require('node:os'),path=require('node:path'),{DatabaseSync}=require('node:sqlite');
const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'weekly-retention-'));const dbPath=path.join(tmp,'weekly.sqlite');let oldApi=null,newApi=null,inspect=null;
try{let at=schedule[0].opensAt;oldApi=createCompetition({storagePath:dbPath,schedule,now:()=>at,verifiedIdentitySecret:'b'.repeat(32)});const prior=oldApi.start({consent:true,shareScore:true},'synthetic-account-retention');oldApi.remove(prior.token);oldApi.close();oldApi=null;
 inspect=new DatabaseSync(dbPath);assert.equal(inspect.prepare('SELECT count(*) n FROM verified_attempt').get().n,1);assert.equal(inspect.prepare('SELECT count(*) n FROM entry').get().n,0);inspect.close();inspect=null;
 at=schedule[0].closesAt+1;newApi=createCompetition({storagePath:dbPath,schedule:[],now:()=>at,verifiedIdentitySecret:'b'.repeat(32)});newApi.prune(at);newApi.close();newApi=null;inspect=new DatabaseSync(dbPath);assert.equal(inspect.prepare('SELECT count(*) n FROM verified_attempt').get().n,0);console.log('Expired verified identity retention passed after schedule removal');
}finally{if(inspect)inspect.close();if(oldApi)oldApi.close();if(newApi)newApi.close();fs.rmSync(tmp,{recursive:true,force:true})}

const recoveryTmp=fs.mkdtempSync(path.join(os.tmpdir(),'weekly-verified-withdraw-')),recoveryPath=path.join(recoveryTmp,'weekly.sqlite');let recoveryApi=null,inspection=null;
try{
 let at=schedule[0].opensAt;const secret='withdraw-recovery-secret-'.repeat(2);
 recoveryApi=createCompetition({storagePath:recoveryPath,schedule,now:()=>at,verifiedIdentitySecret:secret});
 const owned=recoveryApi.start({consent:true,shareScore:true},'verified-owner');const other=recoveryApi.start({consent:true,shareScore:true},'verified-other');
 recoveryApi.answer(owned.token,{questionId:'Q1',option:'A'});recoveryApi.submit(owned.token);recoveryApi.submit(other.token);
 assert.equal(recoveryApi.leaderboard('fixture-week').participants,2);
 assert.deepEqual(recoveryApi.verifiedEntries('unrelated-account').entries,[]);
 assert.throws(()=>recoveryApi.verifiedEntries(null),/Verified participant required/);
 assert.deepEqual(recoveryApi.verifiedEntries('verified-owner').entries,[{examId:'fixture-week',alias:owned.alias,shared:true,submitted:true}]);
 assert.equal(recoveryApi.removeVerifiedEntry('fixture-week','unrelated-account').removed,true);
 assert.equal(recoveryApi.leaderboard('fixture-week').participants,2);
 recoveryApi.close();recoveryApi=null;
 // Fresh process and authenticated session, no bearer token or browser state needed.
 recoveryApi=createCompetition({storagePath:recoveryPath,schedule,now:()=>at,verifiedIdentitySecret:secret});
 assert.equal(recoveryApi.removeVerifiedEntry('fixture-week','verified-owner').removed,true);
 assert.equal(recoveryApi.leaderboard('fixture-week').participants,1);
 assert.equal(recoveryApi.removeVerifiedEntry('fixture-week','verified-owner').removed,true);
 assert.equal(recoveryApi.verifiedEntries('verified-owner').entries.length,0);
 assert.throws(()=>recoveryApi.state(owned.token),/unavailable/);
 assert.throws(()=>recoveryApi.start({consent:true,shareScore:true},'verified-owner'),/already entered/);
 recoveryApi.close();recoveryApi=null;at=schedule[0].closesAt+1;
 recoveryApi=createCompetition({storagePath:recoveryPath,schedule:[],now:()=>at,verifiedIdentitySecret:secret});
 assert.equal(recoveryApi.verifiedEntries('verified-other').entries.length,1);
 assert.equal(recoveryApi.removeVerifiedEntry('fixture-week','verified-other').removed,true);
 recoveryApi.close();recoveryApi=null;inspection=new DatabaseSync(recoveryPath);
 assert.equal(inspection.prepare('SELECT count(*) n FROM verified_entry_link').get().n,0);assert.equal(inspection.prepare('SELECT count(*) n FROM entry').get().n,0);
 assert.equal(inspection.prepare('SELECT count(*) n FROM verified_attempt').get().n,0);
 console.log('Authenticated recovery, account isolation, cross-session withdrawal and expired identity deletion passed');
}finally{if(inspection)inspection.close();if(recoveryApi)recoveryApi.close();fs.rmSync(recoveryTmp,{recursive:true,force:true})}
