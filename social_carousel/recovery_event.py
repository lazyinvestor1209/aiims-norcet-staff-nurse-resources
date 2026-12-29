"""Scheduled owner-only recovery event. No secrets, no network, no shell."""
import datetime as dt
import json
import os
import re
from pathlib import Path
from zoneinfo import ZoneInfo

REPOSITORY = "lazyinvestor1209/aiims-norcet-staff-nurse-resources"
OWNER_ID = 360935507
ISSUE = 800
HOURS = (8, 13, 20)
CUTOVER = dt.date(2026, 12, 29)
FIRST_HOUR = 13
TZ = ZoneInfo("Asia/Kolkata")

def validate(payload, now, environ):
    if (environ.get("GITHUB_EVENT_NAME") != "issue_comment"
            or environ.get("GITHUB_REF") != "refs/heads/main"
            or environ.get("GITHUB_REPOSITORY") != REPOSITORY
            or environ.get("GITHUB_RUN_ATTEMPT") != "1"):
        raise ValueError("Recovery event context rejected.")
    repo = payload.get("repository", {})
    issue = payload.get("issue", {})
    comment = payload.get("comment", {})
    sender = payload.get("sender", {})
    user = comment.get("user", {})
    if (payload.get("action") != "created" or repo.get("full_name") != REPOSITORY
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
    match = re.fullmatch(r"(probe|recover) ([0-9]{4}-[0-9]{2}-[0-9]{2}) (08|13|20)", body) if isinstance(body, str) else None
    if match is None:
        raise ValueError("Recovery command rejected.")
    mode, date_text, hour_text = match.groups()
    try:
        day = dt.date.fromisoformat(date_text)
        hour = int(hour_text)
    except ValueError:
        raise ValueError("Recovery date rejected.") from None
    if hour not in HOURS or day < CUTOVER or (day == CUTOVER and hour < FIRST_HOUR):
        raise ValueError("Recovery hour or date rejected; no backfill.")
    created = comment.get("created_at")
    if not isinstance(created, str) or comment.get("updated_at") != created:
        raise ValueError("Recovery comment must be newly created and unchanged.")
    try:
        timestamp = dt.datetime.fromisoformat(created.replace("Z", "+00:00"))
        elapsed = (now - timestamp).total_seconds()
    except (TypeError, ValueError):
        raise ValueError("Recovery comment timestamp rejected.") from None
    local = now.astimezone(TZ)
    start = dt.datetime.combine(day, dt.time(hour), tzinfo=TZ)
    if local.date() != day or not 0 <= (local-start).total_seconds() <= 90*60 or timestamp < start or not 0 <= elapsed <= 10*60:
        raise ValueError("Recovery event outside authorized time window.")
    return mode, hour

def event_mode(now, environ=None):
    env = os.environ if environ is None else environ
    with Path(env["GITHUB_EVENT_PATH"]).open(encoding="utf-8") as fh:
        return validate(json.load(fh), now, env)

if __name__ == "__main__":
    mode, _hour = event_mode(dt.datetime.now(TZ))
    # Only fixed enum output, never the event body or secret.
    with Path(os.environ["GITHUB_OUTPUT"]).open("a", encoding="utf-8") as fh:
        fh.write("mode=" + mode + "\n")
    print("Owner recovery event accepted:", mode)
