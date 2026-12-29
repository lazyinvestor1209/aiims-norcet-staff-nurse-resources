// Reviewed recovery contract v1: exact selected ledger/auth/key functions and
// ordered write-ahead markers, NOT whole content generation or renderer files.
export const CONTRACT_VERSION=1;
export const CONTRACTS=Object.freeze({
  "social_carousel/publisher.py": {
    blocks:["slot_for","existing_slot","test_confirmed","fresh_state","State",
      "LEGACY_VERIFIED_CAROUSELS","unresolved_publication","authorized_carousel"],
    constants:['BRANCH="sarkaripe-social-publisher-state"','CRONS={"30 0 * * *":6,"30 7 * * *":13,"30 12 * * *":18}'],
    markers:['occupied=existing_slot(state.data,slot)','state.data["slots"][slot]=entry',
      'state.save("Reserve "+slot+" before sending media")','entry.update(status="publishing",creation_id=container,media_ref=hosted.ref)',
      'state.save("Record " + slot + " publish intent")','media_id=meta.publish(user,container)'],
    digest:"94330aca7a17f84de09df091eeafd91259b04b1e07511ae2ba860af22b883580"
  },
  "social_carousel/daily_reel_publisher.py": {
    blocks:["reel_bootstrap_confirmed","paired_parent","require_trigger","paused"],
    constants:['PRIOR_TEST="reel-test-2026-12-28"'],
    markers:['existing=state.data["slots"].get(trigger.slot)','state.data["slots"][trigger.slot]=entry',
      'state.save("Reserve fresh daily Reel "+trigger.slot)','entry.update(status="publishing",creation_id=container)',
      'state.save("Record daily Reel publish intent "+trigger.slot)','media_id=meta.publish(user,container)'],
    digest:"74503c9196076e87969b73326da3b8d2a2257edb9a2947dab5b04621cfa78b66"
  },
  "social_exams/publish.py": {
    blocks:["slot_for","authorize","authorize_owner","fresh","known_manual_failure","validate_state","State"],
    constants:['STATE_BRANCH="sarkaripe-exams-publisher-state"','ACCOUNT="sarkaripe.exams"'],
    markers:['if slot in state.data["slots"] or (not manual and slot.endswith("00") and slot[:-2]+"30" in state.data["slots"]):',
      'state.data["slots"][slot]=entry','state.save("Reserve Exams slot "+slot)','entry.update(status="publishing",creation_id=container)',
      'state.save("Record Exams publish intent "+slot)','mid=api.publish(user,container)'],
    digest:"5fa0988d24b3a6298b05ee0dd7f007c4084b57cffd1a335450bf861f02cf0b30"
  },
  "social_exams/bank.py": {blocks:[],constants:['CRONS={"30 0 * * *":6,"30 4 * * *":10,"30 8 * * *":14,"30 12 * * *":18}'],markers:[],digest:"a489906f18a3728c9da4056f13df42a6ab9f455414ad866966d61b44c7a4ce04"}
});
export const contractPaths=account=>account==="nursing"?
  ["social_carousel/publisher.py","social_carousel/daily_reel_publisher.py"]:
  ["social_exams/publish.py","social_exams/bank.py"];
export function contractText(path,source){
  const contract=CONTRACTS[path];
  if(!contract||typeof source!=="string")throw new Error("contract-source-missing");
  const lines=source.replace(/\r\n/g,"\n").split("\n");
  const blocks=contract.blocks.map(name=>{
    const matches=[];
    for(let i=0;i<lines.length;i++)if(lines[i].startsWith("def "+name+"(")||lines[i].startsWith("class "+name+":")||lines[i].startsWith(name+"="))matches.push(i);
    if(matches.length!==1)throw new Error("contract-function-mismatch");
    const i=matches[0];
    let j=i+1;
    while(j<lines.length&&!/^(?:def |class |[A-Z][A-Z0-9_]*\s*=)/.test(lines[j]))j++;
    return lines.slice(i,j).join("\n").trimEnd();
  });
  for(const expected of contract.constants)if(lines.filter(line=>line===expected).length!==1)throw new Error("contract-constant-mismatch");
  let cursor=-1;
  for(const marker of contract.markers){
    const matches=lines.map((line,i)=>line.trim()===marker?i:-1).filter(i=>i>=0);
    if(matches.length!==1||matches[0]<=cursor)throw new Error("contract-marker-mismatch");
    cursor=matches[0];
  }
  return JSON.stringify({version:CONTRACT_VERSION,path,blocks,constants:contract.constants,markers:contract.markers});
}
export async function contractDigest(path,source){
  const data=new TextEncoder().encode(contractText(path,source));
  const hash=await crypto.subtle.digest("SHA-256",data);
  return Array.from(new Uint8Array(hash),b=>b.toString(16).padStart(2,"0")).join("");
}
