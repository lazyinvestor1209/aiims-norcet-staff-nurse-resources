"""Isolated, opt-in publishing for the verified JustMockAI Exams account. No credential logging."""
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"social_carousel"))
sys.path.insert(0,str(ROOT))
import argparse
import datetime as dt
import json
import os
import re
import tempfile
import time
import shutil
import hashlib
from urllib import request,error,parse
from zoneinfo import ZoneInfo
from publisher import Meta, NoRedirect, run_git, validate_public_images, write_media, DEFAULT_API_VERSION
from bank import program, CRONS, SLOTS, NEW_SLOTS, THREE_REEL_SLOTS, SCHEDULE_CUTOVER, THREE_REELS_CUTOVER, slots_for, format_for, choose, history_dates
from exams_recovery_event import event_mode, require_nominal_slot_open, require_generic_manual_open
from priority import TOPICS
from reels import timed_plan, concept_plan, encode, reel_caption, MCQ_SECONDS, CONCEPT_SECONDS
from ai import prepare
from voice_reels import (validate_voice_attempts, voice_enabled, reserve_voice_attempt, require_voice_epoch,
                         voice_plan, render_voice, DISCLOSURE)
from render import render,caption,formula_carousel,mcq_carousel
from branding import EXACT_EXAMS_ID, permitted_username, verified_profile
from manual_publish_event import manual_event,verify_live_manual
import manual_content

ACCOUNT="sarkaripe.exams"
REPOSITORY="lazyinvestor1209/aiims-norcet-staff-nurse-resources"
REPOSITORY_ID="1471139370"
STATE_BRANCH="sarkaripe-exams-publisher-state"
MEDIA_PREFIX="refs/heads/sarkaripe-exams-social-media/"
TZ=ZoneInfo("Asia/Kolkata")

def required_exams_user_id(value):
    if not isinstance(value,str) or value!=EXACT_EXAMS_ID:
        raise RuntimeError("Set EXAMS_IG_USER_ID to the existing authorized Exams Graph account ID. Account discovery is disabled.")
    return value

class ExamsIdentityError(RuntimeError):
    """Only fixed diagnostic categories, never provider bodies or account values."""
    def __init__(self,category):
        self.category=category if category in ("EXAMS_DIRECT_ACCOUNT_PERMISSION_DENIED","EXAMS_DIRECT_ACCOUNT_UNAVAILABLE","EXAMS_ACCOUNT_IDENTITY_MISMATCH") else "EXAMS_DIRECT_ACCOUNT_UNAVAILABLE"
        super().__init__("Exams account access not verified.")

class ExamsMeta(Meta):
    """Inherited HTTPS transport and publishing methods; Nursing verify is never called."""
    def verify(self):
        user=required_exams_user_id(self.user_id)
        try: result=self.call(user,{"fields":"id,username"})
        except RuntimeError as exc:
            # The shared transport sanitizes HTTP errors. Map only recognized
            # permission error shapes to a fixed category; echo no error text.
            denial=re.match(r"^Instagram API HTTP (?:401|403)(?:;|$)|^Instagram API HTTP 400; Meta code (?:10|190|200)(?:/\d+)?;",str(exc))
            raise ExamsIdentityError("EXAMS_DIRECT_ACCOUNT_PERMISSION_DENIED" if denial else "EXAMS_DIRECT_ACCOUNT_UNAVAILABLE") from None
        name=result.get("username")
        if str(result.get("id",""))!=user or not permitted_username(user,name):
            raise ExamsIdentityError("EXAMS_ACCOUNT_IDENTITY_MISMATCH")
        self.verified_username=name.lower()
        return user

def configured_exams_user_id():
    try:
        return required_exams_user_id(os.environ.get("EXAMS_IG_USER_ID",""))
    except RuntimeError:
        # Do not reveal the configured value, including malformed input.
        print("EXAMS_CONFIG_ID_MISSING_OR_INVALID: set the exact authorized EXAMS_IG_USER_ID; discovery disabled.")
        raise

