"""Independent daily Reel publisher. Date-effective nominal slots per IST day, no test post.

Uses the shared account, quota, ledger and concurrency safeguards. Only the
new daily schedule or exact locked owner recovery event can reach publication.
The renderer selects fresh, independently checked original fact-bank entries.
"""
import nursing_brand as nursing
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

from PIL import Image,ImageChops,ImageStat
from io import BytesIO
from publisher import (ROOT,State,run_git,connected_meta,test_confirmed,historical_stems,
                       near_duplicate,remember_questions,unresolved_publication,verify_nursing_account,existing_slot)
from question_bank import load_bank,normalized_stem
from fact_bank import load_facts,REL,SOURCES
from verified_pyq import ROWS as RESERVED_PYQ
from reel_test_publisher import (check_mp4_layout,check_checkout,verify_public_media,
                                 build_reel,verified_reel_permalink,MAX_VIDEO,MAX_COVER,FILES)
from daily_reel_event import REPOSITORY,TZ,FIRST_DAY,event_trigger
from schedule_profile import SCHEDULE_CUTOVER,THREE_REELS_CUTOVER,carousel_hours,reel_hours,reel_kind,requires_pair,program

AUDIO_DESCRIPTOR="Original programmed soft tonal mallet/piano harmony, two crisp accelerating countdowns, one bright answer reveal and gentle promotional outro; no sampled music, noise or rain"
PRIOR_TEST="reel-test-2026-12-28"

def source_blob(root):
    path=(root/REL).resolve()
    if not path.is_relative_to(root.resolve()) or not path.is_file():
        raise RuntimeError("Reviewed daily Reel fact source is unavailable.")
    data=path.read_bytes()
    return sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()

def eligible_facts(root,ledger,bank,allow_pair_slot=None,allow_medium=False):
    """Independent guard, not just a claim from the renderer."""
    compiled=load_facts(root)
    history=historical_stems(ledger,bank)
    reserved={normalized_stem(row["stem"]) for row in RESERVED_PYQ}
    history.update(reserved)
    held=[entry for key,entry in ledger["slots"].items() if key!=allow_pair_slot]
    held_ids={entry.get("paired_question_id") for entry in held}
    if allow_pair_slot is None:
        from paired_topics import future_pair_ids
        held_ids.update(future_pair_ids(ledger))
    held_hashes={entry.get("paired_stem_hash") for entry in held}
    history.update(normalized_stem(entry["paired_stem_text"]) for entry in held if entry.get("paired_stem_text"))
    by_id={q.id:q for q in bank}
    used_ids=set(ledger["used_ids"]);used_stems=set(ledger["used_stems"])
    items=[]
    for q in compiled:
        if (not q.id.startswith("fact:") or q.path!=REL.as_posix()
                or q.label!="NORCET-style practice" or q.exam!="NORCET-style practice"
                or q.difficulty not in (("Easy","Medium") if allow_medium else ("Easy",)) or by_id.get(q.id)!=q
                or len(q.evidence)!=1 or q.evidence[0] not in SOURCES.values()
                or not q.evidence[0].startswith(("https://training.seer.cancer.gov/","https://www.cdc.gov/"))
                or q.id in used_ids or q.stem_hash in used_stems or q.id in held_ids or q.stem_hash in held_hashes
                or any(near_duplicate(normalized_stem(q.stem),past) for past in history)):
            continue
        items.append(q)
    return items

def verify_daily_assets(folder,seconds=53):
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
        if (len(streams)!=2 or len(v)!=1 or len(a)!=1 or not seconds-.1<=duration<=seconds+.2
                or v[0]["codec_name"]!="h264" or v[0]["width"]!=1080 or v[0]["height"]!=1920
                or v[0]["pix_fmt"]!="yuv420p" or v[0].get("field_order")!="progressive"
                or Fraction(v[0]["avg_frame_rate"])!=30 or int(v[0]["nb_frames"])!=round(seconds*30)
                or int(v[0].get("bit_rate",probe["format"]["bit_rate"]))>25_000_000
                or a[0]["codec_name"]!="aac" or not 0<int(a[0]["sample_rate"])<=48000
                or a[0]["channels"] not in (1,2) or not 0<int(a[0]["bit_rate"])<=160000):
            raise ValueError("Unexpected stream format.")
    except (KeyError,ValueError,TypeError,ZeroDivisionError,subprocess.SubprocessError):
        raise RuntimeError("Daily Reel failed exact duration/codec checks.") from None
    return {name:sha256((folder/name).read_bytes()).hexdigest() for name in FILES}

