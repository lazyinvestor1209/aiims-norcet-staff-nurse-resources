"""Held owner-authorized one-time Nursing pulse-ox Hindi/Kore Reel for missed nominal 06 slot. No generation."""
import datetime as dt
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from urllib import request
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[1]
REPOSITORY="lazyinvestor1209/aiims-norcet-staff-nurse-resources"
REPOSITORY_ID=1471139370
OWNER_ID=360935507
OWNER="lazyinvestor1209"
WORKFLOW="approved-nursing-pulseox-20270102.yml"
ISSUE=800
COMMAND="approved-pulseox-hindi-reel-2027-01-02"
KEY="reel-2027-01-02-06"
NOMINAL="2027-01-02-06"
ALIASES=(KEY,NOMINAL)
PREVIEW_REF="refs/heads/preview-voice-reservations/2027-01-02-06/nursing"
DAY=dt.date(2027,1,2)
TZ=ZoneInfo("Asia/Kolkata")
API_VERSION="v27.0"
SOURCE="https://www.fda.gov/consumers/consumer-updates/pulse-oximeter-basics"
NIH_SOURCE="https://www.nhlbi.nih.gov/news/2023/updating-pulse-oximeters"
SOURCE_ID="nursing-pulse-ox-fda-nih-original-v1"
LESSON_ID="nursing-pulse-oximetry-light-absorption-20270102"
TRANSCRIPT_SHA="bc3073a93f4f3f13785eacfb76bfdb49770d2e989baec6e1a7ba503d1f74c5cd"
SOURCE_PINS={"manifest.json":"9a4d0bfebe3c9a624295ae501b03f436da81fdccd4f7519af0540cad44d82378","model.py":"502730e7287856b47b9144c90f1c41991c72c22b9433433c72e2d8142894f977","compose.py":"7aef88cbf552e5f5f9ee045e757f8aec0392d37b63bed2e9387800e6bfe031a7"}
MODEL="gemini-3.8-flash-lite-tts"
VOICE="Kore"
PROVIDER_DAY="2027-01-01"
PROJECT_SHA="e86a0a6ab6bccd6bd204b23f9cd9aed1d8d7d3916a9db0fb3a3be1d15c72b840"
CAPTION="""Pulse oximeter oxygen का अंदाज़ा कैसे लगाता है? 🔎

Exam tip: red और infrared light absorption. SpO₂ एक अनुमान है; सिर्फ reading नहीं, मरीज़ के लक्षण भी देखें। Revision के लिए save करो!

AI-generated narration; original educational 3D device illustration, not a real device or diagnostic demonstration.
FDA: https://www.fda.gov/consumers/consumer-updates/pulse-oximeter-basics
NIH NHLBI: https://www.nhlbi.nih.gov/news/2023/updating-pulse-oximeters
#NORCET #NursingOfficer #Nursing #JustMockAI"""

@dataclass(frozen=True)
class AssetSpec:
    enabled:bool
    commit:str
    sha256:str
    size:int
    preview_receipt_sha256:str
    qa_receipt_sha256:str
    attribution_sha256:str
    preview_video_sha256:str
    raw_audio_sha256:str
    preview_reservation_commit:str
    preview_reservation_sha256:str
    preview_head:str
    preview_run_id:str
    width:int
    height:int
    duration_ms:int
    frames:int

# Exact owner-requested one-off after actual output, offline ASR and visual QA.
REVIEWED=AssetSpec(True,"c8187035b37e9284ea29b5c257f058a8bb28ae06","255eacad45bde343583d34a8f49a3e60508c3bfe3da871479a61665ffa5bf5fc",2704191,"b3670cf136df9de84363ef4713999202f5d5e087e1c19615c3d35293c28aa508","138bce1b1a50eeddf2c14a2d9319a8e2da164a8d26d955cb248c4caf6cbc8e7e","fd5f90749c040e8268131c1c78a6918e4ed958fdc64b3f3d3d02d9bb8cf07acf","0ff31a9b20f580ec1d245e3b082bf3ff0d045c5eb0d791337a28ce6d7b58d815","2a6571f8c8b941759fc0af4880fe74dc416cafc26abcb661ae838573f24a448e","979eab51ab9ad23ec176eba88f9a286579f13d43","c45c3c9457de886de13eefcb0c06aac9350170a4b27835506f46b618e6ad86f6","e4653b4a4b2235c4efe0c1c2e9cdb61dae1f3210","53230985765",1080,1920,46367,1391)

