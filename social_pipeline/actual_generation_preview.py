"""Exact Jan 2 owner-only real voice/ASR preview. Never uploads to Meta."""
import datetime as dt,json,os,re,sys,subprocess,base64,hmac
from pathlib import Path
from dataclasses import fields
from social_pipeline import generation_preview as g, actual_generation_gate as gate
from social_pipeline.stage_machine import Store,slot
from social_voice.narration import VoiceClient,SpeechPhase,MODEL,VOICE
OWNER=gate.OWNER;REPO=gate.REPO;FLOW=gate.FLOW;COMMAND=gate.COMMAND
def auth(account,env,event,now):
    try:return gate.authorize(account,env,event,now)
    except gate.Hold as e:raise g.Held(str(e)) from None
def verify_live_owner(token,event):
    comment=event["comment"];issue=event["issue"]
    current=g.gh_get(f"/repos/{REPO}/issues/comments/{comment['id']}",token)
    live_issue=g.gh_get(f"/repos/{REPO}/issues/{issue['number']}",token)
    g.req(current.get("id")==comment["id"] and current.get("body")==COMMAND and
      current.get("author_association")=="OWNER" and str(current.get("user",{}).get("id"))==OWNER
      and current.get("created_at")==comment.get("created_at")==current.get("updated_at")==comment.get("updated_at")
      and current.get("issue_url")==f"https://api.github.com/repos/{REPO}/issues/{issue['number']}"
      and live_issue.get("number")==issue["number"] and live_issue.get("locked") is True and live_issue.get("state")=="open"
      and "pull_request" not in live_issue,"LIVE_OWNER_COMMAND_CHANGED")
def verify_review(admission,source,source_dir):
    evidence={k:v for k,v in source["source"].items() if k not in ("observed_at",)}
    g.req(admission.get("source_evidence_sha256")==g.digest(evidence)
       and admission.get("source_route_sha256")==g.digest(source.get("source_attempts",[]))
       and admission.get("visual_preflight_sha256")==g.sha_file(source_dir/"visual-preflight.json")
       and source["source_identity"]==admission["source_identity"]
       and source["transcript_sha256"]==admission["transcript_sha256"]
       and source["manifest_sha256"]==admission["manifest_sha256"],"EXACT_SOURCE_VISUAL_REVIEW_REQUIRED")
def validate_key(proof,api_key,admission,m,now):
    # Strong complete key fingerprint in addition to old held Preview proof.
    g.req(isinstance(api_key,str) and hmac.compare_digest(g.sha_bytes(api_key.encode()),admission["key_sha256"]),"ACCOUNT_FULL_KEY_HASH_MISMATCH")
    g.validate_voice_proof(proof,proof.account,api_key,m,now)

