"""Single dated preview continuation, same nominal workflow. No Meta."""
import base64,datetime as dt,hashlib,hmac,json,os,re,sys
from pathlib import Path
from zoneinfo import ZoneInfo
from social_pipeline import recurring_source_release as s
from social_pipeline.remote_slot_journal import Journal,STAGES,need,sha,digest,encode
from social_pipeline.git_slot_transport import GitRefTransport
ROOT=s.ROOT;PT=ZoneInfo("America/Los_Angeles");UTC=s.UTC
MODEL="gemini-3.8-flash-lite-tts";VOICE="Kore"
CONFIG=ROOT/"social_pipeline/recurring_voice_admission.json"
VOICE_FILES={"social_pipeline/recurring_voice_continuation.py","social_pipeline/recurring_voice_media.py","social_pipeline/recurring_voice_spend.py","social_voice/narration.py","social_voice/expressive_kore.py","social_motion/scene_cue_mix.py","social_pipeline/actual_asr.py",".github/workflows/recurring-reel.yml"}
def now():return dt.datetime.now(UTC)
def admission(config,source_admission,slot,clock):
    need(type(config) is dict and config.get("schema")==1 and type(config.get("admission")) is dict,"VOICE_PREVIEW_DISABLED")
    a=config["admission"]
    need(set(a)=={"account","day","hour","provider_day","source_id","transcript_sha256","project_sha256","key_hint_sha256","model_lock_sha256","owner_approval_sha256","checked_at","expires_at","free_tier","remaining","owner_one_attempt_unknown_quota","style","expressive_request_sha256"} and a["account"]==slot.account=="nursing"
      and a["day"]==slot.day and a["hour"]==slot.hour and a["free_tier"] is True and isinstance(a["source_id"],str)
      and all(sha(a[k]) for k in ("transcript_sha256","project_sha256","key_hint_sha256","model_lock_sha256","owner_approval_sha256"))
      and VOICE_FILES.issubset(source_admission["files"]),"VOICE_ADMISSION_SCOPE")
    checked=dt.datetime.fromisoformat(a["checked_at"]);expires=dt.datetime.fromisoformat(a["expires_at"])
    need(checked.tzinfo is not None and expires.tzinfo is not None and checked<=clock<expires<=checked+dt.timedelta(hours=6)
      and a["provider_day"]==clock.astimezone(PT).date().isoformat(),"VOICE_PROJECT_DAY")
    reset=dt.datetime.combine(clock.astimezone(PT).date()+dt.timedelta(days=1),dt.time(),PT).astimezone(UTC)
    need(reset-clock>dt.timedelta(minutes=3) and ((type(a["remaining"]) is int and 1<=a["remaining"]<=10) or (a["remaining"]=="unknown" and a["owner_one_attempt_unknown_quota"] is True)),"VOICE_QUOTA_OR_RESET")
    need((a["style"]=="proven" and a["expressive_request_sha256"] is None) or (a["style"]=="expressive" and sha(a["expressive_request_sha256"])),"VOICE_STYLE_ADMISSION")
    return a
def load():
    i,sa,slot=s.load_gate();a=admission(s.strict_json(CONFIG.read_bytes()),sa,slot,now());return i,sa,slot,a
def bind_key(raw,a,slot,run):
    key=raw.strip() if isinstance(raw,str) else ""
    need(len(key)>=4 and not any(ord(c)<32 or ord(c)==127 for c in key),"ACCOUNT_KEY_UNAVAILABLE")
    h=lambda x:hashlib.sha256(x.encode()).hexdigest()
    need(hmac.compare_digest(h(key[-4:]),a["key_hint_sha256"]),"CONFIRMED_FREE_PROJECT_HINT_MISMATCH")
    commitment=h("|".join((run,slot.account,slot.day,str(slot.hour),slot.contract,a["owner_approval_sha256"],h(key))))
    return key,commitment
def source_scope(b,a,slot,run):
    need(b.get("slot")==slot.value and b.get("run_id")==run and b.get("source_id")==a["source_id"] and b.get("transcript_sha256")==a["transcript_sha256"] and b.get("actual_voice") is False and b.get("publication_authorized") is False,"VOICE_SOURCE_ADMISSION_DRIFT")
def project_ref(a):return "heads/social-preview-voice-budget-v1/"+a["project_sha256"]+"/"+a["provider_day"]
def artifact_meta(transport,artifact_id,digest_value,run,head,name):
    need(s.numeric(artifact_id) and s.numeric(run) and sha(digest_value),"ARTIFACT_ID")
    code,m=transport("GET",f"/repos/{s.REPO}/actions/artifacts/{artifact_id}")
    need(code==200 and str(m.get("id"))==artifact_id and m.get("expired") is False and m.get("name")==name+"-"+run and m.get("digest")=="sha256:"+digest_value
      and str(m.get("workflow_run",{}).get("id"))==run and m["workflow_run"].get("head_sha")==head and m["workflow_run"].get("repository_id")==s.REPO_ID,"CONTINUATION_ARTIFACT_METADATA")
