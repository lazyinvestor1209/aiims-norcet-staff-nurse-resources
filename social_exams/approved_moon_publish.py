"""One owner-authorized, hash-pinned pre-rendered SSC Moon Reel. Never generates content."""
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
WORKFLOW="approved-exams-moon-20270101.yml"
ISSUE=886
COMMAND="approved-moon-reel-2027-01-01-retry1"
# Original attempt was independently reviewed: Python import raised
# FileNotFoundError(inkscape) before creating Meta client or opening state.
# Only this single new explicit owner command may retry that proven no-send.
FAILED_RUN_ID=53162086630
FAILED_JOB_ID=164624787680
FAILED_OWNER_COMMENT_ID=8284904077
FAILED_HEAD="8bab020b6ec19e32e47b10f4c30d1d91bb2d2a64"
FAILED_COMPLETED="2027-01-01T15:56:56Z"
KEY="2027-01-01-manual-exams-approved-moon"
DAY=dt.date(2027,1,1)
TZ=ZoneInfo("Asia/Kolkata")
ASSET_COMMIT="42849e92559604de2afd92c49bcdaf5584c3a668"
ASSET_SHA="03a02049aa76fe81dba1b0d048cdb1c6e6a4b83a7ebe071227ff756577fc8e28"
ASSET_SIZE=4045500
ASSET_URL=f"https://raw.githubusercontent.com/{REPOSITORY}/{ASSET_COMMIT}/reel.mp4"
API_VERSION="v27.0"
SOURCE="https://science.nasa.gov/moon/moon-phases/"
CAPTION="""चाँद अपना आकार नहीं बदलता! 🌙

पृथ्वी से हमें उसका रोशन हिस्सा अलग-अलग दिखता है। SSC और Railway के लिए इस आसान science concept को याद रखें।

Source: NASA Moon Phases
AI-generated narration and original educational animation.
#SSC #RailwayExam #GeneralScience #MoonPhases #JustMockAI"""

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
        raise ValueError("Moon workflow context rejected.")
    if (payload.get("action")!="created" or repo.get("id")!=REPOSITORY_ID or repo.get("full_name")!=REPOSITORY
        or repo.get("default_branch")!="main" or obj(repo.get("owner")).get("id")!=OWNER_ID
        or issue.get("number")!=ISSUE or issue.get("locked") is not True or issue.get("state")!="open"
        or "pull_request" in issue or sender.get("id")!=OWNER_ID or user.get("id")!=OWNER_ID
        or sender.get("login")!=OWNER or user.get("login")!=OWNER or comment.get("author_association")!="OWNER"
        or comment.get("body")!=COMMAND or type(comment.get("id")) is not int or comment["id"]<=0):
        raise ValueError("Moon owner command rejected.")
    stamp=comment.get("created_at")
    if not isinstance(stamp,str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z",stamp) or comment.get("updated_at")!=stamp:
        raise ValueError("Moon comment must be fresh and unchanged.")
    created=dt.datetime.fromisoformat(stamp[:-1]+"+00:00")
    if comment["id"]==FAILED_OWNER_COMMENT_ID or created<=dt.datetime.fromisoformat(FAILED_COMPLETED[:-1]+"+00:00"):
        raise ValueError("Retry must be a new owner command after the reviewed no-send run.")
    if now.astimezone(TZ).date()!=DAY or created.astimezone(TZ).date()!=DAY or not dt.timedelta(0)<=now-created<=dt.timedelta(minutes=30 if initial else 60):
        raise ValueError("Moon owner command expired.")
    return (comment["id"],run_id,stamp)

def validate_live(event,comment,issue):
    from_id,_,stamp=event
    user=obj(comment.get("user"))
    if (comment.get("id")!=from_id or comment.get("issue_url")!=f"https://api.github.com/repos/{REPOSITORY}/issues/{ISSUE}"
        or comment.get("body")!=COMMAND or comment.get("created_at")!=stamp or comment.get("updated_at")!=stamp
        or user.get("id")!=OWNER_ID or user.get("login")!=OWNER or comment.get("author_association")!="OWNER"
        or issue.get("number")!=ISSUE or issue.get("locked") is not True or issue.get("state")!="open" or "pull_request" in issue):
        raise ValueError("Moon command authorization changed.")

def validate_failed_predecessor(run,jobs):
    # Metadata is a consistency check of the exact independently inspected
    # immutable failure, not a general proof that a failed Action did not post.
    # Never accept a different, rerun, active, or successful prior attempt.
    if (run.get("id")!=FAILED_RUN_ID or run.get("head_sha")!=FAILED_HEAD
        or run.get("head_branch")!="main" or run.get("event")!="issue_comment"
        or run.get("run_attempt")!=1 or run.get("status")!="completed" or run.get("conclusion")!="failure"
        or run.get("display_title")!=f"Owner approved Moon comment {FAILED_OWNER_COMMENT_ID}"
        or run.get("path")!=f".github/workflows/{WORKFLOW}"
        or obj(run.get("repository")).get("id")!=REPOSITORY_ID
        or obj(run.get("actor")).get("id")!=OWNER_ID):
        raise ValueError("Reviewed original Moon failure not confirmed.")
    records=jobs.get("jobs")
    if not isinstance(records,list) or jobs.get("total_count")!=len(records):
        raise ValueError("Original Moon jobs incomplete.")
    matches=[j for j in records if isinstance(j,dict) and j.get("name")=="publish"]
    if len(matches)!=1:
        raise ValueError("Original Moon failed job not unique.")
    job=matches[0]
    steps=job.get("steps",[])
    if (job.get("id")!=FAILED_JOB_ID or job.get("run_id")!=FAILED_RUN_ID
        or job.get("status")!="completed" or job.get("conclusion")!="failure"
        or not any(isinstance(step,dict) and step.get("name")=="Publish exact approved asset with current Meta disclosure"
                   and step.get("status")=="completed" and step.get("conclusion")=="failure" for step in steps)):
        raise ValueError("Reviewed original Moon publish failure not confirmed.")

def authorize(*,initial=True):
    if os.environ.get("EXAMS_IG_PUBLISH_ENABLED")!="true" or os.environ.get("EXAMS_IG_TOKEN_SOURCE")!="dedicated":
        raise ValueError("Exams publication paused or token not dedicated.")
    from manual_publish_event import _read_manual_json
    event=validate_event(json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text()),dt.datetime.now(TZ),os.environ,initial=initial)
    token=os.environ.get("MOON_READ_TOKEN","")
    if not token or any(c.isspace() for c in token):raise ValueError("Moon gate read token unavailable.")
    validate_live(event,_read_manual_json(f"/issues/comments/{event[0]}",token),_read_manual_json(f"/issues/{ISSUE}",token))
    validate_failed_predecessor(_read_manual_json(f"/actions/runs/{FAILED_RUN_ID}",token),
                                _read_manual_json(f"/actions/runs/{FAILED_RUN_ID}/jobs?filter=latest&per_page=100",token))
    return event

