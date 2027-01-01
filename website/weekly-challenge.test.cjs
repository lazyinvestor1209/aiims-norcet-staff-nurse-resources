'use strict';const assert=require('node:assert/strict'),x=require('./weekly-challenge.js');
const w=x.weekWindow(Date.parse('2026-12-27T18:30:00Z'));
assert.equal(w.id,'2026-12-28');assert.equal(w.end-w.start,604800000);
const p={profile:'norcet-mains-practice',path:'Mock-Tests/Test-001.md',signature:'sig',slots:160,scoreable:160};
const metrics={masterSeries:{records:[p,{...p,path:'Mock-Tests/Test-002.md',scoreable:159}]}};
assert.equal(x.choose(metrics,w,null).path,p.path);assert.equal(x.choose({},w,null),null);
const store=new Map(),ls={getItem:k=>store.get(k)||null,setItem:(k,v)=>store.set(k,v)};
x.remember(ls,p,w);assert.equal(x.readChoice(ls).signature,'sig');
ls.setItem('nursing-master-series-v1:history:'+p.path,JSON.stringify([{signature:'sig',finishedAt:w.start,outcome:{score:90}},{signature:'sig',finishedAt:w.start+1,outcome:{score:92}},{signature:'sig',finishedAt:w.end,outcome:{score:160}},{signature:'other',finishedAt:w.start,outcome:{score:160}}]));
assert.deepEqual(x.attempts(ls,p,w).map(r=>r.outcome.score),[92,90]);
console.log('Personal weekly challenge tests passed');

const digest='a'.repeat(64),typed={profile:'norcet-mains-practice',format:'nursing-json-v1',path:'Mock-Tests/norcet-mains-014-v1.json',number:14,payloadDigest:digest,payloadBytes:42000,signature:digest+'-160',slots:160,scoreable:160};
assert.deepEqual(x.releasedPapers({masterSeries:{records:[typed,{...typed,path:'Mock-Tests/arbitrary.json'},{...typed,path:typed.path.replace('-v1','-v2')},{...typed,signature:'wrong'},{...typed,archived:true}]}}),[typed]);
x.remember(ls,typed,w);assert.equal(x.choose({masterSeries:{records:[p,typed]}},w,x.readChoice(ls)).path,typed.path);
ls.setItem('nursing-master-series-v1:history:'+typed.path,JSON.stringify([{signature:typed.signature,finishedAt:w.start+1,outcome:{score:80,total:160}}]));assert.equal(x.attempts(ls,typed,w)[0].outcome.score,80);