def verify_mcq_frames(folder,q,second,day):
    """Sample encoded boundary frames, compare to actual approved compositions.
    Codec checks alone cannot ensure the second stage hasn't become a reveal.
    """
    from daily_reel_preview import (question_frame,answer_frame,daily_promo,design)
    base=design.background()
    expected=[
        (0.5,question_frame(base,q,15)),(14.5,question_frame(base,q,1)),
        (15.5,answer_frame(base,q)),(29.5,answer_frame(base,q)),
        (30.5,question_frame(base,second,15,second=True)),
        (44.5,question_frame(base,second,1,second=True)),
        (45.5,daily_promo(base,day)),(52.5,daily_promo(base,day))]
    region=(86,386,994,1455)
    def delta(left,right,box=region):
        return sum(ImageStat.Stat(ImageChops.difference(left.crop(box),right.crop(box))).mean)/3
    with Image.open(folder/"cover.jpg") as cover:
        if delta(cover.convert("RGB"),expected[0][1])>8:
            raise RuntimeError("Daily Reel cover is not the unanswered first question.")
    for at,frame in expected:
        try:
            result=subprocess.run(["ffmpeg","-v","error","-ss",str(at),"-i",str(folder/"reel.mp4"),
                "-frames:v","1","-f","image2pipe","-vcodec","png","-"],check=True,
                stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,timeout=30)
            with Image.open(BytesIO(result.stdout)) as img: actual=img.convert("RGB")
        except (OSError,ValueError,subprocess.SubprocessError):
            raise RuntimeError("Daily Reel boundary frame could not be decoded.") from None
        if actual.size!=frame.size or delta(actual,frame)>8:
            raise RuntimeError(f"Daily Reel boundary at {at} seconds has unexpected content.")
        # Countdown number is a small region: test the region directly on the
        # four sampled question frames, not just a full-image average.
        if at in (0.5,14.5,30.5,44.5) and delta(actual,frame,(820,1346,972,1439))>12:
            raise RuntimeError(f"Daily Reel countdown at {at} seconds is incorrect.")

def verify_daily_preview(root,folder,ledger,bank,expected_id=None,allow_pair_slot=None,draft=None,expected_second_id=None,day=None):
    from daily_reel_preview import (distinct_second,public_second_evidence,evidence_for,daily_caption,
        SECONDS,ANSWER_SECONDS,SECOND_START,SECOND_QUESTION_SECONDS,PROMO_SECONDS)
    eligible={q.id:q for q in eligible_facts(root,ledger,bank,allow_pair_slot)}
    second_pool={q.id:q for q in eligible_facts(root,ledger,bank,allow_medium=True)}
    e=json.loads((folder/"evidence.json").read_text(encoding="utf-8"))
    anchor=eligible.get(e.get("id"))
    q=anchor
    if draft is not None:
        from gemini_mcq import bound_to_source
        if anchor is None or not bound_to_source(anchor,draft) or e.get("source_stem_hash")!=anchor.stem_hash:
            raise RuntimeError("Daily Reel AI evidence/source binding failed.")
        q=draft
    elif e.get("source_stem_hash") is not None:
        raise RuntimeError("Unexpected AI draft evidence.")
    if (q is None or q.difficulty!="Easy" or (expected_id is not None and q.id!=expected_id)
            or e.get("exam")!="NORCET-style practice" or e.get("label")!="NORCET-style practice"
            or e.get("stem")!=q.stem or e.get("stem_hash")!=q.stem_hash
            or e.get("source")!=REL.as_posix() or e.get("source_blob")!=source_blob(root)
            or e.get("source_locator")!=q.id or tuple(e.get("options",[]))!=q.options
            or e.get("letter")!=q.letter or e.get("explanation")!=q.explanation
            or e.get("subject")!=q.subject or e.get("difficulty")!=q.difficulty
            or tuple(e.get("references",[]))!=q.evidence
            or e.get("question_seconds")!=15 or e.get("answer_reveal_seconds")!=15
            or e.get("answer_seconds")!=ANSWER_SECONDS or e.get("duration_seconds")!=SECONDS
            or e.get("second_question_start_seconds")!=SECOND_START
            or e.get("second_question_seconds")!=SECOND_QUESTION_SECONDS
            or e.get("promo_seconds")!=PROMO_SECONDS or e.get("second_answer_revealed") is not False
            or e.get("audio")!=AUDIO_DESCRIPTOR):
        raise RuntimeError("Daily Reel evidence does not match eligible reviewed fact or approved timing.")
    unanswered=e.get("second_question")
    second_matches=[item for item in second_pool.values() if isinstance(unanswered,dict) and item.stem_hash==unanswered.get("stem_hash")]
    second=second_matches[0] if len(second_matches)==1 else None
    if (second is None or (expected_second_id is not None and second.id!=expected_second_id)
            or not distinct_second(anchor,second) or not distinct_second(q,second)
            or unanswered!=public_second_evidence(second)):
        raise RuntimeError("Daily Reel evidence has an unsafe or duplicate second question.")
    expected=evidence_for(root,q,second)
    if draft is not None:expected["source_stem_hash"]=anchor.stem_hash
    if e!=expected:
        raise RuntimeError("Daily Reel evidence contains unexpected metadata.")
    caption=(folder/"caption.txt").read_text(encoding="utf-8").strip()
    if (not caption or len(caption)>2200 or caption!=daily_caption(q,second).strip()
            or nursing.handle() not in caption or nursing.URL not in caption
            or "Original exam-pattern practice, not an official PYQ." not in caption
            or "comment A, B, C or D" not in caption
            or any(ref not in caption for ref in q.evidence)):
        raise RuntimeError("Daily Reel caption/source verification failed.")
    hashes=verify_daily_assets(folder,seconds=SECONDS)
    if day is None:raise RuntimeError("Daily Reel verification requires a nominal preview day.")
    verify_mcq_frames(folder,q,second,day)
    return [q,second],caption,hashes,len(set(second_pool)-{q.id,second.id})

