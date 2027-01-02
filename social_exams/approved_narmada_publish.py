"""One owner-authorized, hash-pinned pre-rendered SSC Narmada Reel. Never generates content."""
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import sys
from urllib import request
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"social_carousel"))
REPOSITORY="lazyinvestor1209/aiims-norcet-staff-nurse-resources"
REPOSITORY_ID=1471139370
OWNER_ID=360935507
OWNER="lazyinvestor1209"
WORKFLOW="approved-exams-narmada-20270102.yml"
ISSUE=886
COMMAND="approved-narmada-reel-2027-01-02"
KEY="2027-01-02-0600"
NOMINAL="2027-01-02-06"
ALIASES=(KEY,"2027-01-02-0630",NOMINAL,"2027-01-02-manual-exams-approved-narmada")
PREVIEW_REF="refs/heads/preview-voice-reservations/2027-01-02-06/exams"
DAY=dt.date(2027,1,2)
TZ=ZoneInfo("Asia/Kolkata")
# Immutable, reviewed final MP4 receipt fields must be filled after actual speech/visual QA.
# No source/output references supplied by workflow input or event.
APPROVED=True
ASSET_COMMIT="14cdc22bf8adca5fe6208372692f436202430b9f"
ASSET_SHA="475d5a3a4bb88a7ecf3494f2e65529c4819c05f6b78f6bbd687e3ff0d05b1845"
ASSET_SIZE=1560024
ASSET_URL=f"https://raw.githubusercontent.com/{REPOSITORY}/{ASSET_COMMIT}/reel.mp4"
PREVIEW_RUN="53230984128"
QA_RECEIPT_SHA="e3d3cbaa1fbb779f721276d137d9f55229058a5f7f0c31743bc6337e16acec78"
PREVIEW_RESERVATION_COMMIT="ae7490c5c72af003043d46f8a519053cf9b5352b"
PREVIEW_RESERVATION_SHA="f60ef378c82eec24b3f4478b625a1c610028a3fd73b87958d859027cbe3a9292"
PREVIEW_HEAD="e4653b4a4b2235c4efe0c1c2e9cdb61dae1f3210"
RAW_AUDIO_SHA="7132a32d94345d14f276e87b95538de4b856107cd5937da1f698692fcf3af535"
SOURCE_VIDEO_SHA="1365b516fe6c5749c18a560e35c94887563948b166c257d8e17f7db03cc621b0"
API_VERSION="v27.0"
SOURCE="https://cwc.gov.in/sites/default/files/volume-3.pdf#page=118"
CONTENT_ID="exams.geo.narmada-rift-westflow-concept-20270102-v1"
MANIFEST_SHA="f78e31bedd55480189ee2f902936b6a9da93080b65f907c6806d6dd316fe6aa6"
TRANSCRIPT_SHA="e7bd4b6434131b0b26df97d508b730428d055fa649d244f3e9f3f04fa73835ac"
# Final caption needs independent content/rights review alongside the exact MP4.
CAPTION="""नर्मदा पश्चिम की ओर क्यों बहती है? 🌊

अमरकंटक से निकलकर नर्मदा विंध्य और सतपुड़ा के बीच रिफ्ट घाटी से पश्चिम की ओर बहती है। Exam tip: नर्मदा और ताप्ती दोनों पश्चिमवाहिनी नदियाँ हैं। Revision के लिए save करो!

यह एक original terrain schematic है, नक्शा नहीं।
Source: CWC https://cwc.gov.in/sites/default/files/volume-3.pdf#page=118
AI-generated narration and original educational animation.
#SSC #RRB #IndianGeography #GeneralKnowledge #JustMockAI"""
def verify_approved():
    if (APPROVED is not True or not re.fullmatch(r"[0-9a-f]{40}",ASSET_COMMIT)
            or not re.fullmatch(r"[0-9a-f]{64}",ASSET_SHA)
            or not 1 <= ASSET_SIZE <= 100000000
            or not re.fullmatch(r"[1-9][0-9]*",PREVIEW_RUN)
            or any(not re.fullmatch(r"[0-9a-f]{64}",x) for x in (QA_RECEIPT_SHA,PREVIEW_RESERVATION_SHA,RAW_AUDIO_SHA,SOURCE_VIDEO_SHA))
            or any(not re.fullmatch(r"[0-9a-f]{40}",x) for x in (PREVIEW_RESERVATION_COMMIT,PREVIEW_HEAD))
            or not SOURCE.startswith("https://")
            or "AI-generated narration and original educational animation." not in CAPTION):
        raise ValueError("Narmada actual artifact review not admitted.")

