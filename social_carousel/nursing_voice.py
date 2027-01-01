"""Prospective source-exact Nursing narration; no import-time network or credentials.

The durable publisher owns dates, authorization, selection and account checks.
This module only adds the reviewed voice and transparent disclosure.
"""
import datetime as dt
from dataclasses import asdict
from hashlib import sha256
import os
from pathlib import Path
import sys
from zoneinfo import ZoneInfo

from PIL import Image,ImageChops,ImageStat,ImageDraw
from io import BytesIO
import subprocess

# Running social_carousel/daily_reel_publisher.py directly places this directory,
# not necessarily the repository root, on sys.path.
ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0,str(ROOT))
from social_voice.narration import (MODEL,VOICE,VoiceClient,VoiceError,SpeechPhase,
                                   CountdownPhase,HoldPhase,assemble_reel)
from social_voice.motion_admissions import apply_reviewed_motion
from social_visuals.concept_3d import MotionCard, render as render_motion

PACIFIC=ZoneInfo("America/Los_Angeles")
IST=ZoneInfo("Asia/Kolkata")
CAP=7
# Separate release gate: schedule migration must never activate voice by itself.
# Change this only in a reviewed, quota-verified, prospective activation PR.
VOICE_RELEASE_DATE=dt.date.max
# Conservative full-workflow bound, including slow response streaming. Deny
# overlapping reservations and any provider-day reset inside that window.
RESERVATION_GAP=dt.timedelta(minutes=21)
DISCLOSURE="AI-generated narration"
META_AI_BASE="https://graph.facebook.com/v27.0/"

def voice_required(now=None):
    import schedule_profile
    cutover=getattr(schedule_profile,"THREE_REELS_CUTOVER",None)
    now=now if now is not None else dt.datetime.now(dt.timezone.utc)
    day=now.astimezone(IST).date()
    return schedule_profile.program.active(day) or (cutover is not None and day>=max(cutover,VOICE_RELEASE_DATE))

def require_voice_evidence(meta,environ=None):
    env=os.environ if environ is None else environ
    if env.get("IG_VOICE_FREE_TIER_VERIFIED")!="true" or env.get("IG_VOICE_PROJECT_ISOLATED")!="true":
        raise VoiceError("NURSING_VOICE_FREE_PROJECT_EVIDENCE_REQUIRED")
    if getattr(meta,"base",None)!=META_AI_BASE:
        raise VoiceError("NURSING_VOICE_META_DISCLOSURE_VERSION_REQUIRED")

def reserve_voice_calls(state,trigger,calls,now=None):
    if type(calls) is not int or calls not in (1,3):
        raise VoiceError("NURSING_VOICE_CALL_COUNT_INVALID")
    instant=now if now is not None else dt.datetime.now(dt.timezone.utc)
    if instant.tzinfo is None:
        raise VoiceError("NURSING_VOICE_CLOCK_INVALID")
    instant=instant.astimezone(dt.timezone.utc)
    local=instant.astimezone(PACIFIC)
    midnight=dt.datetime.combine(local.date()+dt.timedelta(days=1),dt.time(),PACIFIC)
    if midnight.astimezone(dt.timezone.utc)-instant<=RESERVATION_GAP:
        raise VoiceError("NURSING_VOICE_PROVIDER_DAY_BOUNDARY")
    day=local.date().isoformat()
    attempts=state.data.setdefault("voice_attempts",{})
    if not isinstance(attempts,dict):
        raise VoiceError("NURSING_VOICE_LEDGER_INVALID")
    total=0
    previous=None
    for key,entry in attempts.items():
        try:
            if (not isinstance(key,str) or not key or not isinstance(entry,dict)
                    or entry.get("status")!="reserved" or entry.get("model")!=MODEL
                    or entry.get("voice")!=VOICE or type(entry.get("calls")) is not int
                    or entry["calls"] not in (1,3) or not isinstance(entry.get("workflow_run"),str)
                    or not entry["workflow_run"].isdigit()):
                raise ValueError
            when=dt.datetime.fromisoformat(entry["reserved_at"])
            if when.tzinfo is None or when>instant or when.astimezone(PACIFIC).date().isoformat()!=entry["provider_day"]:
                raise ValueError
        except (ValueError,KeyError,TypeError,OverflowError,AttributeError):
            raise VoiceError("NURSING_VOICE_LEDGER_INVALID") from None
        if entry["provider_day"]==day:
            total+=entry["calls"]
        previous=when if previous is None else max(previous,when)
    run=str(trigger.run_id)
    if not run.isdigit() or not isinstance(trigger.slot,str) or not trigger.slot:
        raise VoiceError("NURSING_VOICE_TRIGGER_INVALID")
    from schedule_profile import nominal_aliases
    if any(key in attempts for key in nominal_aliases(trigger.slot)) or total+calls>CAP or (previous is not None and instant-previous<RESERVATION_GAP):
        return False
    attempts[trigger.slot]={"model":MODEL,"voice":VOICE,"calls":calls,"provider_day":day,
                            "reserved_at":instant.isoformat(),"workflow_run":run,"status":"reserved"}
    # State.save is a non-force remote commit/push under the existing publisher
    # concurrency lock. Never call a provider unless it succeeded.
    state.save("Reserve Nursing voice calls for "+trigger.slot)
    return True

