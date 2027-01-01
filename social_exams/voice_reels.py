"""SSC-only Kore plans and durable free-tier reservation policy."""
import datetime as dt
import re
import os
from zoneinfo import ZoneInfo
from dataclasses import asdict
from PIL import ImageDraw
import approved_template as t
from reels import question_frame, answer_frame, promo_frame, NAVY, WHITE
from voice_hindi import hindi_rationale, challenge_safe, reviewed_voice_pair
from bank import quiz_pair_distinct
from quality import accepted
from render import does_not_disclose
from social_voice.narration import MODEL, VOICE, SpeechPhase, CountdownPhase, HoldPhase, VoiceClient, assemble_reel
from social_voice.motion_admissions import apply_reviewed_motion

PT=ZoneInfo("America/Los_Angeles")
DAILY_CALLS=7
GUARD=dt.timedelta(minutes=21)
DISCLOSURE="AI-generated voice."
SLOT_RE=r"\d{4}-\d{2}-\d{2}-(?:\d{4}|manual-exams-[1-9][0-9]*|extra)"

def validate_voice_attempts(data):
    attempts=data.get("voice_attempts",{})
    if not isinstance(attempts,dict):raise RuntimeError("Invalid voice ledger.")
    totals={}
    for slot,row in attempts.items():
        if not isinstance(slot,str) or not re.fullmatch(SLOT_RE,slot) or not isinstance(row,dict):
            raise RuntimeError("Invalid voice reservation.")
        if set(row)!={"model","voice","calls","provider_day","reserved_at","workflow_run","status"}:
            raise RuntimeError("Invalid voice reservation fields.")
        if row["model"]!=MODEL or row["voice"]!=VOICE or type(row["calls"]) is not int or row["calls"] not in (1,3) or row["status"]!="reserved":
            raise RuntimeError("Invalid voice reservation identity.")
        if not isinstance(row["workflow_run"],str) or not re.fullmatch(r"[1-9][0-9]*",row["workflow_run"]):raise RuntimeError("Invalid voice run.")
        try:
            dt.date.fromisoformat(slot[:10])
            stamp=dt.datetime.fromisoformat(row["reserved_at"])
            if stamp.utcoffset()!=dt.timedelta(0) or stamp.astimezone(PT).date().isoformat()!=row["provider_day"]:raise ValueError()
        except (ValueError,TypeError,OverflowError):raise RuntimeError("Invalid voice reservation date.") from None
        totals[row["provider_day"]]=totals.get(row["provider_day"],0)+row["calls"]
    if any(n>DAILY_CALLS for n in totals.values()):raise RuntimeError("Voice quota ledger exceeds cap.")
    return attempts

def reserve_voice_attempt(data,slot,run,now,calls):
    attempts=validate_voice_attempts(data)
    if now.utcoffset()!=dt.timedelta(0) or type(calls) is not int or calls not in (1,3):raise RuntimeError("Invalid voice quota request.")
    if slot in attempts or (slot.endswith("00") and slot[:-2]+"30" in attempts):raise RuntimeError("Voice already reserved; reconcile.")
    local=now.astimezone(PT)
    day=local.date().isoformat()
    midnight=dt.datetime.combine(local.date()+dt.timedelta(days=1),dt.time(),PT)
    if midnight.astimezone(dt.timezone.utc)-now<=GUARD:raise RuntimeError("Voice Pacific reset guard.")
    if any(now-dt.datetime.fromisoformat(row["reserved_at"])<GUARD for row in attempts.values()):
        raise RuntimeError("Voice reservations too close.")
    if sum(row["calls"] for row in attempts.values() if row["provider_day"]==day)+calls>DAILY_CALLS:
        raise RuntimeError("Voice free-tier daily cap.")
    row={"model":MODEL,"voice":VOICE,"calls":calls,"provider_day":day,"reserved_at":now.isoformat(),"workflow_run":run,"status":"reserved"}
    candidate={**attempts,slot:row}
    validate_voice_attempts({"voice_attempts":candidate})
    data["voice_attempts"]=candidate

# A schedule change cannot enable narration. Prospective voice activation needs
# a separate reviewed commit after per-project quota/disclosure verification.
VOICE_RELEASE_DATE=dt.date.max

def voice_required(now=None):
    from bank import THREE_REELS_CUTOVER,program
    instant=now if now is not None else dt.datetime.now(dt.timezone.utc)
    if instant.tzinfo is None:raise RuntimeError("Voice clock must be timezone-aware.")
    day=instant.astimezone(ZoneInfo("Asia/Kolkata")).date()
    return program.active(day) or day>=max(THREE_REELS_CUTOVER,VOICE_RELEASE_DATE)

def require_voice_epoch(kind,narrated,now=None):
    # A Reel may not switch media mode during an attempt. On crossing the
    # actual IST boundary, stop before the next external/ledger side effect.
    if kind!="carousel" and narrated!=voice_required(now):
        raise RuntimeError("Reel voice epoch changed; reconcile without publishing.")

def voice_enabled(data,api,env=os.environ,*,now=None):
    attempts=validate_voice_attempts(data)
    if not voice_required(now):
        if attempts:raise RuntimeError("Unexpected pre-cutover voice reservation; reconcile.")
        return False
    if env.get("EXAMS_VOICE_ENABLED")!="true":
        raise RuntimeError("Voice cannot silently downgrade.")
    if (env.get("EXAMS_VOICE_FREE_TIER_VERIFIED")!="true" or env.get("EXAMS_VOICE_PROJECT_ISOLATED")!="true"
        or getattr(api,"base",None)!="https://graph.facebook.com/v27.0/" or not env.get("EXAMS_GEMINI_API_KEY")):
        raise RuntimeError("Voice activation requires verified separate free project and disclosure API.")
    return True

