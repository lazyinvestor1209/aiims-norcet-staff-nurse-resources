"""Owner-gated, read-only Gemini project suffix correlation. No provider calls."""
import datetime as dt
import hashlib
import hmac
import json
import os
from pathlib import Path
import re
import sys
from zoneinfo import ZoneInfo

REPOSITORY="lazyinvestor1209/aiims-norcet-staff-nurse-resources"
REPO_ID=1471139370
OWNER_ID=360935507
OWNER="lazyinvestor1209"
ISSUE=886
WORKFLOW="gemini-project-binding-audit.yml"
COMMAND="verify-gemini-projects-20270101"
DAY=dt.date(2027,1,1)
TZ=ZoneInfo("Asia/Kolkata")
ROOT=Path(__file__).resolve().parents[1]
# Hashes of four-character dashboard hints only, never actual credentials.
# The first project's ambiguous screenshot compares only the two owner-
# supplied plausible spellings and remains a candidate, not confirmation.
EXPECTED={
    "2d3740d8ff7f9b3e48502b6cea1af4cf303693b2844590ca04e776f809fff01c":"default_project_clear",
    "a648898fcaa8ea51db9a26a3e5069731f85dddef49896a3e380548a9482773c8":"shyatinag_candidate",
    "b7cd1f2dc62ef7a37c6096a19154f81b4860af1d31a0a995846b7152deedde80":"shyatinag_candidate",
}
ENUMS=frozenset(("default_project_clear","shyatinag_candidate","unknown"))

def obj(x):
    return x if isinstance(x,dict) else {}

def valid_key(value):
    return isinstance(value,str) and re.fullmatch(r"AIza[A-Za-z0-9_-]{35}",value) is not None

def classify(value, expected=EXPECTED):
    if not valid_key(value):return "unknown"
    digest=hashlib.sha256(value[-4:].encode("ascii")).hexdigest()
    matches=[label for h,label in expected.items() if hmac.compare_digest(digest,h)]
    if len(matches)!=1 or matches[0] not in ENUMS:return "unknown"
    return matches[0]

def result(nursing,exams,expected=EXPECTED):
    relation=("same" if hmac.compare_digest(nursing,exams) else "different") if valid_key(nursing) and valid_key(exams) else "unknown"
    return classify(nursing,expected),classify(exams,expected),relation

def validate_event(payload,now,env):
    repo=obj(payload.get("repository"));issue=obj(payload.get("issue"))
    comment=obj(payload.get("comment"));sender=obj(payload.get("sender"));user=obj(comment.get("user"))
    if (env.get("GITHUB_EVENT_NAME")!="issue_comment" or env.get("GITHUB_REF")!="refs/heads/main"
        or env.get("GITHUB_REPOSITORY")!=REPOSITORY or env.get("GITHUB_REPOSITORY_ID")!=str(REPO_ID)
        or env.get("GITHUB_ACTOR_ID")!=str(OWNER_ID) or env.get("GITHUB_RUN_ATTEMPT")!="1"
        or env.get("GITHUB_WORKFLOW_REF")!=f"{REPOSITORY}/.github/workflows/{WORKFLOW}@refs/heads/main"):
        raise ValueError("Unexpected audit workflow context.")
    if (payload.get("action")!="created" or repo.get("id")!=REPO_ID or repo.get("full_name")!=REPOSITORY
        or repo.get("default_branch")!="main" or obj(repo.get("owner")).get("id")!=OWNER_ID
        or issue.get("number")!=ISSUE or issue.get("locked") is not True or issue.get("state")!="open" or "pull_request" in issue
        or sender.get("id")!=OWNER_ID or user.get("id")!=OWNER_ID or sender.get("login")!=OWNER or user.get("login")!=OWNER
        or comment.get("author_association")!="OWNER" or comment.get("body")!=COMMAND
        or type(comment.get("id")) is not int or comment["id"]<=0):
        raise ValueError("Audit owner authorization rejected.")
    stamp=comment.get("created_at")
    if not isinstance(stamp,str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z",stamp) or comment.get("updated_at")!=stamp:
        raise ValueError("Audit owner comment changed.")
    created=dt.datetime.fromisoformat(stamp[:-1]+"+00:00")
    if now.astimezone(TZ).date()!=DAY or created.astimezone(TZ).date()!=DAY or not dt.timedelta(0)<=now-created<=dt.timedelta(minutes=30):
        raise ValueError("Audit owner command expired.")
    return comment["id"],stamp

def validate_live(event,comment,issue):
    cid,stamp=event;user=obj(comment.get("user"))
    if (comment.get("id")!=cid or comment.get("issue_url")!=f"https://api.github.com/repos/{REPOSITORY}/issues/{ISSUE}"
        or comment.get("body")!=COMMAND or comment.get("created_at")!=stamp or comment.get("updated_at")!=stamp
        or user.get("id")!=OWNER_ID or user.get("login")!=OWNER or comment.get("author_association")!="OWNER"
        or issue.get("number")!=ISSUE or issue.get("locked") is not True or issue.get("state")!="open" or "pull_request" in issue):
        raise ValueError("Audit owner authorization changed.")

def authorize():
    # Read-only GitHub issue checks; no external model/provider calls.
    sys.path.insert(0,str(ROOT/"social_carousel"))
    from manual_publish_event import _read_manual_json
    env=os.environ;token=env.get("AUDIT_READ_TOKEN","")
    if not token or any(c.isspace() for c in token):raise ValueError("Audit read token unavailable.")
    event=validate_event(json.loads(Path(env["GITHUB_EVENT_PATH"]).read_text()),dt.datetime.now(TZ),env)
    validate_live(event,_read_manual_json(f"/issues/comments/{event[0]}",token),_read_manual_json(f"/issues/{ISSUE}",token))

def main():
    if sys.argv[1:]==["--gate"]:
        authorize()
        with Path(os.environ["GITHUB_OUTPUT"]).open("a",encoding="utf-8") as out:out.write("authorized=true\n")
    elif sys.argv[1:]==["--match"]:
        # Revalidate the owner event immediately before touching secret env.
        authorize()
        n,e,g=result(os.environ.get("GEMINI_API_KEY",""),os.environ.get("EXAMS_GEMINI_API_KEY",""))
        # Output only fixed enums; never echo suffix, digest, key length,
        # token, request/response, credentials, base64 or intermediate values.
        print("NURSING_PROJECT="+n)
        print("EXAMS_PROJECT="+e)
        print("KEY_RELATION="+g)
    else:raise ValueError("Explicit audit mode required.")

if __name__=="__main__":
    try:main()
    except Exception:raise SystemExit("Project binding audit stopped safely.") from None
