"""Isolated, opt-in publishing for @sarkaripe.exams. No credential logging."""
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"social_carousel"))
import argparse
import datetime as dt
import json
import os
import re
import tempfile
from zoneinfo import ZoneInfo
from publisher import Meta, run_git, validate_public_images, write_media, DEFAULT_API_VERSION
from bank import CRONS, SUBJECTS, choose
from priority import TOPICS, eligible
from ai import prepare
from render import render,caption,HANDLE

ACCOUNT="sarkaripe.exams"
REPOSITORY="lazyinvestor1209/aiims-norcet-staff-nurse-resources"
REPOSITORY_ID="1471139370"
STATE_BRANCH="sarkaripe-exams-publisher-state"
MEDIA_PREFIX="refs/heads/sarkaripe-exams-social-media/"
TZ=ZoneInfo("Asia/Kolkata")

class ExamsMeta(Meta):
    """Inherited HTTPS transport, bearer header and publishing methods;
    the Nursing account check is NEVER called."""
    def verify(self):
        user=self.user_id
        if not user:
            matches=set(); cursors=set()
            params={"fields":"id,username","limit":"100"}
            for _ in range(20):
                result=self.call("me/assigned_instagram_accounts",params)
                for row in result.get("data",[]):
                    candidate=str(row.get("id",""))
                    if row.get("username","").lower()==ACCOUNT and candidate.isdigit(): matches.add(candidate)
                paging=result.get("paging",{})
                if not paging.get("next"): break
                cursor=paging.get("cursors",{}).get("after")
                if not isinstance(cursor,str) or not cursor or cursor in cursors:
                    raise RuntimeError("Account discovery pagination incomplete.")
                cursors.add(cursor); params["after"]=cursor
            else: raise RuntimeError("Account discovery limit reached.")
            if len(matches)!=1:
                raise RuntimeError("Expected exactly one assigned Exams account. Check Meta asset access.")
            user=matches.pop()
        result=self.call(user,{"fields":"id,username"})
        if str(result.get("id",""))!=user or result.get("username","").lower()!=ACCOUNT:
            raise RuntimeError("Configured token or ID does not match @sarkaripe.exams.")
        return user

def meta():
    if not os.environ.get("EXAMS_META_TOKEN"):
        print("Selected Meta secret is missing. Do not print or paste the token.")
        raise RuntimeError("Selected Meta secret missing.")
    return ExamsMeta(os.environ.get("EXAMS_META_TOKEN",""),
        os.environ.get("EXAMS_IG_API_VERSION") or DEFAULT_API_VERSION,
        os.environ.get("EXAMS_IG_USER_ID",""))

def verify_account(api):
    try: user=api.verify()
    except Exception:
        print("Exact Exams account access check failed. Inspect Meta asset assignment and optional Exams user ID.")
        raise RuntimeError("Exams account access not verified.") from None
    try: api.verify_quota(user)
    except Exception:
        print("Exams content-publishing quota check failed; authorization or quota is unavailable.")
        raise RuntimeError("Exams quota not verified.") from None
    return user

def slot_for(now,cron):
    if cron not in CRONS: raise RuntimeError("Unknown Exams cron.")
    hour=CRONS[cron]
    target=now.replace(hour=hour,minute=30,second=0,microsecond=0)
    if not 0<=(now-target).total_seconds()<=90*60:
        raise RuntimeError("Outside the scheduled delivery window.")
    return f"{target.date().isoformat()}-{hour:02d}30",hour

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
    return slot_for(now,os.environ.get("EXAMS_IG_CRON",""))

def current_main(root):
    sha=os.environ.get("GITHUB_SHA","")
    if (not re.fullmatch("[a-f0-9]{40}",sha) or run_git(root,"rev-parse","HEAD")!=sha
            or run_git(root,"ls-remote","--heads","origin","refs/heads/main").split()[:1]!=[sha]):
        raise RuntimeError("Exams runner does not have exact current main.")

def fresh():
    return {"version":1,"account":ACCOUNT,"slots":{},"used_ids":[],"used_stems":[]}

def validate_state(data):
    if (data.get("version")!=1 or data.get("account")!=ACCOUNT
        or not isinstance(data.get("slots"),dict) or not isinstance(data.get("used_ids"),list)
        or not isinstance(data.get("used_stems"),list)):
        raise RuntimeError("Unknown or mismatched Exams ledger.")
    for entry in data["slots"].values():
        if (entry.get("status")!="published" or entry.get("permalink_verified") is not True
            or not str(entry.get("media_id","")).isdigit()
            or not re.fullmatch(r"https://(?:www\.)?instagram\.com/p/[A-Za-z0-9_-]+/?",entry.get("permalink",""))):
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
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}-\d{4}",slot): raise RuntimeError("Invalid media slot.")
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

