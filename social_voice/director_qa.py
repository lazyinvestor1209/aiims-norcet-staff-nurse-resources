"""Held director plan + actual-media receipt checks.

Contract only: not an automatic video/ASR renderer, source verifier, or uploader.
Do not set reviewed flags from a plan, synthetic track, or template timestamp.
"""
from dataclasses import dataclass
import hashlib
import math
import re

DIRECTOR_BRIEF=(
 "Direct a new original visual explanation based on the topic and source, without asking for a creator reference. "
 "Choose camera movement, lens, 3D geometry, material and meaningful animation by the story. For Indian geography first establish "
 "the accurately licensed source-based India map/physical terrain context (no disputed or unlicensed political boundaries), then zoom into the precise region/river, then show the deeper source-correct "
 "mechanism/cutaway or clearly labelled schematic; for rivers trace the reviewed source-to-outlet path continuously, use a measured terrain section where available, don't invent boundaries, topography or plate movements. For nursing use anatomically "
 "accurate models, visible source-correct motion/flow and clinical caveats; never deform protected factual geometry. "
 "Avoid clutter: actual speech-aligned readable, colored subtitles only in short phrases; emphasize meaningful spoken words, "
 "not animated paragraphs, long footer disclaimers or fixed approximate captions. Keep essential map/clinical labels and "
 "accessible contrast, source attribution and minimal unobtrusive AI disclosure/caption. Plan rights-safe original nonmusic cues "
 "for meaningful events: short clap/pop, list, reveal, thinking, timer start/ticks or transition. Keep cues sparse and under or "
 "outside narration, never over medical warnings, never a repetitive loop; include at least one relevant sound cue per video. "
 "Use cinematic camera, surface, reflection, particles, atmosphere, grading and secondary motion only where helpful and reviewed. "
 "Final subtitling must be based on actual ASR/verified speech timeline, not draft estimates; inspect actual decoded frame and audio, "
 "verify actual readable subtitles, exact spoken facts, purposeful 3D movement, cue/noise balance and 15s quiz timer. Hold any failed output."
)
CHANNELS=("nursing","exams","space_research","software_research")
TOPICS=("india_geography","clinical","history","science","software","fictional_story","exam_news","math","other_education")
ROLES=("india_map","regional_zoom","mechanism","cross_section","story_scene","question","answer","timeline","comparison",
       "source_visual","cta","diagram")
TECHNIQUES=("cinematic_camera","pbr_materials","contact_shadows","volumetric","particles","physical_interaction",
            "native_terrain","cutaway","source_map","motion_graphics","neutral_light","none")
CUES=("clap","pop","list_item","reveal","think","timer_start","timer_tick","transition","contact")
RIGHTS=("original-owned","cc0-verified","cc-by-verified")
def require(ok,why):
    if not ok:raise ValueError(why)
def num(x,lo,hi):
    return type(x) in (int,float) and math.isfinite(x) and lo<=x<=hi
def sha(x):
    return isinstance(x,str) and re.fullmatch("[0-9a-f]{64}",x) is not None

@dataclass(frozen=True)
class Shot:
    role:str
    camera:str
    meaningful_motion:str
    techniques:tuple
    source_ref:str
    factual_geometry_protected:bool
    rights_verified:bool
    on_screen_paragraph:bool=False

def director_plan(channel,topic,shots,*,first_map_accurate=False,regional_data_verified=False):
    """Review-only authoring outline; future channel profiles remain research only."""
    require(channel in CHANNELS and topic in TOPICS and type(shots) is tuple and 2<=len(shots)<=12,"DIRECTOR_TOPIC_SCOPE")
    for s in shots:
        require(type(s) is Shot and s.role in ROLES and all(isinstance(x,str) and 3<=len(x)<=250 for x in
                (s.camera,s.meaningful_motion,s.source_ref)) and type(s.techniques) is tuple and 1<=len(s.techniques)<=6
                and all(x in TECHNIQUES for x in s.techniques) and s.factual_geometry_protected is True
                and s.rights_verified is True and s.on_screen_paragraph is False,"DIRECTOR_SHOT_INVALID")
        if topic in ("india_geography","clinical"):
            require("physical_interaction" not in s.techniques,"DIRECTOR_PROTECTED_GEOMETRY")
    if topic=="india_geography":
        require(first_map_accurate is True and regional_data_verified is True and len(shots)>=3 and
                shots[0].role=="india_map" and "source_map" in shots[0].techniques and shots[1].role=="regional_zoom"
                and shots[2].role in ("mechanism","cross_section","diagram"),"DIRECTOR_REQUIRED_GEOGRAPHY_SEQUENCE")
    if topic=="clinical":
        require(any(s.role in ("mechanism","cross_section","diagram") for s in shots),"DIRECTOR_CLINICAL_MECHANISM")
    return {"review_only":True,"publish_authorized":False,"channel":channel,"topic":topic,
            "shot_count":len(shots),"research_only_channel":channel.endswith("_research")}

@dataclass(frozen=True)
class Subtitle:
    start:float
    end:float
    # Newlines allowed for two short subtitle lines.
    text:str
    emphasis:str
    color:str

@dataclass(frozen=True)
class SoundCue:
    at:float
    seconds:float
    kind:str
    event:str
    source_sha256:str
    rights:str
    under_voice_ducked:bool=False

