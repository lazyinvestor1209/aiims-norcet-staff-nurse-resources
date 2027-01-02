"""One nominal runtime bridge. Held offline-only; no deployed caller.

Remote transport and actual reviewed component wrappers are separated from
the synthetic full-chain test. No owner release, provider or Meta calls.
"""
import datetime as dt,hashlib,json,re
from pathlib import Path
from dataclasses import fields
from social_pipeline import recurring_generation as r,generation_preview as g
from social_pipeline.remote_slot_journal import Journal,Slot,STAGES,artifact,sha,digest,Held,need
from social_pipeline.stage_machine import digest as stage_digest
LIVE_RUNTIME=False
WORKFLOW=".github/workflows/recurring-reel.yml"
REPOSITORY="lazyinvestor1209/test-ai-platform"
def authorize_event(env,event,release,now):
    """Exact reviewed release supplied by trusted config, never input."""
    need(not LIVE_RUNTIME and env.get("GITHUB_EVENT_NAME")=="workflow_dispatch" and env.get("GITHUB_REPOSITORY")==REPOSITORY and env.get("GITHUB_REF")=="refs/heads/main"
      and env.get("GITHUB_RUN_ATTEMPT")=="1" and re.fullmatch("[1-9][0-9]*",env.get("GITHUB_RUN_ID","")) is not None
      and env.get("GITHUB_WORKFLOW_REF")==REPOSITORY+"/"+WORKFLOW+"@refs/heads/main"
      and env.get("GITHUB_REPOSITORY_ID")==str(r.REPO_ID) and env.get("GITHUB_REPOSITORY_OWNER_ID")==str(r.OWNER_ID) and event.get("repository",{}).get("owner",{}).get("id")==r.OWNER_ID and event.get("repository",{}).get("id")==r.REPO_ID and event.get("repository",{}).get("full_name")==REPOSITORY
      and event.get("sender",{}).get("id")==r.OWNER_ID and event.get("ref") in ("main","refs/heads/main"),"DISPATCH_RUN_SCOPE")
    raw=event.get("inputs",{});need(type(raw) is dict and set(raw)=={"intent"} and isinstance(raw["intent"],str) and len(raw["intent"])<4096,"DISPATCH_INPUT_SCOPE")
    def no_duplicates(pairs):
        d=dict(pairs);need(len(d)==len(pairs),"DUPLICATE_INPUT_KEY");return d
    x=json.loads(raw["intent"],object_pairs_hook=no_duplicates)
    need(type(x) is dict and set(x)=={f.name for f in fields(r.Intent)} and type(x["hour"]) is int and x["head"]==env.get("GITHUB_SHA"),"DISPATCH_HEAD_INPUT_DRIFT")
    x["day"]=dt.date.fromisoformat(x["day"]);intent=r.Intent(**x)
    key,_=r.checked_intent(intent,release,now)
    run=hashlib.sha256((env["GITHUB_RUN_ID"]+":"+intent.request_id).encode()).hexdigest()[:32]
    remote=Slot(intent.account,intent.day.isoformat(),intent.hour,intent.contract_sha256,intent.route_map_sha256,intent.schedule_sha256,intent.head)
    return intent,remote,run,key
def actual_source_read(account,now,token):
    """Existing authenticated read-only Git ledger + current official selector.
    No post, no provider; current catalog may correctly return no unused topic.
    """
    commit,used,ledger=g.read_ledger(account,token)
    mod,receipt,attempts=g.select_runtime_candidate(account,now,used)
    c=r.catalog_entry(account,mod.__name__,now,receipt,attempts[-1]["result"])
    picked=r.choose_reviewed(account,now,(c,),ledger)
    g.require_unchanged_ledger(account,token,commit,used)
    return picked,{"ledger_commit":commit,"source_attempts":attempts,"source":picked.receipt}
