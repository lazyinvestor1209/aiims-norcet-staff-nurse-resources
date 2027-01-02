"""Exact Jan 2 owner-only real voice/ASR preview. Never uploads to Meta."""
import datetime as dt,json,os,re,sys,subprocess
from pathlib import Path
from dataclasses import fields
from social_pipeline import generation_preview as g
from social_pipeline.stage_machine import Store,slot
from social_voice.narration import VoiceClient,SpeechPhase,MODEL,VOICE
OWNER="360935507"
REPO=g.REPO
FLOW=f"{REPO}/.github/workflows/actual-generation-preview.yml@refs/heads/main"
COMMAND="generate-real-preview-2027-01-02-0920"
# Nonsecret exact independent current free-project proofs. Deliberately empty
# until reviewed, with current model lock and exact source/visual review.
ADMISSIONS={}
def auth(account,env,event,now):
    g.require_test_due(now)
    g.req(account in g.LEDGER and env.get("GITHUB_REPOSITORY")==REPO and env.get("GITHUB_REF")=="refs/heads/main"
        and env.get("GITHUB_WORKFLOW_REF")==FLOW and env.get("GITHUB_RUN_ATTEMPT")=="1"
        and env.get("GITHUB_ACTOR_ID")==OWNER and env.get("GITHUB_EVENT_NAME")=="issue_comment"
        and re.fullmatch("[1-9][0-9]*",env.get("GITHUB_RUN_ID","")) is not None,
        "REAL_PREVIEW_OWNER_GATE")
    issue=event.get("issue",{});comment=event.get("comment",{})
    g.req(issue.get("number")==({"nursing":800,"exams":886}[account]) and issue.get("locked") is True
        and issue.get("state")=="open" and "pull_request" not in issue
        and comment.get("body")==COMMAND and comment.get("author_association")=="OWNER"
        and str(comment.get("user",{}).get("id"))==OWNER and str(event.get("sender",{}).get("id"))==OWNER,
        "REAL_PREVIEW_OWNER_GATE")
    g.req(g.git("rev-parse","HEAD")==env.get("GITHUB_SHA"),"REAL_PREVIEW_CHECKOUT_CHANGED")
    g.req(set(ADMISSIONS)=={"nursing","exams"},"CURRENT_FREE_PROJECT_PROOFS_REQUIRED")
    a,b=ADMISSIONS["nursing"],ADMISSIONS["exams"]
    g.req(a["project_sha256"]!=b["project_sha256"] and a["key_hint_sha256"]!=b["key_hint_sha256"],"DISTINCT_PROJECTS_REQUIRED")
    return ADMISSIONS[account]
def remote_reserve(account,proof,source,run_id):
    ref=f"refs/heads/preview-voice-reservations/2027-01-02-0920/{account}"
    g.req(not g.git("ls-remote","--heads","origin",ref),"VOICE_RESERVED_NO_RETRY")
    body={"schema":1,"status":"reserved-do-not-replay","preview_only":True,"account":account,
      "slot":proof.durable_slot,"provider_day":proof.provider_day,"project_sha256":proof.project_sha256,
      "transcript_sha256":proof.transcript_sha256,"contract_sha256":proof.contract_sha256,
      "model_lock_sha256":proof.model_lock_sha256,"owner_review_sha256":proof.owner_review_sha256,
      "source_identity":source["source_identity"],"source_ledger_commit":source["ledger_commit"],"calls":1,
      "model":MODEL,"voice":VOICE,"run_id":run_id}
    # Git objects avoid modifying the checkout or its tracked files. No credentials.
    def inp(args,data):
        return subprocess.check_output(["git",*args],cwd=g.ROOT,input=data,stderr=subprocess.DEVNULL,timeout=60).decode().strip()
    raw=g.json_bytes(body);blob=inp(["hash-object","-w","--stdin"],raw)
    tree=inp(["mktree"],f"100644 blob {blob}\treceipt.json\n".encode())
    commit=inp(["-c","user.name=JustMockAI review","-c","user.email=actions@users.noreply.github.com","commit-tree",tree,"-m","Reserve one non-replay review call"],b"")
    # Create-only force-with-lease empty expectation: existing ref cannot change.
    g.git("push","--force-with-lease="+ref+":","origin",commit+":"+ref)
    g.req(g.git("ls-remote","--heads","origin",ref).split()[:1]==[commit],"VOICE_RESERVATION_UNCERTAIN")
    body["reservation_commit"]=commit
    return body
