"""Owner-only Exams recovery gate. No credentials, network, shell or external actions."""
import datetime as dt
import json
import os
import re
from pathlib import Path
from zoneinfo import ZoneInfo
from bank import slots_for

REPOSITORY="lazyinvestor1209/aiims-norcet-staff-nurse-resources"
REPOSITORY_ID=1471139370
OWNER_ID=360935507
OWNER_LOGIN="lazyinvestor1209"
ISSUE=886
HOURS=(6,10,14,18)
FIRST_DAY=dt.date(2026,12,28)
TZ=ZoneInfo("Asia/Kolkata")
# Temporary owner-requested quality hold, not a schedule or ledger migration.
LEGACY_NOMINAL_REELS_HELD_FROM=dt.date(2027,1,2)

def require_nominal_slot_open(now,day,hour):
    if now.astimezone(TZ).date()>=LEGACY_NOMINAL_REELS_HELD_FROM and slots_for(day)[hour]!="carousel":
        raise ValueError("EXAMS_NOMINAL_REEL_HELD: approved narrated renderer is not released.")
def require_generic_manual_open(now,command):
    if command in ("quiz","reel") and now.astimezone(TZ).date()>=LEGACY_NOMINAL_REELS_HELD_FROM:
        raise ValueError("EXAMS_GENERIC_MANUAL_REEL_HELD: approved narrated renderer is not released.")
EXTRA_DAY=dt.date(2026,12,29)
EXTRA_START=dt.datetime.combine(EXTRA_DAY,dt.time(7,25),tzinfo=TZ)
EXTRA_END=dt.datetime.combine(EXTRA_DAY,dt.time(9,30),tzinfo=TZ)

def validate(payload,now,environ,initial=True):
    if (environ.get("GITHUB_EVENT_NAME")!="issue_comment"
            or environ.get("GITHUB_REF")!="refs/heads/main"
            or environ.get("GITHUB_REPOSITORY")!=REPOSITORY
            or environ.get("GITHUB_REPOSITORY_ID")!=str(REPOSITORY_ID)
            or environ.get("GITHUB_RUN_ATTEMPT")!="1"):
        raise ValueError("Exams owner event context rejected.")
    repo=payload.get("repository",{}); issue=payload.get("issue",{})
    comment=payload.get("comment",{}); sender=payload.get("sender",{})
    user=comment.get("user",{})
    if (payload.get("action")!="created" or repo.get("full_name")!=REPOSITORY
            or repo.get("id")!=REPOSITORY_ID or repo.get("default_branch")!="main"
            or repo.get("owner",{}).get("id")!=OWNER_ID
            or issue.get("number")!=ISSUE or issue.get("locked") is not True
            or issue.get("state")!="open" or "pull_request" in issue
            or sender.get("id")!=OWNER_ID or user.get("id")!=OWNER_ID
            or sender.get("login")!=OWNER_LOGIN or user.get("login")!=OWNER_LOGIN
            or comment.get("author_association")!="OWNER"
            or type(comment.get("id")) is not int or comment["id"]<=0):
        raise ValueError("Exams owner event authorization rejected.")
    created=comment.get("created_at")
    if not isinstance(created,str) or comment.get("updated_at")!=created:
        raise ValueError("Exams owner command must be newly created and unchanged.")
    try:
        stamp=dt.datetime.fromisoformat(created.replace("Z","+00:00"))
        elapsed=(now-stamp).total_seconds()
    except (ValueError,TypeError):
        raise ValueError("Exams owner command timestamp rejected.") from None
    body=comment.get("body")
    local=now.astimezone(TZ)
    if body=="exams-publish-now 2026-12-29":
        if not 0<=elapsed<=(10 if initial else 30)*60 or not EXTRA_START<=stamp<=local<=EXTRA_END:
            raise ValueError("One-off Exams command outside approved window.")
        return ("extra",EXTRA_DAY.isoformat()+"-extra",6)
    match=re.fullmatch(r"exams-recover ([0-9]{4}-[0-9]{2}-[0-9]{2}) (06|10|14|16|18|19|20|22)",body) if isinstance(body,str) else None
    if match is None:
        raise ValueError("Exams owner command rejected.")
    try: day=dt.date.fromisoformat(match.group(1)); hour=int(match.group(2))
    except ValueError: raise ValueError("Exams recovery date rejected.") from None
    start=dt.datetime.combine(day,dt.time(hour),tzinfo=TZ)
    if day<FIRST_DAY or hour not in slots_for(day) or not start<=stamp<=local:
        raise ValueError("Exams recovery slot predates plan, is future, or comment predates slot.")
    require_nominal_slot_open(local,day,hour)
    return ("recover",f"{day.isoformat()}-{hour:02d}00",hour)

def event_mode(now,environ=None,initial=True,*,check_live=False):
    env=os.environ if environ is None else environ
    with Path(env["GITHUB_EVENT_PATH"]).open(encoding="utf-8") as fh:
        payload=json.load(fh)
    result=validate(payload,now,env,initial)
    if check_live and result[0]=="recover":
        from manual_publish_event import verify_live_recovery
        verify_live_recovery(payload,ISSUE,env)
    return result

if __name__=="__main__":
    import sys
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"social_carousel"))
    from manual_publish_event import manual_event,verify_live_manual
    now=dt.datetime.now(TZ)
    manual=manual_event("exams",now)
    if manual:
        require_generic_manual_open(now,manual.command)
        verify_live_manual(manual)
    mode="manual" if manual else event_mode(now,check_live=True)[0]
    # Fixed enum only. Never pass the body, timestamp or user fields to shell.
    with Path(os.environ["GITHUB_OUTPUT"]).open("a",encoding="utf-8") as fh:
        fh.write("mode="+mode+"\n")
    print("Exams owner command accepted:",mode)
