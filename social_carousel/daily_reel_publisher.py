"""Independent daily Reel publisher. One nominal slot per IST day, no test post.

Uses the shared account, quota, ledger and concurrency safeguards. Only the
new daily schedule or exact locked owner recovery event can reach publication.
The renderer selects fresh, independently checked original fact-bank entries.
"""
import argparse
import datetime as dt
from fractions import Fraction
from hashlib import sha1,sha256
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from PIL import Image
from publisher import (ROOT,State,run_git,connected_meta,test_confirmed,historical_stems,
                       near_duplicate,remember_questions)
from question_bank import load_bank,normalized_stem
from fact_bank import load_facts,REL,SOURCES
from verified_pyq import ROWS as RESERVED_PYQ
from reel_test_publisher import (check_mp4_layout,check_checkout,verify_public_media,
                                 build_reel,verified_reel_permalink,MAX_VIDEO,MAX_COVER,FILES)
from daily_reel_event import REPOSITORY,TZ,FIRST_DAY,event_trigger

AUDIO_DESCRIPTOR="Original programmed soft tonal mallet/piano harmony, crisp accelerating ticks, short bright reveal/outro; no sampled music, noise or rain"
PRIOR_TEST="reel-test-2026-12-28"

def source_blob(root):
    path=(root/REL).resolve()
    if not path.is_relative_to(root.resolve()) or not path.is_file():
        raise RuntimeError("Reviewed daily Reel fact source is unavailable.")
    data=path.read_bytes()
    return sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()

def eligible_facts(root,ledger,bank):
    """Independent guard, not just a claim from the renderer."""
    compiled=load_facts(root)
    history=historical_stems(ledger,bank)
    reserved={normalized_stem(row["stem"]) for row in RESERVED_PYQ}
    history.update(reserved)
    by_id={q.id:q for q in bank}
    used_ids=set(ledger["used_ids"]);used_stems=set(ledger["used_stems"])
    items=[]
    for q in compiled:
        if (not q.id.startswith("fact:") or q.path!=REL.as_posix()
                or q.label!="NORCET-style practice" or q.exam!="NORCET-style practice"
                or q.difficulty not in ("Easy","Medium") or by_id.get(q.id)!=q
                or len(q.evidence)!=1 or q.evidence[0] not in SOURCES.values()
                or not q.evidence[0].startswith(("https://training.seer.cancer.gov/","https://www.cdc.gov/"))
                or q.id in used_ids or q.stem_hash in used_stems
                or any(near_duplicate(normalized_stem(q.stem),past) for past in history)):
            continue
        items.append(q)
    return items

def verify_daily_assets(folder):
    video,cover=(folder/name for name in FILES)
    if any(p.is_symlink() or not p.is_file() for p in (video,cover)):
        raise RuntimeError("Daily Reel output files missing or unsafe.")
    if not 0<video.stat().st_size<=MAX_VIDEO or not 0<cover.stat().st_size<=MAX_COVER:
        raise RuntimeError("Daily Reel video or cover size outside limits.")
    check_mp4_layout(video)
    with Image.open(cover) as im:
        if im.format!="JPEG" or im.mode!="RGB" or im.size!=(1080,1920):
            raise RuntimeError("Daily Reel cover must be 1080x1920 RGB JPEG.")
        im.verify()
    try:
        probe=json.loads(subprocess.run(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(video)],
                      check=True,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,timeout=30).stdout)
        streams=probe["streams"]; v=[x for x in streams if x["codec_type"]=="video"]; a=[x for x in streams if x["codec_type"]=="audio"]
        duration=float(probe["format"]["duration"])
        if (len(streams)!=2 or len(v)!=1 or len(a)!=1 or not 26.9<=duration<=27.2
                or v[0]["codec_name"]!="h264" or v[0]["width"]!=1080 or v[0]["height"]!=1920
                or v[0]["pix_fmt"]!="yuv420p" or v[0].get("field_order")!="progressive"
                or Fraction(v[0]["avg_frame_rate"])!=30 or int(v[0]["nb_frames"])!=810
                or int(v[0].get("bit_rate",probe["format"]["bit_rate"]))>25_000_000
                or a[0]["codec_name"]!="aac" or not 0<int(a[0]["sample_rate"])<=48000
                or a[0]["channels"] not in (1,2) or not 0<int(a[0]["bit_rate"])<=160000):
            raise ValueError("Unexpected stream format.")
    except (KeyError,ValueError,TypeError,ZeroDivisionError,subprocess.SubprocessError):
        raise RuntimeError("Daily Reel failed exact duration/codec checks.") from None
    return {name:sha256((folder/name).read_bytes()).hexdigest() for name in FILES}