def obj(x):
    return x if isinstance(x,dict) else {}

def validate_event(payload,now,env,*,initial=True):
    repo=obj(payload.get("repository")); issue=obj(payload.get("issue"))
    comment=obj(payload.get("comment")); user=obj(comment.get("user"))
    sender=obj(payload.get("sender")); run_id=env.get("GITHUB_RUN_ID","")
    if (env.get("GITHUB_EVENT_NAME")!="issue_comment" or env.get("GITHUB_REF")!="refs/heads/main"
        or env.get("GITHUB_REPOSITORY")!=REPOSITORY or env.get("GITHUB_REPOSITORY_ID")!=str(REPOSITORY_ID)
        or env.get("GITHUB_RUN_ATTEMPT")!="1" or env.get("GITHUB_ACTOR_ID")!=str(OWNER_ID)
        or env.get("GITHUB_WORKFLOW_REF")!=f"{REPOSITORY}/.github/workflows/{WORKFLOW}@refs/heads/main"
        or not re.fullmatch(r"[1-9][0-9]*",run_id)):
        raise ValueError("Narmada workflow context rejected.")
    if (payload.get("action")!="created" or repo.get("id")!=REPOSITORY_ID or repo.get("full_name")!=REPOSITORY
        or repo.get("default_branch")!="main" or obj(repo.get("owner")).get("id")!=OWNER_ID
        or issue.get("number")!=ISSUE or issue.get("locked") is not True or issue.get("state")!="open"
        or "pull_request" in issue or sender.get("id")!=OWNER_ID or user.get("id")!=OWNER_ID
        or sender.get("login")!=OWNER or user.get("login")!=OWNER or comment.get("author_association")!="OWNER"
        or comment.get("body")!=COMMAND or type(comment.get("id")) is not int or comment["id"]<=0):
        raise ValueError("Narmada owner command rejected.")
    stamp=comment.get("created_at")
    if not isinstance(stamp,str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z",stamp) or comment.get("updated_at")!=stamp:
        raise ValueError("Narmada comment must be fresh and unchanged.")
    created=dt.datetime.fromisoformat(stamp[:-1]+"+00:00")
    if now.astimezone(TZ).date()!=DAY or now.astimezone(TZ).hour<6 or created.astimezone(TZ).date()!=DAY or created.astimezone(TZ).hour<6 or not dt.timedelta(0)<=now-created<=dt.timedelta(minutes=30 if initial else 60):
        raise ValueError("Narmada owner command expired.")
    return (comment["id"],run_id,stamp)

def validate_live(event,comment,issue):
    from_id,_,stamp=event
    user=obj(comment.get("user"))
    if (comment.get("id")!=from_id or comment.get("issue_url")!=f"https://api.github.com/repos/{REPOSITORY}/issues/{ISSUE}"
        or comment.get("body")!=COMMAND or comment.get("created_at")!=stamp or comment.get("updated_at")!=stamp
        or user.get("id")!=OWNER_ID or user.get("login")!=OWNER or comment.get("author_association")!="OWNER"
        or issue.get("number")!=ISSUE or issue.get("locked") is not True or issue.get("state")!="open" or "pull_request" in issue):
        raise ValueError("Narmada command authorization changed.")

def authorize(*,initial=True):
    if os.environ.get("EXAMS_IG_PUBLISH_ENABLED")!="true" or os.environ.get("EXAMS_IG_TOKEN_SOURCE")!="dedicated":
        raise ValueError("Exams publication paused or token not dedicated.")
    verify_approved()
    from manual_publish_event import _read_manual_json
    event=validate_event(json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text()),dt.datetime.now(TZ),os.environ,initial=initial)
    token=os.environ.get("NARMADA_READ_TOKEN","")
    if not token or any(c.isspace() for c in token):raise ValueError("Narmada gate read token unavailable.")
    validate_live(event,_read_manual_json(f"/issues/comments/{event[0]}",token),_read_manual_json(f"/issues/{ISSUE}",token))
    return event

