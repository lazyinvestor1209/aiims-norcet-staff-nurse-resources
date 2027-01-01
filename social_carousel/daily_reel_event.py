"""Validate the independent daily Reel schedule or locked owner recovery."""
import datetime as dt
from dataclasses import dataclass
import json
import os
import re
from pathlib import Path
from zoneinfo import ZoneInfo
from schedule_profile import SCHEDULE_CUTOVER,THREE_REELS_CUTOVER,reel_hours,delivery_minutes,program

REPOSITORY="lazyinvestor1209/aiims-norcet-staff-nurse-resources"
REPO_ID=1471139370
OWNER_ID=360935507
OWNER_LOGIN="lazyinvestor1209"
ISSUE=820
WORKFLOW_REF=REPOSITORY+"/.github/workflows/sarkaripe-instagram-daily-reels.yml@refs/heads/main"
LEGACY_CRONS={"30 1 * * *":7,"30 14 * * *":20,"30 16 * * *":22}
CRONS={"30 0 * * *":6,"30 12 * * *":18,"30 14 * * *":20,"30 16 * * *":22}
THREE_REEL_CRONS={"30 0 * * *":6,"30 10 * * *":16,"30 14 * * *":20}
HOURS=tuple(sorted(set(THREE_REEL_CRONS.values())|set(CRONS.values())|set(LEGACY_CRONS.values())|set(program.REEL_CRONS.values())))
FIRST_DAY=dt.date(2026,12,28)
TZ=ZoneInfo("Asia/Kolkata")
# Owner rejected the silent legacy renderer. Temporary guard; remove only with
# an independently verified narrated production release on both accounts.
LEGACY_NOMINAL_REELS_HELD_FROM=dt.date(2027,1,2)

def require_nominal_reel_open(local):
    if local.astimezone(TZ).date()>=LEGACY_NOMINAL_REELS_HELD_FROM:
        raise ValueError("NURSING_NOMINAL_REEL_HELD: approved narrated renderer is not released.")
WINDOW_SECONDS={6:45*60,7:45*60,16:90*60,18:90*60,20:90*60,22:90*60}

@dataclass(frozen=True)
class Trigger:
    day: dt.date
    hour: int
    mode: str
    comment_id: int|None
    run_id: str
    manual_key: str|None=None
    manual_command: str|None=None
    @property
    def slot(self): return self.manual_key or f"reel-{self.day.isoformat()}-{self.hour:02d}"

def repo_ok(repo):
    return (isinstance(repo,dict) and repo.get("full_name")==REPOSITORY
            and repo.get("id")==REPO_ID and repo.get("fork") is False
            and repo.get("default_branch")=="main" and repo.get("owner",{}).get("id")==OWNER_ID)

def validate(payload,now,environ,*,initial=True):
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
    if event=="issue_comment":
        from manual_publish_event import validate_manual,manual_candidate
        if manual_candidate("nursing",payload):
            manual=validate_manual("nursing",payload,now,environ,initial=initial)
            if manual.kind!="reel": raise ValueError("Not a manual Reel command.")
            # Generic owner commands are not separate exact reviewed one-offs.
            # Actual day controls the hold, even across midnight after approval.
            if local.date()>=LEGACY_NOMINAL_REELS_HELD_FROM:
                raise ValueError("NURSING_GENERIC_MANUAL_REEL_HELD: approved narrated renderer is not released.")
            manual_day=manual.created_at.astimezone(TZ).date()
            quiz_hour=6 if manual_day>=THREE_REELS_CUTOVER else 20
            concept_hour=16 if program.active(manual_day) else (20 if manual_day>=THREE_REELS_CUTOVER else 22)
            return Trigger(manual_day,quiz_hour if manual.command=="quiz" else concept_hour,
                           "manual",manual.comment_id,manual.run_id,manual.key,manual.command)
    if day<FIRST_DAY: raise ValueError("Daily Reel before plan cutover.")
    if event=="schedule":
        # GitHub scheduled workflows have no webhook-specific payload contract;
        # the trusted runner repository/owner IDs above are mandatory. Check the
        # repository payload too when present and require the exact cron.
        crons=program.REEL_CRONS if program.active(day) else (THREE_REEL_CRONS if day>=THREE_REELS_CUTOVER else (LEGACY_CRONS if day<SCHEDULE_CUTOVER else CRONS))
        hour=crons.get(payload.get("schedule"))
        if hour is None or ("repository" in payload and not repo_ok(payload["repository"])):
            raise ValueError("Unexpected daily Reel cron or repository.")
        if not 0<=(local-dt.datetime.combine(day,dt.time(hour),tzinfo=TZ)).total_seconds()<=delivery_minutes(day,hour)*60:
            raise ValueError("Daily Reel outside the current nominal delivery window.")
        require_nominal_reel_open(local)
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
    match=re.fullmatch(r"reel-recover ([0-9]{4}-[0-9]{2}-[0-9]{2}) (06|07|16|18|19|20|22)",body) if isinstance(body,str) else None
    if not match: raise ValueError("Daily Reel recovery command rejected.")
    try: day=dt.date.fromisoformat(match[1]);hour=int(match[2])
    except ValueError:raise ValueError("Daily Reel recovery date rejected.") from None
    start=dt.datetime.combine(day,dt.time(hour),tzinfo=TZ)
    created=comment.get("created_at")
    if not isinstance(created,str) or comment.get("updated_at")!=created:
        raise ValueError("Recovery comment must be newly created and unchanged.")
    try:
        timestamp=dt.datetime.fromisoformat(created.replace("Z","+00:00"))
        age=(now-timestamp).total_seconds()
    except (TypeError,ValueError):
        raise ValueError("Daily Reel recovery timestamp rejected.") from None
    if day<FIRST_DAY or hour not in reel_hours(day) or not start<=timestamp<=now: raise ValueError("Daily Reel recovery slot predates plan, is future, or comment predates slot.")
    require_nominal_reel_open(local)
    return Trigger(day,hour,"recover",comment["id"],run_id)

def event_trigger(now,environ=None,*,initial=True,check_live=False):
    env=os.environ if environ is None else environ
    with Path(env["GITHUB_EVENT_PATH"]).open(encoding="utf-8") as f:
        payload=json.load(f)
    trigger=validate(payload,now,env,initial=initial)
    if check_live and trigger.mode=="recover":
        from manual_publish_event import verify_live_recovery
        verify_live_recovery(payload,ISSUE,env)
    return trigger

if __name__=="__main__":
    now=dt.datetime.now(TZ)
    trigger=event_trigger(now,check_live=True)
    if trigger.mode=="manual":
        from manual_publish_event import manual_event,verify_live_manual
        verify_live_manual(manual_event("nursing",now))
    with Path(os.environ["GITHUB_OUTPUT"]).open("a",encoding="utf-8") as f:
        f.write("authorized=true\n")
    print("Daily Reel nominal gate accepted:",trigger.mode,trigger.slot)
