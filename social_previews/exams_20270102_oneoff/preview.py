"""Owner-only, single-attempt Jan 2 Exams Narmada CONCEPT preview; never publishes."""
from __future__ import annotations
import argparse
from contextlib import contextmanager
import datetime as dt
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import urllib.request
from social_previews.morning_20270102 import preview as morning

ROOT=Path(__file__).resolve().parents[2]
FIXTURE=Path(__file__).with_name("manifest.json")
REPO=morning.REPO
REPO_ID=morning.REPO_ID
OWNER_ID=morning.OWNER_ID
ISSUE=886
ISSUE_ID=7347700009
WORKFLOW=f"{REPO}/.github/workflows/oneoff-exams-narmada-preview.yml@refs/heads/main"
COMMAND="preview-exams-narmada-2027-01-02 free-tts1"
DAY=morning.DAY
PT=morning.PT
TZ=morning.TZ
PROVIDER_DAY=morning.PROVIDER_DAY
NOMINAL=morning.NOMINAL
MODEL=morning.MODEL
VOICE=morning.VOICE
MANIFEST_SHA="f78e31bedd55480189ee2f902936b6a9da93080b65f907c6806d6dd316fe6aa6"
TRANSCRIPT_SHA="e7bd4b6434131b0b26df97d508b730428d055fa649d244f3e9f3f04fa73835ac"
SOURCE_ID="exams.geo.narmada-rift-westflow-concept-20270102-v1"
WORDS=(15,26,18,25,21)
RESERVATION=f"refs/heads/preview-voice-reservations/{NOMINAL}/exams"
# Explicit owner authorization and free-tier mapping evidence required; never
# infer remaining balance, project digest, or suffix from account credentials.
OWNER_ONE_ATTEMPT_APPROVAL={"account":"exams","free_project_owner_confirmed":True,"one_attempt":True,"owner_reference":"Owner confirmed separate existing free Exams project and account-specific configured secret; Jan 2 07:04:40 IST expressly authorized one attempt despite unknown remaining quota. No new billing or retry.","remaining_verified":False}
class Held(RuntimeError):pass

def exact_concept(original=None):
    if sha256(FIXTURE.read_bytes()).hexdigest()!=MANIFEST_SHA:raise Held("EXAMS_CONCEPT_MANIFEST_MISMATCH")
    original=morning.exact_manifest("exams") if original is None else original
    m=json.loads(FIXTURE.read_text())
    if (m["source_id"]!=SOURCE_ID or m["transcript_sha256"]!=TRANSCRIPT_SHA
        or sha256(m["transcript"].encode()).hexdigest()!=TRANSCRIPT_SHA
        or tuple(len(s["script"].split()) for s in m["sections"])!=WORDS
        or tuple(s["words"] for s in m["sections"])!=WORDS
        or " ".join(s["script"] for s in m["sections"])!=m["transcript"]
        or m["sources"]!=original["sources"] or m["sections"][1:4]!=original["sections"][1:4]):
        raise Held("EXAMS_CONCEPT_SOURCE_MISMATCH")
    return m

def proof(now,approval=None):
    if approval is None:approval=OWNER_ONE_ATTEMPT_APPROVAL
    if approval is None:raise Held("EXAMS_CONCEPT_FREE_OWNER_APPROVAL_HELD")
    if (type(approval) is not dict or set(approval)!={"account","free_project_owner_confirmed","one_attempt","owner_reference","remaining_verified"}
        or approval["account"]!="exams" or approval["free_project_owner_confirmed"] is not True
        or approval["one_attempt"] is not True or approval["remaining_verified"] is not False
        or not isinstance(approval["owner_reference"],str) or not approval["owner_reference"]):
        raise Held("EXAMS_CONCEPT_FREE_OWNER_APPROVAL_INVALID")
    if now.tzinfo is None or now.astimezone(PT).date()!=PROVIDER_DAY or now.astimezone(TZ).date()!=DAY:
        raise Held("EXAMS_CONCEPT_PROVIDER_DAY_CHANGED")
    reset=dt.datetime.combine(PROVIDER_DAY+dt.timedelta(days=1),dt.time(),PT)
    if reset.astimezone(dt.timezone.utc)-now.astimezone(dt.timezone.utc)<=dt.timedelta(minutes=3):
        raise Held("EXAMS_CONCEPT_RESET_BOUNDARY_HELD")
    return approval["owner_reference"]

