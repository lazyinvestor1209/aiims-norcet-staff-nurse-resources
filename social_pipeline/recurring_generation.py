"""Prospective recurring Reel contract, offline preparation only.

No actual issue command, network dispatch, voice provider, publish, or live
release. Reuse tested source/renderer/stage machinery. Production requires
an authenticated remote coordinator and actual account/provider admissions.
"""
from __future__ import annotations
import datetime as dt,importlib,json,re
from pathlib import Path
from dataclasses import dataclass,asdict
from zoneinfo import ZoneInfo
from social_pipeline.stage_machine import Store,Source,ScriptAdmission,EffectReconciliation,Held as StageHeld,choose_source,digest,slot,sha
from social_pipeline import generation_preview as g
from social_pipeline.catalog_scene_director import build_catalog_direction,verify_catalog_direction
UTC=dt.timezone.utc;IST=ZoneInfo("Asia/Kolkata");PT=ZoneInfo("America/Los_Angeles")
REPO_ID=1471139370;OWNER_ID=360935507
HOURS=(6,16,19)
# Separate from old registry and historical 20:00 keys. Real release absent.
LIVE_RECURRING=False
ROUTES={"nursing":("nursing-reel",820),"exams":("exams",886)}
CATALOG={"nursing":("social_previews.nursing_crpf_20270102.candidate","social_previews.nursing_glove_hygiene_evergreen.candidate"),
         "exams":("social_previews.exams_ibps_20270102.candidate","social_previews.exams_rain_shadow_20270102.candidate")}
class Held(RuntimeError):pass
def req(ok,reason):
    if not ok:raise Held(reason)
@dataclass(frozen=True)
class Release:
    account:str
    release_at:dt.datetime
    head:str
    contract_sha256:str
    schedule_sha256:str
    route_map_sha256:str
    issue_id:int
    mode:str="offline-fixture"
@dataclass(frozen=True)
class Intent:
    account:str
    day:dt.date
    hour:int
    repo_id:int
    owner_id:int
    route_id:str
    issue_number:int
    issue_id:int
    head:str
    contract_sha256:str
    schedule_sha256:str
    route_map_sha256:str
    request_id:str
    idempotency_key:str
def identity(account,day,hour):
    req(account in ROUTES and type(day) is dt.date and type(hour) is int and hour in HOURS,"NOMINAL_ROUTE_SCOPE")
    nominal=(f"reel-{day.isoformat()}-{hour:02d}" if account=="nursing" else f"{day.isoformat()}-{hour:02d}00")
    return f"{REPO_ID}:{ROUTES[account][0]}:{nominal}"
def stable_id(account,day,hour,contract,route_map):
    return "|".join((account,identity(account,day,hour),contract,route_map))
def checked_intent(intent,release,now):
    req(type(intent) is Intent and type(release) is Release and release.mode=="offline-fixture"
        and LIVE_RECURRING is False and intent.account==release.account=="nursing"
        and type(intent.day) is dt.date and intent.hour in HOURS and intent.repo_id==REPO_ID and intent.owner_id==OWNER_ID,
        "RECURRING_NOT_ADMITTED")
    req(now.tzinfo is not None and release.release_at.tzinfo is not None
        and release.release_at.utcoffset()==dt.timedelta(0) and now.utcoffset()==dt.timedelta(0)
        and re.fullmatch("[a-f0-9]{40}",release.head or "") and intent.head==release.head
        and all(sha(x) for x in (release.contract_sha256,release.schedule_sha256,release.route_map_sha256))
        and intent.contract_sha256==release.contract_sha256 and intent.schedule_sha256==release.schedule_sha256
        and intent.route_map_sha256==release.route_map_sha256 and re.fullmatch("[a-f0-9]{32}",intent.request_id or "")
        and type(release.issue_id) is int and release.issue_id>0 and intent.issue_id==release.issue_id
        and (intent.route_id,intent.issue_number)==ROUTES[intent.account],"RECURRING_INTENT_CONTRACT")
    nominal=dt.datetime.combine(intent.day,dt.time(intent.hour),IST).astimezone(UTC)
    req(nominal>=release.release_at and now>=nominal+dt.timedelta(minutes=10),"NOMINAL_PRE_CUTOVER_OR_NOT_DUE")
    stable=stable_id(intent.account,intent.day,intent.hour,release.contract_sha256,release.route_map_sha256)
    req(intent.idempotency_key==stable,"RECURRING_IDEMPOTENCY_MISMATCH")
    return slot(intent.account,intent.day,intent.hour),identity(intent.account,intent.day,intent.hour)
