"""Pure owner authorization for permanent issue-comment publishing.

Only the five exact commands on the existing account-specific issues are
recognized. No credentials, subprocesses, network calls or publication here.
The publisher must reserve the deterministic key atomically before posting.
"""
import datetime as dt
import json
import os
import re
from dataclasses import dataclass
from pathlib import Path
from zoneinfo import ZoneInfo

REPOSITORY = "lazyinvestor1209/aiims-norcet-staff-nurse-resources"
REPOSITORY_ID = 1471139370
OWNER_ID = 360935507
OWNER_LOGIN = "lazyinvestor1209"
TZ = ZoneInfo("Asia/Kolkata")
COMMANDS = {"mcq": "carousel", "concept": "carousel", "visual": "carousel",
            "quiz": "reel", "reel": "reel"}
# Each additional account must have its own fixed issue and explicit workflow.
ROUTES = {
    "nursing": (800, {"carousel": "sarkaripe-instagram-carousels.yml",
                     "reel": "sarkaripe-instagram-daily-reels.yml"}),
    "exams": (886, {"carousel": "sarkaripe-exams-instagram.yml",
                   "reel": "sarkaripe-exams-instagram.yml"}),
}
INITIAL_MAX_AGE = dt.timedelta(minutes=30)
PUBLISH_MAX_AGE = dt.timedelta(minutes=60)


@dataclass(frozen=True)
class ManualEvent:
    account: str
    command: str
    kind: str
    key: str
    comment_id: int
    run_id: str
    created_at: dt.datetime

    @property
    def content_type(self):
        return self.command


def _object(value):
    return value if isinstance(value, dict) else {}


def manual_candidate(account, payload):
    """Untrusted shape/route check only. Never sufficient authorization."""
    issue_number, _ = ROUTES[account]
    event = _object(payload)
    body = _object(event.get("comment")).get("body")
    return (_object(event.get("issue")).get("number") == issue_number
            and isinstance(body, str) and body in COMMANDS)


def validate_manual(account, payload, now, environ, initial=True):
    """Reject anything other than an immutable fresh owner command."""
    if not manual_candidate(account, payload):
        raise ValueError("Manual command or issue rejected.")
    issue_number, workflows = ROUTES[account]
    repo = _object(payload.get("repository"))
    issue = _object(payload.get("issue"))
    comment = _object(payload.get("comment"))
    user = _object(comment.get("user"))
    sender = _object(payload.get("sender"))
    command = comment["body"]
    kind = COMMANDS[command]
    workflow_ref = f"{REPOSITORY}/.github/workflows/{workflows[kind]}@refs/heads/main"
    run_id = environ.get("GITHUB_RUN_ID", "")
    if (environ.get("GITHUB_EVENT_NAME") != "issue_comment"
            or environ.get("GITHUB_REF") != "refs/heads/main"
            or environ.get("GITHUB_REPOSITORY") != REPOSITORY
            or environ.get("GITHUB_REPOSITORY_ID") != str(REPOSITORY_ID)
            or environ.get("GITHUB_RUN_ATTEMPT") != "1"
            or environ.get("GITHUB_ACTOR_ID") != str(OWNER_ID)
            or environ.get("GITHUB_WORKFLOW_REF") != workflow_ref
            or not isinstance(run_id, str)
            or re.fullmatch(r"[1-9][0-9]*", run_id) is None):
        raise ValueError("Manual command workflow context rejected.")
    if (payload.get("action") != "created"
            or repo.get("full_name") != REPOSITORY
            or repo.get("id") != REPOSITORY_ID
            or repo.get("default_branch") != "main"
            or _object(repo.get("owner")).get("id") != OWNER_ID
            or issue.get("number") != issue_number
            or issue.get("locked") is not True
            or issue.get("state") != "open"
            or "pull_request" in issue
            or sender.get("id") != OWNER_ID or user.get("id") != OWNER_ID
            or sender.get("login") != OWNER_LOGIN or user.get("login") != OWNER_LOGIN
            or comment.get("author_association") != "OWNER"
            or type(comment.get("id")) is not int or comment["id"] <= 0):
        raise ValueError("Manual command owner authorization rejected.")
    created = comment.get("created_at")
    if (not isinstance(created, str)
            or re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z", created) is None
            or comment.get("updated_at") != created):
        raise ValueError("Manual command must be newly created and unchanged.")
    try:
        stamp = dt.datetime.fromisoformat(created[:-1] + "+00:00")
        elapsed = now - stamp
    except (AttributeError, ValueError, TypeError):
        raise ValueError("Manual command timestamp rejected.") from None
    limit = INITIAL_MAX_AGE if initial else PUBLISH_MAX_AGE
    if not dt.timedelta(0) <= elapsed <= limit:
        raise ValueError("Manual command event expired or is from the future.")
    # Stable across workflow runs and across midnight in the runner.
    # Include the immutable creation day for existing ledger date parsers.
    key = f"{stamp.astimezone(TZ).date().isoformat()}-manual-{account}-{comment['id']}"
    if account == "nursing" and kind == "reel":
        key = "reel-" + key
    return ManualEvent(account, command, kind, key, comment["id"], run_id, stamp)


def manual_event(account, now, environ=None, initial=True):
    """Return None for nonmanual events; raise on a rejected candidate."""
    env = os.environ if environ is None else environ
    if env.get("GITHUB_EVENT_NAME") != "issue_comment":
        return None
    with Path(env["GITHUB_EVENT_PATH"]).open(encoding="utf-8") as fh:
        payload = json.load(fh)
    if not manual_candidate(account, payload):
        return None
    return validate_manual(account, payload, now, env, initial)