def meta():
    user=configured_exams_user_id()
    if not os.environ.get("EXAMS_META_TOKEN"):
        print("EXAMS_CONFIG_TOKEN_MISSING: selected token secret missing; do not paste the value.")
        raise RuntimeError("Selected Meta secret missing.")
    try:
        return ExamsMeta(os.environ.get("EXAMS_META_TOKEN",""),
            os.environ.get("EXAMS_IG_API_VERSION") or DEFAULT_API_VERSION,user)
    except RuntimeError:
        print("EXAMS_CONFIG_TOKEN_OR_API_VERSION_INVALID: inspect the selected token and API version securely.")
        raise RuntimeError("Exams configuration invalid.") from None

def verify_account(api,expected=None,expected_username=None):
    try:
        user=api.verify()
        if (expected is not None and user!=expected) or (expected_username is not None and api.verified_username!=expected_username):
            raise ExamsIdentityError("EXAMS_ACCOUNT_IDENTITY_MISMATCH")
    except ExamsIdentityError as exc:
        print(exc.category+": direct Exams identity check failed; inspect the configured asset and authorization.")
        raise RuntimeError("Exams account access not verified.") from None
    except Exception:
        print("EXAMS_DIRECT_ACCOUNT_UNAVAILABLE: direct Exams identity check failed.")
        raise RuntimeError("Exams account access not verified.") from None
    try: api.verify_quota(user)
    except Exception:
        print("EXAMS_QUOTA_UNKNOWN_OR_EXHAUSTED: authorization or content-publishing quota unavailable.")
        raise RuntimeError("Exams quota not verified.") from None
    return user

def slot_for(now,cron):
    if cron not in CRONS:
        print("EXAMS_SCHEDULE_UNKNOWN_CRON: unrecognized native schedule; no publication.",flush=True)
        raise RuntimeError("Unknown Exams cron.")
    hour=CRONS[cron]
    target=now.replace(hour=hour,minute=0,second=0,microsecond=0)
    if hour not in slots_for(target.date()):
        print(f"EXAMS_SCHEDULE_SLOT_NOT_APPROVED: nominal {hour:02d}:00 IST is not in this date's plan; no publication.",flush=True)
        raise RuntimeError("Exams slot not approved on this date.")
    elapsed=(now-target).total_seconds()
    if not 0<=elapsed<=90*60:
        # The cron expression, not the runner's wall-clock hour, identifies
        # the nominal slot. GitHub can deliver a scheduled event hours late.
        # Never remap the event to a newer slot or bypass the owner recovery gate.
        reason="early" if elapsed<0 else "late"
        print(f"EXAMS_SCHEDULE_WINDOW_MISSED: nominal {hour:02d}:00 IST event is {reason}; no scheduled publication.",flush=True)
        raise RuntimeError("Outside the scheduled delivery window.")
    return f"{target.date().isoformat()}-{hour:02d}00",hour

def main_context(event):
    if (os.environ.get("GITHUB_REPOSITORY")!=REPOSITORY
        or os.environ.get("GITHUB_REPOSITORY_ID")!=REPOSITORY_ID
        or os.environ.get("GITHUB_REF")!="refs/heads/main"
        or os.environ.get("GITHUB_EVENT_NAME")!=event):
        raise RuntimeError("Unexpected Exams workflow context.")

def authorize(now):
    main_context("schedule")
    if os.environ.get("GITHUB_RUN_ATTEMPT")!="1":
        raise RuntimeError("Reruns cannot publish.")
    if os.environ.get("EXAMS_IG_PUBLISH_ENABLED")!="true":
        raise RuntimeError("Exams scheduled publishing is disabled.")
    if os.environ.get("EXAMS_IG_TOKEN_SOURCE")!="dedicated":
        raise RuntimeError("Select verified Exams token source before publishing.")
    slot,hour=slot_for(now,os.environ.get("EXAMS_IG_CRON",""))
    require_nominal_slot_open(now,dt.date.fromisoformat(slot[:10]),hour)
    return slot,hour

def authorize_owner(now):
    main_context("issue_comment")
    if os.environ.get("EXAMS_IG_PUBLISH_ENABLED")!="true" or os.environ.get("EXAMS_IG_TOKEN_SOURCE")!="dedicated":
        raise RuntimeError("Exams publishing disabled or dedicated token not selected.")
    _,slot,hour=event_mode(now,initial=False,check_live=True)
    return slot,hour