def render_existing_actual_voice(candidate,wav,response,model_dir,out,model_lock,*,aliases=(),aliases_sha=None):
    """Real local ASR/native frame renderer/mix for already verified voice.
    Caller must prove provider response and remote reservation provenance;
    this function does not create narration or claim human QA.
    """
    from social_pipeline.actual_asr import align_audio_graded,preflight_model
    m=candidate.manifest
    receipt=json.loads(response.read_text());response_hash=g.sha_file(response)
    need(receipt.get("actual_one_kore_call") is True and receipt.get("provider_response_validated_by_voice_client") is True and receipt.get("voice")=="Kore"
         and receipt.get("account")==m["account"] and receipt.get("audio_sha256")==g.sha_file(wav) and receipt.get("transcript_sha256")==m["transcript_sha256"],"ACTUAL_VOICE_RECEIPT_SCOPE")
    preflight_model(model_dir,model_lock)
    aligned=align_audio_graded(wav,g.sha_file(wav),m["transcript"],m["transcript_sha256"],model_dir,
        expected_model_lock_sha256=model_lock,section_texts=tuple(s["script"] for s in m["sections"]),aliases=aliases,expected_aliases_sha256=aliases_sha,
        provider_receipt_sha256=response_hash,provider_transcript_sha256=m["transcript_sha256"])
    g.write_json(out/"actual-asr.json",aligned)
    media=r.render_native_review(candidate.frame,m,aligned,out,wav)
    quality=r.reviewed_quality(m["account"],candidate.receipt,receipt,response_hash,aligned,media)
    g.write_json(out/"quality.json",quality)
    return media,quality
def generate_with_existing_client(candidate,api_key,proof,remote_claim,reserve_callback,out):
    # Never currently reachable. Real activation must independently bind
    # authenticated project/day reservation AND exact durable effect claim.
    need(LIVE_RUNTIME is True,"LIVE_PROVIDER_NOT_ADMITTED")
    from social_pipeline.generation_preview import VoiceClient,SpeechPhase
    m=candidate.manifest;account=m["account"]
    need(remote_claim.get("stage")=="voice_generate" and sha(remote_claim.get("nonce"),32),"REMOTE_VOICE_CLAIM_REQUIRED")
    def reserve(n):
        g.validate_voice_proof(proof,account,api_key,m,dt.datetime.now(g.UTC))
        return n==1 and reserve_callback(remote_claim,proof,n) is True
    g.validate_voice_proof(proof,account,api_key,m,dt.datetime.now(g.UTC))
    client=VoiceClient(api_key,free_tier_confirmed=True,reserve_calls=reserve,call_limit=1)
    raw,=client.generate_many((SpeechPhase(m["transcript"],(),language="en_hi"),))
    p=out/"actual-kore.wav"
    with p.open("xb") as w:w.write(raw)
    need(client.attempted==1 and g.sha_file(p)==g.sha_bytes(raw),"ONE_CALL_RECEIPT")
    return p
def meta_container_payload(plan,url):
    need(plan.get("expected_account_id")==r.ACCOUNT_IDS.get(plan.get("account")) and plan.get("ai_disclosure") is True and isinstance(plan.get("caption"),str)
        and bool(plan["caption"]) and isinstance(url,str) and url.startswith("https://raw.githubusercontent.com/"+REPOSITORY+"/")
        and sha(plan.get("video_sha256")),"META_MEDIA_SCOPE")
    # Caller verifies immutable asset commit and file digest separately.
    return {"media_type":"REELS","video_url":url,"caption":plan["caption"],"share_to_feed":"true","is_ai_generated":"true"}
def send_with_existing_meta(plan,api,user,actual_username,expected_username,state,creation_id,remote_claim):
    # Existing live dated publisher cannot be invoked for nominal slot.
    # Reuse lower Meta/account/quota helper, only after actual admitted
    # durable publishing intent and exact journal claim. Not activated.
    need(LIVE_RUNTIME is True,"LIVE_META_NOT_ADMITTED")
    from social_pipeline.oneoff_generated_publish import verify_account_and_quota,ACCOUNTS
    need(plan.get("account") in ACCOUNTS and user==ACCOUNTS[plan["account"]][1] and expected_username==ACCOUNTS[plan["account"]][2],"META_ACCOUNT_ROUTE")
    entry=state.data["slots"].get(plan["ledger_key"],{})
    need(user==plan["expected_account_id"] and entry.get("status")=="publishing" and entry.get("creation_id")==creation_id
      and entry.get("content_id")==plan["content_id"] and entry.get("video_sha256")==plan["video_sha256"] and remote_claim.get("stage")=="publish_send"
      and sha(remote_claim.get("nonce"),32),"DURABLE_META_INTENT_REQUIRED")
    verify_account_and_quota(api,user,actual_username,expected_username)
    # One call; no retry. On uncertain outcome preserve ledger and journal.
    return api.publish(user,creation_id)