# This one immutable reviewed January 2 render naturally lasted 46.366667 s.
# The owner-requested immediate Reel exception does not alter recurring duration policy.
def exact_short_preview(spec):
    return (spec.preview_run_id=="53230985765"
        and spec.preview_head=="e4653b4a4b2235c4efe0c1c2e9cdb61dae1f3210"
        and spec.preview_video_sha256=="0ff31a9b20f580ec1d245e3b082bf3ff0d045c5eb0d791337a28ce6d7b58d815"
        and spec.raw_audio_sha256=="2a6571f8c8b941759fc0af4880fe74dc416cafc26abcb661ae838573f24a448e"
        and spec.sha256=="255eacad45bde343583d34a8f49a3e60508c3bfe3da871479a61665ffa5bf5fc"
        and (spec.duration_ms,spec.frames)==(46367,1391))

def validate_asset_spec(spec):
    if (type(spec) is not AssetSpec or spec.enabled is not True
        or any(not re.fullmatch(r"[a-f0-9]{40}",x or "") for x in (spec.commit,spec.preview_reservation_commit,spec.preview_head))
        or any(not re.fullmatch(r"[a-f0-9]{64}",x or "") for x in (spec.sha256,spec.preview_receipt_sha256,spec.qa_receipt_sha256,spec.attribution_sha256,spec.preview_video_sha256,spec.raw_audio_sha256,spec.preview_reservation_sha256))
        or not re.fullmatch(r"[1-9][0-9]*",spec.preview_run_id or "")
        or type(spec.frames) is not int or type(spec.duration_ms) is not int or abs(spec.frames/30*1000-spec.duration_ms)>50
        or type(spec.size) is not int or not 1<=spec.size<=100_000_000
        or (spec.width,spec.height)!=(1080,1920)
        or not (50_000<=spec.duration_ms<=60_000 or exact_short_preview(spec))):
        raise ValueError("Nursing approved pulse-ox artifact not pinned; publication held.")
    return spec

def asset_url(spec):
    validate_asset_spec(spec)
    return f"https://raw.githubusercontent.com/{REPOSITORY}/{spec.commit}/reel.mp4"

def obj(x):return x if isinstance(x,dict) else {}

