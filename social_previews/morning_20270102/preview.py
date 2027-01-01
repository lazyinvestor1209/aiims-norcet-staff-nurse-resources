"""Jan 2 06:00 source-fixture review ONLY. No Instagram upload or live admission."""
from __future__ import annotations
import argparse
import datetime as dt
from hashlib import sha256
import importlib.util
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
import wave
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[2]
FIXTURES=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
REPO="lazyinvestor1209/aiims-norcet-staff-nurse-resources"
REPO_ID="1471139370"
OWNER_ID="360935507"
WORKFLOW=f"{REPO}/.github/workflows/morning-reel-preview.yml@refs/heads/main"
DAY=dt.date(2027,1,2)
TZ=ZoneInfo("Asia/Kolkata")
PT=ZoneInfo("America/Los_Angeles")
PROVIDER_DAY=dt.datetime.combine(DAY,dt.time(6),TZ).astimezone(PT).date()
NOMINAL="2027-01-02-06"
MODEL="gemini-3.8-flash-lite-tts"
VOICE="Kore"
FPS=30
RATE=48000
SIZE=(1080,1920)
# Separate, explicitly reviewed release commit required after actual owner free
# tier + per-model remaining quota + existing key/project mapping proof.
# Recording source fixtures or merging preview code never enables provider use.
LIVE_ENABLED=False
FREE_PROOFS={}
N_KEY_HINT_PIN="bfad98f7c3b820e7c553eb39ad07be84bcd676dec9f26f14f329f39001b780da"
PINS={
    "nursing":{"manifest.json":"9a4d0bfebe3c9a624295ae501b03f436da81fdccd4f7519af0540cad44d82378",
               "model.py":"502730e7287856b47b9144c90f1c41991c72c22b9433433c72e2d8142894f977",
               "compose.py":"7aef88cbf552e5f5f9ee045e757f8aec0392d37b63bed2e9387800e6bfe031a7"},
    "exams":{"manifest.json":"627240871b20e1070d933842067ff8cdb6540206c9a343df86ab1964c3ee5b4b",
             "renderer.py":"dc765a62f88809e89bc462a7522c0c0d9d496429d25012f24aa1ab4cc6a60963",
             "review-receipt.json":"419557f400ff98d0ed999e045a9f36316b3c6f2fea7116f21a6b55c06095561d"},
}
SOURCE_ID={"nursing":"nursing-pulse-ox-fda-nih-original-v1","exams":"exams.geo.narmada-rift-westflow.v1"}
TRANSCRIPT={"nursing":"bc3073a93f4f3f13785eacfb76bfdb49770d2e989baec6e1a7ba503d1f74c5cd",
            "exams":"ba1d251066517e65efc48199649d30577f31d91dd698a100a9edd51dd9aec74e"}
WORDS={"nursing":(19,29,26,25,15),"exams":(11,26,18,25,11)}
STATE_BRANCH={"nursing":"sarkaripe-social-publisher-state","exams":"sarkaripe-exams-publisher-state"}

class PreviewError(RuntimeError):
    pass

def exact_manifest(account):
    if account not in PINS:raise PreviewError("MORNING_ACCOUNT_INVALID")
    for path,pin in PINS[account].items():
        if sha256((FIXTURES/account/path).read_bytes()).hexdigest()!=pin:
            raise PreviewError("MORNING_FIXTURE_MISMATCH")
    m=json.loads((FIXTURES/account/"manifest.json").read_text(encoding="utf-8"))
    if (m["source_id"]!=SOURCE_ID[account] or m["transcript_sha256"]!=TRANSCRIPT[account]
        or sha256(m["transcript"].encode()).hexdigest()!=TRANSCRIPT[account]
        or tuple(len(s["script"].split()) for s in m["sections"])!=WORDS[account]
        or " ".join(s["script"] for s in m["sections"])!=m["transcript"]):
        raise PreviewError("MORNING_TRANSCRIPT_MISMATCH")
    return m

