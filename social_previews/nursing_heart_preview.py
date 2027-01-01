"""One-time source-pinned Nursing Hindi + 3D REVIEW ONLY. No Instagram code."""
from __future__ import annotations
import argparse
import array
import datetime as dt
from functools import lru_cache
from hashlib import sha256
import io
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import wave
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
REPOSITORY = "lazyinvestor1209/aiims-norcet-staff-nurse-resources"
REPOSITORY_ID = 1471139370
OWNER_ID = 360935507
OWNER = "lazyinvestor1209"
ISSUE = 820
WORKFLOW = "oneoff-nursing-heart-preview.yml"
COMMAND = "approved-heart-preview-2027-01-01 free-tts1 retry1-new-key"
PRIOR_COMMENT = 8285451986
PRIOR_RUN = 53165280847
PRIOR_JOB = 164634853954
PRIOR_HEAD = "6f17bee5310d4897bc4bb52be0105758ed26bb30"
PRIOR_COMMAND = "approved-heart-preview-2027-01-01 free-tts1 verified-free-either"
DAY = dt.date(2027, 1, 1)
TZ = ZoneInfo("Asia/Kolkata")
RESERVATION_REF = "refs/heads/sarkaripe-nursing-oneoff-voice-reservation/heart-20270101"
# Bind only the newly owner-disclosed masked Free-tier key row. The exact
# retry owner command separately asserts the private repository secret update.
PROJECT_BINDINGS = {
    "bfad98f7c3b820e7c553eb39ad07be84bcd676dec9f26f14f329f39001b780da": "owner-new-free-project",
}
TRANSCRIPT_PIN = "181d41be20ccfa1bf934ff95145b094a87c7a6c8755d015565e47f19988261c4"
SOURCE = "https://www.nhlbi.nih.gov/health/heart/blood-flow"
WORDS = (33, 25, 22, 22, 28)
SIZE = (1080, 1920)
FPS = 30
RATE = 48000
STEP = 3
TITLES = (
    "क्या हर artery में oxygen-rich blood होता है?",
    "Right ventricle से lungs तक",
    "Lungs से oxygen-rich blood वापस",
    "Left ventricle से पूरे शरीर तक",
    "Exam trick: artery और vein",
)
BOTTOMS = (
    "Vena cava से कम oxygen वाला blood right atrium में आता है।",
    "Pulmonary artery blood को lungs तक ले जाती है।",
    "Pulmonary veins oxygen-rich blood को left atrium में लाती हैं।",
    "Aorta blood को पूरे शरीर तक पहुँचाती है।",
    "Artery दिल से दूर, vein दिल की तरफ। इसे save कर लो!",
)

class PreviewError(RuntimeError):
    pass

def obj(x):
    return x if isinstance(x, dict) else {}