@dataclass(frozen=True)
class ProjectWindow:
    account:str
    project_sha256:str
    free_tier_confirmed:bool
    provider_day:dt.date
    attempt_refs:tuple
    verified_complete:bool
    rpd_cap:int
    owner_one_per_nominal:bool
def check_project(window,account,now):
    # Existing one-off/manual/nominal reservations must all be enumerated by
    # authenticated production adapter, not inferred from this fixture.
    req(now.tzinfo is not None and type(window) is ProjectWindow and window.account==account
      and sha(window.project_sha256) and window.free_tier_confirmed is True
      and window.provider_day==now.astimezone(PT).date() and window.verified_complete is True
      and window.owner_one_per_nominal is True and type(window.rpd_cap) is int and 1<=window.rpd_cap<=10
      and type(window.attempt_refs) is tuple and all(isinstance(x,str) and x for x in window.attempt_refs)
      and len(window.attempt_refs)==len(set(window.attempt_refs))<window.rpd_cap,"PROJECT_QUOTA_OR_RECEIPTS_HELD")
    reset=dt.datetime.combine(window.provider_day+dt.timedelta(days=1),dt.time(),PT).astimezone(UTC)
    req(reset-now>dt.timedelta(minutes=3),"PROVIDER_RESET_BOUNDARY")
    return True
@dataclass(frozen=True)
class Candidate:
    source:Source
    manifest:dict
    frame:object
    receipt:dict
def catalog_entries(account):
    req(account in CATALOG,"ACCOUNT_SCOPE")
    return CATALOG[account]
def catalog_entry(account,module_name,now,verified_result,source_status):
    """Adapt an actual source adapter's verified result and native renderer.

    Caller executes the appropriate current_eligible request; module/path are
    reviewed catalog, never arbitrary import or untrusted page code. This
    helper makes no network request itself and no live/provider claim.
    """
    req(module_name in catalog_entries(account),"SOURCE_ADAPTER_NOT_REVIEWED")
    mod=importlib.import_module(module_name);m,frame,_=mod.frame_source(720)
    req(type(verified_result) is dict and verified_result.get("source_reviewed") is True
        and verified_result.get("identity")==m["identity"] and verified_result.get("normalized_content_sha256")==m["normalized_content_sha256"]
        and verified_result.get("official_url")==m["official_url"] and now.tzinfo is not None,
        "SOURCE_RESULT_NOT_EXACT")
    facts=m["facts"];facts=tuple(facts if isinstance(facts,list) else [k+": "+json.dumps(v,ensure_ascii=False,sort_keys=True) for k,v in sorted(facts.items())])
    raw_pub=verified_result.get("published_date_ist") or verified_result.get("published_at")
    pub=dt.date.fromisoformat(str(raw_pub)[:10]) if raw_pub else None
    event=dt.datetime.fromisoformat(verified_result["event_at"]).astimezone(UTC) if verified_result.get("event_at") else None
    category=m["category"] if m["category"] in ("nursing_concept","exam_concept") else "nursing_recruitment" if account=="nursing" else "banking"
    src=Source(account,category,m["identity"],m["official_url"],now.astimezone(UTC),None,facts,digest(list(facts)),True,False,90,pub,event)
    receipt={"account":account,"source_identity":m["identity"],"normalized_content_sha256":m["normalized_content_sha256"],
      "official_facts_verified":True,"rights_verified":True,"transcript_sha256":m["transcript_sha256"],"source_id":m["source_id"],"source_status":source_status,"no_news_absence_claim":True,
      "actual_source_result":verified_result,"catalog":module_name}
    receipt["scene_director"]=build_catalog_direction(module_name,m,receipt)
    return Candidate(src,m,frame,receipt)