def verify_asset(opener):
    digest=hashlib.sha256();length=0
    with opener.open(request.Request(ASSET_URL,method="GET"),timeout=30) as response:
        if response.status!=200 or response.geturl()!=ASSET_URL or response.headers.get("Content-Type","").split(";")[0].lower() not in ("video/mp4","application/octet-stream"):
            raise RuntimeError("Approved Narmada asset unavailable.")
        while True:
            buf=response.read(128*1024)
            if not buf:break
            length+=len(buf)
            if length>ASSET_SIZE:raise RuntimeError("Approved Narmada asset size mismatch.")
            digest.update(buf)
    if length!=ASSET_SIZE or digest.hexdigest()!=ASSET_SHA:raise RuntimeError("Approved Narmada asset mismatch.")

def pinned_json(opener,commit,name,digest):
    url=f"https://raw.githubusercontent.com/{REPOSITORY}/{commit}/{name}"
    with opener.open(request.Request(url,method="GET"),timeout=20) as response:
        if response.status!=200 or response.geturl()!=url:raise RuntimeError("Narmada evidence unavailable.")
        raw=response.read(64001)
    if len(raw)>64000 or hashlib.sha256(raw).hexdigest()!=digest:raise RuntimeError("Narmada evidence hash mismatch.")
    def pairs(xs):
        d={}
        for k,v in xs:
            if k in d:raise ValueError("Duplicate evidence key.")
            d[k]=v
        return d
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda _:(_ for _ in ()).throw(ValueError("Nonfinite evidence.")))

def verify_review_evidence(opener):
    qa=pinned_json(opener,ASSET_COMMIT,"qa-receipt.json",QA_RECEIPT_SHA)
    final=qa.get("final",{})
    if (qa.get("account")!="exams" or qa.get("provider_run")!=PREVIEW_RUN or qa.get("model")!="gemini-3.8-flash-lite-tts"
        or qa.get("voice_pin")!="Kore" or type(qa.get("calls")) is not int or qa["calls"]!=1
        or qa.get("source_id")!=CONTENT_ID or qa.get("transcript_sha256")!=TRANSCRIPT_SHA
        or qa.get("raw_narration_sha256")!=RAW_AUDIO_SHA or qa.get("original",{}).get("sha256")!=SOURCE_VIDEO_SHA
        or qa.get("actual_visual_reviewed") is not True or qa.get("actual_audio_listened") is not False
        or qa.get("music") is not False or not qa.get("asr",{}).get("segments")
        or final.get("sha256")!=ASSET_SHA or final.get("bytes")!=ASSET_SIZE or final.get("decode")!="PASS"
        or final.get("black_segments")!=[] or final.get("frames")!=1223
        or final.get("video")!=[1080,1920,"h264","30/1","yuv420p"]
        or final.get("audio")[:3]!=["aac","48000",2]
        or type(final.get("seconds")) not in (int,float) or abs(final["seconds"]-40.766667)>.05):
        raise RuntimeError("Narmada actual media/ASR review not exact.")
    res=pinned_json(opener,PREVIEW_RESERVATION_COMMIT,"receipt.json",PREVIEW_RESERVATION_SHA)
    required={"schema":1,"status":"reserved-do-not-replay","preview_only":True,"nominal":NOMINAL,"account":"exams",
        "provider_day":"2027-01-01","model":"gemini-3.8-flash-lite-tts","voice":"Kore","calls":1,
        "run_id":PREVIEW_RUN,"source_head":PREVIEW_HEAD,"source_id":CONTENT_ID,"transcript_sha256":TRANSCRIPT_SHA,
        "manifest_sha256":MANIFEST_SHA,"remaining_verified":False}
    if any(res.get(k)!=v for k,v in required.items()) or type(res.get("calls")) is not int:
        raise RuntimeError("Narmada one-call reservation is not exact.")

def check_reservation_ref(p):
    if p.run_git(p.ROOT,"ls-remote","--heads","origin",PREVIEW_REF).split()[:1]!=[PREVIEW_RESERVATION_COMMIT]:
        raise RuntimeError("Narmada immutable preview reservation changed.")

def slot_empty(state):
    return not any(k in state.get("slots",{}) for k in ALIASES)