def validate_event(payload, now, env, *, initial=True):
    repo = obj(payload.get("repository")); issue = obj(payload.get("issue"))
    comment = obj(payload.get("comment")); user = obj(comment.get("user"))
    sender = obj(payload.get("sender")); run_id = env.get("GITHUB_RUN_ID", "")
    if (env.get("GITHUB_EVENT_NAME") != "issue_comment" or env.get("GITHUB_REF") != "refs/heads/main"
        or env.get("GITHUB_REPOSITORY") != REPOSITORY or env.get("GITHUB_REPOSITORY_ID") != str(REPOSITORY_ID)
        or env.get("GITHUB_RUN_ATTEMPT") != "1" or env.get("GITHUB_ACTOR_ID") != str(OWNER_ID)
        or env.get("GITHUB_WORKFLOW_REF") != f"{REPOSITORY}/.github/workflows/{WORKFLOW}@refs/heads/main"
        or not re.fullmatch(r"[1-9][0-9]*", run_id)):
        raise PreviewError("HEART_WORKFLOW_CONTEXT_REJECTED")
    if (payload.get("action") != "created" or repo.get("id") != REPOSITORY_ID
        or repo.get("full_name") != REPOSITORY or repo.get("default_branch") != "main"
        or obj(repo.get("owner")).get("id") != OWNER_ID or issue.get("number") != ISSUE
        or issue.get("locked") is not True or issue.get("state") != "open" or "pull_request" in issue
        or sender.get("id") != OWNER_ID or user.get("id") != OWNER_ID
        or sender.get("login") != OWNER or user.get("login") != OWNER
        or comment.get("author_association") != "OWNER" or comment.get("body") != COMMAND
        or type(comment.get("id")) is not int or comment["id"] <= PRIOR_COMMENT):
        raise PreviewError("HEART_OWNER_COMMAND_REJECTED")
    stamp = comment.get("created_at")
    if not isinstance(stamp, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", stamp) or comment.get("updated_at") != stamp:
        raise PreviewError("HEART_OWNER_COMMENT_CHANGED")
    created = dt.datetime.fromisoformat(stamp[:-1] + "+00:00")
    if (now.astimezone(TZ).date() != DAY or created.astimezone(TZ).date() != DAY
        or not dt.timedelta(0) <= now-created <= dt.timedelta(minutes=30 if initial else 60)):
        raise PreviewError("HEART_OWNER_COMMAND_EXPIRED")
    return (comment["id"], run_id, stamp)

def validate_live(event, comment, issue):
    ident, _, stamp = event; user = obj(comment.get("user"))
    if (comment.get("id") != ident or comment.get("issue_url") != f"https://api.github.com/repos/{REPOSITORY}/issues/{ISSUE}"
        or comment.get("body") != COMMAND or comment.get("created_at") != stamp or comment.get("updated_at") != stamp
        or user.get("id") != OWNER_ID or user.get("login") != OWNER or comment.get("author_association") != "OWNER"
        or issue.get("number") != ISSUE or issue.get("locked") is not True or issue.get("state") != "open"
        or "pull_request" in issue):
        raise PreviewError("HEART_LIVE_AUTH_CHANGED")

def validate_prior_failure(read, token):
    """Validate immutable prior run identity and exact pre-provider failure evidence.
    Original logs independently reviewed: HEART_NURSING_PROJECT_NOT_VERIFIED
    before preflight/reservation/VoiceClient. Re-check the same run/job/comment
    and zero artifacts; never treat an arbitrary failed run as retry permission.
    """
    root=f"https://api.github.com/repos/{REPOSITORY}"
    prev=read(f"/actions/runs/{PRIOR_RUN}",token)
    job=read(f"/actions/jobs/{PRIOR_JOB}",token)
    comment=read(f"/issues/comments/{PRIOR_COMMENT}",token)
    artifacts=read(f"/actions/runs/{PRIOR_RUN}/artifacts",token)
    steps={s.get("number"):s for s in job.get("steps",[])}
    if (prev.get("id")!=PRIOR_RUN or prev.get("head_sha")!=PRIOR_HEAD
        or prev.get("event")!="issue_comment" or prev.get("run_attempt")!=1
        or prev.get("status")!="completed" or prev.get("conclusion")!="failure"
        or prev.get("workflow_id")!=476880830
        or prev.get("display_title")!=f"Owner heart review command {PRIOR_COMMENT}"
        or obj(prev.get("repository")).get("id")!=REPOSITORY_ID
        or job.get("id")!=PRIOR_JOB or job.get("run_id")!=PRIOR_RUN
        or job.get("head_sha")!=PRIOR_HEAD or job.get("run_attempt")!=1
        or job.get("name")!="preview" or job.get("status")!="completed"
        or job.get("conclusion")!="failure"
        or steps.get(4,{}).get("conclusion")!="success"
        or steps.get(5,{}).get("name")!="Owner authorized ONE Free Kore TTS and source-specific review render"
        or steps.get(5,{}).get("conclusion")!="failure"
        or steps.get(6,{}).get("conclusion")!="success"
        or comment.get("id")!=PRIOR_COMMENT or comment.get("body")!=PRIOR_COMMAND
        or comment.get("issue_url")!=root+f"/issues/{ISSUE}"
        or comment.get("created_at")!=comment.get("updated_at")
        or obj(comment.get("user")).get("id")!=OWNER_ID
        or comment.get("author_association")!="OWNER"
        or artifacts.get("total_count")!=0 or artifacts.get("artifacts")!=[]):
        raise PreviewError("HEART_PRIOR_FAILURE_EVIDENCE_CHANGED")

def authorize(*, initial=True):
    sys.path.insert(0, str(ROOT/"social_carousel"))
    from manual_publish_event import _read_manual_json
    token = os.environ.get("HEART_READ_TOKEN", "")
    if not token or any(c.isspace() for c in token):
        raise PreviewError("HEART_READ_AUTH_UNAVAILABLE")
    event = validate_event(json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text()),
                           dt.datetime.now(TZ), os.environ, initial=initial)
    validate_live(event, _read_manual_json(f"/issues/comments/{event[0]}", token),
                  _read_manual_json(f"/issues/{ISSUE}", token))
    validate_prior_failure(_read_manual_json,token)
    return event