def validate_event(payload,now,env,*,initial=True):
    repo=obj(payload.get("repository"));issue=obj(payload.get("issue"))
    comment=obj(payload.get("comment"));sender=obj(payload.get("sender"));user=obj(comment.get("user"))
    run_id=env.get("GITHUB_RUN_ID","")
    if (env.get("GITHUB_EVENT_NAME")!="issue_comment" or env.get("GITHUB_REF")!="refs/heads/main"
        or env.get("GITHUB_REPOSITORY")!=REPOSITORY or env.get("GITHUB_REPOSITORY_ID")!=str(REPOSITORY_ID)
        or env.get("GITHUB_RUN_ATTEMPT")!="1" or env.get("GITHUB_ACTOR_ID")!=str(OWNER_ID)
        or env.get("GITHUB_WORKFLOW_REF")!=f"{REPOSITORY}/.github/workflows/{WORKFLOW}@refs/heads/main"
        or not re.fullmatch(r"[1-9][0-9]*",run_id)):
        raise ValueError("Nursing one-off workflow context rejected.")
    if (payload.get("action")!="created" or repo.get("id")!=REPOSITORY_ID or repo.get("full_name")!=REPOSITORY
        or repo.get("default_branch")!="main" or obj(repo.get("owner")).get("id")!=OWNER_ID
        or issue.get("number")!=ISSUE or issue.get("locked") is not True or issue.get("state")!="open" or "pull_request" in issue
        or sender.get("id")!=OWNER_ID or user.get("id")!=OWNER_ID or sender.get("login")!=OWNER or user.get("login")!=OWNER
        or comment.get("author_association")!="OWNER" or comment.get("body")!=COMMAND
        or type(comment.get("id")) is not int or comment["id"]<=0):
        raise ValueError("Nursing one-off owner command rejected.")
    stamp=comment.get("created_at")
    if not isinstance(stamp,str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z",stamp) or comment.get("updated_at")!=stamp:
        raise ValueError("Nursing one-off comment must be fresh and unchanged.")
    created=dt.datetime.fromisoformat(stamp[:-1]+"+00:00")
    if now.astimezone(TZ).date()!=DAY or now.astimezone(TZ).hour<6 or created.astimezone(TZ).date()!=DAY or created.astimezone(TZ).hour<6 or not dt.timedelta(0)<=now-created<=dt.timedelta(minutes=30 if initial else 60):
        raise ValueError("Nursing one-off owner command expired.")
    return (comment["id"],run_id,stamp)

def validate_live(event,comment,issue):
    cid,_,stamp=event;user=obj(comment.get("user"))
    if (comment.get("id")!=cid or comment.get("issue_url")!=f"https://api.github.com/repos/{REPOSITORY}/issues/{ISSUE}"
        or comment.get("body")!=COMMAND or comment.get("created_at")!=stamp or comment.get("updated_at")!=stamp
        or user.get("id")!=OWNER_ID or user.get("login")!=OWNER or comment.get("author_association")!="OWNER"
        or issue.get("number")!=ISSUE or issue.get("locked") is not True or issue.get("state")!="open" or "pull_request" in issue):
        raise ValueError("Nursing one-off authorization changed.")

def authorize(*,initial=True):
    validate_asset_spec(REVIEWED)
    if any(os.environ.get(k,"") not in ("","true") for k in ("IG_PUBLISH_ENABLED","IG_REEL_PUBLISH_ENABLED")):
        raise ValueError("Nursing publication paused.")
    from manual_publish_event import _read_manual_json
    env=os.environ;event=validate_event(json.loads(Path(env["GITHUB_EVENT_PATH"]).read_text()),dt.datetime.now(TZ),env,initial=initial)
    token=env.get("PULSEOX_UPLOAD_READ_TOKEN","")
    if not token or any(c.isspace() for c in token):raise ValueError("Nursing one-off gate read token unavailable.")
    validate_live(event,_read_manual_json(f"/issues/comments/{event[0]}",token),_read_manual_json(f"/issues/{ISSUE}",token))
    return event

def probe_asset(path,spec):
    validate_asset_spec(spec)
    out=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration:stream=codec_type,codec_name,width,height,r_frame_rate,nb_frames,sample_rate,channels","-of","json",str(path)],
        stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,check=True,timeout=15)
    value=json.loads(out.stdout);streams=value.get("streams",[])
    videos=[s for s in streams if s.get("codec_type")=="video"]
    audios=[s for s in streams if s.get("codec_type")=="audio"]
    duration=round(float(value.get("format",{}).get("duration","0"))*1000)
    if (len(streams)!=2 or len(videos)!=1 or len(audios)!=1 or videos[0].get("codec_name")!="h264"
        or audios[0].get("codec_name")!="aac" or audios[0].get("sample_rate")!="48000" or audios[0].get("channels")!=1 or (videos[0].get("width"),videos[0].get("height"))!=(spec.width,spec.height)
        or videos[0].get("r_frame_rate")!="30/1" or str(videos[0].get("nb_frames"))!=str(spec.frames)
        or not (50_000<=duration<=60_000 or (exact_short_preview(spec) and duration==46367)) or abs(duration-spec.duration_ms)>50):
        raise RuntimeError("Nursing approved video metadata mismatch.")
    subprocess.run(["ffmpeg","-hide_banner","-v","error","-xerror","-i",str(path),"-f","null","-"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,check=True,timeout=120)

def verify_asset(opener,spec):
    url=asset_url(spec);digest=hashlib.sha256();length=0
    with tempfile.TemporaryDirectory() as temp:
        path=Path(temp)/"reel.mp4"
        with opener.open(request.Request(url,method="GET"),timeout=30) as response, path.open("wb") as out:
            if response.status!=200 or response.geturl()!=url or response.headers.get("Content-Type","").split(";")[0].lower() not in ("video/mp4","application/octet-stream"):
                raise RuntimeError("Approved Nursing asset unavailable.")
            while True:
                buf=response.read(128*1024)
                if not buf:break
                length+=len(buf)
                if length>spec.size:raise RuntimeError("Approved Nursing asset size mismatch.")
                digest.update(buf);out.write(buf)
        if length!=spec.size or digest.hexdigest()!=spec.sha256:raise RuntimeError("Approved Nursing asset mismatch.")
        probe_asset(path,spec)
    verify_review_evidence(opener,spec)

def read_pinned(opener,commit,name,digest,*,limit=64_000):
    url=f"https://raw.githubusercontent.com/{REPOSITORY}/{commit}/{name}"
    with opener.open(request.Request(url,method="GET"),timeout=15) as response:
        if response.status!=200 or response.geturl()!=url:raise RuntimeError("Approved Nursing evidence unavailable.")
        raw=response.read(limit+1)
    if len(raw)>limit or hashlib.sha256(raw).hexdigest()!=digest:raise RuntimeError("Approved Nursing evidence hash mismatch.")
    return raw

def strict_json(raw):
    def pairs(xs):
        result={}
        for k,v in xs:
            if k in result:raise ValueError("Duplicate review receipt key.")
            result[k]=v
        return result
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda _:(_ for _ in ()).throw(ValueError("Nonfinite receipt value.")))