class MemoryArtifacts:
    """Offline artifact stand-in; not persistent GitHub asset storage."""
    def __init__(self):self.data={}
    def write(self,name,record):
        raw=g.json_bytes(record);uri=f"artifact:1:{len(self.data)+1}:{name}.json"
        self.data[uri]=raw;return {"uri":uri,"size":len(raw),"sha256":g.sha_bytes(raw)}
    def read(self,descriptor):
        artifact(descriptor);raw=self.data[descriptor["uri"]]
        need(len(raw)==descriptor["size"] and g.sha_bytes(raw)==descriptor["sha256"],"ARTIFACT_BYTES_DRIFT")
        return json.loads(raw)
def exact_voice_reservation(intent,release,m,window,record):
    key=r.slot(intent.account,intent.day,intent.hour)
    need(type(record) is dict and record.get("account")==intent.account and record.get("slot")==key
      and record.get("contract_sha256")==release.contract_sha256 and record.get("transcript_sha256")==m["transcript_sha256"]
      and record.get("status")=="reserved-do-not-replay" and record.get("calls")==1
      and record.get("provider_day")==window.provider_day.isoformat() and record.get("project_sha256")==window.project_sha256,"VOICE_RESERVE_SCOPE")
    return True
def exact_meta_reservation(plan,p):
    r.exact_publish_receipt(plan,p)
    need(p.get("status")=="reserved-do-not-replay" and p.get("account_verified") is True and p.get("quota_verified") is True
      and p.get("plan_sha256")==g.sha_bytes(g.json_bytes(plan)),"PUBLISH_RESERVATION")
    return True