def proof_for(account,keys,proofs=None,enabled=None,now=None):
    if enabled is None:enabled=LIVE_ENABLED
    if proofs is None:proofs=FREE_PROOFS
    if enabled is not True:raise PreviewError("MORNING_PREVIEW_RELEASE_HELD")
    instant=now if now is not None else dt.datetime.now(dt.timezone.utc)
    if instant.tzinfo is None or instant.astimezone(PT).date()!=PROVIDER_DAY:
        raise PreviewError("MORNING_PROVIDER_QUOTA_DAY_CHANGED_NO_RETRY")
    reset=dt.datetime.combine(PROVIDER_DAY+dt.timedelta(days=1),dt.time(),PT)
    if reset.astimezone(dt.timezone.utc)-instant.astimezone(dt.timezone.utc)<=dt.timedelta(minutes=3):
        raise PreviewError("MORNING_PROVIDER_RESET_BOUNDARY_HELD")
    if type(proofs) is not dict or set(proofs)!={"nursing","exams"}:
        raise PreviewError("MORNING_DISTINCT_FREE_PROJECTS_MISSING")
    if account not in ("nursing","exams") or type(keys) is not dict or set(keys)!={account}:
        raise PreviewError("MORNING_ACCOUNT_SECRET_ISOLATION_REQUIRED")
    projects=[]
    for a in ("nursing","exams"):
        proof=proofs[a]
        if (type(proof) is not dict or set(proof)!={"project_sha256","hint_hash","nominal_day","provider_day","free","model","remaining","owner_evidence"}
            or proof["free"] is not True or proof["model"]!=MODEL or proof["nominal_day"]!=DAY.isoformat()
            or proof["provider_day"]!=PROVIDER_DAY.isoformat()
            or type(proof["remaining"]) is not int or not 1<=proof["remaining"]<=10
            or not isinstance(proof["project_sha256"],str) or not re.fullmatch(r"[0-9a-f]{64}",proof["project_sha256"])
            or not isinstance(proof["owner_evidence"],str) or not proof["owner_evidence"]
            or not isinstance(proof["hint_hash"],str) or not re.fullmatch(r"[0-9a-f]{64}",proof["hint_hash"])):
            raise PreviewError("MORNING_FREE_PROJECT_BINDING_UNVERIFIED")
        if a=="nursing" and proof["hint_hash"]!=N_KEY_HINT_PIN:
            raise PreviewError("MORNING_NURSING_PROJECT_BINDING_CHANGED")
        projects.append(proof["project_sha256"])
    if projects[0]==projects[1] or proofs["nursing"]["hint_hash"]==proofs["exams"]["hint_hash"]:
        raise PreviewError("MORNING_DISTINCT_FREE_PROJECTS_REQUIRED")
    key=keys[account]
    if (not isinstance(key,str) or len(key)<20 or key.strip()!=key or any(c.isspace() for c in key)
        or proofs[account]["hint_hash"]!=sha256(key[-4:].encode()).hexdigest()):
        raise PreviewError("MORNING_FREE_PROJECT_BINDING_UNVERIFIED")
    # The sibling proof is nonsecret and independently reviewed; its actual
    # key is verified only by its own job. Distinct hint hashes prohibit the
    # same key in both successful jobs without exposing either sibling secret.
    # Masked suffix correlation is not cryptographic project identity. An
    # independent owner-reviewed exact project mapping is required in proof.
    return proofs[account]["project_sha256"]

def authorize(now,env,payload):
    if (env.get("GITHUB_REPOSITORY")!=REPO or env.get("GITHUB_REPOSITORY_ID")!=REPO_ID
        or env.get("GITHUB_REF")!="refs/heads/main" or env.get("GITHUB_WORKFLOW_REF")!=WORKFLOW
        or env.get("GITHUB_RUN_ATTEMPT")!="1" or env.get("GITHUB_ACTOR_ID")!=OWNER_ID
        or not re.fullmatch(r"[1-9][0-9]*",env.get("GITHUB_RUN_ID",""))):
        raise PreviewError("MORNING_EVENT_CONTEXT_REJECTED")
    local=now.astimezone(TZ)
    if local.date()!=DAY or local.hour<6:raise PreviewError("MORNING_DATE_OR_SLOT_REJECTED")
    event=env.get("GITHUB_EVENT_NAME")
    if event=="schedule":
        if payload.get("schedule")!="30 0 * * *":raise PreviewError("MORNING_SCHEDULE_REJECTED")
    elif event=="workflow_dispatch":
        if payload.get("inputs",{}).get("approval")!="preview-2027-01-02-0600":
            raise PreviewError("MORNING_MANUAL_APPROVAL_REJECTED")
    else:raise PreviewError("MORNING_EVENT_REJECTED")
    return env["GITHUB_RUN_ID"]