def narration_client(meta,state,trigger,*,authorize,environ=None):
    env=os.environ if environ is None else environ
    require_voice_evidence(meta,env)
    if not callable(authorize):
        raise VoiceError("NURSING_VOICE_AUTHORIZATION_REQUIRED")
    def reserve(count):
        # Recheck the exact owner comment, live pause and main checkout
        # immediately before spending the atomic reservation, not only before
        # selection/rendering or final Instagram publication.
        authorize()
        return reserve_voice_calls(state,trigger,count)
    return VoiceClient(env.get("GEMINI_API_KEY",""),free_tier_confirmed=True,reserve_calls=reserve)

def disclose(frame):
    # Footer right side is intentionally unused, above device/Reels controls.
    from daily_reel_preview import tx,tw,rr,DEEP,WHITE
    frame=frame.copy()
    d=ImageDraw.Draw(frame)
    label=DISCLOSURE.upper()
    width=round(tw(d,label,21,True))+28
    rr(d,(994-width,1534,994,1581),14,DEEP)
    tx(d,(994-width/2,1557),label,21,WHITE,True,"mm")
    return frame

def listening_frame(base,q,second=False):
    from daily_reel_preview import question_frame,tx,rr,DEEP,WHITE,MINT,GREEN
    frame=question_frame(base,q,15,second=second)
    d=ImageDraw.Draw(frame)
    rr(d,(86,1330,994,1455),23,DEEP)
    tx(d,(111,1351),"Listen to the question",34,WHITE,True)
    tx(d,(111,1402),"15-second timer starts after narration",28,MINT,True)
    return disclose(frame)

def spoken_question(q):
    if len(q.options)!=4:
        raise VoiceError("NURSING_VOICE_QUESTION_INVALID")
    return (q.stem.strip()+" "+" ".join("Option "+letter+". "+option.strip().rstrip(".")+"."
            for letter,option in zip("ABCD",q.options)))

def spoken_answer(q):
    from nursing_hindi import answer_transcript
    return answer_transcript(q)

def quiz_plan(q,second,day,*,require_3d=False):
    from daily_reel_preview import question_frame,answer_frame,daily_promo,design,distinct_second
    from nursing_hindi import no_hindi_cross_clue
    if not distinct_second(q,second) or not no_hindi_cross_clue(q,second):
        raise VoiceError("NURSING_VOICE_SECOND_QUESTION_NOT_DISTINCT")
    base=design.background()
    answer=SpeechPhase(spoken_answer(q),(disclose(answer_frame(base,q)),),language="hi",min_seconds=6)
    if require_3d:
        from social_voice.motion_admissions import require_answer_motion
        answer=require_answer_motion(answer,account="nursing",source_id=q.id,evidence=q.evidence)
    return (
        SpeechPhase(spoken_question(q),(listening_frame(base,q),),language="en",min_seconds=4),
        CountdownPhase(tuple(disclose(question_frame(base,q,n)) for n in range(15,0,-1))),
        answer,
        SpeechPhase(spoken_question(second),(listening_frame(base,second,True),),language="en",min_seconds=4),
        CountdownPhase(tuple(disclose(question_frame(base,second,n,second=True)) for n in range(15,0,-1))),
        HoldPhase((disclose(daily_promo(base,day)),),seconds=3,effect="clap"),
    )

def concept_plan(lesson,day):
    from concept_reel_preview import teaching_frame,design,preflight_concept
    from daily_reel_preview import daily_promo
    preflight_concept(lesson)
    if len(lesson["cards"])!=5:
        raise VoiceError("NURSING_VOICE_CONCEPT_INVALID")
    base=design.background()
    # Each Hindi section independently preserves the reviewed English explanation
    # and memory tip. Source pin covers every visible card and official URL.
    # The original English lesson and visuals remain unchanged.
    from nursing_hindi import concept_sections
    sections=concept_sections(lesson)
    if sections is None:
        raise VoiceError("NURSING_HINDI_CONCEPT_REVIEW_REQUIRED")
    spoken=[lesson["topic"].rstrip(".")+". "+sections[0],*sections[1:]]
    phase=SpeechPhase(" ".join(spoken),tuple(disclose(teaching_frame(base,lesson,i,0.0)) for i in range(5)),
                      language="hi",min_seconds=30,weights=tuple(len(s.split()) for s in spoken))
    phase=apply_reviewed_motion(phase,account="nursing",source_id=lesson["id"],source=lesson["source"])
    return (phase,HoldPhase((disclose(daily_promo(base,day)),),seconds=3,effect="pop"))