def run(account,out,model_dir,token,api_key,env,event,prep):
    now=dt.datetime.now(g.UTC);admission=auth(account,env,event,now)
    g.req(isinstance(api_key,str) and api_key and api_key.strip()==api_key,"VOICE_KEY_REQUIRED")
    # Current actual official source, fresh local frames; no provider before all proofs.
    source_dir=out/"source";source_dir.mkdir()
    m,frame,source=g.source_preview(account,now,source_dir,token,correction_review_passed=True)
    verify_review(admission,source,source_dir)
    state=Store(source_dir/"preview-state.sqlite")
    key=slot(account,now.astimezone(g.IST).date(),9,20,test=True)
    contract=state.summary(key)["contract_sha256"]
    g.req(admission["contract_sha256"]==contract,"CURRENT_LEDGER_CONTRACT_REVIEW_REQUIRED")
    proof=g.VoiceProof(**{x.name:(dt.datetime.fromisoformat(admission[x.name]) if x.name=="checked_at" else admission[x.name]) for x in fields(g.VoiceProof)})
    g.req(proof.durable_slot==key,"VOICE_SLOT_PROOF_MISMATCH")
    validate_key(proof,api_key,admission,m,dt.datetime.now(g.UTC))
    from social_pipeline import actual_asr
    actual_asr.preflight_model(model_dir,proof.model_lock_sha256)
    def claim(**kw):
        return state.claim(key,"actual-preview",dt.datetime.now(g.UTC),expected_contract_sha256=contract,lease_seconds=1800,**kw)
    reserved=gate.confirmed_reservation(account,admission,prep,env,event,token,dt.datetime.now(g.UTC))
    voice_reserve=claim(side_effect_authorized=True);pending=[]
    def reserve(n):
        g.req(n==1 and not pending,"SINGLE_ATTEMPT_ONLY")
        g.req(auth(account,env,event,dt.datetime.now(g.UTC))==admission,"OWNER_ADMISSION_CHANGED")
        g.validate_voice_proof(proof,account,api_key,m,dt.datetime.now(g.UTC))
        fresh,_,_=g.read_ledger(account,token);g.req(fresh==source["ledger_commit"],"ACCOUNT_LEDGER_DRIFT")
        verify_live_owner(token,event)
        rr=gate.confirmed_reservation(account,admission,prep,env,event,token,dt.datetime.now(g.UTC))
        g.req(rr==reserved,"VOICE_RESERVATION_DRIFT")
        rs=g.write_json(out/"voice-reservation.json",rr)
        state.complete(voice_reserve,dt.datetime.now(g.UTC),rs)
        c=claim(side_effect_authorized=True);pending.append((c,rs))
        return True
    client=VoiceClient(api_key,free_tier_confirmed=True,reserve_calls=reserve,call_limit=1)
    try:
        raw,=client.generate_many((SpeechPhase(m["transcript"],(),language="en_hi"),))
    except Exception:
        # Durable attempt remains consumed; no automated re-run/repair.
        if pending:state.fail(pending[0][0],dt.datetime.now(g.UTC),"VOICE_ATTEMPT_HELD")
        raise
    wav=out/"actual-kore.wav"
    with wav.open("xb") as w:w.write(raw)
    state.complete(pending[0][0],dt.datetime.now(g.UTC),g.sha_file(wav),effect_receipt=pending[0][1])
    asr_claim=claim()
    aligned=actual_asr.align_audio(wav,g.sha_file(wav),m["transcript"],proof.transcript_sha256,model_dir,
      expected_model_lock_sha256=proof.model_lock_sha256,section_texts=tuple(s["script"] for s in m["sections"]),
      aliases=tuple(tuple(x) for x in admission.get("aliases",())),expected_aliases_sha256=admission.get("aliases_sha256"))
    asr_sha=g.write_json(out/"actual-asr.json",aligned)
    state.complete(asr_claim,dt.datetime.now(g.UTC),asr_sha,actual_review=True)
    render_claim=claim();receipt=g._render_aligned(frame,m,aligned,out,wav,width=720)
    state.complete(render_claim,dt.datetime.now(g.UTC),receipt["video_sha256"],actual_review=True)
    state.complete(claim(),dt.datetime.now(g.UTC),receipt["mixed_audio_sha256"])
    # Do not complete human/independent media QA or grant publish authority.
    g.write_json(out/"actual-stage-summary.json",state.summary(key));state.close()
    fresh,_,_=g.read_ledger(account,token);g.req(fresh==source["ledger_commit"],"ACCOUNT_LEDGER_DRIFT_AFTER_RENDER")
    return receipt
def prepare(account,out,model_dir,token,env,event):
    now=dt.datetime.now(g.UTC);admission=auth(account,env,event,now);verify_live_owner(token,event)
    out.mkdir(exist_ok=False);source_dir=out/"source";source_dir.mkdir()
    _,_,source=g.source_preview(account,now,source_dir,token,correction_review_passed=True)
    verify_review(admission,source,source_dir)
    from social_pipeline import actual_asr
    result=actual_asr.prepare_model(model_dir)
    g.req(result["model_lock_sha256"]==admission["model_lock_sha256"],"ASR_MODEL_LOCK_UNREVIEWED")
    g.write_json(out/"model-preflight.json",result)
    summary=json.loads((source_dir/"stage-summary.json").read_text())
    prep={"account":account,"run_id":env["GITHUB_RUN_ID"],"owner_comment_id":event["comment"]["id"],
      "admission_sha256":gate.digest_obj(admission),"source_evidence_sha256":admission["source_evidence_sha256"],
      "source_route_sha256":admission["source_route_sha256"],"visual_preflight_sha256":g.sha_file(source_dir/"visual-preflight.json"),
      "contract_sha256":summary["contract_sha256"],"model_lock_sha256":result["model_lock_sha256"],"ledger_commit":source["ledger_commit"]}
    gate.validate_prep(account,admission,prep,env,event,dt.datetime.now(g.UTC))
    g.write_json(out/"prepare-receipt.json",prep)
def main():
    account=sys.argv[1];out=Path(sys.argv[2]);model=Path(sys.argv[3]);mode=sys.argv[4] if len(sys.argv)>4 else "actual"
    try:
        env=os.environ;event=json.loads(Path(env["GITHUB_EVENT_PATH"]).read_text())
        # Gate before filesystem/material setup or any source/provider.
        auth(account,env,event,dt.datetime.now(g.UTC))
        if mode=="prepare":prepare(account,out,model,env.get("PIPELINE_READ_TOKEN",""),env,event);return
        g.req(mode=="actual","ACTUAL_PREVIEW_MODE_INVALID")
        out.mkdir(exist_ok=False)
        run(account,out,model,env.get("PIPELINE_READ_TOKEN",""),env.get("ACCOUNT_GEMINI_KEY",""),env,event,json.loads(Path(sys.argv[5]).read_text()))
        print("Actual local ASR and media technical preview only; independent QA still required.")
    except Exception as e:
        s=str(e);print(s if re.fullmatch("[A-Z0-9_]{1,100}",s) else "ACTUAL_PREVIEW_HELD",file=sys.stderr);sys.exit(1)
if __name__=="__main__":main()