def descriptor(run,aid,name,data):
    need(s.numeric(run) and s.numeric(aid),"ARTIFACT_ID")
    return {"uri":f"artifact:{run}:{aid}:{name}","size":len(data),"sha256":hashlib.sha256(data).hexdigest()}
def reserve(j,git,slot,a,b,source_descriptor,run,commitment):
    source_scope(b,a,slot,run);need(sha(commitment),"KEY_COMMITMENT")
    loaded=j.load(slot);need(loaded is not None,"SOURCE_PREFIX_REQUIRED")
    tip,row=loaded;need(row["status"]=="ready" and STAGES[row["next"]]=="voice_reserve" and all(e["result"]==source_descriptor for e in row["history"]),"EXACT_SOURCE_PREFIX_REQUIRED")
    who=hashlib.sha256((run+":"+b["request_id"]).encode()).hexdigest()[:32]
    tip,claim=j.claim(slot,who,"voice_reserve",tip)
    # One held dated preview per project/Pacific day. Existing manual/legacy
    # attempts are not represented by this new ref: numeric/unknown remaining
    # comes from exact current owner free-tier evidence, not guessed totals.
    project={"mode":"single-dated-free-preview","project_sha256":a["project_sha256"],"provider_day":a["provider_day"],"account":slot.account,
       "slot":slot.value,"source_id":b["source_id"],"transcript_sha256":b["transcript_sha256"],"run_id":run,"calls":1,"status":"reserved-do-not-replay","quota_remaining_evidence":a["remaining"]}
    ref=project_ref(a);need(git.read(ref) is None,"PROJECT_DAY_PREVIEW_ALREADY_RESERVED")
    commit=git.create(ref,project);need(git.read(ref)==(commit,project),"PROJECT_RESERVATION_UNCONFIRMED")
    return {"project_ref":ref,"project_commit":commit,"project":project,"slot_tip":tip,"slot_claim":claim,"source_descriptor":source_descriptor,"key_commitment":commitment}
def promote(j,git,slot,res,desc):
    need(git.read(res["project_ref"])==(res["project_commit"],res["project"]),"PROJECT_RESERVATION_DRIFT")
    tip,row=j.finish(slot,res["slot_tip"],res["slot_claim"],desc)
    tip,c=j.claim(slot,res["slot_claim"]["run"],"voice_generate",tip)
    return {"tip":tip,"claim":c}
def verify_effect(j,git,slot,a,res,permit,reservation_desc,run):
    need(res["project_ref"]==project_ref(a) and git.read(res["project_ref"])==(res["project_commit"],res["project"]),"PROJECT_RESERVATION_DRIFT")
    p=res["project"];need(p.get("slot")==slot.value and p.get("run_id")==run and p.get("source_id")==a["source_id"] and p.get("transcript_sha256")==a["transcript_sha256"] and p.get("provider_day")==a["provider_day"] and p.get("calls")==1 and p.get("status")=="reserved-do-not-replay","PROJECT_RESERVATION_SCOPE")
    tip,row=j.load(slot);need(tip==permit["tip"] and row["status"]=="effect_reserved" and row["claim"]==permit["claim"] and row["claim"]["stage"]=="voice_generate" and row["history"][-1]["result"]==reservation_desc,"EXACT_VOICE_EFFECT_CLAIM")
def read_exact(p,expected):
    need(p.is_file() and not p.is_symlink() and p.stat().st_size<=200_000 and sha(expected) and s.hash_file(p)==expected,"RECEIPT_BYTES_DRIFT")
    return s.strict_json(p.read_bytes())
def env_data(name):
    raw=base64.b64decode(os.environ[name],validate=True);need(len(raw)<=200_000,"OUTPUT_SIZE")
    return raw,s.strict_json(raw)
def emit_obj(name,obj):s.output(name,base64.b64encode(encode(obj)).decode())
def source_input(slot,a,i,run,transport):
    raw,b=env_data("SOURCE_BUNDLE_B64")
    need(hashlib.sha256(raw).hexdigest()==os.environ["SOURCE_BUNDLE_SHA"],"SOURCE_OUTPUT_DRIFT")
    source_scope(b,a,slot,run);s.verified_metadata(transport,os.environ["SOURCE_ARTIFACT_ID"],os.environ["SOURCE_ARTIFACT_DIGEST"],run,slot.head)
    return b,descriptor(run,os.environ["SOURCE_ARTIFACT_ID"],"bundle.json",raw)