def choose_reviewed(account,now,options,ledger):
    # Resolver must freshly verify official current facts/corrections for each
    # news source, independently review stable evergreen; unavailable/changed
    # sources recorded by caller and never advertised as 'no news'.
    req(type(ledger) is dict and type(ledger.get("used_ids")) is list and type(ledger.get("slots")) is dict,
        "ACCOUNT_LEDGER_REQUIRED")
    used=set(ledger["used_ids"]);used_hashes=set()
    for row in ledger["slots"].values():
        req(type(row) is dict and row.get("status")=="published","ACCOUNT_LEDGER_RECONCILIATION_REQUIRED")
        for name in ("identity","source_id","source_identity","content_id","concept_id","concept_reel_id"):
            if isinstance(row.get(name),str):used.add(row[name])
        if isinstance(row.get("normalized_content_sha256"),str):used_hashes.add(row["normalized_content_sha256"])
    eligible=[]
    for c in options:
        req(type(c) is Candidate and type(c.manifest) is dict and type(c.receipt) is dict and callable(c.frame),"REVIEWED_CANDIDATE_REQUIRED")
        m=c.manifest
        mf=m.get("facts");expected_facts=tuple(mf if isinstance(mf,list) else [k+": "+json.dumps(v,ensure_ascii=False,sort_keys=True) for k,v in sorted(mf.items())]) if isinstance(mf,(list,dict)) else ()
        req(c.source.facts==expected_facts and c.source.normalized_content_sha256==digest(list(expected_facts)) and c.source.official_url==m.get("official_url") and m.get("account")==account and m.get("identity")==c.source.identity
            and c.receipt.get("official_facts_verified") is True and c.receipt.get("rights_verified") is True and c.receipt.get("source_identity")==m["identity"]
            and isinstance(m.get("source_id"),str) and bool(m["source_id"])
            and c.receipt.get("no_news_absence_claim") is True and m.get("source_reviewed") is True
            and c.receipt.get("normalized_content_sha256")==m.get("normalized_content_sha256")
            and c.receipt.get("transcript_sha256")==m.get("transcript_sha256")
            and sha(m.get("normalized_content_sha256")) and sha(m.get("transcript_sha256"))
            and g.sha_bytes(m["transcript"].encode())==m["transcript_sha256"]
            and " ".join(x["script"] for x in m["sections"])==m["transcript"]
            and sha(m.get("scene_plan_sha256")) and digest(m["sections"])==m["scene_plan_sha256"]
            and isinstance(m.get("rights"),str) and bool(m["rights"]),"REVIEWED_MANIFEST_REQUIRED")
        verify_catalog_direction(m,c.receipt)
        if m["identity"] in used or m.get("source_id") in used or m["normalized_content_sha256"] in used_hashes:continue
        # Current shared duplicate checker includes canonical topic aliases.
        try:g.assert_topic_unused(m,ledger,used)
        except g.Held as e:
            if str(e) in ("TOPIC_ALREADY_USED","SOURCE_ALREADY_USED","HISTORICAL_TOPIC_ALIAS_REVIEW_REQUIRED"):continue
            raise
        eligible.append(c)
    source=choose_source(account,now,tuple(c.source for c in eligible),used_ids=tuple(used),used_content=tuple(used_hashes))
    return next(c for c in eligible if c.source==source)