def validate_preview_receipt(preview,spec):
    if (not isinstance(preview,dict) or preview.get("account")!="nursing" or preview.get("nominal")!=NOMINAL
        or preview.get("source_id")!=SOURCE_ID or preview.get("transcript_sha256")!=TRANSCRIPT_SHA
        or preview.get("source_file_sha256")!=SOURCE_PINS or preview.get("video_sha256")!=spec.preview_video_sha256
        or preview.get("audio_sha256")!=spec.raw_audio_sha256 or preview.get("model")!=MODEL or preview.get("voice")!=VOICE
        or type(preview.get("requests")) is not int or preview["requests"]!=1
        or str(preview.get("run_id"))!=spec.preview_run_id or preview.get("source_head")!=spec.preview_head
        or preview.get("provider_day")!=PROVIDER_DAY or type(preview.get("owner_comment_id")) is not int or preview["owner_comment_id"]<=0
        or preview.get("project_sha256")!=PROJECT_SHA
        or type(preview.get("seconds")) not in (int,float)
        or not ((preview.get("concept_50_60_target_met") is True and 50<=preview["seconds"]<=60)
            or (exact_short_preview(spec) and preview.get("concept_50_60_target_met") is False and round(preview["seconds"]*1000)==46367 and preview.get("actual_voice_seconds")==46.36))
        or preview.get("delivery_fps")!=30 or preview.get("complete_mcq") is not False):
        raise RuntimeError("Approved Nursing preview receipt mismatch.")
    return preview

def validate_qa_receipt(qa,spec):
    # The reviewed exact QA receipt binds final encoded bytes to the original preview receipt.
    expected={"account":"nursing","nominal":NOMINAL,"source_id":SOURCE_ID,"transcript_sha256":TRANSCRIPT_SHA,
        "video_sha256":spec.sha256,"preview_video_sha256":spec.preview_video_sha256,
        "preview_receipt_sha256":spec.preview_receipt_sha256,"audio_sha256":spec.raw_audio_sha256,
        "attribution_sha256":spec.attribution_sha256,"width":spec.width,"height":spec.height,
        "duration_ms":spec.duration_ms,"frames":spec.frames,"model":MODEL,"voice":VOICE}
    required=("actual_visual_reviewed","source_accuracy_verified","original_3d_verified","ai_disclosure_visible","full_decode_verified","approved_exact_media")
    if (not isinstance(qa,dict) or type(qa.get("schema")) is not int or qa.get("schema")!=1 or any(qa.get(k)!=v for k,v in expected.items())
        or any(qa.get(k) is not True for k in required)
        or not (qa.get("actual_audio_listened") is True or (exact_short_preview(spec) and qa.get("actual_audio_listened") is False and qa.get("audio_review_mode")=="offline ASR and objective audio QA; subjective listening not performed" and qa.get("offline_asr_verified") is True and qa.get("concept_50_60_target_met") is False))
        or type(qa.get("audio_peak_dbfs")) not in (int,float) or not -30<=qa["audio_peak_dbfs"]<=-1):
        raise RuntimeError("Approved Nursing exact audio/visual QA receipt missing or mismatched.")

