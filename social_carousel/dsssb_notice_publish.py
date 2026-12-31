"""Single-day, single-key owner-only DSSSB recruitment publication.

Existing schedule/recovery workflows and pinned helpers remain byte-identical.
Only this isolated workflow may accept this exact new command, and it shares
the same Nursing ledger, account verification, media and concurrency.
"""
import argparse
import datetime as dt
import json
import os
import re
from dataclasses import dataclass
from pathlib import Path

from manual_publish_event import (REPOSITORY, REPOSITORY_ID, OWNER_ID, OWNER_LOGIN, TZ,
                                  _API_ROOT, _read_manual_json)

COMMAND="dsssb-notice-2026-12-30"
DAY=dt.date(2026,12,31)
KEY="2026-12-31-manual-nursing-dsssb-70-26"
WORKFLOW="dsssb-nursing-notice-2026-12-30.yml"
ISSUE=800

@dataclass(frozen=True)
class NoticeEvent:
    comment_id:int
    run_id:str
    stamp:dt.datetime

def obj(value):
    return value if isinstance(value,dict) else {}

def validate_event(payload,now,env,*,initial=True):
    repo=obj(payload.get("repository")); issue=obj(payload.get("issue"))
    comment=obj(payload.get("comment")); user=obj(comment.get("user")); sender=obj(payload.get("sender"))
    expected_ref=f"{REPOSITORY}/.github/workflows/{WORKFLOW}@refs/heads/main"
    run_id=env.get("GITHUB_RUN_ID","")
    if (env.get("GITHUB_EVENT_NAME")!="issue_comment" or env.get("GITHUB_REF")!="refs/heads/main"
            or env.get("GITHUB_REPOSITORY")!=REPOSITORY or env.get("GITHUB_REPOSITORY_ID")!=str(REPOSITORY_ID)
            or env.get("GITHUB_RUN_ATTEMPT")!="1" or env.get("GITHUB_ACTOR_ID")!=str(OWNER_ID)
            or env.get("GITHUB_WORKFLOW_REF")!=expected_ref or not re.fullmatch(r"[1-9][0-9]*",run_id)):
        raise ValueError("DSSSB notice workflow context rejected.")
    if (payload.get("action")!="created" or repo.get("id")!=REPOSITORY_ID or repo.get("full_name")!=REPOSITORY
            or repo.get("default_branch")!="main" or obj(repo.get("owner")).get("id")!=OWNER_ID
            or issue.get("number")!=ISSUE or issue.get("locked") is not True or issue.get("state")!="open"
            or "pull_request" in issue or sender.get("id")!=OWNER_ID or user.get("id")!=OWNER_ID
            or sender.get("login")!=OWNER_LOGIN or user.get("login")!=OWNER_LOGIN
            or comment.get("author_association")!="OWNER" or comment.get("body")!=COMMAND
            or type(comment.get("id")) is not int or comment["id"]<=0):
        raise ValueError("DSSSB notice owner command rejected.")
    created=comment.get("created_at")
    if not isinstance(created,str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z",created) or comment.get("updated_at")!=created:
        raise ValueError("DSSSB notice comment must be new and unchanged.")
    stamp=dt.datetime.fromisoformat(created[:-1]+"+00:00")
    age=now-stamp
    if stamp.astimezone(TZ).date()!=DAY or now.astimezone(TZ).date()!=DAY or not dt.timedelta(0)<=age<=dt.timedelta(minutes=30 if initial else 60):
        raise ValueError("DSSSB notice authorization expired.")
    return NoticeEvent(comment["id"],run_id,stamp)

def verify_live(event,env):
    token=env.get("DSSSB_READ_TOKEN","")
    if not isinstance(token,str) or not token or any(c.isspace() for c in token):
        raise ValueError("DSSSB notice requires repository read token.")
    comment=_read_manual_json(f"/issues/comments/{event.comment_id}",token)
    issue=_read_manual_json(f"/issues/{ISSUE}",token)
    user=obj(comment.get("user")); stamp=event.stamp.astimezone(dt.timezone.utc).isoformat().replace("+00:00","Z")
    if (comment.get("id")!=event.comment_id or comment.get("issue_url")!=f"{_API_ROOT}/issues/{ISSUE}"
        or comment.get("body")!=COMMAND or comment.get("created_at")!=stamp or comment.get("updated_at")!=stamp
        or user.get("id")!=OWNER_ID or user.get("login")!=OWNER_LOGIN or comment.get("author_association")!="OWNER"
        or issue.get("number")!=ISSUE or issue.get("locked") is not True or issue.get("state")!="open"
        or "pull_request" in issue):
        raise ValueError("DSSSB notice owner comment was edited, deleted or no longer authorized.")

def authorize(*,initial=True):
    if os.environ.get("IG_PUBLISH_ENABLED","") not in ("","true"):
        raise RuntimeError("Live Nursing publication paused.")
    with Path(os.environ["GITHUB_EVENT_PATH"]).open(encoding="utf-8") as fh:
        payload=json.load(fh)
    event=validate_event(payload,dt.datetime.now(TZ),os.environ,initial=initial)
    verify_live(event,os.environ)
    return event

def prepare_notice():
    # Rendering is deliberately unavailable to the standard-library-only
    # read-only gate. Import the media stack only after authorization.
    from dsssb_notice import prepare_notice as render
    return render()

def verify_account(meta,expected=None):
    import nursing_brand as nursing
    import publisher as p
    user=p.verify_nursing_account(meta,expected)
    if nursing.current_username()!=nursing.NEW_USERNAME:
        raise RuntimeError("DSSSB notice requires exact current Nursing handle.")
    return user

def publish():
    event=authorize()
    import publisher as p
    meta=p.connected_meta()
    p.check_carousel_checkout(p.ROOT)
    state=p.State(p.ROOT)
    try:
        if not p.test_confirmed(state.data):
            raise RuntimeError("Historical verified carousel bootstrap missing.")
        if p.unresolved_publication(state.data):
            raise RuntimeError("Prior ambiguous or unverified publication must be reconciled manually.")
        if p.existing_slot(state.data,KEY) is not None:
            prior=state.data["slots"][KEY]["status"]
            print("DSSSB one-off key already occupied:",prior)
            if prior!="published": raise RuntimeError("Prior incomplete DSSSB notice must be reconciled manually.")
            return
        user=verify_account(meta)
        _,images,cap,metadata,_=prepare_notice()
        verify_account(meta,user)
        if authorize(initial=False)!=event: raise RuntimeError("DSSSB notice authorization changed before reservation.")
        p.check_carousel_checkout(p.ROOT)
        entry={"status":"reserved",**metadata,"caption":cap,"permalink_verified":False,
               "publishing_source":"manual_comment","content_type":COMMAND,"owner_comment_id":event.comment_id,
               "github_run_id":event.run_id,"nominal_slot":False}
        state.data["slots"][KEY]=entry
        state.save("Reserve "+KEY+" before sending media")
        hosted=p.TemporaryMedia(p.ROOT,KEY,images)
        entry.update(media_ref=hosted.ref,media_commit=hosted.commit)
        state.save("Record exact temporary carousel media ref "+KEY)
        urls=[f"https://raw.githubusercontent.com/{REPOSITORY}/{hosted.commit}/{i}.jpg" for i in range(1,7)]
        p.validate_public_images(urls)
        container=meta.build(user,urls,cap)
        verify_account(meta,user)
        if authorize(initial=False)!=event: raise RuntimeError("DSSSB notice authorization changed before intent.")
        p.check_carousel_checkout(p.ROOT)
        entry.update(status="publishing",creation_id=container,media_ref=hosted.ref)
        state.save("Record "+KEY+" publish intent")
        p.check_carousel_checkout(p.ROOT)
        if authorize(initial=False)!=event: raise RuntimeError("DSSSB notice authorization changed after intent.")
        media_id=meta.publish(user,container)
        entry.update(status="published",media_id=media_id)
        state.save("Record confirmed Instagram media "+KEY)
        permalink=meta.verified_permalink(media_id)
        entry.update(permalink=permalink,permalink_verified=True)
        state.save("Verify Instagram carousel permalink "+KEY)
        print("Published:",permalink)
        try:hosted.remove_confirmed()
        except RuntimeError:print("Verified publication; temporary media cleanup failed.")
    finally:
        state.close()

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--gate",action="store_true")
    args=ap.parse_args()
    if args.gate:
        authorize()
        with Path(os.environ["GITHUB_OUTPUT"]).open("a",encoding="utf-8") as fh:
            fh.write("authorized=true\n")
    else:
        publish()
