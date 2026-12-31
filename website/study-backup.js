'use strict';
// GovPrep learner-state transfer. All access is explicit and browser-local; no network or auth/session data.
const StudyBackup=(()=>{
 const SCHEMA='govprep-study-backup',VERSION=2,MAX_BYTES=20*1024*1024,MAX_ENTRIES=100000;
 const FIXED=new Set(['nursing-theme','sarkaripe-theme-preset-v1','sarkaripe-exam-v1','sarkaripe-exam:ssc:practice:v1','sarkaripe-exam:ssc:attempts:v1','sarkaripe-exam:ssc:preferred-language:v1','justmockai-exam:railway:attempts:v1','nursing-reading-size','nursing-studio-rail','nursing-last','nursing-marks-v1','nursing-recent-v1','nursing-routine-v1','nursing-completion-v1','nursing-video-done-v1','nursing-video-recent-v1','nursing-daily-challenge-v1','nursing-local-weekly-mock-v1']);
 const ATTEMPT='nursing-attempt-v1:',HISTORY='nursing-test-history-v1:',TIMING='nursing-question-timing-v1:',MASTER='nursing-master-series-v1:';
 const NDAY='nursing-study-streak-day-v1:',SDAY='sarkaripe-exam:ssc:study-day-v1:',ANSWER='nursing-study-answer-v1:',SPRACTICE='sarkaripe-exam:ssc:practice:v1',SATTEMPT='sarkaripe-exam:ssc:attempts:v1',RATTEMPT='justmockai-exam:railway:attempts:v1',RDAY='justmockai-exam:railway:study-day-v1:';
 const RAIL=typeof module==='object'&&module.exports?require('./railway-catalog.js'):globalThis.JustMockAIRailwayData;
 const SSC=typeof module==='object'&&module.exports?require('./ssc-catalog.js'):globalThis.SarkariPeSSCData;
 const byteSize=s=>new TextEncoder().encode(s).length;
 const validOrigin=s=>{try{const u=new URL(s);return ['https:','http:'].includes(u.protocol)&&u.origin===s}catch{return false}};
 const bad=new Set(['__proto__','prototype','constructor']);
 const object=x=>x!==null&&typeof x==='object'&&!Array.isArray(x);
 const own=(x,k)=>Object.hasOwn(x,k);
 const safePath=p=>typeof p==='string'&&p.length<=512&&/^(Chapters|Mock-Tests)\//.test(p)&&!/[?#%\\\u0000-\u001f]/.test(p)&&!p.split('/').some((x,i,a)=>x==='.'||x==='..'||(!x&&i!==a.length-1));
 const jsonMasterId=p=>typeof p==='string'?(/^Mock-Tests\/(norcet-mains-(?:00[1-9]|0[1-9]\d|100|new-year-2027-special))-v1\.json$/.exec(p)?.[1]||null):null;
 const masterPathFromKey=k=>k.replace(/^nursing-master-series-v1:(?:flex:)?(?:active|history):/,'');
 const text=(s,max=2048)=>typeof s==='string'&&s.length>0&&s.length<=max&&!/[\u0000-\u001f]/.test(s);
 const vid=s=>typeof s==='string'&&/^[A-Za-z0-9_-]{11}$/.test(s);
 const date=s=>typeof s==='string'&&/^\d{4}-\d{2}-\d{2}$/.test(s)&&s.slice(0,4)>='1000'&&Number.isFinite(Date.parse(s+'T00:00:00Z'))&&new Date(s+'T00:00:00Z').toISOString().slice(0,10)===s;
 function category(k){
  if(typeof k!=='string'||k.length>8192)return null;
  if(FIXED.has(k))return 'fixed';
  if(k.startsWith(NDAY)&&date(k.slice(NDAY.length))||k.startsWith(SDAY)&&date(k.slice(SDAY.length))||k.startsWith(RDAY)&&date(k.slice(RDAY.length)))return 'day';
  if(k.startsWith(ANSWER))return 'answer';
  if(k.startsWith(ATTEMPT)&&safePath(k.slice(ATTEMPT.length))&&k.endsWith('.md'))return 'attempt';
  if(k.startsWith(HISTORY))return 'history';
  if(k.startsWith(TIMING))return 'timing';
  for(const p of [MASTER,MASTER+'flex:'])for(const type of ['active','history']){
   const prefix=p+type+':',path=k.slice(prefix.length);
   if(k.startsWith(prefix)&&safePath(path)&&(/^Mock-Tests\/[^/]+\.md$/.test(path)||jsonMasterId(path)))return 'master-'+type;
  }
  return null;
 }
 function clean(v,depth=0){if(depth>32)throw Error('Backup nesting is too deep.');if(Array.isArray(v)){for(const x of v)clean(x,depth+1)}else if(object(v)){for(const [k,x] of Object.entries(v)){if(bad.has(k)||/^(?:password|passwd|credentials?|token|session|access[_-]?token|refresh[_-]?token|auth[_-]?token|authorization|api[_-]?key|client[_-]?secret|secret|cookie|session[_-]?token)$/i.test(k))throw Error('Invalid property in backup.');if(k.length>8192)throw Error('Backup property is too long.');clean(x,depth+1)}}}
 function records(x,valid){return Array.isArray(x)&&x.length<=MAX_ENTRIES&&x.every(valid)}
 const fields=(x,allowed)=>object(x)&&Object.keys(x).every(k=>allowed.split(' ').includes(k));
 const nonneg=n=>Number.isFinite(n)&&n>=0&&n<=Number.MAX_SAFE_INTEGER;
 const integer=n=>Number.isSafeInteger(n)&&n>=0;
 const optional=(x,k,valid)=>!own(x,k)||valid(x[k]);
 const optTime=(x,k)=>optional(x,k,v=>v===null||nonneg(v));
 const choice=v=>['A','B','C','D'].includes(v);
 const idMap=(x,valid)=>object(x)&&Object.keys(x).length<=10000&&Object.entries(x).every(([k,v])=>text(k,8192)&&valid(v));
 const answerEvents=x=>idMap(x,v=>v===null||fields(v,'day at')&&date(v.day)&&nonneg(v.at));
 const durations=x=>idMap(x,nonneg);
 const scoreCounts=x=>[x.correct,x.wrong,x.skipped].every(integer)&&x.correct+x.wrong+x.skipped===x.total;
 const score=x=>fields(x,'score total correct wrong skipped')&&Number.isFinite(x.score)&&integer(x.total)&&x.total>0&&x.total<=10000&&scoreCounts(x);
 const legacyScore=x=>fields(x,'score total correct wrong skipped')&&Number.isFinite(x.score)&&integer(x.total)&&x.total>0&&x.total<=10000&&(scoreCounts(x)||['correct','wrong','skipped'].every(k=>!own(x,k)));
 const subject=x=>fields(x,'chapter attempted correct wrong skipped activeMs activeMsPartial')&&text(x.chapter,200)&&['attempted','correct','wrong','skipped'].every(k=>optional(x,k,integer))&&optional(x,'activeMs',v=>v===null||nonneg(v))&&optional(x,'activeMsPartial',v=>typeof v==='boolean');
 const masterTiming=x=>fields(x,'version partial questionMs sectionMs durationMs sectionElapsedMs')&&optional(x,'version',v=>v===1)&&optional(x,'partial',v=>typeof v==='boolean')&&['questionMs','sectionMs','sectionElapsedMs'].every(k=>optional(x,k,durations))&&optional(x,'durationMs',nonneg);
 const activeMasterTiming=x=>masterTiming(x)&&x.version===1&&durations(x.questionMs)&&durations(x.sectionMs);
 const chapterAttempt=x=>fields(x,'signature selected answerActivity finished deadline penalty at submitReason completedAt durationMs timingVersion startedAt questionMs')&&text(x.signature)&&idMap(x.selected,choice)&&nonneg(x.deadline)&&[0,1/3].includes(x.penalty)&&integer(x.at)&&x.at<10000&&typeof x.finished==='boolean'&&optional(x,'answerActivity',answerEvents)&&optional(x,'submitReason',v=>v===null||['submitted','expired'].includes(v))&&optTime(x,'completedAt')&&optTime(x,'startedAt')&&optional(x,'durationMs',nonneg)&&optional(x,'timingVersion',v=>v===1)&&optional(x,'questionMs',durations);
 const masterFields='id signature start lastSeen answers answerActivity marked mode timing current finishedAt outcome subjects pausedAt pausedMs clockRevision convertedToFlexible';
 const masterCore=(x,k,history=false)=>fields(x,masterFields)&&text(x.id)&&text(x.signature)&&masterMode(x,k)&&(masterClock(x)||history&&!own(x,'start')&&!own(x,'lastSeen')&&!['pausedAt','pausedMs','clockRevision'].some(f=>own(x,f)))&&idMap(x.answers,choice)&&idMap(x.marked,v=>typeof v==='boolean')&&optional(x,'answerActivity',answerEvents)&&optional(x,'timing',history?masterTiming:activeMasterTiming)&&optional(x,'current',v=>integer(v)&&v<10000)&&optional(x,'convertedToFlexible',v=>typeof v==='boolean')&&optional(x,'subjects',v=>records(v,subject))&&optTime(x,'finishedAt')&&optional(x,'outcome',v=>v===null||score(v))&&(x.finishedAt==null||score(x.outcome));
 // Older installations could retain only score metadata. These rows have
 // no signature or answer snapshot and the existing reader treats them as
 // historical summaries, never a resumable or per-question result.
 const legacyMaster=(x,k)=>fields(x,'id mode finishedAt outcome timing subjects')&&text(x.id)&&masterMode(x,k)&&nonneg(x.finishedAt)&&x.finishedAt>0&&legacyScore(x.outcome)&&optional(x,'timing',masterTiming)&&optional(x,'subjects',v=>records(v,subject));
 const typedMaster=(row,k)=>{const paper=jsonMasterId(masterPathFromKey(k));if(!paper)return true;
  const allowed=new Set(Array.from({length:160},(_,i)=>paper+'-q'+String(i+1).padStart(3,'0')));
  const mapOk=m=>!m||Object.keys(m).every(id=>allowed.has(id));
  return /^[a-f0-9]{64}-160$/.test(row.signature||'')&&mapOk(row.answers)&&mapOk(row.marked)&&mapOk(row.answerActivity)&&mapOk(row.timing?.questionMs)&&(!own(row,'current')||row.current<160)&&(!row.outcome||row.outcome.total===160)
 };
 const distinct=(x,key)=>new Set(x.map(key)).size===x.length;
 const safeId=s=>typeof s==='string'&&/^[a-z0-9][a-z0-9-]{0,95}$/.test(s);
 const sscQuestionId=s=>typeof s==='string'&&/^ssc:[a-z0-9][a-z0-9-]{0,95}$/.test(s);
 const knownTheme=['system','sky','mint','sand','midnight','forest','ember'];
 const sscPracticeRow=r=>object(r)&&sscQuestionId(r.id)&&date(r.day)&&Number.isInteger(r.answer)&&r.answer>=0&&r.answer<4&&typeof r.correct==='boolean'&&(!own(r,'chapterId')||safeId(r.chapterId))&&(!own(r,'topicId')||safeId(r.topicId))&&Object.keys(r).every(k=>['id','day','answer','correct','chapterId','topicId'].includes(k));
 function sscAttemptRow(r){
  if(!SSC||!object(r)||!Object.keys(r).every(k=>['schema','family','id','profileId','mockId','mockTitle','title','mockVersion','mode','displayLanguage','profileSnapshot','startedAt','revision','updatedAt','elapsedMs','activeSince','activeBaseMs','pausedAt','lastIndex','questionOrder','answers','marked','answerDays','lastAnswerDay','completedAt','result'].includes(k)))return false;
  if(!optional(r,'profileSnapshot',p=>p===null||fields(p,'id notice subjects counts mins mark penalty qualifying questions minutes subjectPenalties timedWindows')&&(!Object.hasOwn(p,'timedWindows')||Array.isArray(p.timedWindows)&&p.timedWindows.every(w=>fields(w,'id label subjects minutes')))))return false;
  if(!records(r.questionOrder,q=>fields(q,'id text options answer rationale source chapterId topicId difficulty optionRationales localization')&&optional(q,'localization',x=>fields(x,'hi')&&fields(x.hi,'reviewed sourceSignature text options answer optionRationales rationale'))&&optional(q,'source',s=>fields(s,'kind reference'))&&optional(q,'difficulty',v=>['easy','medium','difficult'].includes(v))))return false;
  if(!optional(r,'result',v=>v===null||fields(v,'score right wrong blank elapsedMs sections qualifying')&&['sections','qualifying'].every(k=>records(v[k],row=>fields(row,'subject qualifying right wrong blank score')))))return false;
  if(!['mockTitle','title'].every(k=>optional(r,k,v=>text(v,8192))))return false;
  const storage={getItem:key=>key===SATTEMPT?JSON.stringify([r]):null};
  return SSC.historyStatus(storage).valid===1;
 }
 function railwayAttemptRow(r){
  if(!RAIL||!RAIL.validAttempt(r)||!fields(r,'schema family id profileId mockId mockTitle title mockVersion mode language profileSnapshot startedAt revision updatedAt elapsedMs activeSince activeBaseMs pausedAt lastIndex questionOrder answers marked answerDays lastAnswerDay completedAt result'))return false;
  if(!['title','mockTitle'].every(k=>text(r[k],8192)))return false;
  return records(r.questionOrder,q=>fields(q,'id chapterId topicId objective difficulty text options optionRationales rationale answer reviewed source examProfiles purpose mockId section translations')&&fields(q.source,'kind reference')&&fields(q.translations,'hi')&&fields(q.translations.hi,'text options optionRationales rationale'));
 }
 const dayRecords=x=>object(x)&&Object.entries(x).every(([d,rows])=>date(d)&&object(rows)&&Object.entries(rows).every(([p,ids])=>safePath(p)&&records(ids,id=>text(id))));
 const masterMode=(row,k)=>k.startsWith(MASTER+'flex:')?row.mode==='flexible':row.mode===undefined||row.mode==='strict';
 const masterClock=x=>nonneg(x.start)&&nonneg(x.lastSeen)&&x.lastSeen>=x.start&&(!own(x,'pausedMs')||Number.isFinite(x.pausedMs)&&x.pausedMs>=0&&x.pausedMs<=x.lastSeen-x.start)&&(!own(x,'pausedAt')||Number.isFinite(x.pausedAt)&&x.pausedAt>=x.start+(x.pausedMs||0)&&x.pausedAt<=x.lastSeen)&&(!own(x,'clockRevision')||Number.isSafeInteger(x.clockRevision)&&x.clockRevision>=0);

 function parse(k,v){const kind=category(k);if(!kind||typeof v!=='string'||byteSize(v)>MAX_BYTES)throw Error('Invalid or unsupported study record.');
  if(kind==='day'){if(v!=='1')throw Error('Invalid study day.');return v}
  if(k==='sarkaripe-theme-preset-v1'){if(!knownTheme.includes(v))throw Error('Invalid theme preset.');return v}
  if(k==='sarkaripe-exam-v1'){if(!['all','nursing','ssc','railway'].includes(v))throw Error('Invalid exam preference.');return v}
  if(k==='sarkaripe-exam:ssc:preferred-language:v1'){if(!['en','hi','bilingual_en_hi'].includes(v))throw Error('Invalid SSC language preference.');return v}
  if(k==='nursing-theme'){if(!['light','dark'].includes(v))throw Error('Invalid theme.');return v}
  if(k==='nursing-reading-size'){if(!['normal','large','extra'].includes(v))throw Error('Invalid reading size.');return v}
  if(k==='nursing-studio-rail'){if(!['0','1'].includes(v))throw Error('Invalid navigation setting.');return v}
  if(k==='nursing-last'){if(!safePath(v))throw Error('Invalid recent path.');return v}
  let x;try{x=JSON.parse(v)}catch{throw Error('A study record could not be read.')}clean(x);
  let valid=false;
  if(kind==='answer')valid=object(x)&&date(x.day)&&safePath(x.path)&&(x.path.endsWith('.md')||jsonMasterId(x.path))&&Number.isFinite(x.at)&&x.at>=0&&typeof x.fingerprint==='string'&&/^[0-9a-f]+-\d+$/.test(x.fingerprint)&&text(x.attemptId,8192)&&(!own(x,'outcome')||['correct','incorrect'].includes(x.outcome))&&Object.keys(x).every(p=>['day','path','at','fingerprint','attemptId','outcome'].includes(p))&&k===ANSWER+JSON.stringify([x.day,x.path,x.fingerprint]);
  else if(k===SPRACTICE)valid=records(x,sscPracticeRow)&&distinct(x,r=>JSON.stringify([r.day,r.id]));
  else if(k===SATTEMPT)valid=records(x,sscAttemptRow)&&distinct(x,r=>r.id);
  else if(k===RATTEMPT)valid=records(x,railwayAttemptRow)&&distinct(x,r=>r.id);
  else if(k==='nursing-marks-v1')valid=records(x,row=>fields(row,'path stem')&&safePath(row.path)&&typeof row.stem==='string'&&row.stem.length>0&&row.stem.length<=65536&&!row.stem.includes('\u0000'));
  else if(k==='nursing-recent-v1')valid=records(x,row=>fields(row,'path')&&safePath(row.path));
  else if(k==='nursing-video-done-v1')valid=records(x,vid);
  else if(k==='nursing-video-recent-v1')valid=records(x,row=>fields(row,'id title kind chapter')&&vid(row.id)&&typeof row.title==='string'&&['theory','mcq','pyq'].includes(row.kind)&&text(row.chapter));
  else if(k==='nursing-completion-v1')valid=object(x)&&Object.entries(x).every(([p,row])=>safePath(p)&&fields(row,'slots signature at mode')&&optional(row,'slots',integer)&&optional(row,'signature',v=>v===null||text(v))&&optional(row,'at',v=>typeof v==='string'&&Number.isFinite(Date.parse(v)))&&optional(row,'mode',v=>['pending','manual','done'].includes(v)));
  else if(k==='nursing-routine-v1')valid=fields(x,'goal days banks outcomes streakDeferred')&&optional(x,'goal',integer)&&object(x.days)&&object(x.banks)&&(!own(x,'outcomes')||object(x.outcomes))&&(!own(x,'streakDeferred')||dayRecords(x.streakDeferred))&&Object.entries(x.days).every(([d,rows])=>date(d)&&object(rows)&&Object.entries(rows).every(([p,ids])=>safePath(p)&&records(ids,id=>text(id))))&&Object.entries(x.banks).every(([p,row])=>safePath(p)&&fields(row,'questions total last')&&optional(row,'total',integer)&&optional(row,'last',v=>v===''||date(v))&&idMap(row.questions,q=>fields(q,'right due')&&typeof q.right==='boolean'&&date(q.due)))&&Object.entries(x.outcomes||{}).every(([d,rows])=>date(d)&&object(rows)&&Object.entries(rows).every(([p,values])=>safePath(p)&&object(values)&&Object.values(values).every(v=>['correct','incorrect','skipped'].includes(v))));
  else if(k==='nursing-daily-challenge-v1')valid=fields(x,'day path')&&date(x.day)&&safePath(x.path);
  else if(k==='nursing-local-weekly-mock-v1')valid=fields(x,'week path signature')&&text(x.week)&&safePath(x.path)&&text(x.signature);
  else if(kind==='attempt')valid=chapterAttempt(x);
  else if(kind==='history')valid=fields(x,'path id mode kind completedAt correct wrong skipped score total answered percentage accuracy penalty elapsedMs')&&optional(x,'kind',v=>['Mock test','PYQ practice','MCQ practice'].includes(v))&&optional(x,'answered',integer)&&Number.isFinite(x.percentage)&&optional(x,'accuracy',v=>v===null||Number.isFinite(v))&&optional(x,'penalty',v=>[0,1/3].includes(v))&&optional(x,'elapsedMs',nonneg)&&(x.completedAt===null||nonneg(x.completedAt))&&safePath(x.path)&&/^Chapters\/[^/]+\/.+\.md$/i.test(x.path)&&text(x.id)&&k===HISTORY+encodeURIComponent(x.path)+':'+x.id&&['timed','learning'].includes(x.mode)&&Number.isFinite(x.score)&&Number.isInteger(x.total)&&x.total>0&&[x.correct,x.wrong,x.skipped].every(n=>Number.isInteger(n)&&n>=0)&&x.correct+x.wrong+x.skipped===x.total;
  else if(kind==='timing')valid=fields(x,'path fingerprint attemptId mode outcome durationMs completedAt questionNumber')&&optional(x,'questionNumber',v=>integer(v)&&v>0&&v<=10000)&&safePath(x.path)&&text(x.fingerprint,256)&&text(x.attemptId,200)&&k===TIMING+encodeURIComponent(x.path)+':'+encodeURIComponent(x.fingerprint)+':'+encodeURIComponent(x.attemptId)&&['timed','learning','quick','review','remaining','mistakes','saved','weak','pyq','master','master-prelims','master-mains'].includes(x.mode)&&['correct','incorrect','skipped'].includes(x.outcome)&&(x.durationMs===null||nonneg(x.durationMs))&&(x.completedAt===null||nonneg(x.completedAt));
  else if(kind==='master-active')valid=masterCore(x,k)&&typedMaster(x,k);
  else if(kind==='master-history')valid=records(x,row=>typedMaster(row,k)&&(!jsonMasterId(masterPathFromKey(k))&&legacyMaster(row,k)||masterCore(row,k,true)&&nonneg(row.finishedAt)&&row.finishedAt>0&&score(row.outcome)))&&distinct(x,row=>row.id);
  if(!valid)throw Error('A study record has an unsupported format: '+k.split(':')[0]);return x;
 }
 function snapshot(store,origin,now=new Date()){const entries=[],ignored=[];for(let i=0;i<store.length;i++){const key=store.key(i);if(typeof key!=='string'||!category(key))continue;const value=store.getItem(key);if(value===null)continue;try{parse(key,value)}catch{
  // A damaged row in a large aggregate must not prevent transferring other
  // valid, uniquely identified records. Leave the original store untouched.
  if(key===SATTEMPT||key===RATTEMPT||key===SPRACTICE||category(key)==='master-history'){
   let rows=null;try{rows=JSON.parse(value)}catch{}
   if(Array.isArray(rows)&&rows.length<=MAX_ENTRIES){
    const identity=row=>key===SPRACTICE?JSON.stringify([row?.day,row?.id]):row?.id;
    const counts=new Map();for(const row of rows){const id=identity(row);counts.set(id,(counts.get(id)||0)+1)}
    const valid=[];for(const row of rows){try{if(counts.get(identity(row))!==1)throw Error('Duplicate');parse(key,JSON.stringify([row]));valid.push(row)}catch{ignored.push(category(key))}}
    if(valid.length){entries.push({key,value:JSON.stringify(valid)});continue}
    if(rows.length)continue;
   }
  }
  ignored.push(category(key));continue
 }entries.push({key,value})}entries.sort((a,b)=>a.key.localeCompare(b.key));if(entries.length>MAX_ENTRIES)throw Error('Too many study records for a single backup.');return {schema:SCHEMA,version:VERSION,createdAt:now.toISOString(),origin:String(origin),entries,omitted:ignored.length}}
 function decode(raw){if(typeof raw!=='string'||byteSize(raw)>MAX_BYTES)throw Error('Backup is too large.');let file;try{file=JSON.parse(raw)}catch{throw Error('Choose a valid JustMockAI study backup.')}if(!object(file)||file.schema!==SCHEMA||![1,VERSION].includes(file.version)||!Array.isArray(file.entries)||file.entries.length>MAX_ENTRIES||typeof file.origin!=='string'||file.origin.length>512||!validOrigin(file.origin)||typeof file.createdAt!=='string'||!Number.isFinite(Date.parse(file.createdAt)))throw Error('Unsupported backup format.');clean(file);if(!Number.isSafeInteger(file.omitted??0)||(file.omitted??0)<0||Object.keys(file).some(k=>!['schema','version','createdAt','origin','entries','omitted'].includes(k)))throw Error('Unsupported backup metadata.');const seen=new Set();for(const e of file.entries){if(!object(e)||typeof e.key!=='string'||e.key.length>8192||seen.has(e.key)||Object.keys(e).some(k=>!['key','value'].includes(k)))throw Error('Duplicate or invalid study record.');parse(e.key,e.value);seen.add(e.key)}return file}
 const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 // Keep legacy and current theme preferences coherent across mixed-generation browsers.
 const themeScheme=t=>['midnight','forest','ember'].includes(t)?'dark':['sky','mint','sand'].includes(t)?'light':null;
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
  else if(category(k)==='master-history'||k===SATTEMPT||k===RATTEMPT)value=arr(stored,incoming,r=>r.id);
  else if(k===SPRACTICE)value=arr(stored,incoming,r=>JSON.stringify([r.day,r.id]));
  else if(k==='nursing-routine-v1'){
   value={...stored,days:map(stored.days,incoming.days,(a,b)=>map(a,b,(x,y)=>arr(x,y,id=>id))),outcomes:map(stored.outcomes||{},incoming.outcomes||{},(a,b)=>map(a,b,(x,y)=>map(x,y,select))),banks:map(stored.banks,incoming.banks,(a,b)=>{
    const questions=map(a.questions,b.questions,select);
    // Keep the current bank metadata when versions differ; individual fingerprint records stay whole.
    const metadata={...a};for(const [key,x] of Object.entries(b))if(key!=='questions'&&!own(metadata,key))metadata[key]=x;else if(key!=='questions'&&!equal(metadata[key],x))conflicts++;
    return {...metadata,questions}
   })};
   // Deferrals may be imported only for new question contributions. Never remove existing streak credit.
   if(own(stored,'streakDeferred')||own(incoming,'streakDeferred')){
    value.streakDeferred=map(stored.streakDeferred||{},incoming.streakDeferred||{},(a,b)=>map(a,b,(x,y)=>arr(x,y,id=>id)));
    for(const [day,rows] of Object.entries(value.streakDeferred))for(const [path,ids] of Object.entries(rows)){
     const prior=stored.streakDeferred?.[day]?.[path]||[],credited=stored.days?.[day]?.[path]||[];
     const retained=ids.filter(id=>prior.includes(id)||!credited.includes(id));conflicts+=ids.length-retained.length;
     value.streakDeferred[day]={...value.streakDeferred[day],[path]:retained};
    }
   }
   for(const [key,x] of Object.entries(incoming))if(!['days','outcomes','banks','streakDeferred'].includes(key)&&!own(value,key))value[key]=x;else if(!['days','outcomes','banks','streakDeferred'].includes(key)&&!equal(value[key],x))conflicts++;
  }else value=select(stored,incoming);
  return {value,conflicts}
 }
 // Master-series active/history keys are two views of the same attempt.
 // Never import a differing representation of an existing ID across those keys:
 // finishing a resumed active attempt otherwise replaces its historical result.
 function masterPair(key){const kind=category(key);if(kind!=='master-active'&&kind!=='master-history')return null;
  const p=key.startsWith(MASTER+'flex:')?MASTER+'flex:':MASTER,type=kind==='master-active'?'active':'history',path=key.slice((p+type+':').length);
  return {active:p+'active:'+path,history:p+'history:'+path,type};
 }
 function plan(file,store){
  const changes=[],guardMap=new Map(['nursing-theme','sarkaripe-theme-preset-v1'].map(key=>[key,store.getItem(key)])),incoming=new Map(file.entries.map(e=>[e.key,e.value]));
  const summary={add:0,merge:0,same:0,conflicts:0,conflictKeys:0};
  const guarded=key=>{if(!guardMap.has(key))guardMap.set(key,store.getItem(key));return guardMap.get(key)};
  for(const {key,value:raw} of file.entries){
   let value=raw,source=parse(key,value),conflicts=0;const before=store.getItem(key),pair=masterPair(key);
   const countConflict=()=>{summary.conflicts+=conflicts;summary.conflictKeys++};
   if(pair){
    const activeRaw=guarded(pair.active),historyRaw=guarded(pair.history);
    try{
     if(pair.type==='active'){
      const saved=historyRaw===null?[]:parse(pair.history,historyRaw),other=incoming.has(pair.history)?parse(pair.history,incoming.get(pair.history)):[];
      if([...saved,...other].some(r=>r.id===source.id&&!equal(r,source))){conflicts++;countConflict();continue}
     }else if(activeRaw!==null){
      const active=parse(pair.active,activeRaw),rows=source.filter(r=>r.id!==active.id||equal(r,active));
      conflicts+=source.length-rows.length;
      if(conflicts){source=rows;value=JSON.stringify(rows);if(!rows.length){countConflict();continue}}
     }
    }catch{conflicts++;countConflict();continue}
   }
   if(before===null){
    if(key==='sarkaripe-theme-preset-v1'){const legacy=guarded('nursing-theme');if(legacy!==null&&value!==(legacy==='dark'?'midnight':legacy==='light'?'sky':null)){conflicts++;countConflict();continue}}
    if(key==='nursing-theme'){const preset=guarded('sarkaripe-theme-preset-v1');if(preset!==null&&(!themeScheme(preset)||themeScheme(preset)!==value)){conflicts++;countConflict();continue}}
    changes.push({key,before,after:value});summary.add++;if(conflicts)countConflict();continue
   }
   if(before===value){if(conflicts)countConflict();else summary.same++;continue}
   let current;try{current=parse(key,before)}catch{conflicts++;countConflict();continue}
   const result=merge(current,source,key);conflicts+=result.conflicts;if(conflicts)countConflict();
   if(equal(current,result.value)){if(!conflicts)summary.same++;continue}
   const after=JSON.stringify(result.value);parse(key,after);changes.push({key,before,after});summary.merge++
  }
  return {changes,summary,guards:[...guardMap].map(([key,before])=>({key,before}))}
 }
 function apply(plan,store){for(const e of plan.changes)parse(e.key,e.after);if([...plan.changes,...(plan.guards||[])].some(e=>store.getItem(e.key)!==e.before))throw Error('Study data changed after preview. Preview again before importing.');
  const expected=new Map((plan.guards||[]).map(e=>[e.key,e.before]));const written=[];try{for(const e of plan.changes){if(store.getItem(e.key)!==e.before)throw Error('Study data changed during import.');const pair=masterPair(e.key),related=pair?[pair.active,pair.history]:['nursing-theme','sarkaripe-theme-preset-v1'].includes(e.key)?['nursing-theme','sarkaripe-theme-preset-v1']:[];if(related.some(k=>expected.has(k)&&store.getItem(k)!==expected.get(k)))throw Error('Related study record changed during import.');store.setItem(e.key,e.after);written.push(e);expected.set(e.key,e.after);if(store.getItem(e.key)!==e.after)throw Error('Could not verify imported data.')}return written.length}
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
  const data=JSON.stringify(backup,null,2);if(new Blob([data]).size>StudyBackup.MAX_BYTES)throw Error('Backup is too large.');const url=URL.createObjectURL(new Blob([data],{type:'application/json'})),a=document.createElement('a');a.href=url;a.download='justmockai-study-backup-'+new Date().toISOString().slice(0,10)+'.json';document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);say('Backup prepared with '+backup.entries.length+' records. '+(backup.omitted?backup.omitted+' unsupported records could not be exported; keep this site accessible. ':'')+'Keep the private file safe. No data was uploaded.')}catch(e){say(e.message||'Unable to save backup.',true)}};
 fileInput.onchange=async()=>{const revision=++selection;pending=null;preview.hidden=true;applyButton.disabled=true;const file=fileInput.files?.[0];if(!file)return;
  try{if(file.size>StudyBackup.MAX_BYTES)throw Error('Backup is too large.');const data=StudyBackup.decode(await file.text());if(revision!==selection)return;const plan=StudyBackup.plan(data,localStorage);pending={data,plan};source.textContent='Backup from '+data.origin+' · '+new Date(data.createdAt).toLocaleString();$('backup-counts').textContent=describe(plan.summary)+(data.omitted?' · '+data.omitted+' source records omitted as unreadable or unsupported':'');$('backup-conflicts').hidden=!plan.summary.conflicts;preview.hidden=false;applyButton.disabled=plan.changes.length===0;say('Preview only. Nothing has been changed.');}catch(e){if(revision===selection)say(e.message||'Could not read backup.',true)}};
 applyButton.onclick=()=>{if(!pending)return;applyButton.disabled=true;try{const count=StudyBackup.apply(pending.plan,localStorage);say(count+' compatible records imported. '+(pending.plan.summary.conflicts?'Conflicting records stayed on this browser unchanged; keep the original backup for unresolved records. ':'')+(pending.data.omitted?pending.data.omitted+' unreadable or unsupported source records were not transferred. ':'')+'Open your study hub to see the imported progress.');pending=null;preview.hidden=true;fileInput.value='';}catch(e){say(e.message||'Import failed. Keep your backup.',true);fileInput.value='';pending=null;preview.hidden=true}};
}