class TemporaryDailyReelMedia:
    """Host only the approved current nominal Reel MP4 and cover."""
    def __init__(self,root,folder,slot):
        if not re.fullmatch(r"reel-[0-9]{4}-[0-9]{2}-[0-9]{2}-(06|07|16|18|19|20|22|manual-nursing-[1-9][0-9]*)",slot):
            raise RuntimeError("Invalid daily Reel slot.")
        if re.fullmatch(r"reel-\d{4}-\d{2}-\d{2}-\d{2}",slot):
            try: day=dt.date.fromisoformat(slot[5:15]); hour=int(slot[-2:])
            except ValueError: raise RuntimeError("Invalid nominal Reel date.") from None
            if hour not in reel_hours(day): raise RuntimeError("Invalid Reel kind for nominal date.")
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

def require_trigger(*,initial=True):
    now=dt.datetime.now(TZ)
    trigger=event_trigger(now,initial=initial,check_live=True)
    if trigger.mode=="manual":
        from manual_publish_event import manual_event,verify_live_manual
        verify_live_manual(manual_event("nursing",now,initial=initial))
    return trigger

def paused():
    return any(os.environ.get(k,"") not in ("","true") for k in ("IG_PUBLISH_ENABLED","IG_REEL_PUBLISH_ENABLED"))

def reel_bootstrap_confirmed(ledger):
    prior=ledger["slots"].get(PRIOR_TEST,{})
    return (test_confirmed(ledger) and prior.get("status")=="published"
            and prior.get("content_mode")=="reel_test" and prior.get("permalink_verified") is True
            and bool(prior.get("permalink")))

CONCEPT_AUDIO="Original soft tonal piano/mallet focus instrumental; gentle spaced notes, no countdown ticks, sampled music, noise or rain"

def paired_parent(ledger,day,bank):
    key=day.isoformat()+"-06"
    parent=ledger["slots"].get(key,{})
    if (parent.get("status")!="published" or not re.fullmatch(r"https://(?:www\.)?instagram\.com/p/[A-Za-z0-9_-]+/?",parent.get("permalink",""))
            or parent.get("permalink_verified") is not True
            or parent.get("content_mode")!="concept" or not parent.get("concept_id")):
        raise RuntimeError("07 Reel requires verified same-day 06 concept; no substitute.")
    from paired_topics import PAIRS
    q=next((q for q in bank if q.id==parent.get("paired_question_id")),None)
    if (q is None or q.difficulty!="Easy" or q.id not in PAIRS.get(parent["concept_id"],())
            or q.stem_hash!=parent.get("paired_stem_hash")
            or normalized_stem(q.stem)!=normalized_stem(parent.get("paired_stem_text",""))):
        raise RuntimeError("07 Reel paired source identity changed; no substitute.")
    return key,parent,q