def verify_asset(opener):
    digest=hashlib.sha256();length=0
    with opener.open(request.Request(ASSET_URL,method="GET"),timeout=30) as response:
        if response.status!=200 or response.geturl()!=ASSET_URL or response.headers.get("Content-Type","").split(";")[0].lower() not in ("video/mp4","application/octet-stream"):
            raise RuntimeError("Approved Moon asset unavailable.")
        while True:
            buf=response.read(128*1024)
            if not buf:break
            length+=len(buf)
            if length>ASSET_SIZE:raise RuntimeError("Approved Moon asset size mismatch.")
            digest.update(buf)
    if length!=ASSET_SIZE or digest.hexdigest()!=ASSET_SHA:raise RuntimeError("Approved Moon asset mismatch.")

def create_container(api,user):
    # Official v27 IGUser /media lists is_ai_generated; no retry or omission
    # on refused label. A JSON HTTP success is container acceptance only.
    result=api.call(user+"/media",{"media_type":"REELS","video_url":ASSET_URL,"caption":CAPTION,
            "share_to_feed":"true","is_ai_generated":"true"},True)
    cid=str(result.get("id",""))
    if not re.fullmatch(r"[1-9][0-9]*",cid):raise RuntimeError("Invalid Moon Reel container.")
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
        if KEY in state.data["slots"]:
            print("Approved Moon key already occupied; never resend.");return
        if any(e.get("asset_sha256")==ASSET_SHA or e.get("approved_asset_sha256")==ASSET_SHA or
                (isinstance(e.get("asset_sha256"),dict) and ASSET_SHA in e["asset_sha256"].values())
                for e in state.data["slots"].values()):
            raise RuntimeError("Approved asset already covered by existing ledger.")
        if p.verify_account(api)!=user_id or api.verified_username!="justmockai.exams":
            raise RuntimeError("Require exact current JustMockAI Exams account.")
        verify_asset(request.build_opener(p.NoRedirect()))
        if authorize(initial=False)!=event:raise RuntimeError("Moon authorization changed.")
        p.current_main(p.ROOT)
        entry={"status":"reserved","kind":"concept_reel","trigger":"owner_approved_prerendered",
               "owner_comment_id":event[0],"workflow_run":event[1],"approved_asset_sha256":ASSET_SHA,
               "asset_commit":ASSET_COMMIT,"source":SOURCE,"voice":"Kore","ai_disclosure_requested":True,
               "nominal_slot":False,"permalink_verified":False}
        state.data["slots"][KEY]=entry
        state.save("Reserve one-time approved Moon Reel "+KEY)
        # Any failure after reservation holds the account for reconciliation.
        # Do not delete a reservation or retry a possibly accepted API call.
        cid=create_container(api,user_id)
        if p.verify_account(api,user_id,"justmockai.exams")!=user_id or authorize(initial=False)!=event:
            raise RuntimeError("Moon authorization changed before publish intent.")
        p.current_main(p.ROOT)
        entry.update(status="publishing",creation_id=cid)
        state.save("Record approved Moon publish intent "+KEY)
        p.current_main(p.ROOT)
        if authorize(initial=False)!=event:raise RuntimeError("Moon authorization changed after intent.")
        mid=api.publish(user_id,cid)
        entry.update(status="published",media_id=mid)
        state.save("Record confirmed approved Moon media "+KEY)
        link=p.verified_reel_permalink(api,user_id,mid)
        entry.update(permalink=link,permalink_verified=True,verified_at=dt.datetime.now(dt.timezone.utc).isoformat())
        state.save("Verify approved Moon Reel permalink "+KEY)
        print("Verified approved Moon Reel:",link,flush=True)
    finally:state.close()

if __name__=="__main__":
    if sys.argv[1:]==["--gate"]:
        authorize()
        with Path(os.environ["GITHUB_OUTPUT"]).open("a",encoding="utf-8") as out:out.write("authorized=true\n")
    elif sys.argv[1:]==["--publish"]:
        publish_once()
    else: raise SystemExit("Explicit gate or publish required.")