def validate_preview_reservation(res,preview,spec):
    expected={"schema":1,"status":"reserved-do-not-replay","preview_only":True,"nominal":NOMINAL,"account":"nursing",
        "provider_day":PROVIDER_DAY,"model":MODEL,"voice":VOICE,"calls":1,"run_id":spec.preview_run_id,
        "owner_comment_id":preview["owner_comment_id"],"source_head":spec.preview_head,"source_id":SOURCE_ID,
        "transcript_sha256":TRANSCRIPT_SHA,"project_sha256":preview["project_sha256"]}
    if not isinstance(res,dict) or any(res.get(k)!=v for k,v in expected.items()) or type(res.get("calls")) is not int:
        raise RuntimeError("Approved Nursing one-call reservation does not match the reviewed preview.")

def verify_review_evidence(opener,spec):
    preview=validate_preview_receipt(strict_json(read_pinned(opener,spec.commit,"preview-receipt.json",spec.preview_receipt_sha256)),spec)
    validate_qa_receipt(strict_json(read_pinned(opener,spec.commit,"qa-receipt.json",spec.qa_receipt_sha256)),spec)
    note=read_pinned(opener,spec.commit,"SOURCE-ATTRIBUTION.txt",spec.attribution_sha256,limit=16_384).decode("utf-8","strict")
    if SOURCE not in note or NIH_SOURCE not in note or SOURCE_ID not in note:raise RuntimeError("Official Nursing source attribution missing.")
    res=strict_json(read_pinned(opener,spec.preview_reservation_commit,"receipt.json",spec.preview_reservation_sha256))
    validate_preview_reservation(res,preview,spec)

def check_preview_ref(p,spec):
    if p.run_git(p.ROOT,"ls-remote","--heads","origin",PREVIEW_REF).split()[:1]!=[spec.preview_reservation_commit]:
        raise RuntimeError("Exact shared Nursing preview reservation changed or missing.")

def create_container(api,user,spec):
    # Official v27 IGUser media lists is_ai_generated. No alternate version
    # or request without disclosure, and no voice/provider fallback.
    result=api.call(user+"/media",{"media_type":"REELS","video_url":asset_url(spec),"caption":CAPTION,
            "share_to_feed":"true","is_ai_generated":"true"},True)
    cid=str(result.get("id",""))
    if not re.fullmatch(r"[1-9][0-9]*",cid):raise RuntimeError("Invalid Nursing Reel container.")
    api.wait_ready(cid)
    return cid

def clean_or_duplicate(ledger,spec,unresolved):
    if (not isinstance(ledger,dict) or ledger.get("version")!=1 or not isinstance(ledger.get("slots"),dict)):
        raise RuntimeError("Nursing ledger unavailable.")
    slots=ledger["slots"]
    present=[k for k in ALIASES if k in slots]
    if len(present)>1:raise RuntimeError("Conflicting aliases for Nursing nominal slot.")
    if present:return False # occupied regardless of status; never retry
    for entry in slots.values():
        if not isinstance(entry,dict) or entry.get("status")!="published":
            raise RuntimeError("Prior incomplete Nursing publication requires reconciliation.")
        hashes=entry.get("asset_sha256")
        if (entry.get("approved_asset_sha256")==spec.sha256 or hashes==spec.sha256
            or isinstance(hashes,dict) and spec.sha256 in hashes.values()
            or entry.get("concept_reel_id") in (LESSON_ID,SOURCE_ID) or entry.get("concept_id") in (LESSON_ID,SOURCE_ID) or entry.get("source_id")==SOURCE_ID):
            raise RuntimeError("Approved Nursing lesson or asset already covered by ledger.")
    if unresolved(ledger):raise RuntimeError("Prior uncertain Nursing publication requires reconciliation.")
    return True