def prepare_nominal(intent,release,now,options,ledger,out):
    """Reusable real source/scene preparation entry, no paid/voice/Meta step.

    Fixture contract only: caller may use actual verified source+native
    renderer adapters; the local SQLite DB is NOT production remote state.
    """
    key,ledger_key=checked_intent(intent,release,now)
    req(out.is_dir(),"REVIEW_DIRECTORY_REQUIRED")
    req(ledger_key.split(":",2)[2] not in ledger.get("slots",{}),"NOMINAL_ALREADY_OCCUPIED")
    # Existing exact local state is a hold/readback, never a new run from
    # scratch. Production continuation uses durable per-stage lease/receipts.
    if (out/"recurring-state.sqlite").exists():
        req((out/"source.json").is_file(),"EXISTING_PREPARATION_RECONCILIATION_REQUIRED")
        prior=json.loads((out/"source.json").read_text())
        req(prior.get("slot")==key and prior.get("ledger_key")==ledger_key,"EXISTING_PREPARATION_SLOT_MISMATCH")
        existing=Store(out/"recurring-state.sqlite")
        try:
            summary=existing.summary(key);req(summary["contract_sha256"]==release.contract_sha256,"EXISTING_PREPARATION_CONTRACT_DRIFT")
            return summary
        finally:existing.close()
    candidate=choose_reviewed(intent.account,now,options,ledger)
    m=candidate.manifest
    state=Store(out/"recurring-state.sqlite")
    try:
        state.start(key,now,contract_sha256=release.contract_sha256)
        def claim(**kw):return state.claim(key,"recurring-offline",now,expected_contract_sha256=release.contract_sha256,**kw)
        receipt={"slot":key,"ledger_key":ledger_key,"request_id":intent.request_id,"source":candidate.receipt,
                 "manifest":m,"mode":"offline-preparation","publish_authorized":False}
        source_sha=g.write_json(out/"source.json",receipt)
        state.complete(claim(),now,source_sha)
        state.complete(claim(),now,source_sha,source=candidate.source)
        template_sha=g.write_json(out/"manifest.json",m)
        admission=ScriptAdmission(key,release.contract_sha256,candidate.source.identity,candidate.source.normalized_content_sha256,
           source_sha,"local_template",template_sha,m["transcript_sha256"],None,None,None)
        sc=claim(script_admission=admission)
        state.complete(sc,now,state.summary(key)["script_admission_sha256"])
        state.complete(claim(script_admission=admission),now,m["transcript_sha256"])
        state.complete(claim(),now,m["scene_plan_sha256"])
        rc=claim();frames=[]
        for i in verify_catalog_direction(m,candidate.receipt):
            im=candidate.frame(i,.5);req(im.size==(720,1280),"NATIVE_FRAME_REQUIRED")
            p=out/f"scene-{i+1}.png";im.save(p);frames.append(g.sha_file(p))
        visual={"native_px":[720,1280],"frame_hashes":frames,"actual_voice":False,"actual_asr":False,
                "publish_authorized":False,"mode":"offline-preparation"}
        visual_sha=g.write_json(out/"visual.json",visual);state.complete(rc,now,visual_sha)
        summary=state.summary(key);g.write_json(out/"stage-summary.json",summary);return summary
    finally:state.close()
