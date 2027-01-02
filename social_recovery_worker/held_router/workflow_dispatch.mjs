// Held portable single-dispatch adapter, never called by deployed Worker.
export const LIVE_DISPATCH = false;
const REPO = "lazyinvestor1209/aiims-norcet-staff-nurse-resources";
const WORKFLOW = "recurring-reel.yml"; // future reviewed workflow, absent today
const sha = (s,n=64) => typeof s==="string" && new RegExp("^[a-f0-9]{"+n+"}$").test(s);
function need(v,code){if(!v)throw Error(code);}
export function validate(intent,release,now){
  need(Object.keys(intent).sort().join(",")===["account","day","hour","repo_id","owner_id","route_id","issue_number","issue_id","head","contract_sha256","schedule_sha256","route_map_sha256","request_id","idempotency_key"].sort().join(","),"INTENT_SHAPE");
  need(!LIVE_DISPATCH && release.mode==="offline-fixture" && intent.account==="nursing" && release.account===intent.account,"HELD_RELEASE");
  need(intent.repo_id===1471139370 && intent.owner_id===360935507 && intent.route_id==="nursing-reel" && intent.issue_number===820 && intent.issue_id===release.issue_id && Number.isSafeInteger(intent.issue_id) && intent.issue_id>0,"IDENTITY");
  need([6,16,19].includes(intent.hour) && /^\d{4}-\d{2}-\d{2}$/.test(intent.day) && sha(intent.request_id,32),"NOMINAL");
  const time = Date.parse(intent.day+"T"+String(intent.hour).padStart(2,"0")+":00:00+05:30");
  need(Number.isFinite(time)&&new Date(time+19800000).toISOString().slice(0,10)===intent.day && Number.isFinite(Date.parse(release.release_at)) && time>=Date.parse(release.release_at) && now>=time+600000,"NOT_DUE");
  for(const key of ["head","contract_sha256","route_map_sha256","schedule_sha256"])need(intent[key]===release[key] && sha(intent[key],key==="head"?40:64),"PIN_DRIFT");
  const recovery = "1471139370:nursing-reel:reel-"+intent.day+"-"+String(intent.hour).padStart(2,"0");
  need(intent.idempotency_key===["nursing",recovery,intent.contract_sha256,intent.route_map_sha256].join("|"),"IDEMPOTENCY");
  return "dispatch:"+recovery;
}
export async function dispatch(intent,release,now,storage,http){
  const key=validate(intent,release,now);
  // Read current protected default ref before reserving a dispatch. Receiver
  // independently compares actual checked-out SHA and exact release pins.
  const ref=await http("GET","/repos/"+REPO+"/git/ref/heads/main",null);
  need(ref.status===200 && ref.body?.ref==="refs/heads/main" && ref.body?.object?.sha===intent.head,"HEAD_DRIFT");
  // storage.transaction must serialize on one durable object; commit claim
  // BEFORE external POST. Never send from inside a retried transaction.
  const granted=await storage.transaction(async tx=>{
    if(await tx.get(key))return false;
    await tx.put(key,{state:"reserved",intent});return true;
  });
  if(!granted)return {status:"already-reserved-or-dispatched"};
  let response;
  try{
    response=await http("POST","/repos/"+REPO+"/actions/workflows/"+WORKFLOW+"/dispatches",{
      ref:"main",inputs:{intent:JSON.stringify(intent)}
    });
  }catch{return {status:"unknown-dispatch-hold"};}
  // 204 accepted is not actual runner success. All unexpected responses
  // remain held: no second ambiguous POST. Receiver checks exact head.
  if(response.status!==204)return {status:"dispatch-rejected-hold"};
  await storage.transaction(async tx=>{const old=await tx.get(key);need(old?.state==="reserved" && old.intent.request_id===intent.request_id,"DISPATCH_RESERVATION_DRIFT");await tx.put(key,{...old,state:"accepted"});});
  return {status:"dispatch-accepted-not-run-proof"};
}
