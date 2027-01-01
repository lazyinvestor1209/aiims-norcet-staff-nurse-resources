'use strict';
// Personal weekly mock only. Never calls a leaderboard service or claims a national rank.
const WeeklyChallenge=(()=>{
 const storageKey='nursing-local-weekly-mock-v1';
 const IST=330*60*1000,WEEK=7*86400000;
 function weekWindow(now=Date.now()){
  const shifted=new Date(now+IST),day=shifted.getUTCDay();
  const start=Date.UTC(shifted.getUTCFullYear(),shifted.getUTCMonth(),shifted.getUTCDate()-((day+6)%7))-IST;
  return {start,end:start+WEEK,id:new Date(start+IST).toISOString().slice(0,10)};
 }
 function typedPaper(r){const m=/^Mock-Tests\/norcet-mains-(\d{3})-v1\.json$/.exec(r.path||'');return r.format==='nursing-json-v1'&&r.archived!==true&&m&&Number(m[1])>=1&&Number(m[1])<=100&&r.number===Number(m[1])&&/^[a-f0-9]{64}$/.test(r.payloadDigest||'')&&r.signature===r.payloadDigest+'-160'&&Number.isSafeInteger(r.payloadBytes)&&r.payloadBytes>0&&r.payloadBytes<=2_000_000&&(!Object.hasOwn(r,'questionKeys')||Array.isArray(r.questionKeys)&&r.questionKeys.length===160&&new Set(r.questionKeys).size===160&&r.questionKeys.every(k=>typeof k==='string'&&/^[a-f0-9]+-\d+$/.test(k)))}
 function releasedPapers(metrics){return (Array.isArray(metrics?.masterSeries?.records)?metrics.masterSeries.records:[]).filter(r=>r?.profile==='norcet-mains-practice'&&typeof r.path==='string'&&(/^Mock-Tests\/[^/]+\.md$/.test(r.path)||typedPaper(r))&&r.slots===160&&r.scoreable===160&&typeof r.signature==='string').sort((a,b)=>a.path.localeCompare(b.path))}
 function choose(metrics,window,previous){
  const papers=releasedPapers(metrics);if(!papers.length)return null;
  const match=previous?.week===window.id&&papers.find(r=>r.path===previous.path&&r.signature===previous.signature);
  return match||papers[Math.floor(window.start/WEEK)%papers.length];
 }
 function readChoice(store){try{return JSON.parse(store.getItem(storageKey)||'null')}catch{return null}}
 function remember(store,paper,window){if(!paper)return;try{store.setItem(storageKey,JSON.stringify({week:window.id,path:paper.path,signature:paper.signature}))}catch{}}
 function attempts(store,paper,window){
  if(!paper)return [];
  try{const data=JSON.parse(store.getItem('nursing-master-series-v1:history:'+paper.path)||'[]');
   return (Array.isArray(data)?data:[]).filter(r=>r?.signature===paper.signature&&Number.isFinite(r.finishedAt)&&r.finishedAt>=window.start&&r.finishedAt<window.end&&Number.isFinite(r.outcome?.score)&&(!typedPaper(paper)||r.outcome.total===160)).sort((a,b)=>b.outcome.score-a.outcome.score||a.finishedAt-b.finishedAt)
  }catch{return []}
 }
 return {weekWindow,releasedPapers,choose,readChoice,remember,attempts};
})();
function mountWeeklyChallenge(){
 if(document.documentElement.dataset.initialPage==='inner')return;
 const source=document.getElementById('chapter-insights-panel')||document.getElementById('performance-panel');
 if(!source||document.getElementById('weekly-challenge-panel'))return;
 const panel=node('details',undefined,'study-panel');panel.id='weekly-challenge-panel';
 const body=node('div',undefined,'study-panel-body');panel.append(node('summary','Weekly NORCET practice challenge'),body);source.after(panel);
 let metrics=null;
 function render(){
  body.replaceChildren();const window=WeeklyChallenge.weekWindow(),paper=WeeklyChallenge.choose(metrics,window,WeeklyChallenge.readChoice(localStorage));
  const fmt=n=>new Date(n).toLocaleDateString('en-IN',{timeZone:'Asia/Kolkata',day:'numeric',month:'short'});
  const card=node('article',undefined,'learning-card');card.append(node('span','Week of '+fmt(window.start)+' – '+fmt(window.end-1)+' · IST','learning-label'));body.append(card);
  if(!paper){card.append(node('p',metrics?'A released full-syllabus Mains mock is not available for this week yet.':'Checking the released mock series…','muted'));return}
  WeeklyChallenge.remember(localStorage,paper,window);const rows=WeeklyChallenge.attempts(localStorage,paper,window);
  card.append(node('h3',paper.title||'NORCET Mains practice mock'),node('p','160 questions · 180 minutes · Four timed sections · Negative marking','muted'));
  if(rows.length){const best=rows[0];card.append(node('strong','Best this week: '+best.outcome.score.toFixed(2)+' / 160'),node('p',rows.length+' completed attempt'+(rows.length===1?'':'s')+' on this paper','muted'))}
  else card.append(node('p','No completed attempts this week.','muted'));
  const link=node('a','Open full-syllabus mock series →','panel-text-link');link.href=window.SarkariPeExams?.masterPublicHref(paper)||'./norcet/mock-tests/';card.append(link);card.append(node('p','Personal results stay on this browser. Shared national leaderboard and percentile are not available yet.','muted'));
 }
 render();Promise.resolve(getHomeDisplayMetrics()).then(v=>{metrics=v||{};render()}).catch(()=>{metrics={};render()});
 document.addEventListener('study-history-change',render);window.addEventListener('focus',render);window.addEventListener('storage',render);
}
if(typeof module!=='undefined')module.exports=WeeklyChallenge;
else document.addEventListener('DOMContentLoaded',mountWeeklyChallenge,{once:true});
