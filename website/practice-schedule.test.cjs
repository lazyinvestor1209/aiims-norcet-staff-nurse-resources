'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const C=require('./practice-schedule.js');
const a=Date.parse('2026-12-31T11:00:00+05:30'),w=172800000;
assert.equal(C.anchor,a);assert.equal(C.windowMs,w);
const reviewedPlan={
 'norcet-mains-practice':['mock-005','mock-006','mock-007','mock-008','mock-009','mock-010','mock-011','mock-012','mock-013'],
 'cgl-2026-tier1':['cgl-2026-tier1-mock-05','cgl-2026-tier1-mock-06','cgl-2026-tier1-mock-07','cgl-2026-tier1-mock-08','cgl-2026-tier1-mock-09','cgl-2026-tier1-mock-10','cgl-2026-tier1-mock-11','cgl-2026-tier1-mock-12','cgl-2026-tier1-mock-15','cgl-2026-tier1-mock-16','cgl-2026-tier1-mock-17'],
 'chsl-2026-tier1':['chsl-2026-tier1-mock-05','chsl-2026-tier1-mock-06','chsl-2026-tier1-mock-07','chsl-2026-tier1-mock-09','chsl-2026-tier1-mock-10','chsl-2026-tier1-mock-11'],
 'cpo-2026-paper1':['cpo-2026-paper1-mock-02','cpo-2026-paper1-mock-03'],
 'mts-2025-cbe':['mts-2025-cbe-mock-03','mts-2025-cbe-mock-04','mts-2025-cbe-mock-05']
};
assert.deepEqual(C.groups,reviewedPlan);
assert.equal(C.state('norcet-mains-practice','mock-005',a).start,a);
assert.equal(C.state('norcet-mains-practice','mock-009',a).start,Date.parse('2027-01-08T11:00:00+05:30'));
assert.equal(C.state('cgl-2026-tier1','cgl-2026-tier1-mock-08',a).start,Date.parse('2027-01-06T11:00:00+05:30'));
for(const [group,ids] of Object.entries(C.groups)){
 assert.ok(ids.length&&new Set(ids).size===ids.length);
 for(const [i,id] of ids.entries()){
  const start=a+i*w,end=start+w;
  assert.deepEqual(C.state(group,id,start-1),{phase:'upcoming',scheduled:true,start,end});
  assert.equal(C.canStart(group,id,start-1),false);
  assert.equal(C.state(group,id,start).phase,'live');
  assert.equal(C.canStart(group,id,start),true);
  assert.equal(C.state(group,id,end-1).phase,'live');
  assert.equal(C.state(group,id,end).phase,'past');
  assert.equal(C.canStart(group,id,end),true);
  assert.equal(C.state(group,id,NaN).phase,'upcoming');
 }
}
assert.equal(C.state('norcet-mains-practice','mock-010',a).phase,'upcoming');
assert.equal(C.state('cgl-2026-tier1','cgl-2026-tier1-mock-09',a).phase,'upcoming');
assert.equal(C.state('not-published','anything',a).scheduled,false);
assert.equal(C.state('norcet-mains-practice','mock-001',a).phase,'past');
assert.match(C.description(C.state('norcet-mains-practice','mock-006',a),a),/Starts in 2d.*2 Jan 2027.*IST/);
assert.match(C.description(C.state('norcet-mains-practice','mock-005',a),a),/Ends in 2d 00h 00m 00s.*2 Jan 2027.*IST/);
assert.match(C.description(C.state('norcet-mains-practice','mock-006',a+1000),a+1000),/Starts in 1d 23h 59m 59s.*2 Jan 2027.*IST/);
assert.match(C.description(C.state('norcet-mains-practice','mock-005',a+w-1),a+w-1),/Ends in 0m 01s/);
const root=__dirname,metrics=JSON.parse(fs.readFileSync(path.join(root,'study-metrics.json'))),ssc=JSON.parse(fs.readFileSync(path.join(root,'ssc-catalog.json')));
const groups=new Map();
const specialIds=new Set(C.specialCandidates.map(r=>r.id));
const specialRecords=[];
for(const r of metrics.masterSeries.records){if(specialIds.has(r.paperId)){specialRecords.push({id:r.paperId,group:r.profile});continue;}const id=r.profile==='norcet-mains-practice'?'mock-'+String(r.number).padStart(3,'0'):'prelims-mock-'+String(r.number).padStart(3,'0');if(!groups.has(r.profile))groups.set(r.profile,[]);groups.get(r.profile).push({id,group:r.profile});}
for(const r of ssc.mocks){if(specialIds.has(r.id)){specialRecords.push({id:r.id,group:r.profileId});continue;}if(!groups.has(r.profileId))groups.set(r.profileId,[]);groups.get(r.profileId).push({id:r.id,group:r.profileId});}
for(const [group,ids] of Object.entries(C.groups)){
 const records=groups.get(group);assert.ok(records,'Unknown release group: '+group);
 for(const id of ids)assert.equal(records.filter(r=>r.id===id).length,1,'Scheduled record must be published exactly once: '+id);
 const partition=C.partition(records,r=>[r.group,r.id],a);
 assert.equal(partition.live.length,1);assert.equal(partition.upcoming.length,ids.length-1);
 const retainedPast={'norcet-mains-practice':4,'cgl-2026-tier1':4,'chsl-2026-tier1':4,'mts-2025-cbe':2}[group];
 assert.equal(partition.past.length,retainedPast,'Keep exact past inventory at one-time launch');
 for(const {id} of partition.past){assert.ok(/(?:mock-00[1-4]|mock-0[1-4])$/.test(id));assert.equal(C.canStart(group,id,a),true);}
 for(let i=0;i<=ids.length;i++){const rolled=C.partition(records,r=>[r.group,r.id],a+i*w);assert.equal(rolled.past.length,retainedPast+i,'Archive grows permanently as each slot ends');assert.equal(rolled.upcoming.length,Math.max(0,ids.length-i-1));assert.equal(rolled.live.length,i<ids.length?1:0);}

 assert.equal(new Set(Object.values(partition).flat().map(x=>x.record.id)).size,records.length);
 assert.equal(C.partition(records,r=>[r.group,r.id],a+ids.length*w).past.length,records.length);
}
const cpo=[...groups.entries()].find(([id])=>id.startsWith('cpo-'));assert.ok(cpo,'Existing CPO remains published');assert.equal(cpo[1].length,1);assert.equal(C.partition(cpo[1],r=>[r.group,r.id],a).past.length,1);
console.log('Fixed IST release windows, exact published identities, chronological correction, all boundaries and permanent past inventory verified.');

const literal=require('../deployment/holiday-special/release-proof.cjs').releaseFromSource(fs.readFileSync(path.join(root,'practice-schedule.js')));
if(literal===null)assert.equal(specialRecords.length,0);
else {
 const span=C.validateSpecialRelease(literal);assert.ok(span);assert.equal(specialRecords.length,5);
 for(const r of C.specialCandidates){
  assert.equal(specialRecords.filter(x=>x.id===r.id&&x.group===r.group).length,1);
  const regular=groups.get(r.group)||[];
  const all=[...regular,{id:r.id,group:r.group}];
  const current=C.partition(all,x=>[x.group,x.id],span.start).live.map(x=>x.id);
  const base=C.partition(regular,x=>[x.group,x.id],span.start).live.map(x=>x.id);
  assert.deepEqual(current,[...base,r.id]);
 }
}