def reviewed_quality(account,source,voice,provider_receipt_sha256,asr,media):
    # Graded technical gate: no cosmetic/partial-caption/target-duration hold.
    req(account in ROUTES and source.get("official_facts_verified") is True and source.get("rights_verified") is True
        and source.get("account")==account and voice.get("account")==account and voice.get("actual_one_kore_call") is True
        and voice.get("voice")=="Kore" and voice.get("provider_response_validated_by_voice_client") is True
        and sha(voice.get("audio_sha256")) and voice.get("audio_sha256")==media.get("source_audio_sha256")==asr.get("audio_sha256")
        and sha(voice.get("transcript_sha256")) and voice.get("transcript_sha256")==asr.get("provider_transcript_sha256")==source.get("transcript_sha256")
        and sha(provider_receipt_sha256) and asr.get("provider_receipt_sha256")==provider_receipt_sha256
        and asr.get("actual_asr_executed") is True and asr.get("speech_presence_verified") is True
        and asr.get("critical_fact_mismatch") is not True and media.get("decoded_full") is True
        and sha(media.get("video_sha256")) and media.get("native_dimensions") in ([720,1280],[1080,1920]) and type(media.get("seconds")) in (int,float) and 0<media["seconds"]<=120,
        "ACTUAL_MEDIA_FACT_AUDIO_RIGHTS_HOLD")
    warnings=list(media.get("quality_warnings",[]))
    if asr.get("alignment_passed") is not True and "ASR_PARTIAL" not in warnings:warnings.append("ASR_PARTIAL")
    return {"technical_review_passed":True,"warnings":warnings,"publication_authorized":False}

# Future production port uses these exact plan/proof objects and existing
# account queue, remote create-only state and actual Meta wrapper. The fixture
# below will never instantiate VoiceClient, Meta or an external transport.
ACCOUNT_IDS={"nursing":"17841425951616122","exams":"17841476010893269"}
class TransientRead(RuntimeError):pass
class EffectUnknown(RuntimeError):pass
def exact_record(out,name,record):
    path=out/name
    # One stage receipt, never overwrite a different previous receipt.
    raw=g.json_bytes(record);sha_value=g.sha_bytes(raw)
    if path.exists():req(g.sha_file(path)==sha_value,"EXISTING_RECEIPT_DRIFT")
    else:path.write_bytes(raw)
    return sha_value
def read_record(out,name):
    p=out/name;req(p.is_file() and not p.is_symlink() and p.stat().st_size<=2_000_000,"STAGE_RECEIPT_MISSING")
    return json.loads(p.read_text())
def read_stage(out,state,key,stage,name):
    p=out/name;expected=state.summary(key)["outputs"].get(stage,{}).get("artifact_sha256")
    req(sha(expected) and p.is_file() and g.sha_file(p)==expected,"STAGE_ARTIFACT_DRIFT")
    return read_record(out,name)
def build_publish_plan(intent,release,now,candidate,voice,provider_receipt_sha256,asr,media,current_ledger):
    key,ledger_key=checked_intent(intent,release,now)
    current=choose_reviewed(intent.account,now,(candidate,),current_ledger)
    req(current.source.identity==candidate.source.identity and ledger_key.split(":",2)[2] not in current_ledger["slots"],"NOMINAL_ALREADY_OCCUPIED")
    quality=reviewed_quality(intent.account,candidate.receipt,voice,provider_receipt_sha256,asr,media)
    m=candidate.manifest
    req(isinstance(m.get("caption"),str) and bool(m["caption"]) and g.sha_bytes(m["caption"].encode())==m.get("caption_sha256"),"SOURCE_CAPTION_PROOF_REQUIRED")
    return {"account":intent.account,"expected_account_id":ACCOUNT_IDS[intent.account],"slot":key,
       "ledger_key":ledger_key.split(":",2)[2],"idempotency_key":intent.idempotency_key,
       "contract_sha256":release.contract_sha256,"content_id":m["identity"],"source_id":m["source_id"],
       "source":m["official_url"],"source_facts_sha256":m["normalized_content_sha256"],
       "transcript_sha256":m["transcript_sha256"],"video_sha256":media["video_sha256"],
       "caption":m["caption"],"ai_disclosure":True,"quality_warnings":quality["warnings"],"publication_authorized":False}