def run(account,out,model_dir,token,api_key,env,event):
    now=dt.datetime.now(g.UTC);admission=auth(account,env,event,now)
    g.req(isinstance(api_key,str) and api_key and api_key.strip()==api_key,"VOICE_KEY_REQUIRED")
    # Current actual official source, fresh local frames; no provider before all proofs.
    source_dir=out/"source";source_dir.mkdir()
    m,frame,source=g.source_preview(account,now,source_dir,token,correction_review_passed=True)
    g.req(source["source_identity"]==admission["source_identity"]
      and source["transcript_sha256"]==admission["transcript_sha256"]
      and source["manifest_sha256"]==admission["manifest_sha256"],"EXACT_SOURCE_REVIEW_REQUIRED")
    state=Store(source_dir/"preview-state.sqlite")
    key=slot(account,now.astimezone(g.IST).date(),9,20,test=True)
    contract=state.summary(key)["contract_sha256"]
    g.req(admission["contract_sha256"]==contract,"CURRENT_LEDGER_CONTRACT_REVIEW_REQUIRED")
    proof=g.VoiceProof(**{x.name:(dt.datetime.fromisoformat(admission[x.name]) if x.name=="checked_at" else admission[x.name]) for x in fields(g.VoiceProof)})
    g.req(proof.durable_slot==key,"VOICE_SLOT_PROOF_MISMATCH")
    g.validate_voice_proof(proof,account,api_key,m,dt.datetime.now(g.UTC))
    from social_pipeline import actual_asr
    model_info=actual_asr.prepare_model(model_dir)
    g.req(model_info["model_lock_sha256"]==proof.model_lock_sha256,"ASR_MODEL_LOCK_UNREVIEWED")
    actual_asr.preflight_model(model_dir,proof.model_lock_sha256)
    def claim(**kw):
        return state.claim(key,"actual-preview",dt.datetime.now(g.UTC),expected_contract_sha256=contract,lease_seconds=1800,**kw)
    voice_reserve=claim(side_effect_authorized=True);pending=[]
    def reserve(n):
        g.req(n==1 and not pending,"SINGLE_ATTEMPT_ONLY")
        g.req(auth(account,env,event,dt.datetime.now(g.UTC))==admission,"OWNER_ADMISSION_CHANGED")
        g.validate_voice_proof(proof,account,api_key,m,dt.datetime.now(g.UTC))
        fresh,_,_=g.read_ledger(account,token);g.req(fresh==source["ledger_commit"],"ACCOUNT_LEDGER_DRIFT")
        rr=remote_reserve(account,proof,source,env["GITHUB_RUN_ID"])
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
def main():
    account=sys.argv[1];out=Path(sys.argv[2]);model=Path(sys.argv[3])
    try:
        env=os.environ;event=json.loads(Path(env["GITHUB_EVENT_PATH"]).read_text())
        # Gate before filesystem/material setup or any source/provider.
        auth(account,env,event,dt.datetime.now(g.UTC))
        out.mkdir(exist_ok=False)
        run(account,out,model,env.get("PIPELINE_READ_TOKEN",""),env.get("ACCOUNT_GEMINI_KEY",""),env,event)
        print("Actual local ASR and media technical preview only; independent QA still required.")
    except Exception as e:
        s=str(e);print(s if re.fullmatch("[A-Z0-9_]{1,100}",s) else "ACTUAL_PREVIEW_HELD",file=sys.stderr);sys.exit(1)
if __name__=="__main__":main()
