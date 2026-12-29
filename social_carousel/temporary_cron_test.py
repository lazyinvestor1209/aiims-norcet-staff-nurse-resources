"""Temporary dual-account native cron test; no Meta calls or state mutation here."""
import datetime as dt
import json
import os
import re
import sys
from pathlib import Path
from urllib import request

UTC=dt.timezone.utc
REPO="lazyinvestor1209/aiims-norcet-staff-nurse-resources"
REPO_ID="1471139370"
OWNER_ID=360935507
OWNER_LOGIN="lazyinvestor1209"
ISSUE=894
COMMAND="arm-automatic-carousel-test 2026-12-29 sarkaripe-dual-01"
CRON="*/5 2-4 29 12 *"
START=dt.datetime(2026,12,29,2,24,34,tzinfo=UTC)
END=dt.datetime(2026,12,29,4,0,tzinfo=UTC) # 09:30 IST, before 10:00 Exams
SLOTS={"nursing":("2026-12-29-cron-test-nursing",13),"exams":("2026-12-29-cron-test-exams",14)}
PATHS={"nursing":".github/workflows/sarkaripe-instagram-carousels.yml","exams":".github/workflows/sarkaripe-exams-instagram.yml"}

def timestamp(value):
    if not isinstance(value,str): raise ValueError("Missing timestamp.")
    result=dt.datetime.fromisoformat(value.replace("Z","+00:00"))
    if result.tzinfo is None: raise ValueError("Naive timestamp.")
    return result

def owner(value):
    return isinstance(value,dict) and value.get("id")==OWNER_ID and value.get("login")==OWNER_LOGIN

def validate(account,now,env,payload,issue,comments,run):
    path=PATHS[account]
    if (env.get("GITHUB_EVENT_NAME")!="schedule" or env.get("GITHUB_REF")!="refs/heads/main"
        or env.get("GITHUB_REPOSITORY")!=REPO or env.get("GITHUB_REPOSITORY_ID")!=REPO_ID
        or env.get("GITHUB_REPOSITORY_OWNER_ID")!=str(OWNER_ID)
        or env.get("GITHUB_WORKFLOW_REF")!=REPO+"/"+path+"@refs/heads/main"
        or env.get("GITHUB_RUN_ATTEMPT")!="1" or not re.fullmatch(r"[1-9][0-9]*",env.get("GITHUB_RUN_ID",""))
        or not re.fullmatch(r"[0-9a-f]{40}",env.get("GITHUB_SHA",""))
        or payload.get("schedule")!=CRON):
        raise ValueError("Temporary cron context rejected.")
    if not START<=now<END:return False
    if (issue.get("number")!=ISSUE or issue.get("state")!="open" or issue.get("locked") is not True
        or "pull_request" in issue or not owner(issue.get("user"))
        or issue.get("comments")!=len(comments) or len(comments)>=100):
        raise ValueError("Temporary cron arm issue rejected.")
    matches=[c for c in comments if c.get("body")==COMMAND]
    if not matches:return False
    if len(matches)!=1:raise ValueError("Repeated test arm rejected.")
    c=matches[0]
    if (not owner(c.get("user")) or c.get("author_association")!="OWNER"
        or type(c.get("id")) is not int or c["id"]<=0 or c.get("updated_at")!=c.get("created_at")):
        raise ValueError("Temporary cron arm rejected.")
    arm=timestamp(c["created_at"])
    if not START<=arm<END-dt.timedelta(minutes=25):raise ValueError("Test arm too early or too late.")
    if (str(run.get("id"))!=env["GITHUB_RUN_ID"] or run.get("event")!="schedule"
        or run.get("run_attempt")!=1 or run.get("head_sha")!=env["GITHUB_SHA"] or run.get("head_branch")!="main"
        or run.get("path")!=path or str(run.get("repository",{}).get("id"))!=REPO_ID
        or str(run.get("head_repository",{}).get("id"))!=REPO_ID):
        raise ValueError("Native GitHub schedule run not verified.")
    created=timestamp(run["created_at"])
    return arm+dt.timedelta(minutes=10)<=created<=now and now<min(END,arm+dt.timedelta(minutes=60))

class NoRedirect(request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):raise ValueError("Unexpected GitHub redirect.")

def read(path):
    token=os.environ.get("CRON_TEST_READ_TOKEN","")
    if not token or not re.fullmatch(r"[!-~]+",token):raise ValueError("Missing read token.")
    url="https://api.github.com/repos/"+REPO+path
    try:
        with request.build_opener(NoRedirect()).open(request.Request(url,headers={"Authorization":"Bearer "+token,"Accept":"application/vnd.github+json","User-Agent":"SarkariPe-Cron-Test"}),timeout=10) as r:
            return json.load(r)
    except Exception:
        raise RuntimeError("Temporary cron GitHub read failed.") from None

def eligible(account,now):
    env=os.environ
    if not START<=now<END:return False
    with Path(env["GITHUB_EVENT_PATH"]).open(encoding="utf-8") as f:payload=json.load(f)
    if not re.fullmatch(r"[1-9][0-9]*",env.get("GITHUB_RUN_ID","")):raise ValueError("Invalid run ID.")
    issue=read(f"/issues/{ISSUE}")
    comments=read(f"/issues/{ISSUE}/comments?per_page=100")
    run=read("/actions/runs/"+env["GITHUB_RUN_ID"])
    return validate(account,now,env,payload,issue,comments,run)

def authorize(account,now):
    if not eligible(account,now):raise RuntimeError("One-time automatic test not eligible.")
    return SLOTS[account]

if __name__=="__main__":
    try:
        if len(sys.argv)!=2 or sys.argv[1] not in PATHS:raise ValueError("Invalid test account.")
        ready=eligible(sys.argv[1],dt.datetime.now(UTC))
        with Path(os.environ["GITHUB_OUTPUT"]).open("a",encoding="utf-8") as f:f.write("ready="+("true" if ready else "false")+"\n")
        print("CRON_TEST_READY" if ready else "CRON_TEST_WAIT_OR_EXPIRED")
    except Exception:
        print("Temporary cron gate stopped safely; no publication authorized.",file=sys.stderr)
        sys.exit(1)
