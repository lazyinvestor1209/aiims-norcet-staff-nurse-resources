"""One-time owner-only Reel event; no secrets, network or shell."""
import datetime as dt
import json
import os
from pathlib import Path
from zoneinfo import ZoneInfo

REPOSITORY="lazyinvestor1209/aiims-norcet-staff-nurse-resources"
REPO_ID=1471139370
OWNER_ID=360935507
OWNER_LOGIN="lazyinvestor1209"
ISSUE=812
DAY=dt.date(2026,12,28)
COMMAND="reel-test 2026-12-28"
SLOT="reel-test-2026-12-28"
TZ=ZoneInfo("Asia/Kolkata")

def validate(payload,now,environ):
    if (environ.get("GITHUB_EVENT_NAME")!="issue_comment"
            or environ.get("GITHUB_REF")!="refs/heads/main"
            or environ.get("GITHUB_REPOSITORY")!=REPOSITORY
            or environ.get("GITHUB_RUN_ATTEMPT")!="1"):
        raise ValueError("Reel event context rejected.")
    if not isinstance(payload,dict):
        raise ValueError("Reel event payload rejected.")
    repo=payload.get("repository",{})
    issue=payload.get("issue",{})
    comment=payload.get("comment",{})
    sender=payload.get("sender",{})
    user=comment.get("user",{})
    if (payload.get("action")!="created" or repo.get("full_name")!=REPOSITORY
            or repo.get("id")!=REPO_ID or repo.get("fork") is not False
            or repo.get("default_branch")!="main" or repo.get("owner",{}).get("id")!=OWNER_ID
            or issue.get("number")!=ISSUE or issue.get("locked") is not True
            or issue.get("state")!="open" or "pull_request" in issue
            or sender.get("id")!=OWNER_ID or user.get("id")!=OWNER_ID
            or sender.get("login")!=OWNER_LOGIN or user.get("login")!=OWNER_LOGIN
            or comment.get("author_association")!="OWNER" or type(comment.get("id")) is not int
            or comment["id"]<=0 or comment.get("body")!=COMMAND):
        raise ValueError("Reel owner authorization rejected.")
    created=comment.get("created_at")
    if not isinstance(created,str) or comment.get("updated_at")!=created:
        raise ValueError("Reel command must be newly created and unchanged.")
    try:
        timestamp=dt.datetime.fromisoformat(created.replace("Z","+00:00"))
        elapsed=(now-timestamp).total_seconds()
    except (TypeError,ValueError):
        raise ValueError("Reel command timestamp rejected.") from None
    if now.astimezone(TZ).date()!=DAY or not 0<=elapsed<=600:
        raise ValueError("Reel command outside authorized ten-minute window.")
    return comment["id"]

def event_id(now,environ=None):
    env=os.environ if environ is None else environ
    with Path(env["GITHUB_EVENT_PATH"]).open(encoding="utf-8") as fh:
        return validate(json.load(fh),now,env)

if __name__=="__main__":
    event_id(dt.datetime.now(TZ))
    with Path(os.environ["GITHUB_OUTPUT"]).open("a",encoding="utf-8") as fh:
        fh.write("authorized=true\n")
    print("Locked one-time owner Reel command accepted.")
