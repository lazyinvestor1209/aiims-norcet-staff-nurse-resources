// Reviewed recovery contract v3: exact selected ledger/auth/key functions and
// ordered write-ahead markers, NOT whole content generation or renderer files.
export const CONTRACT_VERSION=3;
export const CONTRACTS=Object.freeze({
  "social_carousel/publisher.py": {
    blocks:["slot_for","existing_slot","test_confirmed","fresh_state","State",
      "LEGACY_VERIFIED_CAROUSELS","unresolved_publication","authorized_carousel",
      "required_nursing_user_id","connected_meta","verify_nursing_account","Meta.verify"],
    constants:['BRANCH="sarkaripe-social-publisher-state"','CRONS={"30 1 * * *":7,"30 7 * * *":13}','LEGACY_CRONS={"30 0 * * *":6,"30 7 * * *":13,"30 12 * * *":18}','THREE_REEL_CRONS={"30 4 * * *":10}'],
    markers:['occupied=existing_slot(state.data,slot)','state.data["slots"][slot]=entry',
      'state.save("Reserve "+slot+" before sending media")','entry.update(status="publishing",creation_id=container,media_ref=hosted.ref)',
      'state.save("Record " + slot + " publish intent")','media_id=meta.publish(user,container)'],
    digest:"6b9997a0b981228476f2541a3776005230a0a12fa864ceee096d73088e943a9d"
  },
  "social_carousel/daily_reel_publisher.py": {
    blocks:["reel_bootstrap_confirmed","paired_parent","require_trigger","paused"],
    constants:['PRIOR_TEST="reel-test-2026-12-28"'],
    markers:['existing_key=existing_slot(state.data,trigger.slot)','existing=state.data["slots"].get(existing_key) if existing_key is not None else None','narrated=voice_required()','voice_client=narration_client(meta,state,trigger,authorize=authorize_voice)','questions,caption,hashes,metadata=prepare_reel(root,folder,state.data,bank,trigger.day,trigger.hour,voice_client=voice_client)','state.data["slots"][trigger.slot]=entry',
      'state.save("Reserve fresh daily Reel "+trigger.slot)','entry.update(status="publishing",creation_id=container)',
      'state.save("Record daily Reel publish intent "+trigger.slot)','media_id=meta.publish(user,container)'],
    digest:"f36e687197de7a50c7233d322b0a677b4d8935437882b43289c0b5c717e359fc"
  },
  "social_exams/publish.py": {
    blocks:["slot_for","main_context","authorize","authorize_owner","authorize_manual","fresh","known_manual_failure","validate_state","State",
      "required_exams_user_id","configured_exams_user_id","meta","verify_account","ExamsMeta.verify","build_reel","build","_build","build_manual","_build_manual","live"],
    constants:['REPOSITORY="lazyinvestor1209/test-ai-platform"','REPOSITORY_ID="1471139370"','STATE_BRANCH="sarkaripe-exams-publisher-state"','ACCOUNT="sarkaripe.exams"'],
    markers:['if slot in state.data["slots"] or (not manual and slot.endswith("00") and slot[:-2]+"30" in state.data["slots"]):',
      'narrated=planned_kind!="carousel" and voice_enabled(state.data,api,now=dt.datetime.now(TZ))','reserve_voice_attempt(state.data,slot,os.environ.get("GITHUB_RUN_ID",""),dt.datetime.now(dt.timezone.utc),calls)','state.save("Reserve Exams voice quota "+slot)','hashes,narration=render_voice(phases,folder,reserve_calls,os.environ["EXAMS_GEMINI_API_KEY"])','state.data["slots"][slot]=entry','state.save("Reserve Exams slot "+slot)','entry.update(status="publishing",creation_id=container)',
      'state.save("Record Exams publish intent "+slot)','mid=api.publish(user,container)'],
    digest:"c358201352ca4b6bddc42a77565e7d938c3a1eaec1a5ecc2d79526c41f7c7764"
  },
  "social_carousel/nursing_voice.py": {
    blocks:["voice_required","require_voice_evidence","reserve_voice_calls","narration_client"],constants:['CAP=7','VOICE_RELEASE_DATE=dt.date.max'],markers:[],digest:"1569c761dba7fcdf90439d2da47bf0908d18edefeaf044b5577e762cd56173da"
  },
  "social_exams/voice_reels.py": {
    blocks:["validate_voice_attempts","reserve_voice_attempt","voice_required","require_voice_epoch","voice_enabled"],constants:['DAILY_CALLS=7','VOICE_RELEASE_DATE=dt.date.max'],markers:[],digest:"c7f0a5c071d56d9a479e5ab7fc0e28f60545b8fdf9eb40307713b3d12a2d6227"
  },
  "social_carousel/nursing_brand.py": {
    blocks:["confirmed_username","bind_verified_username"],
    constants:['ACCOUNT_ID = "17841425951616122"','LEGACY_USERNAME = "sarkaripe.nursing"','NEW_USERNAME = "justmockai.nursing"','ALLOWED_USERNAMES = frozenset((LEGACY_USERNAME, NEW_USERNAME))'],
    markers:[],digest:"01e8ad04f8d6e25681ba5990985b88874b363db38fc6a9ff6539bae9261f0799"
  },
  "social_exams/branding.py": {
    blocks:["permitted_username"],
    constants:['EXACT_EXAMS_ID="17841476010893269"','LEGACY_ACCOUNT="sarkaripe.exams"','RENAMED_ACCOUNT="justmockai.exams"'],
    markers:[],digest:"05a0504b7dac16aafe88156d3354ccd5fce444dcc1631feec42d57712d422f0e"
  },
  "social_carousel/schedule_profile.py": {blocks:["carousel_hours","reel_hours","reel_kind","requires_pair","delivery_minutes","nominal_aliases"],constants:['SCHEDULE_CUTOVER=dt.date(2026,12,31)','LEGACY_CAROUSEL_HOURS=(6,13,18)','CAROUSEL_HOURS=(7,13)','LEGACY_REEL_HOURS=(7,20,22)','REEL_HOURS=(6,18,20,22)','THREE_REELS_CUTOVER=dt.date(2027,1,1)','THREE_REEL_CAROUSEL_HOURS=(10,)','THREE_REEL_HOURS=(6,16,20)'],markers:[],digest:"817d0a411dcfac8d58ea85d47e9f76cec965005e2d660039531e26c36c534b01"},
  "social_program.py": {blocks:["active","needs_3d","require_program_reel"],constants:['CUTOVER = None','REEL_HOURS=(6,16,19)','CAROUSEL_HOURS=(10,)','EXAMS_SLOTS={6:"mcq_reel",10:"carousel",16:"concept_reel",19:"mcq_reel"}','NURSING_REELS={6:"clinical_mcq_reel",16:"concept_reel",19:"mcq_reel"}','REEL_CRONS={"30 0 * * *":6,"30 10 * * *":16,"30 13 * * *":19}'],markers:[],digest:"9e20cda37284187090cf8dbcb60fda1172a0743dc17832da84bc90fa72c442bf"},
  "social_exams/bank.py": {blocks:["slots_for"],constants:['SCHEDULE_CUTOVER=Date(2026,12,31)','SLOTS={6:"carousel",10:"concept_reel",14:"carousel",18:"mcq_reel"}','NEW_SLOTS={6:"mcq_reel",10:"carousel",14:"carousel",18:"mcq_reel",20:"mcq_reel",22:"concept_reel"}','THREE_REELS_CUTOVER=Date(2027,1,1)','THREE_REEL_SLOTS={6:"mcq_reel",10:"carousel",16:"mcq_reel",20:"concept_reel"}','CRONS={"30 0 * * *":6,"30 4 * * *":10,"30 8 * * *":14,"30 10 * * *":16,"30 12 * * *":18,"30 14 * * *":20,"30 16 * * *":22,"30 13 * * *":19}'],markers:[],digest:"6d5aab7d3287abe7ee9b10683367dcd8f952b1320d858065db591ef5f394f641"}
});
export const contractPaths=account=>account==="nursing"?
  ["social_carousel/publisher.py","social_carousel/daily_reel_publisher.py","social_carousel/nursing_brand.py","social_carousel/schedule_profile.py","social_carousel/nursing_voice.py","social_program.py"]:
  ["social_exams/publish.py","social_exams/bank.py","social_exams/branding.py","social_exams/voice_reels.py","social_program.py"];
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
