'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const C=require('./practice-schedule.js');
const a=Date.parse('2026-12-31T11:00:00+05:30'),w=172800000;
assert.equal(C.anchor,a);assert.equal(C.windowMs,w);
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
assert.equal(C.state('not-published','anything',a).scheduled,false);
assert.equal(C.state('norcet-mains-practice','mock-001',a).phase,'past');
assert.match(C.description(C.state('norcet-mains-practice','mock-011',a),a),/Starts in 2d.*2 Jan 2027.*IST/);
assert.match(C.description(C.state('norcet-mains-practice','mock-010',a),a),/Ends in 2d 00h 00m 00s.*2 Jan 2027.*IST/);
assert.match(C.description(C.state('norcet-mains-practice','mock-011',a+1000),a+1000),/Starts in 1d 23h 59m 59s.*2 Jan 2027.*IST/);
assert.match(C.description(C.state('norcet-mains-practice','mock-010',a+w-1),a+w-1),/Ends in 0m 01s/);
const root=__dirname,metrics=JSON.parse(fs.readFileSync(path.join(root,'study-metrics.json'))),ssc=JSON.parse(fs.readFileSync(path.join(root,'ssc-catalog.json')));
const groups=new Map();
for(const r of metrics.masterSeries.records){const id=r.profile==='norcet-mains-practice'?'mock-'+String(r.number).padStart(3,'0'):'prelims-mock-'+String(r.number).padStart(3,'0');if(!groups.has(r.profile))groups.set(r.profile,[]);groups.get(r.profile).push({id,group:r.profile});}
for(const r of ssc.mocks){if(!groups.has(r.profileId))groups.set(r.profileId,[]);groups.get(r.profileId).push({id:r.id,group:r.profileId});}
for(const [group,ids] of Object.entries(C.groups)){
 const records=groups.get(group);assert.ok(records,'Unknown release group: '+group);
 for(const id of ids)assert.equal(records.filter(r=>r.id===id).length,1,'Scheduled record must be published exactly once: '+id);
 const partition=C.partition(records,r=>[r.group,r.id],a);
 assert.equal(partition.live.length,1);assert.equal(partition.upcoming.length,ids.length-1);
 assert.ok(partition.past.length>0,'Keep past practice available');
 assert.equal(new Set(Object.values(partition).flat().map(x=>x.record.id)).size,records.length);
 assert.equal(C.partition(records,r=>[r.group,r.id],a+ids.length*w).past.length,records.length);
}
console.log('Fixed IST release windows, exact published identities, all boundaries and untouched past inventory verified.');
