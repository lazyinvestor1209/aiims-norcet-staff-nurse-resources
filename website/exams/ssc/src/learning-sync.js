import {supabaseUrl,supabasePublishableKey} from './ranked-config.js';
const uuid=/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
const exams=new Set(['cgl','chsl','mts','gd','cpo','steno','selection']);
const modes=new Set(['Practice','Mock','PYQ']);
const int=(x,min,max)=>Number.isInteger(x)&&x>=min&&x<=max;
const money=x=>Number.isFinite(x)&&Math.abs(x*100-Math.round(x*100))<1e-7;

// Old anonymous history is never assigned to the currently signed-in account.
export function learningPayload(entry,now=Date.now()){
  if(!entry||typeof entry.clientAttemptId!=='string'||!uuid.test(entry.clientAttemptId)||
    !exams.has(entry.examId)||!modes.has(entry.mode)||typeof entry.date!=='string')return null;
  const time=Date.parse(entry.date);
  if(!Number.isFinite(time)||time<Date.UTC(2000,0,1)||time>now+300000||
    ![entry.correct,entry.incorrect,entry.unanswered].every(x=>int(x,0,1000))||
    !int(entry.correct+entry.incorrect+entry.unanswered,1,1000)||
    !int(entry.elapsedSeconds,0,86400)||!money(entry.marks)||!money(entry.max)||
    entry.max<=0||entry.max>10000||Math.abs(entry.marks)>entry.max)return null;
  return {p_attempt_id:entry.clientAttemptId,p_exam_id:entry.examId,p_mode:entry.mode,
    p_completed_at:new Date(time).toISOString(),p_correct:entry.correct,p_incorrect:entry.incorrect,
    p_unanswered:entry.unanswered,p_marks:Math.round(entry.marks*100)/100,
    p_max_marks:Math.round(entry.max*100)/100,p_elapsed_seconds:entry.elapsedSeconds};
}

// The token is captured from the explicitly confirmed account, never read from a mutable client
// during an upload. A later sign-in cannot redirect an in-flight write to a different owner.
export async function learningRpc(name,args,accessToken,{fetcher=globalThis.fetch,url=supabaseUrl,key=supabasePublishableKey}={}){
  if(!['govprep_save_learning_attempt','govprep_learning_history','govprep_delete_learning_history','govprep_delete_learning_attempt'].includes(name)||
    typeof accessToken!=='string'||!accessToken||!/^https:\/\/[a-z0-9-]+\.supabase\.co\/?$/.test(url)||
    !/^sb_publishable_[A-Za-z0-9_-]+$/.test(key))throw Error('Learning account service unavailable.');
  if(name==='govprep_delete_learning_attempt'&&(!args||Object.keys(args).length!==1||typeof args.p_attempt_id!=='string'||!uuid.test(args.p_attempt_id)))throw Error('Invalid backup ID.');
  const response=await fetcher(url.replace(/\/$/,'')+'/rest/v1/rpc/'+name,{
    method:'POST',headers:{apikey:key,Authorization:'Bearer '+accessToken,'Content-Type':'application/json'},
    body:JSON.stringify(args),cache:'no-store',redirect:'error'
  });
  if(!response.ok)throw Error('Learning sync failed. Sign in again or retry later.');
  return response.json();
}
// Validate the owner-scoped RPC response and retain the exact server timestamp for pagination.
// PostgreSQL timestamps can have microseconds; converting the cursor to Date would lose them.
export const learningPageSize=50;
export function learningHistoryPage(rows,seen=new Set()){
  if(!Array.isArray(rows)||rows.length>learningPageSize)throw Error('Invalid history page');
  const ids=new Set(seen);
  for(const row of rows){
    if(!row||typeof row.attempt_id!=='string'||!uuid.test(row.attempt_id)||
       ids.has(row.attempt_id.toLowerCase())||!exams.has(row.exam_id)||!modes.has(row.mode)||
       row.source!=='client_reported'||typeof row.completed_at!=='string'||
       !Number.isFinite(Date.parse(row.completed_at))||!money(row.marks)||!money(row.max_marks)||
       row.max_marks<=0||row.max_marks>10000||Math.abs(row.marks)>row.max_marks)throw Error('Invalid history row');
    ids.add(row.attempt_id.toLowerCase());
  }
  const last=rows.at(-1);
  return {rows,ids,cursor:rows.length===learningPageSize?{p_before:last.completed_at,p_before_id:last.attempt_id}:null};
}