def exact_publish_receipt(plan,receipt,*,verified=False):
    req(type(receipt) is dict and receipt.get("account")==plan["account"]
       and receipt.get("account_id")==plan["expected_account_id"] and receipt.get("slot")==plan["slot"]
       and receipt.get("contract_sha256")==plan["contract_sha256"] and receipt.get("content_id")==plan["content_id"]
       and receipt.get("video_sha256")==plan["video_sha256"] and receipt.get("ai_disclosure") is True,
       "PUBLISH_RECEIPT_IDENTITY_MISMATCH")
    if verified:
        req(receipt.get("verified_read_only") is True and receipt.get("status")=="published"
          and isinstance(receipt.get("media_id"),str) and re.fullmatch("[1-9][0-9]*",receipt["media_id"])
          and isinstance(receipt.get("permalink"),str) and re.fullmatch(r"https://www\.instagram\.com/reel/[A-Za-z0-9_-]+/?",receipt["permalink"]),
          "VERIFIED_PERMALINK_REQUIRED")
    return True
def render_native_review(frame,manifest,asr,out,wav):
    """Actual local rendering interface, no provider/send or schedule."""
    return g._render_aligned(frame,manifest,asr,out,wav,width=720)
def run_nominal_fixture(intent,release,now,candidate,ports,window,out):
    """End-to-end OFFLINE transport fixture driven by the real durable stages.

    Ports: ledger(), reserve_voice(), voice(), align(), render(), reserve_publish(),
    publish(), verify(), record_posted(), reconcile_publish(). No live port is
    admitted here. A production adapter must use the existing remote account
    state/lock, actual source/VoiceClient/local ASR-native render/Meta helpers
    and verified ledger; do not mistake this SQLite fixture for that adapter.
    """
    req(getattr(ports,"mode",None)=="offline-fixture" and LIVE_RECURRING is False,"LIVE_TRANSPORT_NOT_ADMITTED")
    key,_=checked_intent(intent,release,now)
    if not (out/"recurring-state.sqlite").exists():
        prepare_nominal(intent,release,now,(candidate,),ports.ledger(),out)
    state=Store(out/"recurring-state.sqlite")
    try:
        prior=read_record(out,"source.json")
        req(prior.get("slot")==key and prior["manifest"]==candidate.manifest and prior["source"]==candidate.receipt
            and g.sha_file(out/"source.json")==state.summary(key)["outputs"].get("source_review",{}).get("artifact_sha256"),"EXISTING_PREPARATION_SLOT_MISMATCH")
        def finish():
            return {"mode":"offline-fixture","state":state.summary(key),"publication_authorized":False,"actual_provider_called":False,"actual_meta_called":False}
        while True:
            summary=state.summary(key);stage=summary["stage"]
            req(summary["contract_sha256"]==release.contract_sha256,"CONTRACT_DRIFT")
            if summary["status"] in ("held","complete") or (summary["status"]=="retry" and now.timestamp()<summary["next_at"]):return finish()
            claim=state.claim(key,"fixture-runtime",now,expected_contract_sha256=release.contract_sha256,
              side_effect_authorized=stage in ("voice_reserve","voice_generate","publish_reserve","publish_send"))
            if claim is None:return finish()
            effect=None;review=False;send_invoked=False
            try:
                m=candidate.manifest
                if stage=="voice_reserve":
                    check_project(window,intent.account,now)
                    v=ports.reserve_voice(intent,m,window)
                    req(v.get("account")==intent.account and v.get("slot")==key and v.get("contract_sha256")==release.contract_sha256 and v.get("transcript_sha256")==m["transcript_sha256"]
                        and v.get("project_sha256")==window.project_sha256 and v.get("provider_day")==window.provider_day.isoformat()
                        and v.get("calls")==1 and v.get("status")=="reserved-do-not-replay","VOICE_RESERVATION_SCOPE")
                    art=exact_record(out,"voice-reservation.json",v)
                elif stage=="voice_generate":
                    v=read_stage(out,state,key,"voice_reserve","voice-reservation.json")
                    check_project(window,intent.account,now)
                    req(v.get("project_sha256")==window.project_sha256 and v.get("provider_day")==window.provider_day.isoformat(),"VOICE_RESERVED_PROJECT_DAY_DRIFT")
                    vr=ports.voice(intent,m,v)
                    req(vr.get("account")==intent.account and vr.get("actual_one_kore_call") is True and vr.get("voice")=="Kore"
                      and vr.get("transcript_sha256")==m["transcript_sha256"] and sha(vr.get("audio_sha256")),"VOICE_EFFECT_RECEIPT_REQUIRED")
                    art=exact_record(out,"voice-response.json",vr);effect=art
                elif stage=="actual_asr":
                    vr=read_stage(out,state,key,"voice_generate","voice-response.json");vh=g.sha_file(out/"voice-response.json")
                    a=ports.align(intent,m,vr,vh)
                    req(a.get("provider_receipt_sha256")==vh and a.get("provider_transcript_sha256")==m["transcript_sha256"] and a.get("audio_sha256")==vr["audio_sha256"]
                      and a.get("actual_asr_executed") is True and a.get("speech_presence_verified") is True and a.get("critical_fact_mismatch") is not True,"ACTUAL_AUDIO_OR_FACT_HOLD")
                    art=exact_record(out,"asr.json",a);review=True
                elif stage=="render_final":
                    vr=read_stage(out,state,key,"voice_generate","voice-response.json");a=read_stage(out,state,key,"actual_asr","asr.json")
                    media=ports.render(intent,candidate,vr,a)
                    art=exact_record(out,"media.json",media);review=True
                elif stage=="sound_mix":
                    media=read_stage(out,state,key,"render_final","media.json");art=media["mixed_audio_sha256"];req(sha(art),"MIX_RECEIPT_REQUIRED")
                elif stage=="actual_media_qa":
                    vr=read_stage(out,state,key,"voice_generate","voice-response.json");a=read_stage(out,state,key,"actual_asr","asr.json");media=read_stage(out,state,key,"render_final","media.json")
                    quality=reviewed_quality(intent.account,candidate.receipt,vr,g.sha_file(out/"voice-response.json"),a,media)
                    art=exact_record(out,"quality.json",quality);review=True
                elif stage=="publish_reserve":
                    vr=read_stage(out,state,key,"voice_generate","voice-response.json");a=read_stage(out,state,key,"actual_asr","asr.json");media=read_stage(out,state,key,"render_final","media.json")
                    plan=build_publish_plan(intent,release,now,candidate,vr,g.sha_file(out/"voice-response.json"),a,media,ports.ledger())
                    plan_sha=exact_record(out,"publish-plan.json",plan)
                    p=ports.reserve_publish(plan)
                    exact_publish_receipt(plan,p)
                    req(p.get("status")=="reserved-do-not-replay" and p.get("quota_verified") is True and p.get("account_verified") is True and p.get("plan_sha256")==plan_sha,"PUBLISH_RESERVATION_SCOPE")
                    art=exact_record(out,"publish-reservation.json",p)
                elif stage=="publish_send":
                    plan=read_record(out,"publish-plan.json");p=read_stage(out,state,key,"publish_reserve","publish-reservation.json")
                    exact_publish_receipt(plan,p);req(p["plan_sha256"]==g.sha_file(out/"publish-plan.json"),"PUBLISH_PLAN_DRIFT")
                    fresh=ports.ledger();choose_reviewed(intent.account,now,(candidate,),fresh)
                    req(plan["ledger_key"] not in fresh["slots"] and ports.check_publish(plan) is True,"PUBLISH_ACCOUNT_QUOTA_OR_DUPLICATE_HELD")
                    exact_record(out,"send-claim.json",asdict(claim))
                    send_invoked=True
                    pr=ports.publish(plan,p)
                    exact_publish_receipt(plan,pr)
                    req(pr.get("status")=="accepted" and re.fullmatch("[1-9][0-9]*",pr.get("media_id","")),"PUBLISH_ACCEPTANCE_MISSING")
                    art=exact_record(out,"published-effect.json",pr);effect=art
                elif stage=="verify_permalink":
                    plan=read_record(out,"publish-plan.json");p=read_stage(out,state,key,"publish_reserve","publish-reservation.json")
                    req(p["plan_sha256"]==g.sha_file(out/"publish-plan.json"),"PUBLISH_PLAN_DRIFT")
                    pr=read_stage(out,state,key,"publish_send","published-effect.json")
                    receipt=ports.verify(plan,pr);exact_publish_receipt(plan,receipt,verified=True)
                    req(receipt["media_id"]==pr["media_id"],"VERIFIED_MEDIA_ID_MISMATCH")
                    art=exact_record(out,"verified-post.json",receipt);ports.record_posted(plan,receipt);review=True
                else:raise Held("RECURRING_STAGE_NOT_IMPLEMENTED")
                state.complete(claim,now,art,actual_review=review,effect_receipt=effect)
            except TransientRead:
                # Only pre-effect read/local execution retry; stage store
                # independently rejects replay on reserve/send stages.
                state.fail(claim,now,"UNKNOWN_META_POST" if send_invoked else "TRANSIENT_READ",transient=not send_invoked,quota_available=True)
                return finish()
            except EffectUnknown:
                state.fail(claim,now,"UNKNOWN_META_POST" if stage=="publish_send" else "UNKNOWN_PROVIDER_OUTCOME")
                return finish()
            except (Held,g.Held,StageHeld) as exc:
                why=str(exc);state.fail(claim,now,"UNKNOWN_META_POST" if send_invoked else why if re.fullmatch("[A-Z0-9_]{1,80}",why) else "STAGE_HELD")
                return finish()
            except Exception:
                if not send_invoked:raise
                state.fail(claim,now,"UNKNOWN_META_POST")
                return finish()
    finally:state.close()