def publish_once():
    event=authorize()
    spec=validate_asset_spec(REVIEWED)
    import publisher as p
    import nursing_brand as nursing
    from daily_reel_publisher import reel_bootstrap_confirmed
    from reel_test_publisher import verified_reel_permalink
    user=p.required_nursing_user_id(os.environ.get("IG_USER_ID",""))
    api=p.Meta(os.environ.get("IG_ACCESS_TOKEN",""),API_VERSION,user)
    p.check_carousel_checkout(p.ROOT)
    state=p.State(p.ROOT)
    try:
        if not clean_or_duplicate(state.data,spec,p.unresolved_publication):
            print("Approved Nursing nominal slot occupied; no duplicate.");return
        if not reel_bootstrap_confirmed(state.data):raise RuntimeError("Nursing Reel bootstrap not verified.")
        def check_account():
            if p.verify_nursing_account(api,user)!=user or nursing.current_username()!=nursing.NEW_USERNAME:
                raise RuntimeError("Require exact current JustMockAI Nursing account.")
        if p.existing_slot(state.data,KEY) is not None:raise RuntimeError("Nursing nominal slot occupied by existing alias.")
        check_preview_ref(p,spec)
        check_account()
        verify_asset(request.build_opener(p.NoRedirect()),spec)
        if authorize(initial=False)!=event:raise RuntimeError("Nursing authorization changed before reserve.")
        p.check_carousel_checkout(p.ROOT)
        check_preview_ref(p,spec)
        entry={"status":"reserved","content_mode":"concept_reel","concept_id":LESSON_ID,"concept_reel_id":LESSON_ID,
               "source_id":SOURCE_ID,"trigger":"owner_approved_prerendered_nominal","owner_comment_id":event[0],"github_run_id":event[1],
               "approved_asset_sha256":spec.sha256,"asset_sha256":{"reel.mp4":spec.sha256},"asset_commit":spec.commit,
               "preview_receipt_sha256":spec.preview_receipt_sha256,"qa_receipt_sha256":spec.qa_receipt_sha256,"transcript_sha256":TRANSCRIPT_SHA,
               "source":SOURCE,"secondary_source":NIH_SOURCE,"voice":VOICE,"model":MODEL,"preview_run_id":spec.preview_run_id,
               "preview_reservation_ref":PREVIEW_REF,"preview_reservation_commit":spec.preview_reservation_commit,
               "preview_reservation_sha256":spec.preview_reservation_sha256,"approved_preview_video_sha256":spec.preview_video_sha256,
               "attribution_sha256":spec.attribution_sha256,"ai_disclosure_requested":True,"nominal_slot":True,
               "nominal_ist":"06:00","local_date":"2027-01-02","caption":CAPTION,"permalink_verified":False}
        state.data["slots"][KEY]=entry
        state.save("Reserve approved Nursing pulse-ox nominal Reel "+KEY)
        # After reservation, any failure remains held; no rollback or retry.
        p.check_carousel_checkout(p.ROOT)
        if authorize(initial=False)!=event:raise RuntimeError("Nursing authorization changed before container.")
        check_preview_ref(p,spec)
        cid=create_container(api,user,spec)
        check_account()
        if authorize(initial=False)!=event:raise RuntimeError("Nursing authorization changed before publish intent.")
        p.check_carousel_checkout(p.ROOT)
        entry.update(status="publishing",creation_id=cid)
        state.save("Record approved Nursing publish intent "+KEY)
        p.check_carousel_checkout(p.ROOT)
        if authorize(initial=False)!=event:raise RuntimeError("Nursing authorization changed after intent.")
        check_preview_ref(p,spec)
        mid=api.publish(user,cid)
        entry.update(status="published",media_id=mid)
        state.save("Record confirmed approved Nursing media "+KEY)
        link=verified_reel_permalink(api,user,mid)
        entry.update(permalink=link,permalink_verified=True,verified_at=dt.datetime.now(dt.timezone.utc).isoformat())
        state.save("Verify approved Nursing Reel permalink "+KEY)
        print("Verified approved Nursing Reel:",link,flush=True)
    finally:state.close()

if __name__=="__main__":
    if sys.argv[1:]==["--gate"]:
        authorize()
        with Path(os.environ["GITHUB_OUTPUT"]).open("a",encoding="utf-8") as out:out.write("authorized=true\n")
    elif sys.argv[1:]==["--publish"]:publish_once()
    else:raise SystemExit("Explicit Nursing one-off gate or publish required.")