def verify_phase_frames(folder,phases,result):
    """Decode representative timing boundaries and exact branded cover.
    
    Compare the source-exact visual content, timer region and AI disclosure;
    especially the second question before/following its countdown.
    """
    def delta(left,right,box):
        return sum(ImageStat.Stat(ImageChops.difference(left.crop(box),right.crop(box))).mean)/3
    regions=((86,386,994,1455),(86,1330,994,1455),(820,1346,972,1439),(650,1534,994,1581))
    expected=[]
    start=0.0
    for phase,length in zip(phases,result.phase_seconds):
        if isinstance(phase,CountdownPhase):
            for i in (0,7,14):
                expected.append((start+i+.5,phase.visual_frames[i]))
        elif isinstance(phase,SpeechPhase) and phase.motion_review is not None:
            if result.motion_receipt is None or result.motion_receipt.account!="nursing":
                raise VoiceError("NURSING_VOICE_MOTION_RECEIPT_MISSING")
            # Shared assembler already decoded and verified every moving scene.
        else:
            expected.append((start+.35,phase.visual_frames[0]))
            expected.append((start+length-.35,phase.visual_frames[-1]))
        start+=length
    cover_source=phases[0].visual_frames[0]
    if type(cover_source) is MotionCard:
        cover_source=render_motion(cover_source,0.0,(1080,1920),narrated=True)
    with Image.open(folder/"cover.jpg") as cover:
        if any(delta(cover.convert("RGB"),cover_source,r)>10 for r in regions):
            raise VoiceError("NURSING_VOICE_COVER_MISMATCH")
    for at,frame in expected:
        try:
            result=subprocess.run(["ffmpeg","-v","error","-ss",f"{at:.6f}","-i",str(folder/"reel.mp4"),
                "-frames:v","1","-f","image2pipe","-vcodec","png","-"],check=True,
                stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,timeout=30)
            with Image.open(BytesIO(result.stdout)) as im:
                actual=im.convert("RGB")
        except (OSError,ValueError,subprocess.SubprocessError):
            raise VoiceError("NURSING_VOICE_FRAME_DECODE_FAILED") from None
        if actual.size!=frame.size or any(delta(actual,frame,r)>10 for r in regions):
            raise VoiceError("NURSING_VOICE_FRAME_MISMATCH")

def render_verified(folder,phases,caption,client):
    from daily_reel_publisher import verify_daily_assets
    caption=caption.strip()+"\n\n"+DISCLOSURE+"."
    if len(caption)>2200:
        raise VoiceError("NURSING_VOICE_CAPTION_TOO_LONG")
    result=assemble_reel(phases,folder/"reel.mp4",client,cover_path=folder/"cover.jpg")
    transcripts=tuple(p for p in phases if isinstance(p,SpeechPhase))
    expected_languages=("en","hi","en") if len(transcripts)==3 else ("hi",)
    if (tuple(p.language for p in transcripts)!=expected_languages
            or result.model!=MODEL or result.voice!=VOICE or result.speech_requests!=len(transcripts)
            or len(result.phase_seconds)!=len(phases) or len(result.speech_receipts)!=len(transcripts)
            or any(r.language!=p.language or r.transcript_sha256!=sha256(p.transcript.encode()).hexdigest()
                   for p,r in zip(transcripts,result.speech_receipts))
            or any(seconds!=15 for p,seconds in zip(phases,result.phase_seconds) if isinstance(p,CountdownPhase))
            or abs(sum(result.phase_seconds)-result.seconds)>.01):
        raise VoiceError("NURSING_VOICE_RECEIPT_INVALID")
    hashes=verify_daily_assets(folder,seconds=result.seconds)
    if hashes.get("reel.mp4")!=result.video_sha256 or hashes.get("cover.jpg")!=result.cover_sha256:
        raise VoiceError("NURSING_VOICE_ASSET_HASH_MISMATCH")
    verify_phase_frames(folder,phases,result)
    metadata={"model":result.model,"voice":result.voice,"speech_requests":result.speech_requests,
              "duration_seconds":result.seconds,"phase_seconds":list(result.phase_seconds),
              "speech_receipts":[asdict(r) for r in result.speech_receipts],
              "video_sha256":result.video_sha256,"cover_sha256":result.cover_sha256,
              "disclosure":DISCLOSURE,"meta_ai_generated":True,
              "spoken_languages":list(expected_languages),"narration_provenance":"source-pinned-reviewed-hindi-v1"}
    if result.motion_receipt is not None:metadata["motion"]=asdict(result.motion_receipt)
    if result.final_effect is not None:metadata["final_effect"]=result.final_effect
    (folder/"caption.txt").write_text(caption,encoding="utf-8")
    return caption,hashes,metadata
