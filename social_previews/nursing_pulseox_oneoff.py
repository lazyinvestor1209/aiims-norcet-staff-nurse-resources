"""Owner-authorized Jan 2 Nursing pulse-ox preview ONLY. Held, no Instagram code."""
import argparse
import datetime as dt
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sys
import tempfile

from social_previews.morning_20270102 import preview as base

ACCOUNT="nursing"
REPO=base.REPO
OWNER_ID=360935507
OWNER="lazyinvestor1209"
ISSUE=820
WORKFLOW="oneoff-nursing-pulseox-preview.yml"
COMMAND="approved-pulseox-preview-2027-01-02 free-tts1"
# Owner explicitly authorizes ONE attempt now, unknown remaining balance.
# Prior user-confirmed free project/key mapping and successful Jan1 preview.
# A 429, network error or other failure consumes this attempt; no replay.
LIVE_ENABLED=True
FREE_PROOF={"project_sha256":"e86a0a6ab6bccd6bd204b23f9cd9aed1d8d7d3916a9db0fb3a3be1d15c72b840",
            "hint_hash":base.N_KEY_HINT_PIN,"nominal_day":base.DAY.isoformat(),
            "provider_day":base.PROVIDER_DAY.isoformat(),"free":True,"model":base.MODEL,
            "remaining":"unknown","owner_one_attempt_approved":True,
            "owner_evidence":"Owner verified new Free-tier project key row Jan 1, 2027; authorized exactly one attempt with unknown balance Jan 2 07:04 IST."}
REF=f"refs/heads/preview-voice-reservations/{base.NOMINAL}/{ACCOUNT}"
KEY_NAME="PULSEOX_NURSING_KEY"
TOKEN_NAME="PULSEOX_READ_TOKEN"

class GateError(RuntimeError): pass

def obj(value): return value if isinstance(value,dict) else {}

def check_date(now):
    local=now.astimezone(base.TZ)
    if local.date()!=base.DAY or local.hour<6 or now.astimezone(base.PT).date()!=base.PROVIDER_DAY:
        raise GateError("PULSEOX_DATE_OR_PROVIDER_DAY_REJECTED")
    reset=dt.datetime.combine(base.PROVIDER_DAY+dt.timedelta(days=1),dt.time(),base.PT)
    if reset-now<=dt.timedelta(minutes=3):
        raise GateError("PULSEOX_PROVIDER_RESET_BOUNDARY_HELD")