def verify_daily_preview(root,folder,ledger,bank,expected_id=None):
    eligible={q.id:q for q in eligible_facts(root,ledger,bank)}
    e=json.loads((folder/"evidence.json").read_text(encoding="utf-8"))
    q=eligible.get(e.get("id"))
    if (q is None or (expected_id is not None and q.id!=expected_id)
            or e.get("stem")!=q.stem or e.get("stem_hash")!=q.stem_hash
            or e.get("source")!=REL.as_posix() or e.get("source_blob")!=source_blob(root)
            or e.get("source_locator")!=q.id or tuple(e.get("options",[]))!=q.options
            or e.get("letter")!=q.letter or e.get("explanation")!=q.explanation
            or e.get("subject")!=q.subject or e.get("difficulty")!=q.difficulty
            or tuple(e.get("references",[]))!=q.evidence
            or e.get("question_seconds")!=15 or e.get("answer_reveal_seconds")!=15
            or e.get("answer_seconds")!=7 or e.get("duration_seconds")!=27 or e.get("audio")!=AUDIO_DESCRIPTOR):
        raise RuntimeError("Daily Reel evidence does not match eligible reviewed fact or approved timing.")
    caption=(folder/"caption.txt").read_text(encoding="utf-8").strip()
    if (not caption or len(caption)>2200 or "@sarkaripe.nursing" not in caption
            or "sarkaripe.pages.dev" not in caption or "Original exam-pattern practice, not an official PYQ." not in caption
            or any(ref not in caption for ref in q.evidence)):
        raise RuntimeError("Daily Reel caption/source verification failed.")
    hashes=verify_daily_assets(folder)
    return q,caption,hashes,len(eligible)-1

class TemporaryDailyReelMedia:
    """Host only the approved current nominal Reel MP4 and cover."""
    def __init__(self,root,folder,slot):
        if not re.fullmatch(r"reel-[0-9]{4}-[0-9]{2}-[0-9]{2}",slot):
            raise RuntimeError("Invalid daily Reel slot.")
        self.repo=root;self.ref="refs/heads/sarkaripe-social-media/"+slot
        if run_git(root,"ls-remote","--heads","origin",self.ref):
            raise RuntimeError("Daily Reel media ref already exists; never overwrite.")
        with tempfile.TemporaryDirectory() as td:
            work=Path(td)/"media"
            run_git(root,"worktree","add","--detach","--no-checkout",str(work),"HEAD")
            try:
                run_git(work,"switch","--orphan",self.ref.removeprefix("refs/heads/"))
                for name in FILES: shutil.copyfile(folder/name,work/name)
                run_git(work,"add","--",*FILES)
                run_git(work,"-c","user.name=SarkariPe Publisher","-c","user.email=actions@users.noreply.github.com",
                        "commit","-m","[CF-Pages-Skip] Temporary daily Reel "+slot)
                self.commit=run_git(work,"rev-parse","HEAD")
                if not re.fullmatch("[a-f0-9]{40}",self.commit): raise RuntimeError("Unexpected daily Reel media commit.")
                run_git(work,"push","origin",f"HEAD:{self.ref}")
            finally: run_git(root,"worktree","remove","--force",str(work))
    def urls(self):
        return {name:f"https://raw.githubusercontent.com/{REPOSITORY}/{self.commit}/{name}" for name in FILES}
    def remove_confirmed(self):
        current=run_git(self.repo,"ls-remote","--heads","origin",self.ref).split()
        if current and current[0]==self.commit:
            run_git(self.repo,"push",f"--force-with-lease={self.ref}:{self.commit}","origin",":"+self.ref)
        elif current: print("Daily Reel media ref changed; retained for reconciliation.")

def require_trigger():
    return event_trigger(dt.datetime.now(TZ))

def paused():
    return any(os.environ.get(k,"") not in ("","true") for k in ("IG_PUBLISH_ENABLED","IG_REEL_PUBLISH_ENABLED"))

def reel_bootstrap_confirmed(ledger):
    prior=ledger["slots"].get(PRIOR_TEST,{})
    return (test_confirmed(ledger) and prior.get("status")=="published"
            and prior.get("content_mode")=="reel_test" and prior.get("permalink_verified") is True
            and bool(prior.get("permalink")))