def verify_concept_preview(folder,ledger,lesson,inventory,draft=None):
    if lesson not in inventory:
        raise RuntimeError("Concept Reel lesson not in reviewed inventory.")
    used={entry.get(k) for entry in ledger["slots"].values() for k in
          ("concept_id","image_concept_id","revision_id","concept_reel_id")}
    if lesson["id"] in used: raise RuntimeError("Concept Reel teaching ID already reserved.")
    e=json.loads((folder/"evidence.json").read_text(encoding="utf-8"))
    if (e.get("content_mode")!="concept_reel" or e.get("concept_id")!=lesson["id"]
            or e.get("topic")!=lesson["topic"] or e.get("subject")!=lesson["subject"]
            or e.get("source")!=lesson["source"] or e.get("source_name")!=lesson["source_name"]
            or not lesson["source"].startswith("https://") or e.get("duration_seconds")!=50
            or e.get("teaching_cards")!=5 or e.get("teaching_seconds_each")!=9 or e.get("audio")!=CONCEPT_AUDIO):
        raise RuntimeError("Concept Reel evidence/source/timing mismatch.")
    from gemini_concept import bound_to_source
    from concept_reel_preview import concept_caption
    expected=lesson
    if draft is not None:
        if not bound_to_source(lesson,draft,"concept_reel") or e.get("draft_cards")!=json.loads(json.dumps(draft["cards"])):
            raise RuntimeError("Concept Reel AI draft evidence/source binding failed.")
        expected=draft
    elif "draft_cards" in e:
        raise RuntimeError("Unexpected concept AI draft evidence.")
    caption=(folder/"caption.txt").read_text(encoding="utf-8").strip()
    if (not caption or len(caption)>2200 or nursing.handle() not in caption
            or nursing.URL not in caption or lesson["source"] not in caption
            or caption!=concept_caption(expected).strip()):
        raise RuntimeError("Concept Reel caption lacks reviewed source/brand.")
    return caption,verify_daily_assets(folder,seconds=50),e

def gemini_draft(anchor,ledger,bank,required=False):
    """Conservatively draft one eligible practice question; never change its key.
    On invalid output, unavailable API, duplicate or overflow, retain the exact
    reviewed source question. No state writes or publication happen here.
    """
    if not required and os.environ.get("IG_GEMINI_ENABLED")!="true":
        return None,{"origin":"verified-bank","reason":"disabled"}
    from gemini_mcq import Gemini,Rejected,generate_batch,bound_to_source
    from daily_reel_preview import question_frame,answer_frame,design,QUESTION_SECONDS
    from difflib import SequenceMatcher
    history=historical_stems(ledger,bank)
    history.update(normalized_stem(row["stem"]) for row in RESERVED_PYQ)
    history.update(normalized_stem(v["paired_stem_text"]) for v in ledger["slots"].values()
                   if v.get("paired_stem_text") and v.get("paired_question_id")!=anchor.id)
    hashes=set(ledger["used_stems"])
    def duplicate(stem):
        from question_bank import fingerprint
        norm=normalized_stem(stem)
        return fingerprint(stem) in hashes or any(near_duplicate(norm,old) for old in history)
    def previous(_q,stem):
        norm=normalized_stem(stem)
        return sorted(history,key=lambda old:(-SequenceMatcher(None,norm,old,autojunk=False).ratio(),old))[:16]
    try:
        drafts,model,reviewer=generate_batch(Gemini(os.environ.get("GEMINI_API_KEY","")),
                                           [anchor],previous,duplicate)
        draft=drafts[0]
        if not bound_to_source(anchor,draft): raise Rejected("source binding failed")
        base=design.background()
        question_frame(base,draft,QUESTION_SECONDS)
        answer_frame(base,draft)
    except (Rejected,ValueError,AssertionError,RuntimeError) as exc:
        # Never print response text or keys. No live write or retry.
        reason=str(exc) if isinstance(exc,Rejected) else "draft does not fit approved layout"
        print("GEMINI_FALLBACK: "+reason,flush=True)
        if required: raise RuntimeError("Gemini read-only verification failed: "+reason) from None
        return None,{"origin":"verified-bank","reason":reason}
    print("GEMINI_REVIEWED: "+model+" reviewed by "+reviewer,flush=True)
    return draft,{"origin":"gemini-reviewed","draft_model":model,"review_model":reviewer,
                  "source_stem_hash":anchor.stem_hash}