def validate_event(payload,now,env,*,initial=True):
    check_date(now)
    repo=obj(payload.get("repository"));issue=obj(payload.get("issue"))
    comment=obj(payload.get("comment"));user=obj(comment.get("user"));sender=obj(payload.get("sender"))
    run=env.get("GITHUB_RUN_ID","")
    if (env.get("GITHUB_EVENT_NAME")!="issue_comment" or env.get("GITHUB_REF")!="refs/heads/main"
        or env.get("GITHUB_REPOSITORY")!=REPO or env.get("GITHUB_REPOSITORY_ID")!=base.REPO_ID
        or env.get("GITHUB_ACTOR_ID")!=str(OWNER_ID) or env.get("GITHUB_RUN_ATTEMPT")!="1"
        or env.get("GITHUB_WORKFLOW_REF")!=f"{REPO}/.github/workflows/{WORKFLOW}@refs/heads/main"
        or not re.fullmatch(r"[1-9][0-9]*",run)):
        raise GateError("PULSEOX_WORKFLOW_CONTEXT_REJECTED")
    if (payload.get("action")!="created" or str(repo.get("id"))!=base.REPO_ID or repo.get("full_name")!=REPO
        or repo.get("default_branch")!="main" or obj(repo.get("owner")).get("id")!=OWNER_ID
        or issue.get("number")!=ISSUE or issue.get("locked") is not True or issue.get("state")!="open" or "pull_request" in issue
        or user.get("id")!=OWNER_ID or sender.get("id")!=OWNER_ID or user.get("login")!=OWNER or sender.get("login")!=OWNER
        or comment.get("author_association")!="OWNER" or comment.get("body")!=COMMAND
        or type(comment.get("id")) is not int or comment["id"]<=0):
        raise GateError("PULSEOX_OWNER_COMMAND_REJECTED")
    stamp=comment.get("created_at")
    if not isinstance(stamp,str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z",stamp) or comment.get("updated_at")!=stamp:
        raise GateError("PULSEOX_COMMAND_CHANGED")
    created=dt.datetime.fromisoformat(stamp[:-1]+"+00:00")
    if created.astimezone(base.TZ).date()!=base.DAY or not dt.timedelta(0)<=now-created<=dt.timedelta(minutes=30 if initial else 60):
        raise GateError("PULSEOX_COMMAND_EXPIRED")
    return (comment["id"],run,stamp)

def validate_live(event,comment,issue):
    cid,_,stamp=event;user=obj(comment.get("user"))
    if (comment.get("id")!=cid or comment.get("issue_url")!=f"https://api.github.com/repos/{REPO}/issues/{ISSUE}"
        or comment.get("body")!=COMMAND or comment.get("created_at")!=stamp or comment.get("updated_at")!=stamp
        or user.get("id")!=OWNER_ID or user.get("login")!=OWNER or comment.get("author_association")!="OWNER"
        or issue.get("number")!=ISSUE or issue.get("locked") is not True or issue.get("state")!="open" or "pull_request" in issue):
        raise GateError("PULSEOX_LIVE_AUTH_CHANGED")

def check_proof(key,proof=None,enabled=None,now=None):
    if enabled is None:enabled=LIVE_ENABLED
    if proof is None:proof=FREE_PROOF
    if enabled is not True:raise GateError("PULSEOX_RELEASE_HELD")
    check_date(now or dt.datetime.now(dt.timezone.utc))
    if (type(proof) is not dict or set(proof)!={"project_sha256","hint_hash","nominal_day","provider_day","free","model","remaining","owner_evidence","owner_one_attempt_approved"}
        or proof["free"] is not True or proof["model"]!=base.MODEL or proof["nominal_day"]!=base.DAY.isoformat()
        or proof["provider_day"]!=base.PROVIDER_DAY.isoformat() or proof["remaining"]!="unknown" or proof["owner_one_attempt_approved"] is not True
        or not isinstance(proof["owner_evidence"],str) or not proof["owner_evidence"]
        or not isinstance(proof["project_sha256"],str) or proof["project_sha256"]!="e86a0a6ab6bccd6bd204b23f9cd9aed1d8d7d3916a9db0fb3a3be1d15c72b840"
        or proof["hint_hash"]!=base.N_KEY_HINT_PIN or not isinstance(key,str) or len(key)<20 or key.strip()!=key
        or any(c.isspace() for c in key) or sha256(key[-4:].encode()).hexdigest()!=proof["hint_hash"]):
        raise GateError("PULSEOX_FREE_PROJECT_OR_BALANCE_UNVERIFIED")
    return proof["project_sha256"]

def authorize(*,initial=True):
    if LIVE_ENABLED is not True:raise GateError("PULSEOX_RELEASE_HELD")
    sys.path.insert(0,str(base.ROOT/"social_carousel"))
    from manual_publish_event import _read_manual_json
    token=os.environ.get(TOKEN_NAME,"")
    if not token or any(c.isspace() for c in token):raise GateError("PULSEOX_READ_AUTH_UNAVAILABLE")
    event=validate_event(json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text()),dt.datetime.now(dt.timezone.utc),os.environ,initial=initial)
    validate_live(event,_read_manual_json(f"/issues/comments/{event[0]}",token),_read_manual_json(f"/issues/{ISSUE}",token))
    return event

def live_auth(initial=True):
    event=authorize(initial=initial)
    if any(k in os.environ for k in ("MORNING_EXAMS_KEY","EXAMS_GEMINI_API_KEY","PULSEOX_EXAMS_KEY")):
        raise GateError("PULSEOX_ACCOUNT_SECRET_ISOLATION_REQUIRED")
    project=check_proof(os.environ.get(KEY_NAME,""))
    head=base.current_main()
    base.existing_slot(ACCOUNT)
    return event,project,head