def publish_daily(root):
    trigger=require_trigger()
    if paused(): print("Daily Reel publishing paused; no changes.");return
    check_checkout(root)
    state=State(root);entry=None;reservation_saved=False;intent_started=False
    try:
        if not reel_bootstrap_confirmed(state.data):
            raise RuntimeError("Verified one-time Reel and carousel bootstrap required.")
        existing=state.data["slots"].get(trigger.slot)
        if existing is not None:
            if existing.get("status")=="published" and existing.get("permalink_verified") is True:
                print("Daily Reel already published; no duplicate. Post:",existing["permalink"]);return
            raise RuntimeError("Daily Reel nominal slot already occupied; never retry automatically.")
        if any(v.get("status")=="publishing" or
               (k.startswith("reel-") and v.get("status")=="published" and v.get("permalink_verified") is not True)
               for k,v in state.data["slots"].items()):
            raise RuntimeError("Prior ambiguous or unverified Reel publication requires reconciliation.")
        bank=load_bank(root)
        allowed={q.id:q for q in eligible_facts(root,state.data,bank)}
        if not allowed:
            print("DAILY_REEL_RESERVE_LOW: 0 eligible fresh reviewed facts. No publication.")
            raise RuntimeError("No unused eligible daily Reel question.")
        from daily_reel_preview import select_daily_question,render_daily_reel
        selected=select_daily_question(root,state.data,trigger.day)
        if allowed.get(selected.id)!=selected:
            raise RuntimeError("Daily renderer selected unreviewed or duplicate question.")
        with tempfile.TemporaryDirectory() as td:
            folder=Path(td)
            render_daily_reel(folder,root=root,ledger=state.data,day=trigger.day,question=selected)
            q,caption,hashes,remaining=verify_daily_preview(root,folder,state.data,bank,expected_id=selected.id)
            if require_trigger()!=trigger or paused():raise RuntimeError("Daily Reel authorization changed before reservation.")
            meta=connected_meta();user=meta.verify();meta.verify_quota(user)
            if remaining<7:
                print(f"DAILY_REEL_RESERVE_LOW: {remaining} unused reviewed candidate facts after selection; replenish.",flush=True)
            entry={"status":"reserved","content_mode":"daily_reel","nominal_slot":False,
                   "nominal_ist":"20:15","local_date":trigger.day.isoformat(),"trigger":trigger.mode,
                   "owner_comment_id":trigger.comment_id,"github_run_id":trigger.run_id,
                   "questions":[q.id],"stems":[q.stem_hash],"caption":caption,"asset_sha256":hashes,
                   "eligible_reel_candidates_remaining":remaining,"permalink_verified":False,
                   "evidence":[{"path":q.path,"source_blob":source_blob(root),"source_locator":q.id,
                                "links":list(q.evidence),"difficulty":q.difficulty,"answer_reveal_seconds":15,
                                "duration_seconds":27}]}
            state.data["slots"][trigger.slot]=entry
            remember_questions(state.data,[q],bank)
            state.save("Reserve fresh daily Reel "+trigger.slot)
            reservation_saved=True
            hosted=TemporaryDailyReelMedia(root,folder,trigger.slot)
            entry.update(media_ref=hosted.ref,media_commit=hosted.commit)
            state.save("Record exact temporary daily Reel media ref")
            urls=hosted.urls();verify_public_media(urls,hashes,folder)
            container=build_reel(meta,user,urls,caption)
            if require_trigger()!=trigger or paused():raise RuntimeError("Daily Reel authorization changed before intent.")
            entry.update(status="publishing",creation_id=container)
            intent_started=True
            state.save("Record daily Reel publish intent "+trigger.slot)
            media_id=meta.publish(user,container)
            entry.update(status="published",media_id=media_id)
            state.save("Record confirmed daily Reel media ID "+trigger.slot)
            permalink=verified_reel_permalink(meta,user,media_id)
            entry.update(permalink=permalink,permalink_verified=True)
            state.save("Verify exact daily Reel permalink "+trigger.slot)
            try:hosted.remove_confirmed()
            except RuntimeError:print("Verified daily Reel published; temporary media cleanup failed.")
            print("Verified daily Reel:",permalink)
    except Exception:
        if reservation_saved and not intent_started and entry is not None:
            entry.update(status="failed_before_publish",failure_stage="before_publish_intent")
            try:state.save("Record known daily Reel pre-intent failure; no publication")
            except RuntimeError:print("Could not persist known failure; retain reservation for reconciliation.")
        raise
    finally:state.close()

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--verify-preview",type=Path)
    opts=ap.parse_args()
    if opts.verify_preview:
        from publisher import fresh_state
        q,_,_,remaining=verify_daily_preview(ROOT,opts.verify_preview,fresh_state(),load_bank(ROOT))
        print("Verified original daily source, 15-second countdown, 27-second video and custom cover; no account mutation. Remaining candidate estimate:",remaining)
        return
    publish_daily(ROOT)

if __name__=="__main__":main()
