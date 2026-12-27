'use strict';
(()=>{
 const entry=document.getElementById('master-series-entry');
 if(!entry)return;
 const name='NORCET mock test series',links=[entry];
 function addLink(parent,cls,label,before=null){if(!parent||parent.querySelector('a[href*="master-series"]'))return;const link=document.createElement('a');link.href=entry.getAttribute('href');link.textContent=label;link.className=cls;if(before)parent.insertBefore(link,before);else parent.append(link);links.push(link)}
 const daily=document.getElementById('daily-panel');addLink(daily?.parentElement,'studio-action',name+' ›',daily);
 addLink(document.querySelector('#nav-more .nav-more-links'),'',name);
 entry.hidden=false;entry.textContent=name+' ›';
 fetch('./study-metrics.json',{cache:'no-cache'}).then(r=>{if(!r.ok)throw Error('Catalog unavailable');return r.json()}).then(data=>{
  const count=(data.masterSeries?.records||[]).filter(r=>r.profile==='norcet-mains-practice'&&r.scoreable===160).length;
  if(!count)return;
  entry.textContent=name+' · '+count+' '+(count===1?'test':'tests')+' ›';
 }).catch(()=>{});
})();
