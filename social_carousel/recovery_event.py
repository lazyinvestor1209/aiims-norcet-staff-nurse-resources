"""Scheduled owner-only recovery event. No secrets, no network, no shell."""
import datetime as dt
import json
import os
import re
from pathlib import Path
from zoneinfo import ZoneInfo
from schedule_profile import carousel_hours,delivery_minutes

REPOSITORY = "lazyinvestor1209/test-ai-platform"
REPOSITORY_ID = 1471139370
OWNER_ID = 360935507
ISSUE = 800
HOURS = (6, 7, 10, 13, 18)
FIRST_DAY = dt.date(2026,12,28)
TZ = ZoneInfo("Asia/Kolkata")

def validate(payload, now, environ):
    if (environ.get("GITHUB_EVENT_NAME") != "issue_comment"
            or environ.get("GITHUB_REF") != "refs/heads/main"
            or environ.get("GITHUB_REPOSITORY_ID") != str(REPOSITORY_ID)
            or environ.get("GITHUB_REPOSITORY") != REPOSITORY
            or environ.get("GITHUB_RUN_ATTEMPT") != "1"):
        raise ValueError("Recovery event context rejected.")
    repo = payload.get("repository", {})
    issue = payload.get("issue", {})
    comment = payload.get("comment", {})
    sender = payload.get("sender", {})
    user = comment.get("user", {})
    if (payload.get("action") != "created" or repo.get("full_name") != REPOSITORY
            or repo.get("id") != REPOSITORY_ID
            or repo.get("default_branch") != "main"
            or repo.get("owner", {}).get("id") != OWNER_ID
            or issue.get("number") != ISSUE or not issue.get("locked") is True
            or issue.get("state") != "open" or "pull_request" in issue
            or sender.get("id") != OWNER_ID or user.get("id") != OWNER_ID
            or sender.get("login") != "lazyinvestor1209"
            or user.get("login") != "lazyinvestor1209"
            or comment.get("author_association") != "OWNER"
            or type(comment.get("id")) is not int or comment["id"] <= 0):
        raise ValueError("Recovery event authorization rejected.")
    body = comment.get("body")
    # One-time owner-requested standalone carousel; never occupies a nominal slot.
    manual = body == "manual-carousel 2026-12-29"
    if manual:
        mode, date_text, hour_text = "manual_once", "2026-12-29", "13"
    else:
        match = re.fullmatch(r"(probe|recover) ([0-9]{4}-[0-9]{2}-[0-9]{2}) (06|07|10|13|18)", body) if isinstance(body, str) else None
        if match is None:
            raise ValueError("Recovery command rejected.")
        mode, date_text, hour_text = match.groups()
    try:
        day = dt.date.fromisoformat(date_text)
        hour = int(hour_text)
    except ValueError:
        raise ValueError("Recovery date rejected.") from None
    if not manual and hour not in carousel_hours(day):
        raise ValueError("Recovery hour rejected.")
    created = comment.get("created_at")
    if not isinstance(created, str) or comment.get("updated_at") != created:
        raise ValueError("Recovery comment must be newly created and unchanged.")
    try:
        timestamp = dt.datetime.fromisoformat(created.replace("Z", "+00:00"))
        elapsed = (now - timestamp).total_seconds()
    except (TypeError, ValueError):
        raise ValueError("Recovery comment timestamp rejected.") from None
    local = now.astimezone(TZ)
    start = dt.datetime.combine(day, dt.time(7,25) if manual else dt.time(hour), tzinfo=TZ)
    if manual or mode=="probe":
        window = 125*60 if manual else delivery_minutes(day,hour)*60
        if local.date() != day or not 0 <= (local-start).total_seconds() <= window or not 0 <= elapsed <= 10*60:
            raise ValueError("Recovery event outside authorized time window.")
    elif day < FIRST_DAY or not start <= timestamp <= now:
        raise ValueError("Recovery slot predates plan, is future, or comment predates slot.")
    return mode, day.isoformat(), hour

def event_mode(now, environ=None, *, check_live=False):
    env = os.environ if environ is None else environ
    with Path(env["GITHUB_EVENT_PATH"]).open(encoding="utf-8") as fh:
        payload=json.load(fh)
    result=validate(payload,now,env)
    if check_live and result[0]=="recover":
        from manual_publish_event import verify_live_recovery
        verify_live_recovery(payload,ISSUE,env)
    return result

if __name__ == "__main__":
    from manual_publish_event import manual_event,verify_live_manual
    now=dt.datetime.now(TZ)
    manual=manual_event("nursing",now)
    if manual is not None:
        if manual.kind!="carousel": raise ValueError("Not a manual carousel command.")
        verify_live_manual(manual)
        mode="manual"
    else:
        mode, _day, _hour = event_mode(now,check_live=True)
    # Only fixed enum output, never the event body or secret.
    with Path(os.environ["GITHUB_OUTPUT"]).open("a", encoding="utf-8") as fh:
        fh.write("mode=" + mode + "\n")
    print("Owner recovery event accepted:", mode)