def authorize_manual(now,initial=False):
    main_context("issue_comment")
    if os.environ.get("EXAMS_IG_PUBLISH_ENABLED")!="true" or os.environ.get("EXAMS_IG_TOKEN_SOURCE")!="dedicated":
        raise RuntimeError("Exams publishing disabled or dedicated token not selected.")
    event=manual_event("exams",now,initial=initial)
    if event is None:raise RuntimeError("Not an Exams manual command.")
    require_generic_manual_open(now,event.command)
    verify_live_manual(event)
    return event

def current_main(root):
    sha=os.environ.get("GITHUB_SHA","")
    if (not re.fullmatch("[a-f0-9]{40}",sha) or run_git(root,"rev-parse","HEAD")!=sha
            or run_git(root,"ls-remote","--heads","origin","refs/heads/main").split()[:1]!=[sha]):
        raise RuntimeError("Exams runner does not have exact current main.")

def fresh():
    return {"version":1,"account":ACCOUNT,"slots":{},"used_ids":[],"used_stems":[]}

def known_manual_failure(slot,entry):
    # A proven pre-intent failure cannot have published. Keep the key occupied
    # and reject all ambiguous or malformed ledger records as before.
    comment=entry.get("comment_id")
    command=entry.get("content_type")
    return (entry.get("status")=="failed_before_publish"
            and entry.get("failure_stage")=="before_publish_intent"
            and entry.get("trigger")=="owner_manual"
            and entry.get("publishing_source")=="owner_manual"
            and type(comment) is int and comment>0
            and isinstance(slot,str)
            and re.fullmatch(r"\d{4}-\d{2}-\d{2}-manual-exams-"+str(comment),slot) is not None
            and isinstance(command,str) and command in manual_content.KINDS
            and entry.get("kind")==manual_content.KINDS[command]
            and isinstance(entry.get("workflow_run"),str)
            and re.fullmatch(r"[1-9][0-9]*",entry["workflow_run"]) is not None
            and all(k not in entry for k in ("creation_id","media_id","permalink","verified_at"))
            and entry.get("permalink_verified",False) is False)

def validate_state(data):
    validate_voice_attempts(data)
    if (data.get("version")!=1 or data.get("account")!=ACCOUNT
        or not isinstance(data.get("slots"),dict) or not isinstance(data.get("used_ids"),list)
        or not isinstance(data.get("used_stems"),list)):
        raise RuntimeError("Unknown or mismatched Exams ledger.")
    for slot,entry in data["slots"].items():
        if known_manual_failure(slot,entry):continue
        if (entry.get("status")!="published" or entry.get("permalink_verified") is not True
            or not str(entry.get("media_id","")).isdigit()
            or not re.fullmatch(r"https://(?:www\.)?instagram\.com/"+("reel" if entry.get("kind") in ("concept_reel","mcq_reel") else "p")+r"/[A-Za-z0-9_-]+/?",entry.get("permalink",""))):
            raise RuntimeError("Unresolved Exams publication; reconcile before another publish.")

class State:
    def __init__(self,root):
        self.root=root; self.tmp=tempfile.TemporaryDirectory()
        self.path=Path(self.tmp.name)/"state"
        self.ref="refs/heads/"+STATE_BRANCH
        try:
            if run_git(root,"ls-remote","--heads","origin",self.ref):
                run_git(root,"fetch","--no-tags","--depth=1","origin",self.ref)
                run_git(root,"worktree","add","--detach",str(self.path),"FETCH_HEAD")
            else:
                run_git(root,"worktree","add","--detach","--no-checkout",str(self.path),"HEAD")
                run_git(self.path,"switch","--orphan",STATE_BRANCH)
            ledger=self.path/"ledger.json"
            self.data=json.loads(ledger.read_text()) if ledger.exists() else fresh()
            validate_state(self.data)
        except Exception:
            self.close()
            raise
    def save(self,message):
        (self.path/"ledger.json").write_text(json.dumps(self.data,indent=2,sort_keys=True)+"\n")
        run_git(self.path,"add","--","ledger.json")
        run_git(self.path,"-c","user.name=SarkariPe Exams Publisher","-c","user.email=actions@users.noreply.github.com","commit","-m","[CF-Pages-Skip] "+message)
        run_git(self.path,"push","origin",f"HEAD:{self.ref}")
    def close(self):
        try:
            if self.path.exists(): run_git(self.root,"worktree","remove","--force",str(self.path))
        finally: self.tmp.cleanup()