def match_project(key):
    if not isinstance(key, str) or len(key) < 20 or key.strip() != key or any(c.isspace() for c in key):
        raise PreviewError("HEART_NURSING_KEY_UNAVAILABLE")
    project = PROJECT_BINDINGS.get(sha256(key[-4:].encode()).hexdigest())
    if not project:
        raise PreviewError("HEART_NURSING_PROJECT_NOT_VERIFIED")
    return project

def git(*args, stdin=None):
    try:
        return subprocess.run(["git", *args], cwd=ROOT, input=stdin, check=True,
                              stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=30).stdout.decode().strip()
    except (OSError, subprocess.SubprocessError, UnicodeError):
        raise PreviewError("HEART_GIT_RESERVATION_FAILED") from None

def current_main():
    expected = os.environ.get("GITHUB_SHA", "")
    if (not re.fullmatch("[a-f0-9]{40}", expected) or git("rev-parse", "HEAD") != expected
        or git("ls-remote", "--heads", "origin", "refs/heads/main").split()[:1] != [expected]):
        raise PreviewError("HEART_MAIN_CHANGED")
    return expected

def reserve_one(count, event, project):
    if count != 1 or authorize(initial=False) != event:
        raise PreviewError("HEART_RESERVATION_AUTH_CHANGED")
    main = current_main()
    if git("ls-remote", "--heads", "origin", RESERVATION_REF):
        raise PreviewError("HEART_SINGLE_CALL_OCCUPIED_NO_RETRY")
    # One immutable orphan receipt. Never print credentials; never delete or
    # overwrite this ref, including timeout/429/malformed provider response.
    receipt = {"schema":1,"status":"reserved-do-not-replay","account":"nursing",
               "project":project,"model":"gemini-3.8-flash-lite-tts","voice":"Kore",
               "calls":1,"owner_comment_id":event[0],"run_id":event[1],"source_head":main,
               "transcript_sha256":TRANSCRIPT_PIN,"prior_zero_request_run":PRIOR_RUN,"created_utc":dt.datetime.now(dt.timezone.utc).isoformat()}
    blob = git("hash-object","-w","--stdin",stdin=(json.dumps(receipt,sort_keys=True)+"\n").encode())
    tree = git("mktree",stdin=f"100644 blob {blob}\treceipt.json\n".encode())
    commit = git("-c","user.name=JustMockAI preview gate","-c","user.email=actions@users.noreply.github.com",
                 "commit-tree",tree,"-m","Reserve ONE owner-approved Free Nursing heart preview voice request")
    git("push",f"--force-with-lease={RESERVATION_REF}:","origin",f"{commit}:{RESERVATION_REF}")
    if git("ls-remote","--heads","origin",RESERVATION_REF).split()[:1] != [commit]:
        raise PreviewError("HEART_RESERVATION_READBACK_FAILED")
    if authorize(initial=False) != event or current_main() != main:
        # Reservation stays occupied; no provider request.
        raise PreviewError("HEART_AUTH_CHANGED_AFTER_RESERVATION")
    return True

