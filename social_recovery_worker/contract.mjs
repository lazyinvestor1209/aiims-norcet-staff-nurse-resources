// Reviewed recovery contract v2: exact selected ledger/auth/key functions and
// ordered write-ahead markers, NOT whole content generation or renderer files.
export const CONTRACT_VERSION=2;
export const CONTRACTS=Object.freeze({
  "social_carousel/publisher.py": {
    blocks:["slot_for","existing_slot","test_confirmed","fresh_state","State",
      "LEGACY_VERIFIED_CAROUSELS","unresolved_publication","authorized_carousel",
      "required_nursing_user_id","connected_meta","verify_nursing_account","Meta.verify"],
    constants:['BRANCH="sarkaripe-social-publisher-state"','CRONS={"30 0 * * *":6,"30 7 * * *":13,"30 12 * * *":18}'],
    markers:['occupied=existing_slot(state.data,slot)','state.data["slots"][slot]=entry',
      'state.save("Reserve "+slot+" before sending media")','entry.update(status="publishing",creation_id=container,media_ref=hosted.ref)',
      'state.save("Record " + slot + " publish intent")','media_id=meta.publish(user,container)'],
    digest:"f1dd0fb19d85393256c4a0993126a6ac77837acc60aef489414772e71f1aef4d"
  },
  "social_carousel/daily_reel_publisher.py": {
    blocks:["reel_bootstrap_confirmed","paired_parent","require_trigger","paused"],
    constants:['PRIOR_TEST="reel-test-2026-12-28"'],
    markers:['existing=state.data["slots"].get(trigger.slot)','state.data["slots"][trigger.slot]=entry',
      'state.save("Reserve fresh daily Reel "+trigger.slot)','entry.update(status="publishing",creation_id=container)',
      'state.save("Record daily Reel publish intent "+trigger.slot)','media_id=meta.publish(user,container)'],
    digest:"d6581645b44bf2352590d3b0484f1468264cbefbf5887e3d8c14c89466f1b1f2"
  },
  "social_exams/publish.py": {
    blocks:["slot_for","authorize","authorize_owner","fresh","known_manual_failure","validate_state","State",
      "required_exams_user_id","configured_exams_user_id","meta","verify_account","ExamsMeta.verify"],
    constants:['STATE_BRANCH="sarkaripe-exams-publisher-state"','ACCOUNT="sarkaripe.exams"'],
    markers:['if slot in state.data["slots"] or (not manual and slot.endswith("00") and slot[:-2]+"30" in state.data["slots"]):',
      'state.data["slots"][slot]=entry','state.save("Reserve Exams slot "+slot)','entry.update(status="publishing",creation_id=container)',
      'state.save("Record Exams publish intent "+slot)','mid=api.publish(user,container)'],
    digest:"93522b821dd8124879626844143e26a4b3bc671e2400ee0056dc61f87ded5e5d"
  },
  "social_carousel/nursing_brand.py": {
    blocks:["confirmed_username","bind_verified_username"],
    constants:['ACCOUNT_ID = "17841425951616122"','LEGACY_USERNAME = "sarkaripe.nursing"','NEW_USERNAME = "justmockai.nursing"','ALLOWED_USERNAMES = frozenset((LEGACY_USERNAME, NEW_USERNAME))'],
    markers:[],digest:"916959782fe2ed4352e150189484ad23fa663eeb812c3e1ea170bfa4ea1eeb9c"
  },
  "social_exams/branding.py": {
    blocks:["permitted_username"],
    constants:['EXACT_EXAMS_ID="17841476010893269"','LEGACY_ACCOUNT="sarkaripe.exams"','RENAMED_ACCOUNT="justmockai.exams"'],
    markers:[],digest:"7c41c821a0725fde8adb556d2a4262ed3ffedba575f0f5da660d35a79a13e660"
  },
  "social_exams/bank.py": {blocks:[],constants:['CRONS={"30 0 * * *":6,"30 4 * * *":10,"30 8 * * *":14,"30 12 * * *":18}'],markers:[],digest:"04d700289b4f25a2295d6b9d7be39cfb2b7cde295dc86e83b427e5645b3dbad3"}
});
export const contractPaths=account=>account==="nursing"?
  ["social_carousel/publisher.py","social_carousel/daily_reel_publisher.py","social_carousel/nursing_brand.py"]:
  ["social_exams/publish.py","social_exams/bank.py","social_exams/branding.py"];
export function contractText(path,source){
  const contract=CONTRACTS[path];
  if(!contract||typeof source!=="string")throw new Error("contract-source-missing");
  const lines=source.replace(/\r\n/g,"\n").split("\n");
  const blocks=contract.blocks.map(name=>{
    if(name.includes(".")){
      const [owner,method,...rest]=name.split(".");
      if(rest.length||!owner||!method)throw new Error("contract-method-mismatch");
      const classMatches=lines.map((line,i)=>(line.startsWith("class "+owner+":")||line.startsWith("class "+owner+"("))?i:-1).filter(i=>i>=0);
      if(classMatches.length!==1)throw new Error("contract-class-mismatch");
      const start=classMatches[0];let end=start+1;
      while(end<lines.length&&!/^(?:def |class |[A-Z][A-Z0-9_]*\s*=)/.test(lines[end]))end++;
      const matches=[];
      for(let i=start+1;i<end;i++)if(lines[i].startsWith("    def "+method+"("))matches.push(i);
      if(matches.length!==1)throw new Error("contract-method-mismatch");
      let j=matches[0]+1;
      while(j<end&&!/^    (?:def |@)/.test(lines[j]))j++;
      return lines.slice(matches[0],j).join("\n").trimEnd();
    }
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
