const key='govprep.history.v1';
const fields=['marks','max','accuracy','correct','incorrect','unanswered','attempted','elapsedSeconds'];
const pickNumbers=(value,keys)=>Object.fromEntries(keys.filter(k=>Number.isFinite(value?.[k])).map(k=>[k,value[k]]));
function breakdown(rows){
 return Array.isArray(rows)?rows.slice(0,500).filter(row=>row&&typeof row.subject==='string').map(row=>({
  subject:row.subject.slice(0,120),
  ...(typeof row.chapter==='string'?{chapter:row.chapter.slice(0,120)}:{}),
  ...(typeof row.topic==='string'?{topic:row.topic.slice(0,120)}:{}),
  ...pickNumbers(row,fields)
 })):[];
}
export function localHistoryExport(storage,now=new Date()){
 // Do not copy arbitrary properties, tokens, ranked sessions or other storage keys.
 const raw=storage.getItem(key);
 const history=raw===null?[]:JSON.parse(raw);
 if(!Array.isArray(history))throw Error('Invalid local history');
 const attempts=history.filter(h=>h&&['Practice','Mock','PYQ'].includes(h.mode)).slice(0,1000).map(h=>{
  if(typeof h.date!=='string'||!['marks','max','accuracy'].every(k=>Number.isFinite(h[k])))throw Error('Invalid local attempt');
  return ({
  mode:h.mode,date:h.date.slice(0,64),
  ...(/^([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})$/i.test(h.clientAttemptId)&&typeof h.clientAttemptId==='string'?{clientAttemptId:h.clientAttemptId}:{}),
  ...(typeof h.examId==='string'?{examId:h.examId.slice(0,40)}:{}),
  ...(typeof h.mockId==='string'?{mockId:h.mockId.slice(0,100)}:{}),
  ...(typeof h.reason==='string'?{reason:h.reason.slice(0,32)}:{}),
  ...pickNumbers(h,fields),
  ...(h.config&&typeof h.config==='object'?{config:pickNumbers(h.config,['count','minutes','correctMark','penalty'])}:{}),
  subjects:breakdown(h.subjects),topics:breakdown(h.topics)
 });});
 return {format:'govprep-local-history',version:1,source:'self_reported',exportedAt:now.toISOString(),attempts};
}
export function clearLocalHistory(storage){
 try{storage.removeItem(key);return storage.getItem(key)===null;}catch{return false;}
}