def run(args,*,cwd=ROOT,stdin=None,timeout=300):
    try:
        return subprocess.run(args,cwd=cwd,input=stdin,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,
                              check=True,timeout=timeout).stdout
    except (OSError,subprocess.SubprocessError):
        raise PreviewError("MORNING_COMMAND_STOPPED") from None

def git(*args,stdin=None):
    return run(["git",*args],stdin=stdin,timeout=60).decode().strip()

def current_main():
    expected=os.environ.get("GITHUB_SHA","")
    if not re.fullmatch(r"[0-9a-f]{40}",expected) or git("rev-parse","HEAD")!=expected:
        raise PreviewError("MORNING_HEAD_REJECTED")
    if git("ls-remote","--heads","origin","refs/heads/main").split()[:1]!=[expected]:
        raise PreviewError("MORNING_MAIN_CHANGED")
    return expected

def existing_slot(account):
    branch="refs/heads/"+STATE_BRANCH[account]
    ref=git("ls-remote","--heads","origin",branch).split()[:1]
    if len(ref)!=1 or not re.fullmatch(r"[0-9a-f]{40}",ref[0]):
        raise PreviewError("MORNING_STATE_UNAVAILABLE")
    git("fetch","--no-tags","origin",ref[0])
    data=json.loads(git("show",ref[0]+":ledger.json"))
    if type(data.get("slots")) is not dict or git("ls-remote","--heads","origin",branch).split()[:1]!=ref:
        raise PreviewError("MORNING_STATE_CHANGED")
    slot=("reel-" if account=="nursing" else "")+NOMINAL
    attempts=data.get("voice_attempts",{})
    if type(attempts) is not dict:raise PreviewError("MORNING_STATE_INVALID")
    if any(k in data["slots"] or k in attempts for k in (slot,slot+"00",slot+"30")):
        raise PreviewError("MORNING_NOMINAL_SLOT_ALREADY_OCCUPIED")

def env_keys(account):
    names={"nursing":"MORNING_NURSING_KEY","exams":"MORNING_EXAMS_KEY"}
    if account not in names or any(name in os.environ for a,name in names.items() if a!=account):
        raise PreviewError("MORNING_ACCOUNT_SECRET_ISOLATION_REQUIRED")
    return {account:os.environ.get(names[account],"")}

def live_auth(account):
    now=dt.datetime.now(dt.timezone.utc)
    event=authorize(now,os.environ,json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text()))
    project=proof_for(account,env_keys(account),now=now)
    head=current_main()
    existing_slot(account)
    return event,project,head

def reserve(count,account,auth):
    if count!=1 or live_auth(account)!=auth:raise PreviewError("MORNING_RESERVATION_AUTH_CHANGED")
    event,project,head=auth
    ref=f"refs/heads/preview-voice-reservations/{NOMINAL}/{account}"
    if git("ls-remote","--heads","origin",ref):raise PreviewError("MORNING_CALL_ALREADY_RESERVED_NO_RETRY")
    receipt={"schema":1,"status":"reserved-do-not-replay","preview_only":True,"nominal":NOMINAL,
             "account":account,"project_sha256":project,"provider_day":PROVIDER_DAY.isoformat(),"model":MODEL,"voice":VOICE,"calls":1,
             "run_id":event,"source_head":head,"source_id":SOURCE_ID[account],
             "transcript_sha256":TRANSCRIPT[account],"created_utc":dt.datetime.now(dt.timezone.utc).isoformat()}
    blob=git("hash-object","-w","--stdin",stdin=(json.dumps(receipt,sort_keys=True)+"\n").encode())
    tree=git("mktree",stdin=f"100644 blob {blob}\treceipt.json\n".encode())
    commit=git("-c","user.name=JustMockAI preview gate","-c","user.email=actions@users.noreply.github.com",
               "commit-tree",tree,"-m","Reserve ONE non-replay morning preview voice call")
    git("push",f"--force-with-lease={ref}:","origin",f"{commit}:{ref}")
    if git("ls-remote","--heads","origin",ref).split()[:1]!=[commit] or live_auth(account)!=auth:
        raise PreviewError("MORNING_RESERVATION_READBACK_FAILED")
    return True

