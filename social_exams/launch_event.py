"""One-time, owner-authorized inaugural Exams upload and real scheduled test.
The scheduled test is eligible >= 600 seconds after verified first publication.
No changes to the normal four-slot schedule. All validity windows expire.
"""
import datetime as dt
import json
import os
from pathlib import Path
import re
import sys
from zoneinfo import ZoneInfo
import publish as p

UTC=dt.timezone.utc
TZ=ZoneInfo("Asia/Kolkata")
REPO=p.REPOSITORY
REPO_ID=p.REPOSITORY_ID
OWNER_ID=360935507
OWNER_LOGIN="lazyinvestor1209"
ISSUE=862
WORKFLOW_REF=REPO+"/.github/workflows/sarkaripe-exams-launch-test.yml@refs/heads/main"
COMMAND="exams-launch-and-test 2026-12-29"
CRON="*/5 19-20 28 12 *"
START=dt.datetime(2026,12,28,19,0,tzinfo=UTC)
END=dt.datetime(2026,12,28,21,0,tzinfo=UTC)
DAY="2026-12-29"
FIRST=DAY+"-0001"
SECOND=DAY+"-0002"
FIRST_TRIGGER="launch_now"
SECOND_TRIGGER="launch_scheduled_test"

def validate(payload,now,env):
    event=env.get("GITHUB_EVENT_NAME")
    if (not START<=now.astimezone(UTC)<END or event not in ("issue_comment","schedule")
        or env.get("GITHUB_REF")!="refs/heads/main" or env.get("GITHUB_REPOSITORY")!=REPO
        or env.get("GITHUB_REPOSITORY_ID")!=REPO_ID or env.get("GITHUB_REPOSITORY_OWNER_ID")!=str(OWNER_ID)
        or env.get("GITHUB_WORKFLOW_REF")!=WORKFLOW_REF or env.get("GITHUB_RUN_ATTEMPT")!="1"
        or not re.fullmatch(r"[1-9][0-9]*",env.get("GITHUB_RUN_ID",""))):
        raise ValueError("One-time Exams launch context rejected.")
    repo=payload.get("repository")
    if repo is not None and (not isinstance(repo,dict) or repo.get("full_name")!=REPO or str(repo.get("id"))!=REPO_ID or repo.get("fork") is not False or repo.get("default_branch")!="main" or repo.get("owner",{}).get("id")!=OWNER_ID):
        raise ValueError("One-time Exams repository rejected.")
    if event=="schedule":
        if payload.get("schedule")!=CRON:raise ValueError("Unexpected launch test cron.")
        return "scheduled",SECOND,14
    issue=payload.get("issue",{});comment=payload.get("comment",{})
    sender=payload.get("sender",{});user=comment.get("user",{})
    if (repo is None or payload.get("action")!="created" or issue.get("number")!=ISSUE
        or issue.get("state")!="open" or issue.get("locked") is not True or "pull_request" in issue
        or sender.get("id")!=OWNER_ID or user.get("id")!=OWNER_ID or sender.get("login")!=OWNER_LOGIN
        or user.get("login")!=OWNER_LOGIN or comment.get("author_association")!="OWNER"
        or type(comment.get("id")) is not int or comment["id"]<=0 or comment.get("body")!=COMMAND):
        raise ValueError("Owner launch command rejected.")
    created=comment.get("created_at")
    if not isinstance(created,str) or comment.get("updated_at")!=created:
        raise ValueError("Edited command rejected.")
    then=dt.datetime.fromisoformat(created.replace("Z","+00:00"))
    if not 0<=(now-then).total_seconds()<=1200:
        raise ValueError("Launch command expired.")
    return "first",FIRST,6

def permitted(phase,data,now):
    if not START<=now.astimezone(UTC)<END:return False
    if phase=="first":return True  # live() rejects existing first slot, even on replay
    first=data.get("slots",{}).get(FIRST)
    if (not isinstance(first,dict) or first.get("trigger")!=FIRST_TRIGGER or first.get("kind")!="carousel"
        or first.get("status")!="published" or first.get("permalink_verified") is not True
        or not re.fullmatch(r"https://(?:www\.)?instagram\.com/p/[A-Za-z0-9_-]+/?",first.get("permalink",""))):
        return False
    try:verified=dt.datetime.fromisoformat(first["verified_at"]);elapsed=(now-verified).total_seconds()
    except (KeyError,TypeError,ValueError):return False
    # First eligible real GitHub cron tick at least ten minutes later;
    # a late/suspended scheduler may miss this bounded validation window.
    return 600<=elapsed<=3600

def event(now):
    with Path(os.environ["GITHUB_EVENT_PATH"]).open(encoding="utf-8") as f:
        return validate(json.load(f),now,os.environ)

def auth(now):
    phase,slot,hour=event(now)
    if os.environ.get("EXAMS_LAUNCH_PHASE")!=phase or os.environ.get("EXAMS_IG_PUBLISH_ENABLED")!="true" or os.environ.get("EXAMS_IG_TOKEN_SOURCE")!="dedicated":
        raise ValueError("One-time Exams publishing disabled or wrong phase.")
    return slot,hour

def probe(now):
    phase,slot,hour=event(now)
    ready=False
    p.current_main(p.ROOT)
    # Read exact durable state only; no token, media or state mutation.
    if not p.run_git(p.ROOT,"ls-remote","--heads","origin","refs/heads/"+p.STATE_BRANCH):
        ready=phase=="first"
    else:
        state=p.State(p.ROOT)
        try:ready=slot not in state.data["slots"] and permitted(phase,state.data,now)
        finally:state.close()
    with Path(os.environ["GITHUB_OUTPUT"]).open("a",encoding="utf-8") as f:
        f.write("authorized="+("true" if ready else "false")+"\nphase="+phase+"\n")
    print("EXAMS_LAUNCH_GATE_"+("READY" if ready else "WAIT_OR_ALREADY_DONE"))

def main():
    now=dt.datetime.now(TZ)
    if sys.argv[1:]==["probe"]:probe(now)
    elif sys.argv[1:]==["publish"]:
        phase,_,_=event(now)
        p.live(authorize_fn=auth,gate=lambda data,at:permitted(phase,data,at),
               trigger=FIRST_TRIGGER if phase=="first" else SECOND_TRIGGER)
    else:raise ValueError("Invalid launch mode.")
if __name__=="__main__":
    try:main()
    except Exception:
        print("Exams launch stopped safely; inspect authorization, current main, verified state and quota. No automatic retry.",file=sys.stderr)
        sys.exit(1)