def reserve(count,auth):
    if count!=1 or live_auth(initial=False)!=auth:raise GateError("PULSEOX_RESERVATION_AUTH_CHANGED")
    event,project,head=auth
    if base.git("ls-remote","--heads","origin",REF):raise GateError("PULSEOX_CALL_ALREADY_RESERVED_NO_RETRY")
    receipt={"schema":1,"status":"reserved-do-not-replay","preview_only":True,"nominal":base.NOMINAL,
             "account":ACCOUNT,"project_sha256":project,"provider_day":base.PROVIDER_DAY.isoformat(),
             "model":base.MODEL,"voice":base.VOICE,"calls":1,"run_id":event[1],"owner_comment_id":event[0],
             "source_head":head,"source_id":base.SOURCE_ID[ACCOUNT],"transcript_sha256":base.TRANSCRIPT[ACCOUNT],
             "created_utc":dt.datetime.now(dt.timezone.utc).isoformat()}
    blob=base.git("hash-object","-w","--stdin",stdin=(json.dumps(receipt,sort_keys=True)+"\n").encode())
    tree=base.git("mktree",stdin=f"100644 blob {blob}\treceipt.json\n".encode())
    commit=base.git("-c","user.name=JustMockAI preview gate","-c","user.email=actions@users.noreply.github.com",
                    "commit-tree",tree,"-m","Reserve ONE owner-approved Nursing pulseox review call")
    base.git("push",f"--force-with-lease={REF}:","origin",f"{commit}:{REF}")
    if base.git("ls-remote","--heads","origin",REF).split()[:1]!=[commit] or live_auth(initial=False)!=auth:
        raise GateError("PULSEOX_RESERVATION_READBACK_FAILED")
    return True

def main():
    parser=argparse.ArgumentParser();parser.add_argument("mode",choices=("gate","render"));args=parser.parse_args()
    if args.mode=="gate":
        authorize()
        with open(os.environ["GITHUB_OUTPUT"],"a") as f:f.write("authorized=true\n")
        return
    auth=live_auth()
    if base.git("ls-remote","--heads","origin",REF):raise GateError("PULSEOX_CALL_ALREADY_RESERVED_NO_RETRY")
    with tempfile.TemporaryDirectory() as td:
        m,frame,stills=base.preflight(ACCOUNT,Path(td))
        if live_auth(initial=False)!=auth:raise GateError("PULSEOX_AUTH_CHANGED_DURING_PREFLIGHT")
        from social_voice.narration import SpeechPhase,VoiceClient
        phase=SpeechPhase(m["transcript"],stills,"en_hi",weights=base.WORDS[ACCOUNT])
        client=VoiceClient(os.environ[KEY_NAME],free_tier_confirmed=True,call_limit=1,reserve_calls=lambda n:reserve(n,auth))
        try:raw,=client.generate_many((phase,))
        except Exception as exc:
            # Only fixed internal provider statuses may be reported. Never log
            # a provider response, credential or arbitrary exception message.
            detail=str(exc)
            safe=detail if detail in ("VOICE_QUOTA_EXHAUSTED","VOICE_CONNECTION_FAILED","VOICE_BUDGET_RESERVATION_FAILED","VOICE_BUDGET_RESERVATION_DENIED") or re.fullmatch(r"VOICE_HTTP_[1-5][0-9]{2}",detail) else "VOICE_PREVIEW_CALL_STOPPED"
            raise GateError(safe) from None
        out=base.ROOT/"nursing-pulseox-review-artifact"
        receipt=base.compose(ACCOUNT,m,frame,raw,out)
        receipt.update({"requests":client.attempted,"model":base.MODEL,"voice":base.VOICE,"run_id":auth[0][1],
                        "project_sha256":auth[1],"provider_day":base.PROVIDER_DAY.isoformat(),
                        "owner_comment_id":auth[0][0],"source_head":auth[2]})
        (out/"receipt.json").write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+"\n")
        print("Actual original Nursing review artifact ready; no publication.")
if __name__=="__main__":
    try:main()
    except (GateError,base.PreviewError) as exc:print(str(exc),file=sys.stderr);sys.exit(1)
    except BaseException:print("PULSEOX_PREVIEW_STOPPED",file=sys.stderr);sys.exit(1)
