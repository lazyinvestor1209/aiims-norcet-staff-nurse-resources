'use strict';
(()=>{
 const entry=document.getElementById('master-series-entry');
 if(!entry)return;
 const E=window.SarkariPeExams,selection=E?.resolve(new URL(location.href),E.getPreference());
 if(selection&&!['home','library'].includes(selection.view))return;
 const release=E?.beginStartupWork?.();
 const name='NORCET mock test series';
 entry.hidden=false;entry.textContent=name+' ›';
 // Reuse the page's exact inventory promise instead of a second cold request.
 const inventory=typeof getMetrics==='function'?(selection?.view==='home'&&typeof getHomeDisplayMetrics==='function'?getHomeDisplayMetrics():getMetrics()):fetch('./study-metrics.json',{cache:'no-cache'}).then(r=>{if(!r.ok)throw Error('Catalog unavailable');return r.json()});
 inventory.then(data=>{
  if(!data)return;
  const count=(data.masterSeries?.records||[]).filter(r=>r.profile==='norcet-mains-practice'&&r.scoreable===160).length;
  if(!count)return;
  entry.textContent=name+' · '+count+' '+(count===1?'test':'tests')+' ›';
  document.documentElement.dataset.masterSeriesCount=String(count);
  document.dispatchEvent(new Event('master-series-count'));
  const label=document.querySelector('[data-master-series-count-label]');
  if(label)label.textContent=count+' '+(count===1?'test':'tests')+' · 160 questions · 180 min';
 }).catch(()=>{}).finally(()=>release?.());
})();