def comment_fields(obj,now):
    if (not isinstance(obj,dict) or obj.get("body")!=COMMAND
        or obj.get("user",{}).get("id")!=int(OWNER_ID) or obj.get("author_association")!="OWNER"
        or type(obj.get("id")) is not int or obj["id"]<=0 or obj.get("created_at")!=obj.get("updated_at")):
        raise Held("EXAMS_CONCEPT_OWNER_COMMENT_REJECTED")
    try:made=dt.datetime.fromisoformat(obj["created_at"].replace("Z","+00:00"))
    except (ValueError,AttributeError,TypeError,KeyError):raise Held("EXAMS_CONCEPT_COMMENT_TIME_REJECTED") from None
    if made.tzinfo is None or made.astimezone(TZ).date()!=DAY or not dt.timedelta(0)<=now-made<=dt.timedelta(minutes=45):
        raise Held("EXAMS_CONCEPT_COMMENT_TIME_REJECTED")
    return obj["id"]

def issue_fields(obj):
    if (not isinstance(obj,dict) or obj.get("id")!=ISSUE_ID or obj.get("number")!=ISSUE
        or obj.get("locked") is not True or obj.get("state")!="open" or obj.get("pull_request") is not None
        or obj.get("user",{}).get("id")!=int(OWNER_ID)):
        raise Held("EXAMS_CONCEPT_ISSUE_REJECTED")

def authorize(now,env,payload):
    if (env.get("GITHUB_REPOSITORY")!=REPO or env.get("GITHUB_REPOSITORY_ID")!=REPO_ID
        or env.get("GITHUB_REF")!="refs/heads/main" or env.get("GITHUB_WORKFLOW_REF")!=WORKFLOW
        or env.get("GITHUB_RUN_ATTEMPT")!="1" or env.get("GITHUB_ACTOR_ID")!=OWNER_ID
        or env.get("GITHUB_EVENT_NAME")!="issue_comment" or not re.fullmatch(r"[1-9][0-9]*",env.get("GITHUB_RUN_ID",""))
        or payload.get("action")!="created" or payload.get("sender",{}).get("id")!=int(OWNER_ID)
        or payload.get("repository",{}).get("id")!=int(REPO_ID) or payload.get("repository",{}).get("full_name")!=REPO
        or now.astimezone(TZ).date()!=DAY or now.astimezone(TZ).hour<6):
        raise Held("EXAMS_CONCEPT_EVENT_REJECTED")
    issue_fields(payload.get("issue"))
    cid=comment_fields(payload.get("comment"),now)
    return env["GITHUB_RUN_ID"],cid

def read_live(path):
    token=os.environ.get("EXAMS_PREVIEW_READ_TOKEN","")
    if not token:raise Held("EXAMS_CONCEPT_LIVE_TOKEN_MISSING")
    url=f"https://api.github.com/repos/{REPO}/{path}"
    try:
        request=urllib.request.Request(url,headers={"Authorization":f"Bearer {token}","Accept":"application/vnd.github+json","User-Agent":"JustMockAI-held-preview"})
        with urllib.request.build_opener(_NoRedirect()).open(request,timeout=15) as response:
            if response.status!=200:raise Held("EXAMS_CONCEPT_LIVE_READ_FAILED")
            return json.loads(response.read(200000))
    except Exception:raise Held("EXAMS_CONCEPT_LIVE_READ_FAILED") from None

class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None

def live_auth(require_key=False):
    now=dt.datetime.now(dt.timezone.utc)
    runid,cid=authorize(now,os.environ,json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text()))
    owner_reference=proof(now)
    head=morning.current_main()
    issue_fields(read_live(f"issues/{ISSUE}"))
    fresh=read_live(f"issues/comments/{cid}")
    if comment_fields(fresh,now)!=cid or fresh.get("issue_url")!=f"https://api.github.com/repos/{REPO}/issues/{ISSUE}":
        raise Held("EXAMS_CONCEPT_LIVE_COMMENT_CHANGED")
    morning.existing_slot("exams")
    if any(name in os.environ for name in ("GEMINI_API_KEY","MORNING_NURSING_KEY","HEART_NURSING_KEY","NURSING_GEMINI_API_KEY")):
        raise Held("EXAMS_CONCEPT_SIBLING_KEY_REJECTED")
    if require_key:
        key=os.environ.get("EXAMS_PREVIEW_KEY","")
        if len(key)<20 or key.strip()!=key or any(c.isspace() for c in key):raise Held("EXAMS_CONCEPT_KEY_MISSING")
    return runid,cid,head,owner_reference

def reservation_empty():
    if morning.git("ls-remote","--heads","origin",RESERVATION):raise Held("EXAMS_CONCEPT_ALREADY_RESERVED_NO_RETRY")