def load_review():
    data = json.loads((Path(__file__).with_name("heart-flow-hindi-20270101.json")).read_text())
    transcript = data["transcript"]
    sections = data["sections"]
    if (data["source"] != SOURCE or data["lesson"] != "heart-flow" or data["account"] != "nursing"
        or data["transcript_sha256"] != TRANSCRIPT_PIN or sha256(transcript.encode()).hexdigest() != TRANSCRIPT_PIN
        or tuple(len(x["text"].split()) for x in sections) != WORDS or " ".join(x["text"] for x in sections) != transcript
        or [s["scene"] for s in sections] != list(range(5))
        or data["voice"]["name"] != "Kore" or data["voice"]["language"] != "hi"):
        raise PreviewError("HEART_TRANSCRIPT_PIN_MISMATCH")
    return transcript

@lru_cache(maxsize=20)
def font(size, bold=True):
    from PIL import ImageFont, features
    if not features.check("raqm"):
        raise PreviewError("HEART_HINDI_SHAPING_UNAVAILABLE")
    return ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSansDevanagari-"
                             + ("Bold" if bold else "Regular") + ".ttf",size,
                             layout_engine=ImageFont.Layout.RAQM)

def text_fit(draw, text, y, x, width, height, sizes, fill):
    for size in sizes:
        f=font(size); lines=[]
        for word in text.split():
            if not lines or draw.textlength(lines[-1]+" "+word,font=f)>width:
                lines.append(word)
            else:
                lines[-1]+=" "+word
        if all(draw.textlength(line,font=f)<=width for line in lines) and len(lines)*(size+12)<=height:
            for i,line in enumerate(lines):
                draw.text((x,y+i*(size+12)),line,font=f,fill=fill)
            return
    raise PreviewError("HEART_HINDI_COPY_OVERFLOW")

def render_scene(card, progress):
    from PIL import ImageDraw
    from social_visuals.concept_3d import render, NAVY, CREAM
    image=render(card,progress,SIZE,narrated=True); d=ImageDraw.Draw(image)
    d.rectangle((64,260,1016,444),fill=NAVY)
    text_fit(d,TITLES[card.scene],274,70,940,152,(48,45,42,38),CREAM)
    d.rounded_rectangle((60,1680,1020,1834),radius=30,fill=(29,37,62),outline=(54,70,109),width=2)
    text_fit(d,BOTTOMS[card.scene],1697,92,892,125,(34,31,28),CREAM)
    return image

def scene_counts(speech_frames):
    if speech_frames < 5*60:
        raise PreviewError("HEART_AUDIO_TOO_SHORT")
    weights=[speech_frames*w/sum(WORDS) for w in WORDS]
    counts=[int(x) for x in weights]
    for i in sorted(range(5),key=lambda i:(-(weights[i]-counts[i]),i))[:speech_frames-sum(counts)]:
        counts[i]+=1
    if min(counts)<60 or sum(counts)!=speech_frames:
        raise PreviewError("HEART_SCENE_TIMING_INVALID")
    return tuple(counts)

def plan_duration(seconds):
    # Don't stretch or sacrifice voice for a nominal 55 seconds. If actual
    # speech can't fit 50–60s with a short end card, hold raw audio for review.
    speech_frames=math.ceil(seconds*FPS)
    hold_frames=min(36,1800-speech_frames)
    if hold_frames<18 or not 1500<=speech_frames+hold_frames<=1800:
        raise PreviewError("HEART_NARRATION_DURATION_REVIEW_REQUIRED")
    return scene_counts(speech_frames),hold_frames

def media_run(args, *, capture=False, timeout=240):
    try:
        return subprocess.run(args,check=True,stdout=subprocess.PIPE if capture else subprocess.DEVNULL,
                              stderr=subprocess.DEVNULL,timeout=timeout).stdout
    except (OSError,subprocess.SubprocessError):
        raise PreviewError("HEART_MEDIA_QA_FAILED") from None