def spoken(value,language):
    text=re.sub(r"_{2,}", "खाली जगह" if language=="hi" else "blank", str(value))
    if language=="hi":
        pairs={"×":" गुणा ","÷":" भाग ","−":" घटा ","+":" जोड़ ","=":" बराबर ","/":" बटा ","%":" प्रतिशत","<":" से कम ",">":" से अधिक "}
        text=re.sub(r"₹\s*(\d+(?:[,.]\d+)*)",r"\1 रुपये",text)
    else:
        pairs={"×":" times ","÷":" divided by ","−":" minus ","+":" plus ","=":" equals ","/":" divided by ","%":" percent","<":" less than ",">":" greater than "}
        text=re.sub(r"₹\s*(\d+(?:[,.]\d+)*)",r"\1 rupees",text)
    for symbol,word in pairs.items():text=text.replace(symbol,word)
    return re.sub(r"\s+"," ",text).strip()

def language_for(q):
    # The owner's permanent rule is English speech for every exam's question
    # and answer choices, independent of the on-screen bilingual eligibility.
    return "en"

def question_script(q,challenge=False,concept=False):
    lang=language_for(q)
    intro="Now your challenge." if challenge else "Today's question."
    choices=" ".join(f"Option {'ABCD'[i]}. {spoken(o,lang).rstrip('.')}." for i,o in enumerate(q.options))
    cta=("Comment your answer." if challenge else "Let's understand the answer." if concept
         else "You have fifteen seconds to think.")
    return f"{intro} {spoken(q.stem,lang)} {choices} {cta}",lang

def answer_script(q):
    # Exact correct choice is retained, even for English vocabulary or an
    # official technical word. Explanation itself is reviewed everyday Hindi.
    intro=f"सही जवाब विकल्प {('ए','बी','सी','डी')['ABCD'.index(q.answer)]}, {spoken(q.correct,'hi')} है।"
    return intro+" "+spoken(hindi_rationale(q),"hi"),"hi"

def labeled(image):
    im=image.copy();d=ImageDraw.Draw(im)
    t.tx(d,(944,235),"AI VOICE",16,WHITE,True,"rt")
    return im

def listening(q,challenge=False,concept=False):
    im=question_frame(q,15,challenge);d=ImageDraw.Draw(im)
    t.rr(d,(64,1320,944,1502),22,NAVY)
    t.tx(d,(96,1354),"LISTEN TO THE QUESTION",27,WHITE,True)
    t.tx(d,(96,1402),"Explanation follows." if concept else "The timer starts after the options.",26,WHITE)
    return labeled(im)

def voice_plan(kind,questions,*,require_3d=False):
    if not questions or not all(accepted(q) for q in questions):raise RuntimeError("Unreviewed SSC voice content.")
    if kind=="mcq_reel":
        if len(questions)!=2 or not quiz_pair_distinct(*questions) or not reviewed_voice_pair(*questions):raise RuntimeError("Invalid reviewed voice quiz pair.")
        a,b=questions
        qa,la=question_script(a);ans,lb=answer_script(a);qb,lc=question_script(b,True)
        if not does_not_disclose(qa,b) or not does_not_disclose(ans,b) or not challenge_safe(ans,b):raise RuntimeError("Challenge answer disclosed.")
        answer=SpeechPhase(ans,(labeled(answer_frame(a,b)),),language=lb)
        if require_3d:
            from social_voice.motion_admissions import require_answer_motion
            answer=require_answer_motion(answer,account="exams",source_id=a.id,evidence=a.evidence)
        return (SpeechPhase(qa,(listening(a),),language=la),
                CountdownPhase(tuple(labeled(question_frame(a,n)) for n in range(15,0,-1))),
                answer,
                SpeechPhase(qb,(listening(b,True),),language=lc),
                CountdownPhase(tuple(labeled(question_frame(b,n,True)) for n in range(15,0,-1))),
                HoldPhase((labeled(promo_frame(save_tip=True)),),seconds=2,effect="clap"))
    if kind!="concept_reel" or len(questions)!=1:raise RuntimeError("Invalid voice concept.")
    q=questions[0]
    english,_=question_script(q,concept=True)
    hindi,_=answer_script(q)
    # One mixed-language request: English question/options, then Hindi teaching.
    # Its visual cues follow that order; a concept does not have a quiz countdown.
    phase=SpeechPhase(english+" "+hindi,(listening(q,concept=True),labeled(answer_frame(q))),
                      language="en_hi",weights=(max(1,len(english.split())),max(1,len(hindi.split()))))
    phase=apply_reviewed_motion(phase,account="exams",source_id=q.id,source=q.evidence)
    return (phase,HoldPhase((labeled(promo_frame("Save this concept for revision.")),),seconds=2,effect="pop"))

def render_voice(phases,folder,reserve_calls,key):
    client=VoiceClient(key,free_tier_confirmed=True,reserve_calls=reserve_calls,call_limit=3)
    result=assemble_reel(phases,folder/"reel.mp4",client,cover_path=folder/"cover.jpg")
    receipt={"model":result.model,"voice":result.voice,"requests":result.speech_requests,
             "seconds":result.seconds,"phase_seconds":list(result.phase_seconds),
             "speech_receipts":[asdict(r) for r in result.speech_receipts],
             "video_sha256":result.video_sha256,"cover_sha256":result.cover_sha256,"ai_generated":True}
    if result.motion_receipt is not None:
        if result.motion_receipt.account!="exams":raise RuntimeError("Wrong motion account.")
        receipt["motion"]=asdict(result.motion_receipt)
    if result.final_effect is not None:receipt["final_effect"]=result.final_effect
    return {"reel.mp4":result.video_sha256,"cover.jpg":result.cover_sha256},receipt
