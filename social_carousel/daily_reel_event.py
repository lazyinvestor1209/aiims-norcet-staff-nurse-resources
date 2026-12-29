"""Validate the independent daily Reel schedule or locked owner recovery."""
import datetime as dt
from dataclasses import dataclass
import json
import os
import re
from pathlib import Path
from zoneinfo import ZoneInfo

REPOSITORY="lazyinvestor1209/aiims-norcet-staff-nurse-resources"
REPO_ID=1471139370
OWNER_ID=360935507
OWNER_LOGIN="lazyinvestor1209"
ISSUE=820
WORKFLOW_REF=REPOSITORY+"/.github/workflows/sarkaripe-instagram-daily-reels.yml@refs/heads/main"
CRONS={"30 0 * * *":6,"30 12 * * *":18,"30 16 * * *":22}
HOURS=tuple(CRONS.values())
FIRST_DAY=dt.date(2026,12,29)
# New plan starts with the first upcoming Reel slot; never backfill the past morning.
FIRST_HOUR=18
TZ=ZoneInfo("Asia/Kolkata")
WINDOW_SECONDS={6:45*60,18:90*60,22:90*60}

@dataclass(frozen=True)
class Trigger:
    day: dt.date
    hour: int
    mode: str
    comment_id: int|None
    run_id: str
    @property
    def slot(self): return f"reel-{self.day.isoformat()}-{self.hour:02d}"

def repo_ok(repo):
    return (isinstance(repo,dict) and repo.get("full_name")==REPOSITORY
            and repo.get("id")==REPO_ID and repo.get("fork") is False
            and repo.get("default_branch")=="main" and repo.get("owner",{}).get("id")==OWNER_ID)

def validate(payload,now,environ):
    event=environ.get("GITHUB_EVENT_NAME")
    run_id=environ.get("GITHUB_RUN_ID","")
    if (event not in ("schedule","issue_comment") or environ.get("GITHUB_REF")!="refs/heads/main"
            or environ.get("GITHUB_REPOSITORY")!=REPOSITORY or environ.get("GITHUB_REPOSITORY_ID")!=str(REPO_ID)
            or environ.get("GITHUB_REPOSITORY_OWNER_ID")!=str(OWNER_ID)
            or environ.get("GITHUB_WORKFLOW_REF")!=WORKFLOW_REF
            or environ.get("GITHUB_RUN_ATTEMPT")!="1" or not run_id.isdigit()):
        raise ValueError("Daily Reel workflow context rejected.")
    if not isinstance(payload,dict) or now.tzinfo is None:
        raise ValueError("Daily Reel event payload rejected.")
    local=now.astimezone(TZ); day=local.date()
    if day<FIRST_DAY: raise ValueError("Daily Reel before plan cutover.")
    if event=="schedule":
        # GitHub scheduled workflows have no webhook-specific payload contract;
        # the trusted runner repository/owner IDs above are mandatory. Check the
        # repository payload too when present and require the exact cron.
        hour=CRONS.get(payload.get("schedule"))
        if hour is None or ("repository" in payload and not repo_ok(payload["repository"])):
            raise ValueError("Unexpected daily Reel cron or repository.")
        if day==FIRST_DAY and hour<FIRST_HOUR: raise ValueError("Daily Reel before plan cutover.")
        if not 0<=(local-dt.datetime.combine(day,dt.time(hour),tzinfo=TZ)).total_seconds()<=WINDOW_SECONDS[hour]:
            raise ValueError("Daily Reel outside the current nominal delivery window.")
        return Trigger(day,hour,"schedule",None,run_id)
    repo=payload.get("repository",{});issue=payload.get("issue",{})
    comment=payload.get("comment",{});sender=payload.get("sender",{});user=comment.get("user",{})
    if (payload.get("action")!="created" or not repo_ok(repo)
            or issue.get("number")!=ISSUE or issue.get("locked") is not True
            or issue.get("state")!="open" or "pull_request" in issue
            or sender.get("id")!=OWNER_ID or user.get("id")!=OWNER_ID
            or sender.get("login")!=OWNER_LOGIN or user.get("login")!=OWNER_LOGIN
            or comment.get("author_association")!="OWNER" or type(comment.get("id")) is not int
            or comment["id"]<=0):
        raise ValueError("Daily Reel recovery owner authorization rejected.")
    body=comment.get("body")
    match=re.fullmatch(r"reel-recover ([0-9]{4}-[0-9]{2}-[0-9]{2}) (06|18|22)",body) if isinstance(body,str) else None
    if not match or match[1]!=day.isoformat(): raise ValueError("Daily Reel recovery command rejected.")
    hour=int(match[2])
    if day==FIRST_DAY and hour<FIRST_HOUR: raise ValueError("Daily Reel before plan cutover.")
    if not 0<=(local-dt.datetime.combine(day,dt.time(hour),tzinfo=TZ)).total_seconds()<=WINDOW_SECONDS[hour]:
        raise ValueError("Daily Reel outside the current nominal delivery window.")
    created=comment.get("created_at")
    if not isinstance(created,str) or comment.get("updated_at")!=created:
        raise ValueError("Recovery comment must be newly created and unchanged.")
    try:
        timestamp=dt.datetime.fromisoformat(created.replace("Z","+00:00"))
        age=(now-timestamp).total_seconds()
    except (TypeError,ValueError):
        raise ValueError("Daily Reel recovery timestamp rejected.") from None
    if not 0<=age<=600 or timestamp.astimezone(TZ)<dt.datetime.combine(day,dt.time(hour),tzinfo=TZ):
        raise ValueError("Daily Reel recovery comment outside nominal window.")
    return Trigger(day,hour,"recover",comment["id"],run_id)

def event_trigger(now,environ=None):
    env=os.environ if environ is None else environ
    with Path(env["GITHUB_EVENT_PATH"]).open(encoding="utf-8") as f:
        return validate(json.load(f),now,env)

if __name__=="__main__":
    trigger=event_trigger(dt.datetime.now(TZ))
    with Path(os.environ["GITHUB_OUTPUT"]).open("a",encoding="utf-8") as f:
        f.write("authorized=true\n")
    print("Daily Reel nominal gate accepted:",trigger.mode,trigger.slot)
