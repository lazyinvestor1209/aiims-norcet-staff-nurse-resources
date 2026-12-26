'use strict';
// GovPrep learner-state transfer. All access is explicit and browser-local; no network or auth/session data.
const StudyBackup=(()=>{
 const SCHEMA='govprep-study-backup',VERSION=1,MAX_BYTES=20*1024*1024,MAX_ENTRIES=100000;
 const FIXED=new Set(['nursing-theme','nursing-reading-size','nursing-studio-rail','nursing-last','nursing-marks-v1','nursing-recent-v1','nursing-routine-v1','nursing-completion-v1','nursing-video-done-v1','nursing-video-recent-v1','nursing-daily-challenge-v1','nursing-local-weekly-mock-v1']);
 const ATTEMPT='nursing-attempt-v1:',HISTORY='nursing-test-history-v1:',TIMING='nursing-question-timing-v1:',MASTER='nursing-master-series-v1:';
 const bad=new Set(['__proto__','prototype','constructor']);
 const object=x=>x!==null&&typeof x==='object'&&!Array.isArray(x);
 const own=(x,k)=>Object.hasOwn(x,k);
 const safePath=p=>typeof p==='string'&&p.length<=512&&/^(Chapters|Mock-Tests)\//.test(p)&&!/[?#%\\\u0000-\u001f]/.test(p)&&!p.split('/').some((x,i,a)=>x==='.'||x==='..'||(!x&&i!==a.length-1));
 const text=(s,max=2048)=>typeof s==='string'&&s.length>0&&s.length<=max&&!/[\u0000-\u001f]/.test(s);
 const vid=s=>typeof s==='string'&&/^[A-Za-z0-9_-]{11}$/.test(s);
 const date=s=>typeof s==='string'&&/^\d{4}-\d{2}-\d{2}$/.test(s);
 function category(k){if(FIXED.has(k))return 'fixed';if(k.startsWith(ATTEMPT)&&safePath(k.slice(ATTEMPT.length))&&k.endsWith('.md'))return 'attempt';if(k.startsWith(HISTORY))return 'history';if(k.startsWith(TIMING))return 'timing';if(k.startsWith(MASTER+'active:')&&safePath(k.slice((MASTER+'active:').length))&&/^Mock-Tests\/[^/]+\.md$/.test(k.slice((MASTER+'active:').length)))return 'master-active';if(k.startsWith(MASTER+'history:')&&safePath(k.slice((MASTER+'history:').length))&&/^Mock-Tests\/[^/]+\.md$/.test(k.slice((MASTER+'history:').length)))return 'master-history';return null}
 function clean(v,depth=0){if(depth>32)throw Error('Backup nesting is too deep.');if(Array.isArray(v)){for(const x of v)clean(x,depth+1)}else if(object(v)){for(const [k,x] of Object.entries(v)){if(bad.has(k))throw Error('Invalid property in backup.');if(k.length>8192)throw Error('Backup property is too long.');clean(x,depth+1)}}}
 function records(x,valid){return Array.isArray(x)&&x.every(valid)}
 function parse(k,v){const kind=category(k);if(!kind||typeof v!=='string'||v.length>MAX_BYTES)throw Error('Invalid or unsupported study record.');
  if(k==='nursing-theme'){if(!['light','dark'].includes(v))throw Error('Invalid theme.');return v}
  if(k==='nursing-reading-size'){if(!['normal','large','extra'].includes(v))throw Error('Invalid reading size.');return v}
  if(k==='nursing-studio-rail'){if(!['0','1'].includes(v))throw Error('Invalid navigation setting.');return v}
  if(k==='nursing-last'){if(!safePath(v))throw Error('Invalid recent path.');return v}
  let x;try{x=JSON.parse(v)}catch{throw Error('A study record could not be read.')}clean(x);
  let valid=false;
  if(k==='nursing-marks-v1')valid=records(x,row=>object(row)&&safePath(row.path)&&typeof row.stem==='string'&&row.stem.length>0&&row.stem.length<=65536&&!row.stem.includes('\u0000'));
  else if(k==='nursing-recent-v1')valid=records(x,row=>object(row)&&safePath(row.path));
  else if(k==='nursing-video-done-v1')valid=records(x,vid);
  else if(k==='nursing-video-recent-v1')valid=records(x,row=>object(row)&&vid(row.id)&&typeof row.title==='string'&&['theory','mcq','pyq'].includes(row.kind)&&text(row.chapter));
  else if(k==='nursing-completion-v1')valid=object(x)&&Object.entries(x).every(([p,row])=>safePath(p)&&object(row));
  else if(k==='nursing-routine-v1')valid=object(x)&&object(x.days)&&object(x.banks)&&(!own(x,'outcomes')||object(x.outcomes))&&Object.entries(x.days).every(([d,rows])=>date(d)&&object(rows)&&Object.entries(rows).every(([p,ids])=>safePath(p)&&records(ids,id=>text(id))))&&Object.entries(x.banks).every(([p,row])=>safePath(p)&&object(row)&&object(row.questions)&&Object.values(row.questions).every(q=>object(q)&&typeof q.right==='boolean'&&date(q.due)))&&Object.entries(x.outcomes||{}).every(([d,rows])=>date(d)&&object(rows)&&Object.entries(rows).every(([p,values])=>safePath(p)&&object(values)&&Object.values(values).every(v=>['correct','incorrect','skipped'].includes(v))));
  else if(k==='nursing-daily-challenge-v1')valid=object(x)&&date(x.day)&&safePath(x.path);
  else if(k==='nursing-local-weekly-mock-v1')valid=object(x)&&text(x.week)&&safePath(x.path)&&text(x.signature);
  else if(kind==='attempt')valid=object(x)&&text(x.signature)&&object(x.selected)&&Number.isFinite(x.deadline)&&typeof x.finished==='boolean';
  else if(kind==='history')valid=object(x)&&safePath(x.path)&&text(x.id)&&k===HISTORY+encodeURIComponent(x.path)+':'+x.id&&['timed','learning'].includes(x.mode)&&Number.isFinite(x.score)&&Number.isInteger(x.total)&&x.total>0&&[x.correct,x.wrong,x.skipped].every(n=>Number.isInteger(n)&&n>=0)&&x.correct+x.wrong+x.skipped===x.total;
  else if(kind==='timing')valid=object(x)&&safePath(x.path)&&text(x.fingerprint,256)&&text(x.attemptId,200)&&k===TIMING+encodeURIComponent(x.path)+':'+encodeURIComponent(x.fingerprint)+':'+encodeURIComponent(x.attemptId)&&['timed','learning','quick','review','remaining','mistakes','saved','weak','pyq','master','master-prelims','master-mains'].includes(x.mode)&&['correct','incorrect','skipped'].includes(x.outcome)&&(x.durationMs===null||(Number.isFinite(x.durationMs)&&x.durationMs>=0))&&(x.completedAt===null||Number.isFinite(x.completedAt));
  else if(kind==='master-active')valid=object(x)&&text(x.id)&&text(x.signature)&&Number.isFinite(x.start)&&Number.isFinite(x.lastSeen)&&object(x.answers)&&object(x.marked);
  else if(kind==='master-history')valid=records(x,row=>object(row)&&text(row.id)&&text(row.signature)&&object(row.answers)&&object(row.marked)&&Number.isFinite(row.finishedAt)&&object(row.outcome));
  if(!valid)throw Error('A study record has an unsupported format: '+k.split(':')[0]);return x;
 }
 function snapshot(store,origin,now=new Date()){const entries=[],ignored=[];for(let i=0;i<store.length;i++){const key=store.key(i);if(typeof key!=='string'||!category(key))continue;const value=store.getItem(key);if(value===null)continue;try{parse(key,value)}catch{ignored.push(key.split(':')[0]);continue}entries.push({key,value})}entries.sort((a,b)=>a.key.localeCompare(b.key));return {schema:SCHEMA,version:VERSION,createdAt:now.toISOString(),origin:String(origin),entries,omitted:ignored.length}}
 function decode(raw){if(typeof raw!=='string'||raw.length>MAX_BYTES)throw Error('Backup is too large.');let file;try{file=JSON.parse(raw)}catch{throw Error('Choose a valid GovPrep JSON backup.')}if(!object(file)||file.schema!==SCHEMA||file.version!==VERSION||!Array.isArray(file.entries)||file.entries.length>MAX_ENTRIES||typeof file.origin!=='string'||file.origin.length>512||typeof file.createdAt!=='string'||!Number.isFinite(Date.parse(file.createdAt)))throw Error('Unsupported backup format.');const seen=new Set();for(const e of file.entries){if(!object(e)||typeof e.key!=='string'||e.key.length>8192||seen.has(e.key))throw Error('Duplicate or invalid study record.');parse(e.key,e.value);seen.add(e.key)}return file}
 const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 function merge(stored,incoming,k){let conflicts=0;
  const select=(a,b)=>{if(!equal(a,b))conflicts++;return a};
  const arr=(a,b,key)=>{const result=[...a],seen=new Map(a.map(x=>[key(x),x]));for(const x of b){const id=key(x);if(seen.has(id)){if(!equal(seen.get(id),x))conflicts++}else{result.push(x);seen.set(id,x)}}return result};
  const map=(a,b,resolve)=>{const result={...a};for(const [key,value] of Object.entries(b))result[key]=own(a,key)?resolve(a[key],value):value;return result};
  let value;
  if(k==='nursing-marks-v1')value=arr(stored,incoming,r=>JSON.stringify([r.path,r.stem]));
  else if(k==='nursing-recent-v1')value=arr(stored,incoming,r=>r.path);
  else if(k==='nursing-video-done-v1')value=arr(stored,incoming,r=>r);
  else if(k==='nursing-video-recent-v1')value=arr(stored,incoming,r=>r.id);
  else if(k==='nursing-completion-v1')value=map(stored,incoming,select);
  else if(category(k)==='master-history')value=arr(stored,incoming,r=>r.id);
  else if(k==='nursing-routine-v1'){
   value={...stored,days:map(stored.days,incoming.days,(a,b)=>map(a,b,(x,y)=>arr(x,y,id=>id))),outcomes:map(stored.outcomes||{},incoming.outcomes||{},(a,b)=>map(a,b,(x,y)=>map(x,y,select))),banks:map(stored.banks,incoming.banks,(a,b)=>{
    const questions=map(a.questions,b.questions,select);
    // Keep the current bank metadata when versions differ; individual fingerprint records stay whole.
    const metadata={...a};for(const [key,x] of Object.entries(b))if(key!=='questions'&&!own(metadata,key))metadata[key]=x;else if(key!=='questions'&&!equal(metadata[key],x))conflicts++;
    return {...metadata,questions}
   })};
   for(const [key,x] of Object.entries(incoming))if(!['days','outcomes','banks'].includes(key)&&!own(value,key))value[key]=x;else if(!['days','outcomes','banks'].includes(key)&&!equal(value[key],x))conflicts++;
  }else value=select(stored,incoming);
  return {value,conflicts}
 }
 function plan(file,store){const changes=[],summary={add:0,merge:0,same:0,conflicts:0,conflictKeys:0};for(const {key,value} of file.entries){parse(key,value);const before=store.getItem(key);if(before===null){changes.push({key,before,after:value});summary.add++;continue}if(before===value){summary.same++;continue}let current;try{current=parse(key,before)}catch{summary.conflicts++;summary.conflictKeys++;continue}const source=parse(key,value),result=merge(current,source,key);summary.conflicts+=result.conflicts;if(result.conflicts)summary.conflictKeys++;if(equal(current,result.value)){if(!result.conflicts)summary.same++;continue}const after=JSON.stringify(result.value);parse(key,after);changes.push({key,before,after});summary.merge++}return {changes,summary}}
 function apply(plan,store){if(plan.changes.some(e=>store.getItem(e.key)!==e.before))throw Error('Study data changed after preview. Preview again before importing.');
  const written=[];try{for(const e of plan.changes){if(store.getItem(e.key)!==e.before)throw Error('Study data changed during import.');store.setItem(e.key,e.after);written.push(e);if(store.getItem(e.key)!==e.after)throw Error('Could not verify imported data.')}return written.length}
  catch(error){let rollback=true;for(const e of written.reverse()){try{if(store.getItem(e.key)!==e.after){rollback=false;continue}if(e.before===null)store.removeItem(e.key);else store.setItem(e.key,e.before);if(store.getItem(e.key)!==e.before)rollback=false}catch{rollback=false}}throw Error(rollback?'Import could not be saved. Changes were rolled back; your backup is safe.':'Import was interrupted. Keep both backup files; some records may have been saved.')}
 }
 return {snapshot,decode,plan,apply,category,MAX_BYTES};
})();
if(typeof module!=='undefined')module.exports=StudyBackup;
if(typeof document!=='undefined'){
 const $=id=>document.getElementById(id),status=$('backup-status'),preview=$('backup-preview'),source=$('backup-source'),fileInput=$('backup-file'),applyButton=$('backup-apply');
 let pending=null,selection=0;
 const say=(message,error=false)=>{status.textContent=message;status.classList.toggle('backup-error',error)};
 const describe=s=>s.add+' new records · '+s.merge+' merged · '+s.same+' already present · '+s.conflicts+' unresolved conflicts across '+s.conflictKeys+' records';
 $('backup-export').onclick=()=>{try{const backup=StudyBackup.snapshot(localStorage,location.origin);if(!backup.entries.length&&!backup.omitted){say('No saved learner records on this browser yet.');return}
  const data=JSON.stringify(backup,null,2);if(data.length>StudyBackup.MAX_BYTES)throw Error('Backup is too large.');const url=URL.createObjectURL(new Blob([data],{type:'application/json'})),a=document.createElement('a');a.href=url;a.download='govprep-study-backup-'+new Date().toISOString().slice(0,10)+'.json';document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);say('Backup prepared with '+backup.entries.length+' records. '+(backup.omitted?backup.omitted+' unsupported records could not be exported; keep this site accessible. ':'')+'Keep the private file safe. No data was uploaded.')}catch(e){say(e.message||'Unable to save backup.',true)}};
 fileInput.onchange=async()=>{const revision=++selection;pending=null;preview.hidden=true;applyButton.disabled=true;const file=fileInput.files?.[0];if(!file)return;
  try{if(file.size>StudyBackup.MAX_BYTES)throw Error('Backup is too large.');const data=StudyBackup.decode(await file.text());if(revision!==selection)return;const plan=StudyBackup.plan(data,localStorage);pending={data,plan};source.textContent='Backup from '+data.origin+' · '+new Date(data.createdAt).toLocaleString();$('backup-counts').textContent=describe(plan.summary);$('backup-conflicts').hidden=!plan.summary.conflicts;preview.hidden=false;applyButton.disabled=plan.changes.length===0;say('Preview only. Nothing has been changed.');}catch(e){if(revision===selection)say(e.message||'Could not read backup.',true)}};
 applyButton.onclick=()=>{if(!pending)return;applyButton.disabled=true;try{const count=StudyBackup.apply(pending.plan,localStorage);say(count+' compatible records imported. '+(pending.plan.summary.conflicts?'Conflicting records stayed on this browser unchanged; keep the original backup for unresolved records. ':'')+'Open your study hub to see the imported progress.');pending=null;preview.hidden=true;fileInput.value='';}catch(e){say(e.message||'Import failed. Keep your backup.',true);fileInput.value='';pending=null;preview.hidden=true}};
}
