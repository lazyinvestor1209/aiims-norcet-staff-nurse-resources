"""Pure owner authorization for permanent issue-comment publishing.

Only the five exact commands on the existing account-specific issues are
recognized. The pure event validator never uses credentials or the network.
The live read-only check guards against edits/deletion after event delivery.
The publisher must reserve the deterministic key atomically before posting.
"""
import datetime as dt
import json
from http.client import HTTPException
import os
import re
import sys
from urllib.error import URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener
from dataclasses import dataclass
from pathlib import Path
from zoneinfo import ZoneInfo

REPOSITORY = "lazyinvestor1209/aiims-norcet-staff-nurse-resources"
REPOSITORY_ID = 1471139370
OWNER_ID = 360935507
OWNER_LOGIN = "lazyinvestor1209"
TZ = ZoneInfo("Asia/Kolkata")
DSSSB_NOTICE_COMMAND = "dsssb-notice-2026-12-30"
DSSSB_NOTICE_DAY = dt.date(2026, 12, 31)
DSSSB_NOTICE_KEY = "2026-12-31-manual-nursing-dsssb-70-26"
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


def command_kind(account, command):
    if not isinstance(command, str):
        return None
    if command == DSSSB_NOTICE_COMMAND:
        return "carousel" if account == "nursing" else None
    return COMMANDS.get(command)


def manual_candidate(account, payload):
    """Untrusted shape/route check only. Never sufficient authorization."""
    issue_number, _ = ROUTES[account]
    event = _object(payload)
    body = _object(event.get("comment")).get("body")
    return (_object(event.get("issue")).get("number") == issue_number
            and command_kind(account, body) is not None)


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
    kind = command_kind(account, command)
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
    if command == DSSSB_NOTICE_COMMAND:
        # Single authorized recruitment feed post, regardless of repeat
        # comment ID. Never convert it into a recurring or nominal slot.
        if stamp.astimezone(TZ).date() != DSSSB_NOTICE_DAY or now.astimezone(TZ).date() != DSSSB_NOTICE_DAY:
            raise ValueError("One-off DSSSB notice authorization expired.")
        key = DSSSB_NOTICE_KEY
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


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        # Never send the repository read token to a redirect destination.
        return None


_API_ROOT = "https://api.github.com/repos/" + REPOSITORY
_MAX_RESPONSE = 262144


def _read_manual_json(path, token):
    request = Request(_API_ROOT + path, method="GET", headers={
        "Accept": "application/vnd.github+json",
        "Authorization": "Bearer " + token,
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "SarkariPe-owner-manual-publisher",
    })
    try:
        with build_opener(_NoRedirect()).open(request, timeout=10) as response:
            if response.status != 200:
                raise ValueError("Unexpected response status.")
            body = response.read(_MAX_RESPONSE + 1)
            if len(body) > _MAX_RESPONSE:
                raise ValueError("Response too large.")
            value = json.loads(body)
            if not isinstance(value, dict):
                raise ValueError("Unexpected response.")
            return value
    except (OSError, URLError, HTTPException, ValueError, TypeError):
        # Do not expose raw requests, headers, response bodies or exceptions.
        raise ValueError("Manual command live verification unavailable.") from None


def verify_live_manual(event, environ=None):
    """Verify the current authoritative comment and locked issue before writes.

    GitHub's event payload is immutable: a later edit/delete is not reflected
    in it. A read-only repository token is mandatory for this additional gate.
    No token is required for ordinary schedules and legacy recovery commands.
    """
    env = os.environ if environ is None else environ
    token = env.get("MANUAL_READ_TOKEN")
    if (not isinstance(token, str) or not token or any(c.isspace() for c in token)):
        raise ValueError("Manual command live verification requires a read token.")
    if (not isinstance(event, ManualEvent) or event.account not in ROUTES
            or command_kind(event.account, event.command) != event.kind
            or (event.command == DSSSB_NOTICE_COMMAND and event.key != DSSSB_NOTICE_KEY)
            or type(event.comment_id) is not int or event.comment_id <= 0):
        raise ValueError("Manual command live verification rejected.")
    issue_number, _ = ROUTES[event.account]
    comment = _read_manual_json(f"/issues/comments/{event.comment_id}", token)
    issue = _read_manual_json(f"/issues/{issue_number}", token)
    user = _object(comment.get("user"))
    created = event.created_at.astimezone(dt.timezone.utc).isoformat().replace("+00:00", "Z")
    if (comment.get("id") != event.comment_id
            or comment.get("issue_url") != f"{_API_ROOT}/issues/{issue_number}"
            or comment.get("body") != event.command
            or comment.get("created_at") != created
            or comment.get("updated_at") != created
            or user.get("id") != OWNER_ID or user.get("login") != OWNER_LOGIN
            or comment.get("author_association") != "OWNER"
            or issue.get("number") != issue_number
            or issue.get("locked") is not True or issue.get("state") != "open"
            or "pull_request" in issue):
        raise ValueError("Manual command was edited, deleted or no longer authorized.")



def verify_live_recovery(payload, issue_number, environ=None):
    """Read back an immutable owner recovery comment; no time-age cutoff."""
    env = os.environ if environ is None else environ
    token = env.get("RECOVERY_READ_TOKEN")
    if not isinstance(token, str) or not token or any(c.isspace() for c in token):
        raise ValueError("Recovery live verification requires a read token.")
    if issue_number not in (800, 820, 886):
        raise ValueError("Recovery issue rejected.")
    expected = _object(payload.get("comment"))
    ident = expected.get("id")
    if type(ident) is not int or ident <= 0 or expected.get("created_at") != expected.get("updated_at"):
        raise ValueError("Recovery live verification rejected.")
    comment = _read_manual_json(f"/issues/comments/{ident}", token)
    issue = _read_manual_json(f"/issues/{issue_number}", token)
    user = _object(comment.get("user"))
    if (comment.get("id") != ident or comment.get("issue_url") != f"{_API_ROOT}/issues/{issue_number}"
            or comment.get("body") != expected.get("body") or comment.get("created_at") != expected.get("created_at")
            or comment.get("updated_at") != expected.get("created_at")
            or user.get("id") != OWNER_ID or user.get("login") != OWNER_LOGIN
            or comment.get("author_association") != "OWNER"
            or issue.get("number") != issue_number or issue.get("locked") is not True
            or issue.get("state") != "open" or "pull_request" in issue):
        raise ValueError("Recovery comment was edited, deleted or no longer authorized.")

if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in ROUTES:
        raise SystemExit("Expected a configured manual publishing account.")
    event = manual_event(sys.argv[1], dt.datetime.now(TZ))
    if event is not None:
        verify_live_manual(event)
    # Fixed enums only: issue text and token never enter shell or logs.
    with Path(os.environ["GITHUB_OUTPUT"]).open("a", encoding="utf-8") as fh:
        fh.write("mode=" + ("manual" if event else "not_manual") + "\n")
        if event is not None:
            fh.write("command=" + event.command + "\n")