def main():
    mode=sys.argv[1]
    if mode=="enabled":
        # Admission null is normal source-only behavior, no failure or keys.
        cfg=s.strict_json(CONFIG.read_bytes())
        if cfg.get("admission") is None:s.output("enabled","false");return
        load();s.output("enabled","true");return
    i,sa,slot,a=load();run=os.environ["GITHUB_RUN_ID"]
    if mode=="model-preflight":
        from social_pipeline.actual_asr import prepare_model,preflight_model
        model=Path(sys.argv[2]);receipt=prepare_model(model);need(receipt["model_lock_sha256"]==a["model_lock_sha256"],"ASR_MODEL_LOCK_DRIFT")
        preflight_model(model,a["model_lock_sha256"]);s.output("model_lock_sha256",a["model_lock_sha256"]);return
    if mode=="bind":
        need(os.environ.get("MODEL_PREFLIGHT_SHA")==a["model_lock_sha256"],"MODEL_PREFLIGHT_REQUIRED")
        _,commitment=bind_key(os.environ.pop("ACCOUNT_GEMINI_KEY",""),a,slot,run);s.output("commitment",commitment);return
    transport=s.api_transport(os.environ["JOURNAL_TOKEN"]);git=GitRefTransport(transport);j=Journal(git)
    b,source_desc=source_input(slot,a,i,run,transport);s.check_ledger(transport,b,slot)
    if mode=="reserve":
        res=reserve(j,git,slot,a,b,source_desc,run,os.environ["KEY_COMMITMENT"])
        p=Path(sys.argv[2]);p.mkdir(exist_ok=False);(p/"reservation.json").write_bytes(encode(res));s.output("reservation_sha",s.hash_file(p/"reservation.json"));return
    if mode=="promote":
        p=Path(sys.argv[2])/"reservation.json";res=read_exact(p,os.environ["RESERVATION_SHA"]);artifact_meta(transport,os.environ["RESERVATION_ID"],os.environ["RESERVATION_DIGEST"],run,slot.head,"nominal-voice-reservation")
        permit=promote(j,git,slot,res,descriptor(run,os.environ["RESERVATION_ID"],"reservation.json",p.read_bytes()));emit_obj("permit_b64",permit);return
    if mode=="adopt-voice":
        raw,v=env_data("VOICE_BUNDLE_B64");need(hashlib.sha256(raw).hexdigest()==os.environ["VOICE_BUNDLE_SHA"],"VOICE_OUTPUT_DRIFT")
        artifact_meta(transport,os.environ["VOICE_ARTIFACT_ID"],os.environ["VOICE_ARTIFACT_DIGEST"],run,slot.head,"nominal-actual-voice")
        _,permit=env_data("PERMIT_B64")
        need(v["slot"]==slot.value and v["run_id"]==run and v["source_descriptor"]==source_desc and v["permit"]==permit and v["actual_one_call"] is True and v["publication_authorized"] is False,"VOICE_ARTIFACT_SCOPE")
        tip,row=j.load(slot);need(tip==permit["tip"] and row["claim"]==permit["claim"] and row["history"][-1]["result"]==v["reservation_descriptor"],"VOICE_RESERVATION_ARTIFACT_DRIFT")
        from social_pipeline.recurring_voice_spend import verify_consumed_receipt
        verify_consumed_receipt(git,slot,a,run,permit,v["reservation_descriptor"],v["consumption"])
        j.finish(slot,permit["tip"],permit["claim"],descriptor(run,os.environ["VOICE_ARTIFACT_ID"],"voice-bundle.json",raw));return
    if mode=="adopt-media":
        raw,v=env_data("MEDIA_BUNDLE_B64");need(hashlib.sha256(raw).hexdigest()==os.environ["MEDIA_BUNDLE_SHA"],"MEDIA_OUTPUT_DRIFT")
        artifact_meta(transport,os.environ["MEDIA_ARTIFACT_ID"],os.environ["MEDIA_ARTIFACT_DIGEST"],run,slot.head,"nominal-actual-review")
        tip,row=j.load(slot);need(row["status"]=="ready" and STAGES[row["next"]]=="actual_asr" and v["slot"]==slot.value and v["run_id"]==run and v["source_descriptor"]==source_desc
          and v["voice_descriptor"]==row["history"][-1]["result"] and v["speech_presence_verified"] is True and v["critical_fact_mismatch"] is False and v["decoded_full"] is True and v["publication_authorized"] is False,"ACTUAL_MEDIA_ARTIFACT_SCOPE")
        desc=descriptor(run,os.environ["MEDIA_ARTIFACT_ID"],"media-bundle.json",raw)
        while row["next"]<STAGES.index("publish_reserve"):
            tip,c=j.claim(slot,row["history"][-1]["claim"]["run"],STAGES[row["next"]],tip);tip,row=j.finish(slot,tip,c,desc)
        print("Actual narrated review persisted; stops before any Meta reservation.");return
    raise ValueError("EXPLICIT_CONTINUATION_MODE_REQUIRED")
if __name__=="__main__":
    try:main()
    except Exception as e:
        message=str(e);print(message if re.fullmatch("[A-Z0-9_]{1,100}",message) else "VOICE_CONTINUATION_HELD",file=sys.stderr);sys.exit(1)