def artifact_render(raw, cards, out):
    from PIL import Image, ImageChops
    from social_voice.narration import _inspect_wav, _retime
    from social_motion.effects import Cue, render_effects, pcm16
    # Actual provider bytes preserved for manual listening and any timing-only
    # recut without another request. No raw response or secret ever persisted.
    (out/"narration.wav").write_bytes(raw)
    actual,_,_=_inspect_wav(raw)
    with tempfile.TemporaryDirectory() as tmp:
        pcm,seconds=_retime(raw,1.0,Path(tmp),0)
    counts,hold=plan_duration(seconds)
    speech_frames=sum(counts);total_frames=speech_frames+hold
    duration=total_frames/FPS
    total_samples=total_frames*(RATE//FPS)
    audio=array.array("h");audio.frombytes(pcm)
    if sys.byteorder!="little":audio.byteswap()
    if len(audio)>speech_frames*(RATE//FPS):
        raise PreviewError("HEART_AUDIO_FRAME_ALIGNMENT")
    audio.extend(array.array("h",[0])*(total_samples-len(audio)))
    # Only a final protected non-spoken effect. No guessed word-sync effects.
    start=speech_frames/FPS+.12
    cues=(Cue("pop",start,.25),)
    effect=pcm16(render_effects(duration,cues,voice=((0,seconds),)))
    if any(abs(audio[i]+effect[i])>32767 for i in range(total_samples)):
        raise PreviewError("HEART_AUDIO_CLIPPING")
    mixed=array.array("h",(a+b for a,b in zip(audio,effect)))
    if sys.byteorder!="little":mixed.byteswap()
    output_wav=out/"mixed.wav"
    with wave.open(str(output_wav),"wb") as w:
        w.setnchannels(1);w.setsampwidth(2);w.setframerate(RATE);w.writeframes(mixed.tobytes())
    # Exact 30fps timeline via raw RGB pipe; 10 individually rendered motion
    # samples/sec repeated for 3 frames, never a static-slide substitution.
    target=out/"nursing-heart-hindi-3d-REVIEW.mp4"
    proc=subprocess.Popen(["ffmpeg","-hide_banner","-loglevel","error","-n",
        "-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","30","-i","pipe:0",
        "-i",str(output_wav),"-map","0:v:0","-map","1:a:0","-c:v","libx264",
        "-threads","2","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",
        "-c:a","aac","-b:a","128k","-movflags","+faststart",str(target)],
        stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        for card,count in zip(cards,counts):
            for i in range(0,count,STEP):
                frame=render_scene(card,min(1,i/max(1,count-1))).tobytes()
                proc.stdin.write(frame*min(STEP,count-i))
        frame=render_scene(cards[-1],1.0).tobytes()
        for i in range(hold):proc.stdin.write(frame)
        proc.stdin.close()
        if proc.wait(timeout=90):raise PreviewError("HEART_ENCODE_FAILED")
    except BaseException:
        if proc.poll() is None:proc.kill();proc.wait()
        target.unlink(missing_ok=True)
        raise PreviewError("HEART_ENCODE_FAILED") from None
    # Full decoded media and timestamped sample motion QA.
    media_run(["ffmpeg","-hide_banner","-v","error","-xerror","-i",str(target),"-f","null","-"])
    info=json.loads(media_run(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(target)],capture=True))
    video=[s for s in info["streams"] if s["codec_type"]=="video"]
    streams=[s for s in info["streams"] if s["codec_type"]=="audio"]
    if (len(video)!=1 or len(streams)!=1 or (video[0]["width"],video[0]["height"])!=SIZE
        or video[0]["codec_name"]!="h264" or streams[0]["codec_name"]!="aac"
        or video[0]["r_frame_rate"]!="30/1" or int(video[0]["nb_frames"])!=total_frames
        or abs(float(info["format"]["duration"])-duration)>.1):
        raise PreviewError("HEART_DECODE_CONTRACT_FAILED")
    sheet=Image.new("RGB",(5*216,384),(12,17,37));offset=0
    intervals=[]
    for i,count in enumerate(counts):
        frames=[]
        for fraction in (.2,.8):
            t=(offset+int(count*fraction))/FPS
            b=media_run(["ffmpeg","-hide_banner","-v","error","-ss",f"{t:.6f}","-i",str(target),
                         "-frames:v","1","-f","image2pipe","-vcodec","png","-"],capture=True)
            im=Image.open(io.BytesIO(b)).convert("RGB")
            if im.size!=SIZE or max(im.getextrema()[0])-min(im.getextrema()[0])<=5:
                raise PreviewError("HEART_DECODE_VISUAL_FAILED")
            frames.append(im)
        # Motion is verified in the diagram region, not merely progress bar.
        if ImageChops.difference(frames[0].crop((70,445,1010,1600)),frames[1].crop((70,445,1010,1600))).getbbox() is None:
            raise PreviewError("HEART_DECODED_MOTION_MISSING")
        sheet.paste(frames[0].resize((216,384)),(i*216,0))
        intervals.append({"scene":i,"start_seconds":offset/FPS,"end_seconds":(offset+count)/FPS})
        offset+=count
    sheet.save(out/"five-scenes-QA.jpg",quality=91)
    return {"status":"REVIEW_ONLY_NOT_PUBLISHABLE_UNTIL_MANUAL_QA","source":SOURCE,
            "transcript_sha256":TRANSCRIPT_PIN,"speech_sha256":sha256(raw).hexdigest(),
            "video_sha256":sha256(target.read_bytes()).hexdigest(),
            "provider_wav_seconds":actual,"measured_speech_seconds":seconds,
            "decoded_video_seconds":duration,"video_frames":total_frames,"resolution":list(SIZE),
            "scene_cue_basis":"approximate weighted sections of one actual measured WAV; NOT word alignment",
            "scene_intervals":intervals,"effect":"one original repository nonmusical pop in final hold only",
            "manual_review_required":"Listen to exact Hindi/English terms, verify every scene transition against audio, title/CTA readability and correct anatomy; no Instagram publication here."}

def preflight():
    from PIL import ImageChops
    from social_visuals.concept_3d import reviewed_cards
    transcript=load_review()
    cards=reviewed_cards(lesson="heart-flow",account="nursing",source=SOURCE,
                          transcript=transcript,approved_transcript_sha256=TRANSCRIPT_PIN)
    for card in cards:
        a=render_scene(card,.15);b=render_scene(card,.85)
        if a.size!=SIZE or ImageChops.difference(a.crop((70,445,1010,1600)),b.crop((70,445,1010,1600))).getbbox() is None:
            raise PreviewError("HEART_VISUAL_PREFLIGHT_FAILED")
    if len(cards)!=5 or not all(len(x)>0 for x in (TITLES,BOTTOMS)):
        raise PreviewError("HEART_VISUAL_PREFLIGHT_FAILED")
    return transcript,cards

def live_preview():
    event=authorize();current_main()
    key=os.environ.get("HEART_NURSING_KEY","")
    project=match_project(key)
    transcript,cards=preflight()
    from social_voice.narration import SpeechPhase,VoiceClient
    out=ROOT/"heart-review-artifact"
    out.mkdir(exist_ok=False)
    # This preview uses independently pinned original review cards directly;
    # production admission remains empty and unchanged. Never use preview
    # result as automatic production authorization.
    phase=SpeechPhase(transcript,tuple(cards),"hi",weights=WORDS,speed=1.0)
    client=VoiceClient(key,free_tier_confirmed=True,call_limit=1,
                       reserve_calls=lambda n:reserve_one(n,event,project))
    raw,=client.generate_many((phase,))
    receipt=artifact_render(raw,cards,out)
    receipt.update({"account":"nursing","project":project,"model":"gemini-3.8-flash-lite-tts",
                    "voice":"Kore","tts_requests":client.attempted,"run_id":event[1],
                    "owner_comment_id":event[0]})
    (out/"receipt.json").write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+"\n")
    print("Heart review artifact generated; actual narration and decoded motion verified. Publication still held.",flush=True)

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("mode",choices=("gate","preflight","render"))
    args=parser.parse_args()
    if args.mode=="gate":
        authorize()
        with Path(os.environ["GITHUB_OUTPUT"]).open("a") as f:f.write("authorized=true\n")
    elif args.mode=="preflight":
        preflight()
    else:
        live_preview()