@dataclass(frozen=True)
class ActualTimeline:
    duration:float
    transcript_sha256:str
    audio_sha256:str
    video_sha256:str
    timing_receipt_sha256:str
    timing_method:str
    actual_asr_or_timing_reviewed:bool
    actual_listened:bool
    decoded_subtitles_readable:bool
    source_motion_and_disclosure_reviewed:bool
    actual_mix_reviewed:bool
    no_protected_overlay_blur:bool
    short_footer_only:bool

def _space(x):
    return " ".join(x.split())

def review_actual_timeline(proof,transcript,subtitles,cues,*,speech_windows=(),warning_windows=(),quiz=False,countdown_15s_verified=False,countdown_windows=(),single_question_preview=False):
    """Check actual reviewed receipt and text/interval consistency, never infer quality.

    Receipt SHA and explicit actual-review flags must come from independent
    decoded media review, not script-estimated timing or fabricated metadata.
    Required for future release adapter; current recurring renderer not wired here.
    """
    require(type(proof) is ActualTimeline and num(proof.duration,3,120) and isinstance(transcript,str) and transcript.strip()
            and all(sha(x) for x in (proof.transcript_sha256,proof.audio_sha256,proof.video_sha256,proof.timing_receipt_sha256))
            and hashlib.sha256(transcript.encode()).hexdigest()==proof.transcript_sha256 and
            proof.timing_method in ("actual_asr_verified","actual_manual_alignment_verified")
            and all(x is True for x in (proof.actual_asr_or_timing_reviewed,proof.actual_listened,proof.decoded_subtitles_readable,
                proof.source_motion_and_disclosure_reviewed,proof.actual_mix_reviewed,proof.no_protected_overlay_blur,
                proof.short_footer_only)),"DIRECTOR_ACTUAL_MEDIA_PROOF_REQUIRED")
    require(type(subtitles) is tuple and 1<=len(subtitles)<=180,"DIRECTOR_SUBTITLE_REQUIRED")
    prior=0.
    for s in subtitles:
        require(type(s) is Subtitle and num(s.start,prior,proof.duration) and num(s.end,s.start+.25,proof.duration)
                and s.end-s.start<=5 and isinstance(s.text,str) and 1<=len(s.text.split())<=12
                and len(s.text)<=90 and len(s.text.splitlines())<=2 and isinstance(s.emphasis,str)
                and (not s.emphasis or s.emphasis in s.text) and s.color in ("white","mint","amber","violet","yellow"),
                "DIRECTOR_SUBTITLE_TIMING_OR_READABILITY")
        prior=s.end
    require(subtitles[0].start<=2 and _space(" ".join(s.text for s in subtitles))==_space(transcript),
            "DIRECTOR_SUBTITLE_TRANSCRIPT_MISMATCH")
    require(type(cues) is tuple and 1<=len(cues)<=40,"DIRECTOR_MEANINGFUL_SFX_REQUIRED")
    for windows in (speech_windows,warning_windows):
        require(type(windows) is tuple and all(type(w) is tuple and len(w)==2 and num(w[0],0,proof.duration)
                and num(w[1],w[0],proof.duration) and w[1]>w[0] for w in windows),"DIRECTOR_AUDIO_WINDOWS_INVALID")
    require(bool(speech_windows),"DIRECTOR_ACTUAL_SPEECH_WINDOWS_REQUIRED")
    # Every subtitle begins and ends inside a reviewed speech window (allow
    # small natural subtitle lead/hold only). A draft timer cannot qualify.
    for s in subtitles:
        require(any(a-.15<=s.start and s.end<=b+.30 for a,b in speech_windows),"DIRECTOR_SUBTITLE_SPEECH_MISMATCH")
    previous_end=0.
    for c in cues:
        require(type(c) is SoundCue and c.kind in CUES and isinstance(c.event,str) and 3<=len(c.event)<=160
                and num(c.at,previous_end,proof.duration) and num(c.seconds,.03,1.2)
                and c.at+c.seconds<=proof.duration and sha(c.source_sha256) and c.rights in RIGHTS,
                "DIRECTOR_SFX_SOURCE_OR_TIMING")
        end=c.at+c.seconds
        require(not any(c.at<b and end>a for a,b in warning_windows),"DIRECTOR_MEDICAL_WARNING_UNDERLAY")
        if any(c.at<b and end>a for a,b in speech_windows):
            require(c.under_voice_ducked is True,"DIRECTOR_SFX_VOICE_MASKING")
        previous_end=end
    if quiz is True:
        require(countdown_15s_verified is True and type(countdown_windows) is tuple and type(single_question_preview) is bool and len(countdown_windows)==(1 if single_question_preview else 2),
                "DIRECTOR_QUIZ_TIMER_REQUIRED")
        previous=0.
        for w in countdown_windows:
            require(type(w) is tuple and len(w)==2 and num(w[0],previous,proof.duration) and num(w[1],w[0],proof.duration)
                    and abs(w[1]-w[0]-15)<.04 and not any(w[0]<b and w[1]>a for a,b in speech_windows)
                    and any(c.kind=="timer_start" and w[0]<=c.at<=w[0]+.25 for c in cues),"DIRECTOR_QUIZ_TIMER_REQUIRED")
            previous=w[1]
    else:
        require(quiz is False and countdown_windows==() and single_question_preview is False,"DIRECTOR_QUIZ_TIMER_REQUIRED")
    return {"accepted_receipt":True,"publish_authorized":False,"subtitle_count":len(subtitles),"sound_cue_count":len(cues)}