def prepare_reel(root,folder,ledger,bank,day,hour,*,gemini=False,require_gemini=False,voice_client=None):
    if hour not in reel_hours(day): raise RuntimeError("Unknown Reel slot for nominal date.")
    kind=reel_kind(day,hour)
    program.require_program_reel(day,hour,narrated=voice_client is not None)
    if kind=="concept_reel":
        from concept_reel_preview import select_concept_reel,render_concept_reel,REEL_LESSONS,preflight_concept
        from gemini_concept import render_or_fallback
        if voice_client is not None:
            from nursing_hindi import choose_concept
            lesson=choose_concept(REEL_LESSONS,ledger)
            from nursing_voice import concept_plan,render_verified
            from concept_reel_preview import concept_caption
            used={entry.get(k) for entry in ledger["slots"].values() for k in
                  ("concept_id","image_concept_id","revision_id","concept_reel_id")}
            if lesson not in REEL_LESSONS or lesson["id"] in used or not lesson["source"].startswith("https://"):
                raise RuntimeError("Narrated concept is not eligible in the reviewed inventory.")
            caption,hashes,narration=render_verified(folder,concept_plan(lesson,day),concept_caption(lesson),voice_client)
            return [],caption,hashes,{"content_mode":"concept_reel","concept_id":lesson["id"],
                "concept_reel_id":lesson["id"],"topic":lesson["topic"],"questions":[],"stems":[],
                "content_generation":{"origin":"verified-bank","reason":"source-exact English visuals and reviewed Hindi narration"},
                "evidence":[{"source":lesson["source_name"],"links":[lesson["source"]],
                             "duration_seconds":narration["duration_seconds"]}],"narration":narration}
        lesson=select_concept_reel(root,ledger,day)
        selected,_,origin=render_or_fallback(lesson,"concept_reel",preflight_concept,gemini=gemini,required=require_gemini)
        draft=selected if origin["origin"]=="gemini-reviewed" else None
        render_concept_reel(folder,root=root,ledger=ledger,day=day,lesson=lesson,draft=draft)
        caption,hashes,evidence=verify_concept_preview(folder,ledger,lesson,REEL_LESSONS,draft=draft)
        metadata={"content_mode":"concept_reel","concept_id":lesson["id"],"concept_reel_id":lesson["id"],
                  "topic":lesson["topic"],"questions":[],"stems":[],"content_generation":origin,
                  "evidence":[{"source":lesson["source_name"],"links":[lesson["source"]],"duration_seconds":50}]}
        return [],caption,hashes,metadata
    from daily_reel_preview import select_daily_question,select_second_question,render_daily_reel,distinct_second,SECONDS,candidates
    parent_key=None;parent=None
    case_selected=False
    if requires_pair(day,hour):
        parent_key,parent,selected=paired_parent(ledger,day,bank)
        if voice_client is not None:
            from nursing_hindi import fact_body
            if fact_body(selected) is None:
                raise RuntimeError("Historical paired question needs exact Hindi review; no substitute.")
    elif voice_client is not None:
        from nursing_hindi import choose_first
        selected,case_selected=choose_first(candidates(root,ledger),day,clinical=(kind=="clinical_mcq_reel"))
        if kind=="clinical_mcq_reel" and not case_selected:
            print("NURSING_HINDI_CLINICAL_RESERVE_LOW: no unused reviewed Hindi scenario; using reviewed original MCQ.",flush=True)
    elif kind=="clinical_mcq_reel":
        # Prefer an existing genuinely scenario-worded source-bound Easy
        # fact; no unreviewed clinical scenarios or fabricated case labels.
        cases=[q for q in candidates(root,ledger)
               if re.match(r"^(?:A|An|The) (?:nurse|healthcare worker|patient|client|caregiver|child|infant|newborn)\b",q.stem,re.I)]
        if cases:
            selected=min(cases,key=lambda q:sha256((day.isoformat()+"|"+str(hour)+"|"+q.id).encode()).hexdigest())
            case_selected=True
        else:
            print("CLINICAL_REEL_CASE_RESERVE_LOW: no unused reviewed scenario; using ordinary original MCQ.",flush=True)
            selected=select_daily_question(root,ledger,day)
    else:
        selected=select_daily_question(root,ledger,day)
    allowed={q.id:q for q in eligible_facts(root,ledger,bank,parent_key)}
    if selected.difficulty!="Easy" or allowed.get(selected.id)!=selected:
        if not allowed: print("DAILY_REEL_RESERVE_LOW: 0 eligible reviewed facts; no publication.",flush=True)
        raise RuntimeError("Selected Reel question is not explicitly Easy, unreviewed, used, or held for another morning.")
    if voice_client is not None:
        from nursing_hindi import choose_second
        second=choose_second(candidates(root,ledger,allow_medium=True),selected,day)
    else:
        second=select_second_question(root,ledger,day,selected)
    unused={q.id:q for q in eligible_facts(root,ledger,bank,allow_medium=True)}
    if unused.get(second.id)!=second or not distinct_second(selected,second):
        raise RuntimeError("Second Reel question is not independently eligible or distinct.")
    if voice_client is not None:
        from nursing_voice import quiz_plan,render_verified
        from daily_reel_preview import daily_caption
        q=selected
        phases=quiz_plan(q,second,day,require_3d=True) if program.needs_3d(day,hour) else quiz_plan(q,second,day)
        caption,hashes,narration=render_verified(folder,phases,daily_caption(q,second),voice_client)
        if program.needs_3d(day,hour) and not narration.get("motion"):
            raise RuntimeError("Required verified 3D MCQ output missing; no publication.")
        timing=narration["phase_seconds"]; remaining=len(set(unused)-{q.id,second.id})
        from nursing_hindi import bank as hindi_bank,fact_body
        approved_hindi=hindi_bank()
        hindi_remaining=sum(item.difficulty=="Easy" and item.id not in (q.id,second.id)
                            and fact_body(item,approved_hindi) is not None for item in unused.values())
        if hindi_remaining<7:
            print(f"NURSING_HINDI_ANSWER_RESERVE_LOW: {hindi_remaining} unused reviewed answer scripts; replenish.",flush=True)
        metadata={"content_mode":"paired_mcq_reel" if requires_pair(day,hour) else "daily_reel",
                  "clinical_scenario_selected":case_selected,"questions":[q.id,second.id],
                  "stems":[q.stem_hash,second.stem_hash],"eligible_reel_candidates_remaining":remaining,
                  "eligible_reviewed_hindi_answers_remaining":hindi_remaining,
                  "evidence":[{"path":q.path,"source_blob":source_blob(root),"source_locator":q.id,
                               "links":list(q.evidence),"difficulty":q.difficulty,
                               "answer_reveal_seconds":sum(timing[:2]),"duration_seconds":narration["duration_seconds"]},
                              {"source_blob":source_blob(root),"source_locator":second.id,
                               "difficulty":second.difficulty,"question_start_seconds":sum(timing[:3]),
                               "countdown_start_seconds":sum(timing[:4]),"question_seconds":timing[3]+15,
                               "answer_revealed":False}],
                  "question_generation":{"origin":"verified-bank","reason":"source-exact English visuals and reviewed Hindi narration"},
                  "second_question_generation":{"origin":"verified-bank","answer_revealed":False},
                  "narration":narration}
        if parent_key:metadata.update(parent_slot=parent_key,paired_concept_id=parent["concept_id"])
        if remaining<7:print(f"DAILY_REEL_RESERVE_LOW: {remaining} unused reviewed candidate facts after selection; replenish.",flush=True)
        return [q,second],caption,hashes,metadata
    draft,origin=gemini_draft(selected,ledger,bank,required=require_gemini) if gemini and not case_selected else (None,{"origin":"verified-bank","reason":"approved clinical wording" if case_selected else "preview"})
    if draft is not None and not distinct_second(draft,second):
        if require_gemini:raise RuntimeError("Gemini review disclosed or overlapped the second question.")
        draft=None;origin={"origin":"verified-bank","reason":"second question cross-clue"}
    render_daily_reel(folder,root=root,ledger=ledger,day=day,question=selected,draft=draft,second=second)
    questions,caption,hashes,remaining=verify_daily_preview(root,folder,ledger,bank,expected_id=selected.id,allow_pair_slot=parent_key,draft=draft,expected_second_id=second.id,day=day)
    if len(questions)!=2 or questions[0]!=(draft or selected) or questions[1]!=second:
        raise RuntimeError("Daily Reel verifier did not return both exact eligible questions.")
    q,second=questions
    metadata={"content_mode":"paired_mcq_reel" if requires_pair(day,hour) else "daily_reel",
              "clinical_scenario_selected":case_selected,
              "questions":[q.id,second.id],"stems":[q.stem_hash,second.stem_hash],"eligible_reel_candidates_remaining":remaining,
              "evidence":[{"path":q.path,"source_blob":source_blob(root),"source_locator":q.id,
                           "links":list(q.evidence),"difficulty":q.difficulty,"answer_reveal_seconds":15,
                           "duration_seconds":SECONDS},
                          {"source_blob":source_blob(root),"source_locator":second.id,
                           "difficulty":second.difficulty,"question_start_seconds":30,
                           "question_seconds":15,"answer_revealed":False}]}
    metadata["question_generation"]=origin
    metadata["second_question_generation"]={"origin":"verified-bank","answer_revealed":False}
    if parent_key:
        metadata.update(parent_slot=parent_key,paired_concept_id=parent["concept_id"])
    if remaining<7: print(f"DAILY_REEL_RESERVE_LOW: {remaining} unused reviewed candidate facts after selection; replenish.",flush=True)
    return questions,caption,hashes,metadata