class TemporaryMedia:
    def __init__(self,root,slot,images):
        self.root=root; self.ref=MEDIA_PREFIX+slot
        if not re.fullmatch(r"(?:\d{4}-\d{2}-\d{2}-\d{4}|2026-12-29-extra|\d{4}-\d{2}-\d{2}-manual-exams-[1-9][0-9]*)",slot): raise RuntimeError("Invalid media slot.")
        if run_git(root,"ls-remote","--heads","origin",self.ref):
            raise RuntimeError("Exams temporary media already exists.")
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"media"
            run_git(root,"worktree","add","--detach","--no-checkout",str(path),"HEAD")
            try:
                run_git(path,"switch","--orphan",self.ref.removeprefix("refs/heads/"))
                paths=write_media(images,path)
                run_git(path,"add","--",*[p.name for p in paths])
                run_git(path,"-c","user.name=SarkariPe Exams Publisher","-c","user.email=actions@users.noreply.github.com","commit","-m","[CF-Pages-Skip] Exams temporary carousel "+slot)
                self.commit=run_git(path,"rev-parse","HEAD")
                run_git(path,"push","origin",f"HEAD:{self.ref}")
            finally: run_git(root,"worktree","remove","--force",str(path))
    def urls(self):
        return [f"https://raw.githubusercontent.com/{REPOSITORY}/{self.commit}/{i}.jpg" for i in range(1,7)]
    def remove_confirmed(self):
        current=run_git(self.root,"ls-remote","--heads","origin",self.ref).split()
        if current and current[0]==self.commit:
            run_git(self.root,"push",f"--force-with-lease={self.ref}:{self.commit}","origin",":"+self.ref)

class TemporaryReelMedia(TemporaryMedia):
    def __init__(self,root,slot,folder):
        self.root=root; self.ref=MEDIA_PREFIX+slot
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}-(?:\d{4}|manual-exams-[1-9][0-9]*)",slot):raise RuntimeError("Invalid Reel slot.")
        if run_git(root,"ls-remote","--heads","origin",self.ref):raise RuntimeError("Exams Reel media already exists.")
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"media"
            run_git(root,"worktree","add","--detach","--no-checkout",str(path),"HEAD")
            try:
                run_git(path,"switch","--orphan",self.ref.removeprefix("refs/heads/"))
                for name in ("reel.mp4","cover.jpg"):shutil.copyfile(folder/name,path/name)
                run_git(path,"add","--","reel.mp4","cover.jpg")
                run_git(path,"-c","user.name=SarkariPe Exams Publisher","-c","user.email=actions@users.noreply.github.com","commit","-m","[CF-Pages-Skip] Exams temporary Reel "+slot)
                self.commit=run_git(path,"rev-parse","HEAD")
                if not re.fullmatch("[a-f0-9]{40}",self.commit):raise RuntimeError("Invalid media commit.")
                run_git(path,"push","origin",f"HEAD:{self.ref}")
            finally:run_git(root,"worktree","remove","--force",str(path))
    def urls(self):
        return {name:f"https://raw.githubusercontent.com/{REPOSITORY}/{self.commit}/{name}" for name in ("reel.mp4","cover.jpg")}

def validate_public_reel(urls,folder,hashes):
    opener=request.build_opener(NoRedirect())
    for name in ("reel.mp4","cover.jpg"):
        size=(folder/name).stat().st_size
        for attempt in range(6):
            try:
                with opener.open(request.Request(urls[name],method="GET"),timeout=25) as resp:
                    allowed=("video/mp4","application/octet-stream") if name.endswith(".mp4") else ("image/jpeg","application/octet-stream")
                    if resp.status!=200 or resp.geturl()!=urls[name] or resp.headers.get("Content-Type","").split(";")[0].lower() not in allowed:
                        raise RuntimeError("Public media mismatch.")
                    digest=hashlib.sha256();length=0
                    while True:
                        chunk=resp.read(128*1024)
                        if not chunk:break
                        length+=len(chunk)
                        if length>size:raise RuntimeError("Public media size mismatch.")
                        digest.update(chunk)
                    if length!=size or digest.hexdigest()!=hashes[name]:raise RuntimeError("Public media hash mismatch.")
                    break
            except (error.HTTPError,error.URLError,TimeoutError,RuntimeError,OSError):
                if attempt==5:raise RuntimeError("Exams public Reel assets unavailable.") from None
                time.sleep(5)

