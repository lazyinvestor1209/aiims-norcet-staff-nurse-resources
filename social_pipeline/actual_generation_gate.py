"""Stdlib-only pre-dependency owner and immutable authoring proof gate."""
from pathlib import Path
from datetime import datetime,timedelta,date,time,timezone
from zoneinfo import ZoneInfo
import hashlib,hmac,json,os,re,subprocess,sys,base64
from urllib import request
ROOT=Path(__file__).resolve().parents[1]
OWNER="360935507";REPO="lazyinvestor1209/aiims-norcet-staff-nurse-resources"
FLOW=f"{REPO}/.github/workflows/actual-generation-preview.yml@refs/heads/main"
COMMAND="generate-real-preview-2027-01-02-0920"
PATH=ROOT/"social_pipeline/actual_generation_admissions.json"
ADMISSIONS=json.loads(PATH.read_text())
class Hold(RuntimeError):pass
def require(ok,reason):
    if not ok:raise Hold(reason)
def sha_file(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def expected_files(account):
    candidates=("nursing_crpf_20270102","nursing_glove_hygiene_evergreen") if account=="nursing" else ("exams_ibps_20270102","exams_rain_shadow_20270102")
    files={"social_pipeline/actual_generation_gate.py","social_pipeline/actual_generation_preview.py",
       "social_pipeline/generation_preview.py","social_pipeline/stage_machine.py","social_pipeline/actual_asr.py","social_pipeline/graded_asr.py",
       "social_voice/narration.py","social_voice/creator_style.py","social_voice/director_qa.py","social_voice/__init__.py","social_visuals/__init__.py","social_voice/motion_admissions.py","social_visuals/concept_3d.py","social_motion/effects.py","social_motion/cinematic_mix.py",".github/workflows/actual-generation-preview.yml",
       } | {"social_previews/"+candidate+"/"+name for candidate in candidates for name in ("candidate.py","renderer.py","manifest.json")}
    if account=="nursing":files.add("social_previews/nursing_glove_hygiene_evergreen/network.py")
    return files
def authorize(account,env,event,now):
    ist=ZoneInfo("Asia/Kolkata");due=datetime(2027,1,2,9,20,tzinfo=ist)
    require(now.tzinfo is not None and due<=now.astimezone(ist) and now.astimezone(ist).date()==due.date(),"SOURCE_PREVIEW_NOT_DUE_OR_EXPIRED")
    require(account in ("nursing","exams") and env.get("GITHUB_REPOSITORY")==REPO and env.get("GITHUB_REF")=="refs/heads/main"
        and env.get("GITHUB_WORKFLOW_REF")==FLOW and env.get("GITHUB_RUN_ATTEMPT")=="1"
        and env.get("GITHUB_ACTOR_ID")==OWNER and env.get("GITHUB_EVENT_NAME")=="issue_comment"
        and env.get("GITHUB_REPOSITORY_ID")=="1471139370"
        and re.fullmatch("[1-9][0-9]*",env.get("GITHUB_RUN_ID","")) is not None,
        "REAL_PREVIEW_OWNER_GATE")
    issue=event.get("issue",{});comment=event.get("comment",{})
    repo=event.get("repository",{})
    require(event.get("action")=="created" and repo.get("id")==1471139370 and repo.get("full_name")==REPO and repo.get("default_branch")=="main"
        and str(repo.get("owner",{}).get("id"))==OWNER and issue.get("number")==({"nursing":800,"exams":886}[account]) and issue.get("locked") is True
        and issue.get("state")=="open" and "pull_request" not in issue
        and comment.get("body")==COMMAND and comment.get("author_association")=="OWNER"
        and str(comment.get("user",{}).get("id"))==OWNER and str(event.get("sender",{}).get("id"))==OWNER
        and type(comment.get("id")) is int and comment["id"]>0 and comment.get("created_at")==comment.get("updated_at"),
        "REAL_PREVIEW_OWNER_GATE")
    try:created=datetime.fromisoformat(comment["created_at"].replace("Z","+00:00"))
    except (TypeError,ValueError,KeyError):raise Hold("REAL_PREVIEW_OWNER_GATE") from None
    require(created.tzinfo is not None and timedelta(0)<=now-created<=timedelta(minutes=45),"REAL_PREVIEW_OWNER_COMMAND_STALE")
    require(set(ADMISSIONS)=={"nursing","exams"},"CURRENT_FREE_PROJECT_PROOFS_REQUIRED")
    a,b=ADMISSIONS["nursing"],ADMISSIONS["exams"]
    require(a["project_sha256"]!=b["project_sha256"] and a["mapping_hint_sha256"]!=b["mapping_hint_sha256"],"DISTINCT_PROJECTS_REQUIRED")
    selected=ADMISSIONS[account]
    pins=selected.get("executable_sha256")
    require(type(pins) is dict and set(pins)==expected_files(account)
       and all(re.fullmatch("[a-f0-9]{64}",v or "") and sha_file(ROOT/k)==v for k,v in pins.items()),
       "EXECUTABLE_REVIEW_HASH_REQUIRED")
    actual=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,stderr=subprocess.DEVNULL,timeout=20).decode().strip()
    require(actual==env.get("GITHUB_SHA"),"REAL_PREVIEW_CHECKOUT_CHANGED")
    return selected