def build(hour,date,used,prior_stems=(),require=False,preview=False):
    try: originals=choose(hour,date,used)
    except RuntimeError:
        print("Reviewed Exams question inventory unavailable or exhausted; refill before publishing.")
        raise
    key=os.environ.get("GEMINI_API_KEY","")
    enabled=(not preview and os.environ.get("EXAMS_GEMINI_ENABLED","true")=="true")
    questions,images,mode,model,reviewer=prepare(originals,key,enabled,render,require)
    if set(q.fingerprint for q in questions)&set(prior_stems):
        if require: raise RuntimeError("Gemini duplicated a prior question.")
        questions,images,mode,model,reviewer=originals,render(originals),"reviewed_bank",None,None
    if set(q.fingerprint for q in questions)&set(prior_stems):
        raise RuntimeError("Reviewed original duplicated a prior stem.")
    if not all(eligible(q) for q in questions): raise RuntimeError("Topic evidence missing.")
    print("Content source: "+mode,flush=True)
    return questions,images,caption(questions,hour),mode

def live(root=ROOT):
    now=dt.datetime.now(TZ); slot,hour=authorize(now); current_main(root)
    state=State(root)
    try:
        if slot in state.data["slots"]:
            print("Exams slot already published; no duplicate."); return
        api=meta(); user=verify_account(api)
        print("Exact Exams account verified; no Nursing account accepted.",flush=True)
        questions,images,cap,mode=build(hour,now.date(),state.data["used_ids"],state.data["used_stems"])
        if authorize(dt.datetime.now(TZ))!=(slot,hour): raise RuntimeError("Slot window closed.")
        current_main(root)
        entry={"status":"reserved","source":mode,"questions":[q.id for q in questions],
               "topics":[q.topic for q in questions],"topic_evidence":{q.topic:list(TOPICS[q.topic][2]) for q in questions}}
        state.data["slots"][slot]=entry
        state.data["used_ids"].extend(q.id for q in questions)
        state.data["used_stems"].extend(q.fingerprint for q in questions)
        state.save("Reserve Exams slot "+slot)
        hosted=TemporaryMedia(root,slot,images)
        entry.update(media_ref=hosted.ref,media_commit=hosted.commit)
        state.save("Record Exams temporary media "+slot)
        urls=hosted.urls(); validate_public_images(urls)
        container=api.build(user,urls,cap)
        if authorize(dt.datetime.now(TZ))!=(slot,hour): raise RuntimeError("Slot window closed.")
        current_main(root)
        # Recheck exact account immediately before irreversible publish.
        if api.verify()!=user: raise RuntimeError("Exams account changed.")
        entry.update(status="publishing",creation_id=container)
        state.save("Record Exams publish intent "+slot)
        mid=api.publish(user,container)
        entry.update(status="published",media_id=mid,permalink_verified=False)
        state.save("Record Exams confirmed media "+slot)
        link=api.verified_permalink(mid)
        entry.update(permalink=link,permalink_verified=True)
        state.save("Verify Exams permalink "+slot)
        print("Verified Exams publication: "+link,flush=True)
        try: hosted.remove_confirmed()
        except RuntimeError: print("Publication verified; temporary media cleanup requires review.")
    finally: state.close()

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("mode",choices=["preview","verify-account","verify-gemini","publish"])
    ap.add_argument("--slot",type=int,choices=list(SUBJECTS),default=6)
    ap.add_argument("--output",type=Path,default=Path("exams-preview"))
    args=ap.parse_args()
    if args.mode=="verify-account":
        main_context("workflow_dispatch")
        api=meta(); user=verify_account(api)
        print("EXAMS_ACCOUNT_VERIFIED: exact @sarkaripe.exams; no media created.")
    elif args.mode in ("preview","verify-gemini"):
        require=args.mode=="verify-gemini"
        if require: main_context("workflow_dispatch")
        q,images,cap,mode=build(args.slot,dt.datetime.now(TZ).date(),[],require=require,preview=not require)
        write_media(images,args.output); (args.output/"caption.txt").write_text(cap)
        print("Six-card preview only; no Instagram access or state changes.")
        if require: print("EXAMS_GEMINI_VERIFIED: validated live content.")
    else: live()

if __name__=="__main__":
    try: main()
    except Exception:
        # Never echo unknown exceptions, raw API payloads, headers, IDs,
        # token values, paths or subprocess output in public Actions logs.
        print("Exams workflow stopped safely. Check selected mode, account permission, quota and Exams ledger. No automatic retry.",file=sys.stderr)
        sys.exit(1)