def reserve(count,auth):
    if count!=1 or live_auth(True)!=auth:raise Held("EXAMS_CONCEPT_RESERVATION_AUTH_CHANGED")
    reservation_empty()
    runid,cid,head,owner_reference=auth
    receipt={"schema":1,"status":"reserved-do-not-replay","preview_only":True,"nominal":NOMINAL,"account":"exams",
        "provider_day":PROVIDER_DAY.isoformat(),"model":MODEL,"voice":VOICE,"calls":1,"run_id":runid,"comment_id":cid,
        "source_head":head,"source_id":SOURCE_ID,"manifest_sha256":MANIFEST_SHA,"transcript_sha256":TRANSCRIPT_SHA,
        "owner_reference":owner_reference,"remaining_verified":False,"created_utc":dt.datetime.now(dt.timezone.utc).isoformat()}
    blob=morning.git("hash-object","-w","--stdin",stdin=(json.dumps(receipt,sort_keys=True)+"\n").encode())
    tree=morning.git("mktree",stdin=f"100644 blob {blob}\treceipt.json\n".encode())
    commit=morning.git("-c","user.name=JustMockAI preview gate","-c","user.email=actions@users.noreply.github.com","commit-tree",tree,"-m","Reserve one Exams Narmada Kore preview attempt")
    morning.git("push",f"--force-with-lease={RESERVATION}:","origin",f"{commit}:{RESERVATION}")
    if morning.git("ls-remote","--heads","origin",RESERVATION).split()[:1]!=[commit] or live_auth(True)!=auth:
        raise Held("EXAMS_CONCEPT_RESERVATION_READBACK_FAILED")
    return True

@contextmanager
def concept_timing():
    # Narrow process-local use of the proven renderer/compositor. The existing
    # five visual fixtures remain pinned by morning.exact_manifest().
    old_words=morning.WORDS["exams"];old_hash=morning.TRANSCRIPT["exams"]
    try:
        morning.WORDS["exams"]=WORDS;morning.TRANSCRIPT["exams"]=TRANSCRIPT_SHA
        yield
    finally:
        morning.WORDS["exams"]=old_words;morning.TRANSCRIPT["exams"]=old_hash

def compose(m,frame,raw,out):
    with concept_timing():receipt=morning.compose("exams",m,frame,raw,out)
    receipt.update({"concept_manifest_sha256":MANIFEST_SHA,"source_id":SOURCE_ID,"transcript_sha256":TRANSCRIPT_SHA,
        "visual_kind":"original projected 3D schematic terrain; not map or geospatial data","complete_mcq":False,
        "status":"HELD REVIEW ONLY — no automatic publication; actual speech/scene alignment and audio approval required"})
    return receipt

def render(mode):
    auth=live_auth(True) if mode=="render" else None
    if auth:reservation_empty()
    m=exact_concept()
    with tempfile.TemporaryDirectory() as td:
        original,frame,stills=morning.preflight("exams",Path(td))
        exact_concept(original)
        if mode=="preflight":return
        if mode=="synthetic":
            import array,io,math,wave
            fake=io.BytesIO();rate=24000
            with wave.open(fake,"wb") as w:
                w.setnchannels(1);w.setsampwidth(2);w.setframerate(rate)
                w.writeframes(array.array("h",(int(2000*math.sin(2*math.pi*220*t/rate)) for t in range(rate*20))).tobytes())
            receipt=compose(m,frame,fake.getvalue(),Path(td)/"synthetic-review")
            assert receipt["complete_mcq"] is False and receipt["transcript_sha256"]==TRANSCRIPT_SHA
            print("Complete synthetic-only media decode passed; no speech/provider.");return
        if live_auth(True)!=auth:raise Held("EXAMS_CONCEPT_AUTH_CHANGED")
        from social_voice.narration import SpeechPhase,VoiceClient
        client=VoiceClient(os.environ["EXAMS_PREVIEW_KEY"],free_tier_confirmed=True,call_limit=1,reserve_calls=lambda n:reserve(n,auth))
        phase=SpeechPhase(m["transcript"],stills,"hi",weights=WORDS)
        raw,=client.generate_many((phase,))
        out=ROOT/"exams-narmada-review-artifact"
        receipt=compose(m,frame,raw,out)
        receipt.update({"requests":client.attempted,"model":MODEL,"voice":VOICE,"run_id":auth[0],"remaining_verified":False})
        (out/"receipt.json").write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+"\n")
        print("Actual Kore preview retained; no publication.")

def main():
    parser=argparse.ArgumentParser();parser.add_argument("mode",choices=("gate","preflight","synthetic","render"))
    args=parser.parse_args()
    if args.mode=="gate":
        live_auth();reservation_empty();exact_concept()
        with open(os.environ["GITHUB_OUTPUT"],"a") as f:f.write("authorized=true\n")
        return
    render(args.mode)

if __name__=="__main__":
    try:main()
    except (Held,morning.PreviewError) as exc:print(str(exc),file=sys.stderr);sys.exit(1)
    except BaseException:print("EXAMS_CONCEPT_PREVIEW_HELD_NO_RETRY",file=sys.stderr);sys.exit(1)
