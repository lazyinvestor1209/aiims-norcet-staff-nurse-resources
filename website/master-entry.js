'use strict';
(()=>{
 const entry=document.getElementById('master-series-entry');
 if(!entry)return;
 const name='NORCET mock test series';
 entry.hidden=false;entry.textContent=name+' ›';
 fetch('./study-metrics.json',{cache:'no-cache'}).then(r=>{if(!r.ok)throw Error('Catalog unavailable');return r.json()}).then(data=>{
  const count=(data.masterSeries?.records||[]).filter(r=>r.profile==='norcet-mains-practice'&&r.scoreable===160).length;
  if(!count)return;
  entry.textContent=name+' · '+count+' '+(count===1?'test':'tests')+' ›';
  document.documentElement.dataset.masterSeriesCount=String(count);
  document.dispatchEvent(new Event('master-series-count'));
  const label=document.querySelector('[data-master-series-count-label]');
  if(label)label.textContent=count+' '+(count===1?'test':'tests')+' · 160 questions · 180 min';
 }).catch(()=>{});
})();
