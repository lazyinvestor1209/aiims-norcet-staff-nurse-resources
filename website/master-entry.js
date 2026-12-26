'use strict';
(()=>{
 const entry=document.getElementById('master-series-entry');
 if(!entry)return;
 fetch('./study-metrics.json',{cache:'no-cache'}).then(r=>{if(!r.ok)throw Error('Catalog unavailable');return r.json()}).then(data=>{
  const count=(data.masterSeries?.records||[]).filter(r=>r.profile==='norcet-mains-practice'&&r.scoreable===160).length;
  if(!count)return;
  entry.textContent='NORCET Mains mock series · '+count+' '+(count===1?'test':'tests')+' ›';
  entry.hidden=false;
 }).catch(()=>{});
})();