def reconcile_publish_fixture(intent,release,now,ports,out):
    req(getattr(ports,"mode",None)=="offline-fixture" and LIVE_RECURRING is False,"LIVE_TRANSPORT_NOT_ADMITTED")
    key,_=checked_intent(intent,release,now);state=Store(out/"recurring-state.sqlite")
    try:
        s=state.summary(key);req(s["stage"]=="publish_send" and s["status"]=="held" and s["reason"] in ("UNKNOWN_META_POST","UNKNOWN_PREVIOUS_EFFECT"),"NO_UNCERTAIN_SEND_TO_RECONCILE")
        plan=read_record(out,"publish-plan.json");p0=read_stage(out,state,key,"publish_reserve","publish-reservation.json")
        req(p0["plan_sha256"]==g.sha_file(out/"publish-plan.json"),"PUBLISH_PLAN_DRIFT")
        claim=read_record(out,"send-claim.json")
        req(claim["key"]==key and claim["stage"]=="publish_send" and claim["contract_sha256"]==release.contract_sha256 and claim["content_id"]==plan["content_id"] and claim["attempt"]==s["attempt"],"RECONCILE_CLAIM_MISMATCH")
        p=ports.reconcile_publish(plan);exact_publish_receipt(plan,p,verified=True)
        confirmation=exact_record(out,"reconciled-publish-confirmation.json",p)
        if (out/"published-effect.json").exists():
            accepted=read_record(out,"published-effect.json");exact_publish_receipt(plan,accepted)
            req(accepted.get("status") in ("accepted","published") and accepted.get("media_id")==p["media_id"],"RECONCILED_MEDIA_ID_MISMATCH")
            art=g.sha_file(out/"published-effect.json")
        else:art=exact_record(out,"published-effect.json",p)
        e=EffectReconciliation(key,release.contract_sha256,"publish_send",s["revision"],claim["inputs_sha256"],art,confirmation,True,"confirmed_success")
        return state.reconcile_effect(e,now)
    finally:state.close()