def digest_obj(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
def _git(args,data=None,env=None):
    return subprocess.check_output(["git",*args],cwd=ROOT,input=data,env=env,stderr=subprocess.DEVNULL,timeout=60).decode().strip()
class NoRedirect(request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):raise Hold("RESERVATION_GITHUB_REDIRECT")
def api(path,token):
    require(isinstance(token,str) and token and path.startswith("/repos/"+REPO+"/"),"RESERVATION_GITHUB_SCOPE")
    try:
        req=request.Request("https://api.github.com"+path,headers={"Authorization":"Bearer "+token,
           "Accept":"application/vnd.github.raw+json" if "/contents/" in path else "application/vnd.github+json",
           "User-Agent":"JustMockAI-held-reservation"})
        with request.build_opener(NoRedirect()).open(req,timeout=25) as r:
            data=r.read(5_000_001);require(r.status==200 and len(data)<=5_000_000,"RESERVATION_GITHUB_RESPONSE")
        return json.loads(data)
    except Hold:raise
    except Exception:raise Hold("RESERVATION_GITHUB_READ_UNAVAILABLE") from None
def live_owner(token,event):
    issue=event["issue"];comment=event["comment"]
    i=api(f"/repos/{REPO}/issues/{issue['number']}",token);c=api(f"/repos/{REPO}/issues/comments/{comment['id']}",token)
    require(i.get("number")==issue["number"] and i.get("state")=="open" and i.get("locked") is True and "pull_request" not in i
      and c.get("id")==comment["id"] and c.get("body")==COMMAND and c.get("author_association")=="OWNER"
      and str(c.get("user",{}).get("id"))==OWNER and c.get("issue_url")==f"https://api.github.com/repos/{REPO}/issues/{issue['number']}"
      and c.get("created_at")==c.get("updated_at")==comment.get("created_at")==comment.get("updated_at"),"LIVE_OWNER_COMMAND_CHANGED")
def ledger_tip(account,token):
    branch="sarkaripe-social-publisher-state" if account=="nursing" else "sarkaripe-exams-publisher-state"
    info=api(f"/repos/{REPO}/git/ref/heads/{branch}",token)
    sha=info.get("object",{}).get("sha");require(re.fullmatch("[a-f0-9]{40}",sha or "") and info.get("ref")=="refs/heads/"+branch,"SOURCE_LEDGER_REF_UNAVAILABLE")
    return sha
def reservation_ref(account):
    return f"refs/heads/preview-voice-reservations/2027-01-02-0920/{account}"
def normalize_key(value):
    require(isinstance(value,str),"VOICE_KEY_UNAVAILABLE")
    key=value.strip()
    require(bool(key) and not any(ord(x)<32 or ord(x)==127 for x in key),"VOICE_KEY_UNAVAILABLE")
    return key
def bind_key(account,raw,admission,env,event):
    key=normalize_key(raw);full=hashlib.sha256(key.encode()).hexdigest()
    require(hmac.compare_digest(hashlib.sha256(key[-4:].encode()).hexdigest(),admission["mapping_hint_sha256"]),"CONFIRMED_FREE_PROJECT_HINT_MISMATCH")
    return key,full,key_commitment(account,admission,full,env,event)
def key_commitment(account,admission,full_key_sha256,env,event):
    require(re.fullmatch("[a-f0-9]{64}",full_key_sha256 or "") is not None,"FULL_KEY_DIGEST_INVALID")
    return digest_obj(["runtime-key-binding-v1",account,admission["project_sha256"],env["GITHUB_RUN_ID"],event["comment"]["id"],full_key_sha256])
def validate_prep(account,admission,prep,env,event,now,*,require_binding=True):
    pt=ZoneInfo("America/Los_Angeles")
    checked=datetime.fromisoformat(admission["checked_at"])
    reset=datetime.combine(now.astimezone(pt).date()+timedelta(days=1),time(),pt).astimezone(timezone.utc)
    require(all(re.fullmatch("[a-f0-9]{64}",admission.get(x,"") or "") for x in ("project_sha256","mapping_hint_sha256","owner_review_sha256","contract_sha256","model_lock_sha256")) and admission.get("free_tier") is True and ((type(admission.get("remaining")) is int and 1<=admission["remaining"]<=10) or (admission.get("remaining")=="unknown" and admission.get("owner_one_attempt_unknown_quota") is True))
      and timedelta(0)<=now-checked<=timedelta(hours=6) and admission.get("provider_day")==now.astimezone(pt).date().isoformat()
      and reset-now>timedelta(minutes=3) and admission.get("durable_slot")==f"{account}:2027-01-02:0920:test",
      "CURRENT_FREE_PROJECT_PROOF_REQUIRED")
    require(prep.get("account")==account and prep.get("run_id")==env["GITHUB_RUN_ID"]
       and prep.get("owner_comment_id")==event["comment"]["id"] and prep.get("admission_sha256")==digest_obj(admission)
       and prep.get("source_evidence_sha256")==admission["source_evidence_sha256"]
       and prep.get("source_route_sha256")==admission["source_route_sha256"]
       and prep.get("visual_preflight_sha256")==admission["visual_preflight_sha256"]
       and prep.get("contract_sha256")==admission["contract_sha256"]
       and prep.get("model_lock_sha256")==admission["model_lock_sha256"]
       and re.fullmatch("[a-f0-9]{64}",prep.get("fresh_visual_preflight_sha256","")) is not None
       and re.fullmatch("[a-f0-9]{40}",prep.get("ledger_commit","")) is not None,"PREPARATION_RECEIPT_MISMATCH")
    if require_binding:require(prep.get("key_mapping_verified") is True and re.fullmatch("[a-f0-9]{64}",prep.get("key_binding_sha256","")) is not None,"RUNTIME_FULL_KEY_BINDING_REQUIRED")
def bind_prepared_receipt(account,env,event,path,token,raw,now):
    admission=authorize(account,env,event,now);live_owner(token,event)
    prep=json.loads(path.read_text());validate_prep(account,admission,prep,env,event,now,require_binding=False)
    require(ledger_tip(account,token)==prep["ledger_commit"],"ACCOUNT_LEDGER_DRIFT")
    _,_,binding=bind_key(account,raw,admission,env,event)
    prep["key_binding_sha256"]=binding;prep["key_mapping_verified"]=True
    validate_prep(account,admission,prep,env,event,now)
    path.write_text(json.dumps(prep,sort_keys=True,ensure_ascii=False)+"\n")
def git_auth_env(token):
    require(isinstance(token,str) and token and token.strip()==token,"RESERVATION_WRITE_TOKEN_REQUIRED")
    child=dict(os.environ);child["GIT_CONFIG_COUNT"]="1";child["GIT_CONFIG_KEY_0"]="http.https://github.com/.extraheader"
    child["GIT_CONFIG_VALUE_0"]="AUTHORIZATION: basic "+base64.b64encode(("x-access-token:"+token).encode()).decode()
    return child
def reserve(account,env,event,prep,token,now):
    admission=authorize(account,env,event,now);validate_prep(account,admission,prep,env,event,now);live_owner(token,event)
    require(ledger_tip(account,token)==prep["ledger_commit"],"ACCOUNT_LEDGER_DRIFT")
    ref=reservation_ref(account);child=git_auth_env(token)
    require(not _git(["ls-remote","--heads","origin",ref],env=child),"VOICE_RESERVED_NO_RETRY")
    receipt={"schema":1,"status":"reserved-do-not-replay","preview_only":True,"account":account,
       "slot":admission["durable_slot"],"provider_day":admission["provider_day"],"project_sha256":admission["project_sha256"],
       "transcript_sha256":admission["transcript_sha256"],"contract_sha256":admission["contract_sha256"],
       "model_lock_sha256":admission["model_lock_sha256"],"owner_review_sha256":admission["owner_review_sha256"],
       "source_ledger_commit":prep["ledger_commit"],"owner_comment_id":event["comment"]["id"],"run_id":env["GITHUB_RUN_ID"],
       "admission_sha256":digest_obj(admission),"prep_sha256":digest_obj(prep),"key_binding_sha256":prep["key_binding_sha256"],
       "fresh_visual_preflight_sha256":prep["fresh_visual_preflight_sha256"],"calls":1}
    raw=(json.dumps(receipt,sort_keys=True,separators=(",",":"),ensure_ascii=False)+"\n").encode()
    blob=_git(["hash-object","-w","--stdin"],raw);tree=_git(["mktree"],f"100644 blob {blob}\treceipt.json\n".encode())
    commit=_git(["-c","user.name=JustMockAI review","-c","user.email=actions@users.noreply.github.com","commit-tree",tree,"-m","Reserve one non-replay review call"],b"")
    try:_git(["push","--force-with-lease="+ref+":","origin",commit+":"+ref],env=child)
    except Exception:raise Hold("VOICE_RESERVATION_UNCERTAIN") from None
    require(_git(["ls-remote","--heads","origin",ref],env=child).split()[:1]==[commit],"VOICE_RESERVATION_UNCERTAIN")
def confirmed_reservation(account,admission,prep,env,event,token,now):
    validate_prep(account,admission,prep,env,event,now);live_owner(token,event)
    require(ledger_tip(account,token)==prep["ledger_commit"],"ACCOUNT_LEDGER_DRIFT")
    ref=reservation_ref(account);tip=api("/repos/"+REPO+"/git/ref/"+ref.removeprefix("refs/"),token)
    sha=tip.get("object",{}).get("sha");require(tip.get("ref")==ref and re.fullmatch("[a-f0-9]{40}",sha or ""),"VOICE_RESERVATION_UNAVAILABLE")
    receipt=api(f"/repos/{REPO}/contents/receipt.json?ref={sha}",token)
    require(receipt.get("schema")==1 and receipt.get("status")=="reserved-do-not-replay" and receipt.get("preview_only") is True
       and receipt.get("account")==account and receipt.get("run_id")==env["GITHUB_RUN_ID"]
       and receipt.get("owner_comment_id")==event["comment"]["id"] and receipt.get("slot")==admission["durable_slot"]
       and receipt.get("provider_day")==admission["provider_day"] and receipt.get("project_sha256")==admission["project_sha256"]
       and receipt.get("source_ledger_commit")==prep["ledger_commit"] and receipt.get("admission_sha256")==digest_obj(admission)
       and receipt.get("prep_sha256")==digest_obj(prep) and receipt.get("key_binding_sha256")==prep["key_binding_sha256"]
       and receipt.get("fresh_visual_preflight_sha256")==prep["fresh_visual_preflight_sha256"] and receipt.get("calls")==1
       and api("/repos/"+REPO+"/git/ref/"+ref.removeprefix("refs/"),token).get("object",{}).get("sha")==sha,
       "VOICE_RESERVATION_DRIFT")
    return {**receipt,"reservation_commit":sha}
def main():
    try:
       account=sys.argv[1]
       env=os.environ;event=json.loads(Path(env["GITHUB_EVENT_PATH"]).read_text());now=datetime.now(timezone.utc)
       if len(sys.argv)>2 and sys.argv[2]=="reserve":
           reserve(account,env,event,json.loads(Path(sys.argv[3]).read_text()),env.get("PIPELINE_WRITE_TOKEN",""),now)
       elif len(sys.argv)>2 and sys.argv[2]=="bind-key":
           bind_prepared_receipt(account,env,event,Path(sys.argv[3]),env.get("PIPELINE_READ_TOKEN",""),env.get("ACCOUNT_GEMINI_KEY",""),now)
       else:authorize(account,env,event,now)
       print("Exact held-route admission present")
    except Exception as e:
       reason=str(e);print(reason if re.fullmatch("[A-Z0-9_]{1,100}",reason) else "REAL_PREVIEW_HELD",file=sys.stderr);sys.exit(1)
if __name__=="__main__":main()