def load_module(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module

def preflight(account,work):
    from PIL import Image
    m=exact_manifest(account)
    model_started=time.monotonic()
    if account=="nursing":
        run(["blender","--background","--factory-startup","--python",str(FIXTURES/account/"model.py")],cwd=work,timeout=600)
        cwd=Path.cwd()
        try:
            os.chdir(work);mod=load_module("morning_nursing",FIXTURES/account/"compose.py")
        finally:os.chdir(cwd)
        def frame(i,p):
            section=m["sections"][i]
            a,b=section["provisional_start_sec"],section["provisional_end_sec"]
            return mod.frame(a+(b-a)*min(.999,p))
    else:
        mod=load_module("morning_exams",FIXTURES/account/"renderer.py")
        mod.qa()
        def frame(i,p):return mod.frame(i,p)
    setup_seconds=time.monotonic()-model_started
    sample_started=time.monotonic()
    stills=[]
    for i in range(5):
        a,b=frame(i,.2).convert("RGB"),frame(i,.8).convert("RGB")
        if a.size!=SIZE or b.size!=SIZE or sha256(a.tobytes()).digest()==sha256(b.tobytes()).digest():
            raise PreviewError("MORNING_SOURCE_MOTION_PREFLIGHT_FAILED")
        stills.append(a)
    sample_seconds=time.monotonic()-sample_started
    memline=next((l for l in Path('/proc/meminfo').read_text().splitlines() if l.startswith('MemTotal:')),'MemTotal: unavailable') if Path('/proc/meminfo').is_file() else 'MemTotal: unavailable'
    print(f'CPU logical count={os.cpu_count()}; {memline}; source setup/model seconds={setup_seconds:.2f}; 10 actual 1080x1920 frame samples seconds={sample_seconds:.2f}',flush=True)
    return m,frame,tuple(stills)

def frame_counts(samples,weights):
    count=math.ceil(samples/(RATE//FPS))
    if not 20*FPS<=count<=60*FPS:raise PreviewError("MORNING_AUDIO_DURATION_HELD")
    fractions=[count*w/sum(weights) for w in weights]
    counts=[math.floor(x) for x in fractions]
    for i in sorted(range(5),key=lambda i:(-(fractions[i]-counts[i]),i))[:count-sum(counts)]:counts[i]+=1
    if min(counts)<2*FPS:raise PreviewError("MORNING_SCENE_TOO_SHORT")
    return tuple(counts)

def compose(account,m,frame,raw,out):
    from social_voice.narration import _inspect_wav,_retime
    out.mkdir(exist_ok=False)
    (out/"narration.wav").write_bytes(raw)
    seconds,_,_=_inspect_wav(raw)
    with tempfile.TemporaryDirectory(dir=out) as td:
        pcm,_=_retime(raw,1.0,Path(td),0)
    counts=frame_counts(len(pcm)//2,WORDS[account])
    audio_samples=sum(counts)*(RATE//FPS)
    pcm+=b"\0\0"*(audio_samples-len(pcm)//2)
    audio=out/"aligned.wav"
    with wave.open(str(audio),"wb") as w:
        w.setnchannels(1);w.setsampwidth(2);w.setframerate(RATE);w.writeframes(pcm)
    target=out/f"{account}-morning-REVIEW.mp4"
    proc=subprocess.Popen(["ffmpeg","-hide_banner","-loglevel","error","-n","-f","rawvideo","-pix_fmt","rgb24",
        "-s","1080x1920","-r","30","-i","pipe:0","-i",str(audio),"-map","0:v:0","-map","1:a:0",
        "-c:v","libx264","-threads","2","-preset","veryfast","-crf","21","-pix_fmt","yuv420p","-c:a","aac","-b:a","128k",
        "-movflags","+faststart",str(target)],stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        step=2 if account=="nursing" else 3
        for i,n in enumerate(counts):
            for j in range(0,n,step):
                proc.stdin.write(frame(i,j/max(1,n-1)).convert("RGB").tobytes()*min(step,n-j))
        proc.stdin.close()
        if proc.wait(timeout=120):raise PreviewError("MORNING_ENCODE_FAILED")
    except BaseException:
        if proc.poll() is None:proc.kill();proc.wait()
        target.unlink(missing_ok=True)
        raise PreviewError("MORNING_ENCODE_FAILED") from None
    run(["ffmpeg","-hide_banner","-v","error","-xerror","-i",str(target),"-f","null","-"],timeout=120)
    info=json.loads(run(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(target)]))
    streams=info["streams"];video=[s for s in streams if s["codec_type"]=="video"];audio_stream=[s for s in streams if s["codec_type"]=="audio"]
    if (len(streams)!=2 or len(video)!=1 or len(audio_stream)!=1 or video[0]["codec_name"]!="h264"
        or audio_stream[0]["codec_name"]!="aac" or (video[0]["width"],video[0]["height"])!=SIZE
        or video[0]["r_frame_rate"]!="30/1" or int(video[0]["nb_frames"])!=sum(counts)
        or abs(float(info["format"]["duration"])-sum(counts)/FPS)>.15):
        raise PreviewError("MORNING_DECODE_INVALID")
    from PIL import Image
    sheet=Image.new("RGB",(5*216,384))
    offset=0
    for i,count in enumerate(counts):
        raw_img=run(["ffmpeg","-v","error","-ss",str((offset+count//2)/FPS),"-i",str(target),"-frames:v","1","-f","rawvideo","-pix_fmt","rgb24","pipe:1"],timeout=30)
        im=Image.frombytes("RGB",SIZE,raw_img);sheet.paste(im.resize((216,384)),(i*216,0));offset+=count
    sheet.save(out/"decoded-contact.jpg",quality=95)
    return {"account":account,"nominal":NOMINAL,"source_id":m["source_id"],"transcript_sha256":TRANSCRIPT[account],
            "source_file_sha256":PINS[account],"video_sha256":sha256(target.read_bytes()).hexdigest(),
            "audio_sha256":sha256(raw).hexdigest(),"seconds":sum(counts)/FPS,"actual_voice_seconds":seconds,
            "concept_50_60_target_met":50<=sum(counts)/FPS<=60,"scene_frame_counts":counts,
            "alignment":"approximate reviewed-word weights, manual actual voice/scene checking required",
            "native_visual_sampling_fps":15 if account=="nursing" else 10,"delivery_fps":30,
            "complete_mcq":False,"status":"HELD REVIEW ONLY — no automatic publication or admission"}

def main():
    parser=argparse.ArgumentParser();parser.add_argument("mode",choices=("preflight","synthetic","render"))
    parser.add_argument("account",choices=("nursing","exams"));args=parser.parse_args()
    # Provider-disabled release is checked before any provider or reservation.
    if args.mode=="render":auth=live_auth(args.account)
    with tempfile.TemporaryDirectory() as td:
        m,frame,stills=preflight(args.account,Path(td))
        if args.mode=="preflight":
            print("Source-pinned 5-scene motion preflight OK; no provider or publication.");return
        if args.mode=="synthetic":
            import array,io
            # Laboratory tone only, never music or claimed narration. Private
            # ephemeral fixture, no artifact delivery or uploading.
            fake=io.BytesIO();rate=24000
            with wave.open(fake,"wb") as w:
                w.setnchannels(1);w.setsampwidth(2);w.setframerate(rate)
                w.writeframes(array.array("h",(int(2000*math.sin(2*math.pi*220*t/rate)) for t in range(rate*20))).tobytes())
            start=time.monotonic()
            receipt=compose(args.account,m,frame,fake.getvalue(),Path(td)/"synthetic-only")
            assert receipt["status"].startswith("HELD") and not receipt["complete_mcq"]
            print(f"Synthetic-only 20-second source-specific media test OK in {time.monotonic()-start:.2f}s; no real speech or provider.");return
        if live_auth(args.account)!=auth:raise PreviewError("MORNING_AUTH_CHANGED_DURING_PREFLIGHT")
        from social_voice.narration import SpeechPhase,VoiceClient
        phase=SpeechPhase(m["transcript"],stills,"en_hi" if args.account=="nursing" else "hi",weights=WORDS[args.account])
        client=VoiceClient(env_keys(args.account)[args.account],free_tier_confirmed=True,call_limit=1,reserve_calls=lambda n:reserve(n,args.account,auth))
        raw,=client.generate_many((phase,))
        out=ROOT/f"{args.account}-morning-review-artifact"
        receipt=compose(args.account,m,frame,raw,out)
        receipt.update({"requests":client.attempted,"model":MODEL,"voice":VOICE,"run_id":auth[0]})
        (out/"receipt.json").write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+"\n")
        print("Actual regenerated narrated preview ready for independent review; no publication.")
if __name__=="__main__":
    try:main()
    except PreviewError as exc:print(str(exc),file=sys.stderr);sys.exit(1)
    except BaseException:print("MORNING_PREVIEW_STOPPED",file=sys.stderr);sys.exit(1)