def build_reel(api,user,urls,cap,*,narrated=False):
    params={"media_type":"REELS","video_url":urls["reel.mp4"],"cover_url":urls["cover.jpg"],"caption":cap,"share_to_feed":"true"}
    if narrated:
        if getattr(api,"base",None)!="https://graph.facebook.com/v27.0/" or DISCLOSURE not in cap:
            raise RuntimeError("Narrated Reel disclosure required.")
        params["is_ai_generated"]="true"
    result=api.call(user+"/media",params,True)
    container=str(result.get("id",""))
    if not container.isdigit():raise RuntimeError("Invalid Exams Reel container.")
    for _ in range(60):
        status=api.call(container,{"fields":"status_code"}).get("status_code")
        if status=="FINISHED":return container
        if status in ("ERROR","EXPIRED","PUBLISHED"):raise RuntimeError("Unexpected Exams Reel status.")
        time.sleep(5)
    raise RuntimeError("Exams Reel processing timed out.")

def verified_reel_permalink(api,user,media_id):
    try:result=api.call(media_id,{"fields":"id,media_type,media_product_type,permalink,owner,username"})
    except RuntimeError:result=api.call(media_id,{"fields":"id,media_type,permalink,owner,username"})
    url=parse.urlsplit(result.get("permalink",""))
    owner=result.get("owner",{}).get("id") if isinstance(result.get("owner",{}),dict) else None
    username=result.get("username")
    owned=(user==EXACT_EXAMS_ID and (str(owner)==user or permitted_username(user,username)))
    if owner is not None and str(owner)!=user:owned=False
    if username is not None and not permitted_username(user,username):owned=False
    if (str(result.get("id",""))!=media_id or result.get("media_type")!="VIDEO" or result.get("media_product_type","REELS")!="REELS" or not owned or url.scheme!="https" or url.netloc not in ("www.instagram.com","instagram.com") or not re.fullmatch(r"/reel/[A-Za-z0-9_-]+/?",url.path) or url.query or url.fragment):
        raise RuntimeError("Exams Reel permalink/account could not be verified.")
    return parse.urlunsplit(url)

def renderer_for(hour,day):
    return {"carousel":render,"concept_carousel":manual_content.teaching,"formula_carousel":formula_carousel,
            "mcq_carousel":mcq_carousel,"concept_reel":concept_plan,"mcq_reel":timed_plan}[format_for(hour,day)]

def caption_for(questions,hour,day):
    fmt=format_for(hour,day)
    if fmt=="concept_carousel":return manual_content.manual_caption(questions,"concept")
    if fmt=="formula_carousel":return caption(questions,hour,day,forced_mode="formula")
    if fmt=="mcq_carousel":return caption(questions,hour,day,forced_mode="mcq")
    if fmt=="carousel":return caption(questions,hour,day)
    return reel_caption(questions,fmt)

def build(hour,date,used,prior_stems=(),require=False,preview=False,history=None,*,force_quality=False):
    # Keep both historical and present ten-AM carousel in its existing lane.
    # Explicit offline reviewed-bank tests may exercise future carousel visuals;
    # production calls never force quality for a carousel.
    if slots_for(date)[hour]=="carousel" and not force_quality:
        from quality import legacy_carousel_scope
        with legacy_carousel_scope():
            return _build(hour,date,used,prior_stems,require,preview,history,force_quality=False)
    return _build(hour,date,used,prior_stems,require,preview,history,force_quality=force_quality)