def run_remote_fixture(journal,slot,run,intent,release,now,candidate,ports,vault,window):
    """Real remote journal traversal with synthetic explicit fixture ports.
    Resumed runs load exact stage artifacts, never call earlier effects.
    """
    need(not LIVE_RUNTIME and getattr(ports,"mode",None)=="offline-fixture" and type(vault) is MemoryArtifacts,"OFFLINE_FIXTURE_ONLY")
    r.checked_intent(intent,release,now)
    need(slot==Slot(intent.account,intent.day.isoformat(),intent.hour,intent.contract_sha256,intent.route_map_sha256,intent.schedule_sha256,intent.head),"SLOT_INTENT_DRIFT")
    tip,row=journal.start(slot)
    while row["status"]=="ready" and row["next"]<len(STAGES):
        stage=STAGES[row["next"]];m=candidate.manifest
        previous={e["claim"]["stage"]:vault.read(e["result"]) for e in row["history"]}
        need("source_review" not in previous or previous["source_review"]==candidate.receipt,"RESUMED_SOURCE_DRIFT")
        need("script" not in previous or previous["script"]=={"transcript":m["transcript"],"sha256":m["transcript_sha256"]},"RESUMED_SCRIPT_DRIFT")
        need("scene_plan" not in previous or previous["scene_plan"]=={"sections":m["sections"],"sha256":m["scene_plan_sha256"]},"RESUMED_SCENE_DRIFT")
        kwargs={}
        if stage in ("script_reserve","script"):
            kwargs["script_admission"]={"mode":"local_template","source_review_sha256":row["history"][1]["result"]["sha256"],
                "template_sha256":stage_digest(m["sections"]),"transcript_sha256":m["transcript_sha256"]}
        attempt=row.get("retry_attempt",1)
        tip,claim=journal.claim(slot,run,stage,tip,attempt=attempt,**kwargs)
        if stage=="research":record={"synthetic_fixture":True,"source":candidate.receipt}
        elif stage=="source_review":
            r.choose_reviewed(intent.account,now,(candidate,),ports.ledger());record=candidate.receipt
        elif stage=="script_reserve":record=kwargs["script_admission"]
        elif stage=="script":record={"transcript":m["transcript"],"sha256":m["transcript_sha256"]}
        elif stage=="scene_plan":record={"sections":m["sections"],"sha256":m["scene_plan_sha256"]}
        elif stage=="visual_preflight":
            im=candidate.frame(0,.5);need(im.size==(720,1280),"NATIVE_PREFLIGHT")
            record={"dimensions":list(im.size),"frame_sha256":g.sha_bytes(im.convert("RGB").tobytes())}
        elif stage=="voice_reserve":
            r.check_project(window,intent.account,now);record=ports.reserve_voice(intent,m,window)
            exact_voice_reservation(intent,release,m,window,record)
        elif stage=="voice_generate":
            r.check_project(window,intent.account,now);v=previous["voice_reserve"]
            exact_voice_reservation(intent,release,m,window,v)
            record=ports.voice(intent,m,v)
            need(record.get("account")==intent.account and record.get("voice")=="Kore" and record.get("actual_one_kore_call") is True and record.get("provider_response_validated_by_voice_client") is True and record.get("transcript_sha256")==m["transcript_sha256"] and sha(record.get("audio_sha256")),"VOICE_RECEIPT_SCOPE")
        elif stage=="actual_asr":
            v=previous["voice_generate"];vh=next(e["result"]["sha256"] for e in row["history"] if e["claim"]["stage"]=="voice_generate")
            record=ports.align(intent,m,v,vh)
            need(record.get("provider_receipt_sha256")==vh and record.get("provider_transcript_sha256")==m["transcript_sha256"] and record.get("audio_sha256")==v.get("audio_sha256") and record.get("actual_asr_executed") is True and record.get("speech_presence_verified") is True and record.get("critical_fact_mismatch") is not True,"AUDIO_FACT_HOLD")
        elif stage=="render_final":record=ports.render(intent,candidate,previous["voice_generate"],previous["actual_asr"])
        elif stage=="sound_mix":record={"mixed_audio_sha256":previous["render_final"]["mixed_audio_sha256"]}
        elif stage=="actual_media_qa":
            vh=next(e["result"]["sha256"] for e in row["history"] if e["claim"]["stage"]=="voice_generate")
            record=r.reviewed_quality(intent.account,candidate.receipt,previous["voice_generate"],vh,previous["actual_asr"],previous["render_final"])
        elif stage=="publish_reserve":
            vh=next(e["result"]["sha256"] for e in row["history"] if e["claim"]["stage"]=="voice_generate")
            plan=r.build_publish_plan(intent,release,now,candidate,previous["voice_generate"],vh,previous["actual_asr"],previous["render_final"],ports.ledger())
            p=ports.reserve_publish(plan);exact_meta_reservation(plan,p)
            record={"plan":plan,"reservation":p}
        elif stage=="publish_send":
            p=previous["publish_reserve"];plan=p["plan"];exact_meta_reservation(plan,p["reservation"])
            r.choose_reviewed(intent.account,now,(candidate,),ports.ledger())
            need(plan["ledger_key"] not in ports.ledger()["slots"] and ports.check_publish(plan) is True,"PUBLISH_DUPLICATE_OR_QUOTA")
            record=ports.publish(plan,p["reservation"]);r.exact_publish_receipt(plan,record)
            need(record.get("status")=="accepted" and re.fullmatch("[1-9][0-9]*",record.get("media_id","")),"PUBLISH_ACCEPTANCE")
        elif stage=="verify_permalink":
            plan=previous["publish_reserve"]["plan"];accepted=previous["publish_send"];record=ports.verify(plan,accepted)
            r.exact_publish_receipt(plan,record,verified=True);need(record["media_id"]==accepted["media_id"],"MEDIA_ID_DRIFT")
            ports.record_posted(plan,record)
        else:raise Held("STAGE_UNSUPPORTED")
        desc=vault.write(stage,record);tip,row=journal.finish(slot,tip,claim,desc)
    return {"status":row["status"],"stage_count":row["next"],"synthetic_fixture_only":True,"actual_provider_called":False,"actual_meta_called":False,"publication_authorized":False}

def reconcile_fixture_publish(journal,slot,ports,vault):
    need(not LIVE_RUNTIME and ports.mode=="offline-fixture" and type(vault) is MemoryArtifacts,"OFFLINE_FIXTURE_ONLY")
    tip,row=journal.load(slot);c=row["claim"]
    need(row["status"]=="effect_reserved" and c["stage"]=="publish_send","NO_UNCERTAIN_SEND")
    plan=vault.read(next(e["result"] for e in row["history"] if e["claim"]["stage"]=="publish_reserve"))["plan"]
    receipt=ports.reconcile_publish(plan);r.exact_publish_receipt(plan,receipt,verified=True)
    descriptor=vault.write("reconciled-publish",receipt)
    return journal.reconcile(slot,tip,c,{"run":c["run"],"stage":c["stage"],"outcome":"confirmed_success","receipt_sha256":descriptor["sha256"]},descriptor)
