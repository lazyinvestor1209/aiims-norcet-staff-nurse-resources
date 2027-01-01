/* Railway private native route identity. Never serializes attempt IDs in URLs. */
(function(g){
'use strict';
const profile='rrb-level1-cen09-2025-cbt',key='justmockRailwaySelection';
const validId=id=>typeof id==='string'&&/^rrb-level1-cen09-2025-cbt-mock-(0[1-9]|[1-9][0-9])$/.test(id);
function native(path){
 const prefix='/aiims-norcet-staff-nurse-resources/';path=path.startsWith(prefix)?'/'+path.slice(prefix.length):path;if(path.endsWith('/index.html'))path=path.slice(0,-'index.html'.length);
 const m=/^\/railway\/(?:mock-tests\/(?:([^/]+)\/(result\/)?)?)?$/.exec(path);if(!m)return null;
 if(!m[1])return {view:path.endsWith('/mock-tests/')?'mocks':'home',path:m[0]};
 if(m[1]==='saved'&&!m[2])return {view:'mocks',saved:true,path:m[0]};
 return {view:'mocks',paperId:validId(m[1])?m[1]:null,result:Boolean(m[2]),invalid:!validId(m[1]),path:m[0]};
}
function paper(p,m,result=false){if(p!==profile||!validId(m))return null;return './railway/mock-tests/'+m+'/'+(result?'result/':'')}
function savedHref(m,result=false){if(!validId(m))return null;return './railway/mock-tests/saved/?'+new URLSearchParams({mock:m,...(result?{result:'1'}:{})}).toString()}
function selection(a){return {profileId:a.profileId,mockId:a.mockId,attemptId:a.id,mockVersion:a.mockVersion,completed:a.completedAt!==null}}
function resolve(url,state,rows,knownIds){
 const n=native(url.pathname),p=url.searchParams;if(!n||n.invalid||n.view!=='mocks')return null;
 // The legacy generic exam selector may lead to the series only. Exactly typed
 // private saved fallback accepts one paper and optional completed marker.
 let id=n.paperId,result=n.result===true;
 if(n.saved){if([...p.keys()].some(k=>!['mock','result'].includes(k))||p.getAll('mock').length!==1||p.getAll('result').length>1||p.has('result')&&p.get('result')!=='1')return {invalid:true};id=p.get('mock');result=p.has('result')}
 else if(p.size)return {invalid:true};
 if(!id)return {series:true};
 if(!validId(id))return {invalid:true};
 const known=knownIds.has(id),matching=rows.filter(a=>a.mockId===id&&a.profileId===profile),marker=state?.[key];
 const unavailable=()=>({seriesId:profile,mockId:id,knownPaper:known,resultUnavailable:result,invalid:!result,explicitUnavailable:true});
 if(marker&&marker.mockId===id){
  if(marker.unavailable===true||marker.profileId!==profile)return unavailable();
  if(Object.keys(marker).sort().join(',')!=='attemptId,completed,mockId,mockVersion,profileId'||typeof marker.completed!=='boolean'||marker.completed!==result)return unavailable();
  const match=matching.filter(a=>a.id===marker.attemptId&&a.mockVersion===marker.mockVersion&&(a.completedAt!==null)===result);
  if(match.length!==1)return unavailable();
  return {seriesId:profile,mockId:id,knownPaper:known,attemptId:match[0].id};
 }
 if(result){
  const completed=matching.filter(a=>a.completedAt!==null).sort((a,b)=>b.completedAt-a.completedAt||b.startedAt-a.startedAt||a.id.localeCompare(b.id));
  return completed.length?{seriesId:profile,mockId:id,knownPaper:known,attemptId:completed[0].id}:{seriesId:profile,mockId:id,knownPaper:known,resultUnavailable:true};
 }
 return known&&!n.saved?{seriesId:profile,mockId:id,knownPaper:true}:{invalid:true};
}
function adapter(E){
 const destination=(a,known)=>known?paper(a.profileId,a.mockId,a.completedAt!==null):savedHref(a.mockId,a.completedAt!==null);
 function attempt(a,known,push=false){const href=destination(a,known);return href?E.writeRoute(href,{[key]:selection(a)},push):false}
 function bindAttempt(anchor,a,known){const href=destination(a,known);if(!href)return anchor;anchor.href=href;anchor.addEventListener('click',event=>{if(event.defaultPrevented||event.button!==0||event.metaKey||event.ctrlKey||event.shiftKey||event.altKey)return;if(attempt(a,known,true)){event.preventDefault();g.location.reload()}});return anchor}
 function unavailable(p,id,known,explicit){const href=known?paper(p,id,true):savedHref(id,true);return href?E.writeRoute(href,explicit?{[key]:{profileId:p,mockId:id,unavailable:true}}:null):false}
 return {paper,attempt,bindAttempt,unavailable};
}
const api=Object.freeze({profile,key,validId,native,paper,savedHref,resolve,adapter,selection});
if(typeof module!=='undefined'&&module.exports)module.exports=api;else g.JustMockAIRailwayRoutes=api;
})(typeof window==='undefined'?globalThis:window);