def publish_daily(root):
    trigger=require_trigger()
    if paused(): print("Daily Reel publishing paused; no changes.");return
    meta=connected_meta() # validate explicit ID before Git/Meta/media network work
    check_checkout(root)
    state=State(root);entry=None;reservation_saved=False;intent_started=False
    try:
        if not reel_bootstrap_confirmed(state.data):
            raise RuntimeError("Verified one-time Reel and carousel bootstrap required.")
        existing_key=existing_slot(state.data,trigger.slot)
        existing=state.data["slots"].get(existing_key) if existing_key is not None else None
        if existing is not None:
            if existing.get("status")=="published" and existing.get("permalink_verified") is True:
                print("Daily Reel already published; no duplicate. Post:",existing["permalink"]);return
            raise RuntimeError("Daily Reel nominal slot already occupied; never retry automatically.")
        if unresolved_publication(state.data):
            raise RuntimeError("Prior ambiguous or unverified publication requires reconciliation.")
        user=verify_nursing_account(meta)
        bank=load_bank(root)
        with tempfile.TemporaryDirectory() as td:
            folder=Path(td)
            from nursing_voice import voice_required,narration_client
            narrated=voice_required()
            if narrated:
                def authorize_voice():
                    if require_trigger(initial=False)!=trigger or paused():
                        raise RuntimeError("Daily Reel authorization changed before voice reservation.")
                    check_checkout(root)
                voice_client=narration_client(meta,state,trigger,authorize=authorize_voice)
                questions,caption,hashes,metadata=prepare_reel(root,folder,state.data,bank,trigger.day,trigger.hour,voice_client=voice_client)
                if not metadata.get("narration",{}).get("meta_ai_generated"):
                    raise RuntimeError("Required narrated Reel evidence missing; no publication.")
            else:
                questions,caption,hashes,metadata=prepare_reel(root,folder,state.data,bank,trigger.day,trigger.hour,gemini=True)
            if voice_required() and not narrated:
                raise RuntimeError("Voice cutover occurred before reservation; no silent publish.")
            verify_nursing_account(meta,user)
            if require_trigger(initial=False)!=trigger or paused():raise RuntimeError("Daily Reel authorization changed before reservation.")
            check_checkout(root)
            entry={"status":"reserved",**metadata,"nominal_slot":False,
                   "nominal_ist":f"{trigger.hour:02d}:00","local_date":trigger.day.isoformat(),"trigger":trigger.mode,
                   "owner_comment_id":trigger.comment_id,"github_run_id":trigger.run_id,
                   "caption":caption,"asset_sha256":hashes,"permalink_verified":False}
            if trigger.mode=="manual":
                entry.update(publishing_source="manual_comment",content_type=trigger.manual_command)
                # This is intentionally not a nominal IST slot, despite reusing its renderer.
                entry.pop("nominal_ist",None)
            state.data["slots"][trigger.slot]=entry
            if questions:
                remember_questions(state.data,questions,bank)
                if metadata.get("question_generation",{}).get("origin")=="gemini-reviewed":
                    anchor=next(q for q in bank if q.id==questions[0].id)
                    if anchor.stem_hash not in state.data["used_stems"]:
                        state.data["used_stems"].append(anchor.stem_hash)
                    state.data["used_stem_texts"]=sorted(set(state.data["used_stem_texts"])|{normalized_stem(anchor.stem)})
            state.save("Reserve fresh daily Reel "+trigger.slot)
            reservation_saved=True
            hosted=TemporaryDailyReelMedia(root,folder,trigger.slot)
            entry.update(media_ref=hosted.ref,media_commit=hosted.commit)
            state.save("Record exact temporary daily Reel media ref")
            urls=hosted.urls();verify_public_media(urls,hashes,folder)
            if voice_required() and not narrated:
                raise RuntimeError("Voice cutover occurred before media container; no silent publish.")
            container=build_reel(meta,user,urls,caption,ai_generated=True) if narrated else build_reel(meta,user,urls,caption)
            verify_nursing_account(meta,user)
            if require_trigger(initial=False)!=trigger or paused():raise RuntimeError("Daily Reel authorization changed before intent.")
            check_checkout(root)
            entry.update(status="publishing",creation_id=container)
            intent_started=True
            state.save("Record daily Reel publish intent "+trigger.slot)
            if trigger.mode in ("manual","recover"):
                # An edit/deletion after durable intent is ambiguous for recovery; never retry.
                check_checkout(root)
                if require_trigger(initial=False)!=trigger or paused():
                    raise RuntimeError("Owner Reel authorization changed after intent.")
            if voice_required() and not narrated:
                raise RuntimeError("Voice cutover occurred before publish; no silent publication.")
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
    ap.add_argument("--preview-all",type=Path)
    ap.add_argument("--verify-gemini",type=Path,help="Read-only live API + reviewed Reel preview; never publish")
    ap.add_argument("--date",type=dt.date.fromisoformat,default=None)
    ap.add_argument("--gemini-slot",type=int,choices=(6,16,18,20,22),default=6,help="Manual verification only: MCQ or concept Reel (nominal date gate applies)")
    opts=ap.parse_args()
    if opts.verify_gemini:
        if opts.preview_all or opts.date is not None:
            raise RuntimeError("Gemini verification must run alone.")
        from publisher import fresh_state
        day=dt.datetime.now(TZ).date()
        bank=load_bank(ROOT)
        prepare_reel(ROOT,opts.verify_gemini,fresh_state(),bank,day,opts.gemini_slot,gemini=True,require_gemini=True)
        print("GEMINI_VERIFIED: reviewed source-bound draft and original template, no publishing or state mutation.")
        return
    if opts.preview_all:
        from publisher import fresh_state,prepare_slot
        day=opts.date or dt.datetime.now(TZ).date()
        bank=load_bank(ROOT);ledger=fresh_state()
        for hour in sorted(carousel_hours(day)+reel_hours(day)):
            if hour in carousel_hours(day):
                questions,slides,_,meta,_=prepare_slot(bank,ledger,hour,day,root=ROOT)
                if len(slides)!=6: raise RuntimeError("Carousel schedule preview failed.")
                if questions: remember_questions(ledger,questions,bank)
                ledger["slots"][f"{day.isoformat()}-{hour:02d}"]={"status":"published","permalink":"https://www.instagram.com/p/preview-only/","permalink_verified":True,**meta}
                continue
            folder=opts.preview_all/f"{hour:02d}"
            questions,_,_,metadata=prepare_reel(ROOT,folder,ledger,bank,day,hour)
            if questions: remember_questions(ledger,questions,bank)
            ledger["slots"][f"reel-{day.isoformat()}-{hour:02d}"]={"status":"reserved",**metadata}
            print(f"Verified {hour:02d}:00 Reel preview, including source, video and cover; no account mutation.")
        return
    if opts.date is not None: raise RuntimeError("Date is preview only.")
    publish_daily(ROOT)

if __name__=="__main__":main()