def _build(hour,date,used,prior_stems=(),require=False,preview=False,history=None,*,force_quality=False):
    from quality import accepted
    try: originals=choose(hour,date,used,prior_stems,history,force_quality=True) if force_quality else choose(hour,date,used,prior_stems,history)
    except RuntimeError:
        print("EXAMS_INVENTORY_NO_ELIGIBLE_QUESTIONS: check source coverage and cooldown.")
        raise
    key=os.environ.get("EXAMS_GEMINI_API_KEY","")
    enabled=(not preview and os.environ.get("EXAMS_GEMINI_ENABLED","true")=="true")
    renderer=renderer_for(hour,date)
    questions,images,mode,model,reviewer=prepare(originals,key,enabled,renderer,require)
    if any(not q.revision_of and q.fingerprint in set(prior_stems) for q in questions):
        if require: raise RuntimeError("Gemini duplicated a prior question.")
        questions,images,mode,model,reviewer=originals,renderer(originals),"reviewed_bank",None,None
    if any(not q.revision_of and q.fingerprint in set(prior_stems) for q in questions):
        raise RuntimeError("Reviewed original duplicated a prior stem.")
    if mode=="reviewed_bank":
        if any(q.revision_of for q in questions): mode="reviewed_revision"
        elif any(q.id.startswith("renew-") for q in questions): mode="validated_generator"
    if force_quality and not all(accepted(q) for q in questions):
        raise RuntimeError("SSC editorial quality gate rejected scheduled content.")
    print("Content source: "+mode,flush=True)
    return questions,images,caption_for(questions,hour,date),mode

def build_manual(event,used,prior_stems=()):
    if manual_content.KINDS[event.command]=="carousel":
        from quality import legacy_carousel_scope
        with legacy_carousel_scope():
            return _build_manual(event,used,prior_stems)
    return _build_manual(event,used,prior_stems)

def _build_manual(event,used,prior_stems=()):
    from quality import accepted, legacy_carousel_active
    command=event.command
    originals=manual_content.select(command,event.key,used,prior_stems)
    renderer=manual_content.renderer(command)
    key=os.environ.get("EXAMS_GEMINI_API_KEY","")
    enabled=os.environ.get("EXAMS_GEMINI_ENABLED","true")=="true"
    questions,images,mode,_,_=prepare(originals,key,enabled,renderer)
    prior=set(prior_stems)
    if any(q.revision_of or q.fingerprint in prior for q in questions):
        questions,images,mode=originals,renderer(originals),"reviewed_bank"
    if any(q.revision_of or q.fingerprint in prior for q in questions):
        raise RuntimeError("Manual Exams content must be fresh.")
    if mode=="reviewed_bank" and any(q.id.startswith("renew-") for q in questions):
        mode="validated_generator"
    if not legacy_carousel_active() and not all(accepted(q) for q in questions):raise RuntimeError("SSC editorial quality gate rejected manual content.")
    return questions,images,manual_content.manual_caption(questions,command),mode