def create_container(api,user):
    # Official v27 IGUser /media lists is_ai_generated; no retry or omission
    # on refused label. A JSON HTTP success is container acceptance only.
    result=api.call(user+"/media",{"media_type":"REELS","video_url":ASSET_URL,"caption":CAPTION,
            "share_to_feed":"true","is_ai_generated":"true"},True)
    cid=str(result.get("id",""))
    if not re.fullmatch(r"[1-9][0-9]*",cid):raise RuntimeError("Invalid Narmada Reel container.")
    api.wait_ready(cid)
    return cid

def publish_once():
    event=authorize()
    import publish as p
    token=os.environ.get("EXAMS_META_TOKEN","")
    # Explicitly pin only this reviewed one-off route to v27. No variable
    # mutation, no substitution of a different account, no TTS invocation.
    user_id=p.configured_exams_user_id()
    api=p.ExamsMeta(token,API_VERSION,user_id)
    p.current_main(p.ROOT)
    state=p.State(p.ROOT)
    try:
        if not slot_empty(state.data):
            print("Approved Narmada key already occupied; never resend.");return
        if any(e.get("content_id")==CONTENT_ID or e.get("asset_sha256")==ASSET_SHA or e.get("approved_asset_sha256")==ASSET_SHA or
                (isinstance(e.get("asset_sha256"),dict) and ASSET_SHA in e["asset_sha256"].values())
                for e in state.data["slots"].values()):
            raise RuntimeError("Approved asset already covered by existing ledger.")
        if p.verify_account(api)!=user_id or api.verified_username!="justmockai.exams":
            raise RuntimeError("Require exact current JustMockAI Exams account.")
        check_reservation_ref(p)
        opener=request.build_opener(p.NoRedirect())
        verify_asset(opener)
        verify_review_evidence(opener)
        if authorize(initial=False)!=event:raise RuntimeError("Narmada authorization changed.")
        p.current_main(p.ROOT)
        check_reservation_ref(p)
        entry={"status":"reserved","kind":"concept_reel","trigger":"owner_approved_prerendered_nominal",
               "owner_comment_id":event[0],"workflow_run":event[1],"approved_asset_sha256":ASSET_SHA,
               "approved_preview_run":PREVIEW_RUN,"review_receipt_sha256":QA_RECEIPT_SHA,
               "content_id":CONTENT_ID,"manifest_sha256":MANIFEST_SHA,"transcript_sha256":TRANSCRIPT_SHA,
               "asset_commit":ASSET_COMMIT,"source":SOURCE,"voice":"Kore","ai_disclosure_requested":True,
               "nominal_slot":True,"nominal":NOMINAL,"publishing_source":"owner_approved_prerendered_nominal","preview_reservation_commit":PREVIEW_RESERVATION_COMMIT,"preview_reservation_sha256":PREVIEW_RESERVATION_SHA,"permalink_verified":False}
        state.data["slots"][KEY]=entry
        state.save("Reserve one-time approved Narmada Reel "+KEY)
        # Any failure after reservation holds the account for reconciliation.
        # Do not delete a reservation or retry a possibly accepted API call.
        cid=create_container(api,user_id)
        if p.verify_account(api,user_id,"justmockai.exams")!=user_id or authorize(initial=False)!=event:
            raise RuntimeError("Narmada authorization changed before publish intent.")
        p.current_main(p.ROOT)
        check_reservation_ref(p)
        entry.update(status="publishing",creation_id=cid)
        state.save("Record approved Narmada publish intent "+KEY)
        p.current_main(p.ROOT)
        if authorize(initial=False)!=event:raise RuntimeError("Narmada authorization changed after intent.")
        check_reservation_ref(p)
        mid=api.publish(user_id,cid)
        entry.update(status="published",media_id=mid)
        state.save("Record confirmed approved Narmada media "+KEY)
        link=p.verified_reel_permalink(api,user_id,mid)
        entry.update(permalink=link,permalink_verified=True,verified_at=dt.datetime.now(dt.timezone.utc).isoformat())
        state.save("Verify approved Narmada Reel permalink "+KEY)
        print("Verified approved Narmada Reel:",link,flush=True)
    finally:state.close()

if __name__=="__main__":
    if sys.argv[1:]==["--gate"]:
        authorize()
        with Path(os.environ["GITHUB_OUTPUT"]).open("a",encoding="utf-8") as out:out.write("authorized=true\n")
    elif sys.argv[1:]==["--publish"]:
        publish_once()
    else: raise SystemExit("Explicit gate or publish required.")