def live(root=ROOT,authorize_fn=None,gate=None,trigger="schedule",manual=False):
    auth=authorize_fn or authorize
    now=dt.datetime.now(TZ)
    event=authorize_manual(now,initial=True) if manual else None
    slot,hour=(event.key,None) if event else auth(now)
    def same_authorization():
        if event:
            return authorize_manual(dt.datetime.now(TZ))==event
        return auth(dt.datetime.now(TZ))==(slot,hour)
    configured_exams_user_id() # reject missing or malformed ID before Git or Meta network work
    current_main(root)
    state=State(root)
    reel_tmp=tempfile.TemporaryDirectory()
    entry=None; reservation_saved=False; intent_started=False
    try:
        if slot in state.data["slots"] or (not manual and slot.endswith("00") and slot[:-2]+"30" in state.data["slots"]):
            print("Exams slot already published; no duplicate."); return
        if gate is not None and not gate(state.data,now):
            print("One-time Exams launch gate not yet eligible; no publication.");return
        api=meta(); user=verify_account(api)
        username=api.verified_username
        nominal_day=dt.date.fromisoformat(slot[:10])
        planned_kind=manual_content.KINDS[event.command] if event else slots_for(nominal_day)[hour]
        narrated=planned_kind!="carousel" and voice_enabled(state.data,api,now=dt.datetime.now(TZ))
        require_voice_epoch(planned_kind,narrated,dt.datetime.now(TZ))
        if not event and planned_kind!="carousel":program.require_program_reel(nominal_day,hour,narrated=narrated)
        if narrated and (slot in state.data.get("voice_attempts",{}) or (not manual and slot.endswith("00") and slot[:-2]+"30" in state.data.get("voice_attempts",{}))):
            raise RuntimeError("Voice slot already reserved; reconcile.")
        narration=None
        print("Exact Exams account verified; no Nursing account accepted.",flush=True)
        with verified_profile(user,username):
            if event:
                questions,images,cap,mode=build_manual(event,state.data["used_ids"],state.data["used_stems"])
                kind=manual_content.KINDS[event.command]
            else:
                nominal_day=dt.date.fromisoformat(slot[:10])
                # Late historical Reels retain nominal key/date/format but use current source-reviewed quality.
                kwargs={"force_quality":True} if narrated else {}
                questions,images,cap,mode=build(hour,nominal_day,state.data["used_ids"],state.data["used_stems"],history=history_dates(state.data["slots"]),**kwargs)
                kind=slots_for(nominal_day)[hour]
            if kind!=planned_kind:raise RuntimeError("Unexpected content format.")
            if narrated:
                cap=cap+"\n\n"+DISCLOSURE
                if len(cap)>2200:raise RuntimeError("Narrated caption exceeds platform limit.")
                phases=voice_plan(kind,questions,require_3d=True) if not event and program.needs_3d(nominal_day,hour) else voice_plan(kind,questions)
        if kind!="carousel":
            folder=Path(reel_tmp.name)
            if narrated:
                def reserve_calls(calls):
                    verify_account(api,user,username)
                    if not same_authorization():raise RuntimeError("Slot window closed.")
                    if gate is not None and not gate(state.data,dt.datetime.now(TZ)):raise RuntimeError("Launch gate closed.")
                    current_main(root)
                    require_voice_epoch(kind,narrated,dt.datetime.now(TZ))
                    reserve_voice_attempt(state.data,slot,os.environ.get("GITHUB_RUN_ID",""),dt.datetime.now(dt.timezone.utc),calls)
                    state.save("Reserve Exams voice quota "+slot)
                    return True
                hashes,narration=render_voice(phases,folder,reserve_calls,os.environ["EXAMS_GEMINI_API_KEY"])
                if not event and program.needs_3d(nominal_day,hour) and not narration.get("motion"):
                    raise RuntimeError("Required verified 3D MCQ output missing; no publication.")
            else:hashes=encode(images,folder)
        verify_account(api,user,username)
        if not same_authorization(): raise RuntimeError("Slot window closed.")
        if gate is not None and not gate(state.data,dt.datetime.now(TZ)):raise RuntimeError("One-time Exams launch gate closed.")
        current_main(root)
        require_voice_epoch(kind,narrated,dt.datetime.now(TZ))
        entry={"status":"reserved","trigger":trigger,"kind":kind,"source":mode,"questions":[q.id for q in questions],"topics":[q.topic for q in questions],"topic_evidence":{q.topic:list(dict.fromkeys([*TOPICS[q.topic][2],*(x.evidence for x in questions if x.topic==q.topic and x.evidence)])) for q in questions}}
        if event:entry.update(content_type=event.command,comment_id=event.comment_id,workflow_run=event.run_id,publishing_source="owner_manual")
        if kind!="carousel":entry["asset_sha256"]=hashes
        if narration is not None:entry["narration"]=narration
        state.data["slots"][slot]=entry
        state.data["used_ids"].extend(q.id for q in questions)
        state.data["used_stems"].extend(q.fingerprint for q in questions)
        state.save("Reserve Exams slot "+slot)
        reservation_saved=True
        require_voice_epoch(kind,narrated,dt.datetime.now(TZ))
        hosted=TemporaryMedia(root,slot,images) if kind=="carousel" else TemporaryReelMedia(root,slot,folder)
        entry.update(media_ref=hosted.ref,media_commit=hosted.commit)
        state.save("Record Exams temporary media "+slot)
        require_voice_epoch(kind,narrated,dt.datetime.now(TZ))
        urls=hosted.urls()
        if kind=="carousel":
            validate_public_images(urls);container=api.build(user,urls,cap)
        else:
            validate_public_reel(urls,folder,hashes)
            require_voice_epoch(kind,narrated,dt.datetime.now(TZ))
            container=build_reel(api,user,urls,cap,narrated=True) if narrated else build_reel(api,user,urls,cap)
        verify_account(api,user,username)
        if not same_authorization(): raise RuntimeError("Slot window closed.")
        if gate is not None and not gate(state.data,dt.datetime.now(TZ)):raise RuntimeError("One-time Exams launch gate closed.")
        current_main(root)
        require_voice_epoch(kind,narrated,dt.datetime.now(TZ))
        entry.update(status="publishing",creation_id=container)
        intent_started=True
        state.save("Record Exams publish intent "+slot)
        if (manual or trigger=="owner_recovery") and not same_authorization():raise RuntimeError("Owner authorization changed after intent.")
        require_voice_epoch(kind,narrated,dt.datetime.now(TZ))
        mid=api.publish(user,container)
        entry.update(status="published",media_id=mid,permalink_verified=False)
        state.save("Record Exams confirmed media "+slot)
        link=api.verified_permalink(mid) if kind=="carousel" else verified_reel_permalink(api,user,mid)
        entry.update(permalink=link,permalink_verified=True,verified_at=dt.datetime.now(dt.timezone.utc).isoformat())
        state.save("Verify Exams permalink "+slot)
        print("Verified Exams publication: "+link,flush=True)
        try: hosted.remove_confirmed()
        except RuntimeError: print("Publication verified; temporary media cleanup requires review.")
    except Exception:
        if manual and reservation_saved and not intent_started and entry is not None:
            entry.update(status="failed_before_publish",failure_stage="before_publish_intent")
            try:state.save("Record known Exams manual pre-intent failure "+slot)
            except RuntimeError:print("Manual failure status unavailable; retain reservation for reconciliation.")
        raise
    finally:
        reel_tmp.cleanup();state.close()

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("mode",choices=["preview","verify-account","verify-gemini","publish","manual"])
    ap.add_argument("--slot",type=int,choices=sorted(set(NEW_SLOTS)|set(THREE_REEL_SLOTS)),default=6)
    ap.add_argument("--output",type=Path,default=Path("exams-preview"))
    args=ap.parse_args()
    if args.mode=="verify-account":
        main_context("workflow_dispatch")
        api=meta(); user=verify_account(api)
        print("EXAMS_ACCOUNT_VERIFIED: exact authorized Exams profile; no media created.")
    elif args.mode in ("preview","verify-gemini"):
        require=args.mode=="verify-gemini"
        if require:
            event=os.environ.get("GITHUB_EVENT_NAME")
            if event not in ("workflow_dispatch","push"): raise RuntimeError("Unexpected Gemini verification context.")
            main_context(event)
            if event=="push":
                with Path(os.environ["GITHUB_EVENT_PATH"]).open(encoding="utf-8") as f: payload=json.load(f)
                if "[exams-gemini-check]" not in payload.get("head_commit",{}).get("message",""):
                    raise RuntimeError("Gemini verification push marker missing.")
                current_main(ROOT)
        preview_day=max(dt.datetime.now(TZ).date(),SCHEDULE_CUTOVER,THREE_REELS_CUTOVER)
        q,images,cap,mode=build(args.slot,preview_day,[],require=require,preview=not require,force_quality=slots_for(preview_day)[args.slot]!="carousel")
        if slots_for(preview_day)[args.slot]=="carousel":write_media(images,args.output)
        else:encode(images,args.output)
        (args.output/"caption.txt").write_text(cap)
        print("Exams preview only; no Instagram access or state changes.")
        if require: print("EXAMS_GEMINI_VERIFIED: validated live content.")
    elif args.mode=="manual":
        live(trigger="owner_manual",manual=True)
    else:
        if os.environ.get("GITHUB_EVENT_NAME")=="issue_comment":
            mode,_,_=event_mode(dt.datetime.now(TZ),initial=False)
            live(authorize_fn=authorize_owner,trigger="owner_recovery" if mode=="recover" else "owner_extra")
        else: live()

if __name__=="__main__":
    try: main()
    except Exception:
        # Never echo unknown exceptions, raw API payloads, headers, IDs,
        # token values, paths or subprocess output in public Actions logs.
        print("Exams workflow stopped safely. Check selected mode, account permission, quota and Exams ledger. No automatic retry.",file=sys.stderr)
        sys.exit(1)
