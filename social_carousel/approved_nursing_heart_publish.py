"""Held owner-authorized one-time Nursing heart-flow Hindi/Kore Reel. No generation."""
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
WORKFLOW="approved-nursing-heart-20270101.yml"
ISSUE=800
COMMAND="approved-heart-flow-hindi-reel-2027-01-01"
KEY="reel-2027-01-01-manual-nursing-approved-heart-flow"
DAY=dt.date(2027,1,1)
TZ=ZoneInfo("Asia/Kolkata")
API_VERSION="v27.0"
SOURCE="https://www.nhlbi.nih.gov/health/heart/blood-flow"
HRA_SOURCE="https://humanatlas.io/3d-reference-library"
HRA_LICENSE="https://creativecommons.org/licenses/by/4.0/"
CUTAWAY_SOURCE="https://schule.zdf.de/video/anatomie-des-herzens-creative-commons-clip-100"
CUTAWAY_LICENSE="https://creativecommons.org/licenses/by/4.0/legalcode.de"
MASTER_SHA="f00d9a1371fde4514103003a078d9d65852f6d43d9063e35e30ba67db1757b2a"
TRANSCRIPT_SHA="181d41be20ccfa1bf934ff95145b094a87c7a6c8755d015565e47f19988261c4"
LESSON_ID="heart-flow-hindi-20270101"
CAPTION="""क्या हर artery में oxygen-rich blood होता है? 🤔

Pulmonary artery और pulmonary veins का फर्क याद रखें। इस आसान blood flow diagram से NORCET की तैयारी करें। Save कर लो ताकि revision में काम आए!

Physiology: NIH NHLBI, How Blood Flows through the Heart.
3D anatomy: HuBMAP HRA CCF 3D Reference Object Library v1.2, Visible Human Male (NLM), Browne, Schlehlein, Herr II, Quardokus, Bueckle & Börner (2022). https://humanatlas.io/3d-reference-library
Heart: Kristen Browne, 3D Reference Organ for Heart, Male v1.2, https://doi.org/10.48539/HBM373.VSTV.568
Lung: https://3d.nih.gov/entries/3DPX-021008 · Vessels: https://3d.nih.gov/entries/3DPX-020997
HRA CC BY 4.0: https://creativecommons.org/licenses/by/4.0/ — camera, colors, lighting and labels adapted.
Beating cutaway: Anatomie des Herzens (2021), 3sat/nano/Bluemoon Media/Volker Wasmut,Patrick Zeilhofer/Tobias Adams/Jochen Schmidt. https://schule.zdf.de/video/anatomie-des-herzens-creative-commons-clip-100
CC BY 4.0: https://creativecommons.org/licenses/by/4.0/legalcode.de — cropped, looped, muted and labels added. No endorsement.
AI-generated narration; separate slowed educational flow trace, not medical timing or a diagnostic simulation.
#NORCET #NursingOfficer #Nursing #Anatomy #JustMockAI"""

@dataclass(frozen=True)
class AssetSpec:
    enabled:bool
    commit:str
    sha256:str
    size:int
    receipt_sha256:str
    width:int
    height:int
    duration_ms:int
    attribution_sha256:str
    frames:int

# Owner explicitly approved the exact 2K combined preview, 1 Jan 2027 IST.
# The 1080 compatibility derivative has the identical decoded audio and
# independently matched sampled downscaled frames. Pin only its exact bytes,
# exact receipt and full licensed source attribution. No runtime selection.
REVIEWED=AssetSpec(True,"3569a7aa8ac04778461be3a70a726de1c0019b71","22662641923f1897a9c43134e029f7fb75609dd34a2a01d18a05f6b28efbcd19",7690075,
 "9a608ade2f18825325176ee97614b6546621926a1fffd48570248fbe12e55361",1080,1920,51167,
 "12f995343a2b1506acc0602d03e9e7fc8125b634cef7c8b12eb1969d5cf26918",1535)

def validate_asset_spec(spec):
    if (type(spec) is not AssetSpec or spec.enabled is not True
        or not re.fullmatch(r"[a-f0-9]{40}",spec.commit or "")
        or not re.fullmatch(r"[a-f0-9]{64}",spec.sha256 or "")
        or not re.fullmatch(r"[a-f0-9]{64}",spec.receipt_sha256 or "")
        or not re.fullmatch(r"[a-f0-9]{64}",spec.attribution_sha256 or "")
        or type(spec.frames) is not int or abs(spec.frames/30*1000-spec.duration_ms)>50
        or type(spec.size) is not int or not 1<=spec.size<=100_000_000
        or (spec.width,spec.height) not in ((720,1280),(1080,1920))
        or type(spec.duration_ms) is not int or not 50_000<=spec.duration_ms<=60_000):
        raise ValueError("Nursing approved artifact not pinned; publication held.")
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
    if now.astimezone(TZ).date()!=DAY or created.astimezone(TZ).date()!=DAY or not dt.timedelta(0)<=now-created<=dt.timedelta(minutes=30 if initial else 60):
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
    token=env.get("HEART_READ_TOKEN","")
    if not token or any(c.isspace() for c in token):raise ValueError("Nursing one-off gate read token unavailable.")
    validate_live(event,_read_manual_json(f"/issues/comments/{event[0]}",token),_read_manual_json(f"/issues/{ISSUE}",token))
    return event

def probe_asset(path,spec):
    validate_asset_spec(spec)
    out=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration:stream=codec_type,codec_name,width,height,r_frame_rate,nb_frames","-of","json",str(path)],
        stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,check=True,timeout=15)
    value=json.loads(out.stdout);streams=value.get("streams",[])
    videos=[s for s in streams if s.get("codec_type")=="video"]
    audios=[s for s in streams if s.get("codec_type")=="audio"]
    duration=round(float(value.get("format",{}).get("duration","0"))*1000)
    if (len(streams)!=2 or len(videos)!=1 or len(audios)!=1 or videos[0].get("codec_name")!="h264"
        or audios[0].get("codec_name")!="aac" or (videos[0].get("width"),videos[0].get("height"))!=(spec.width,spec.height)
        or videos[0].get("r_frame_rate")!="30/1" or str(videos[0].get("nb_frames"))!=str(spec.frames)
        or not 50_000<=duration<=60_000 or abs(duration-spec.duration_ms)>50):
        raise RuntimeError("Nursing approved video metadata mismatch.")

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
    verify_attribution(opener,spec)

def verify_attribution(opener,spec):
    validate_asset_spec(spec)
    url=f"https://raw.githubusercontent.com/{REPOSITORY}/{spec.commit}/COMBINED-ATTRIBUTION.txt"
    with opener.open(request.Request(url,method="GET"),timeout=15) as response:
        if response.status!=200 or response.geturl()!=url:raise RuntimeError("Approved combined attribution unavailable.")
        raw=response.read(16_385)
    if len(raw)>16_384 or hashlib.sha256(raw).hexdigest()!=spec.attribution_sha256:
        raise RuntimeError("Approved combined attribution mismatch.")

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
    if KEY in slots:
        return False # occupied regardless of status; never retry
    for entry in slots.values():
        if not isinstance(entry,dict) or entry.get("status")!="published":
            raise RuntimeError("Prior incomplete Nursing publication requires reconciliation.")
        hashes=entry.get("asset_sha256")
        if (entry.get("approved_asset_sha256")==spec.sha256 or hashes==spec.sha256
            or isinstance(hashes,dict) and spec.sha256 in hashes.values()
            or entry.get("concept_reel_id")==LESSON_ID):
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
            print("Approved Nursing key occupied; no duplicate.");return
        if not reel_bootstrap_confirmed(state.data):raise RuntimeError("Nursing Reel bootstrap not verified.")
        def check_account():
            if p.verify_nursing_account(api,user)!=user or nursing.current_username()!=nursing.NEW_USERNAME:
                raise RuntimeError("Require exact current JustMockAI Nursing account.")
        check_account()
        verify_asset(request.build_opener(p.NoRedirect()),spec)
        if authorize(initial=False)!=event:raise RuntimeError("Nursing authorization changed before reserve.")
        p.check_carousel_checkout(p.ROOT)
        entry={"status":"reserved","content_mode":"concept_reel","concept_id":LESSON_ID,"concept_reel_id":LESSON_ID,
               "trigger":"owner_approved_prerendered","owner_comment_id":event[0],"github_run_id":event[1],
               "approved_asset_sha256":spec.sha256,"asset_sha256":{"reel.mp4":spec.sha256},"asset_commit":spec.commit,
               "generation_receipt_sha256":spec.receipt_sha256,"transcript_sha256":TRANSCRIPT_SHA,
               "source":SOURCE,"voice":"Kore","anatomy_source":HRA_SOURCE,"anatomy_license":HRA_LICENSE,
               "cutaway_source":CUTAWAY_SOURCE,"cutaway_license":CUTAWAY_LICENSE,
               "approved_master_sha256":MASTER_SHA,"attribution_sha256":spec.attribution_sha256,"ai_disclosure_requested":True,"nominal_slot":False,"permalink_verified":False}
        state.data["slots"][KEY]=entry
        state.save("Reserve approved Nursing heart-flow Reel "+KEY)
        # After reservation, any failure remains held; no rollback or retry.
        cid=create_container(api,user,spec)
        check_account()
        if authorize(initial=False)!=event:raise RuntimeError("Nursing authorization changed before publish intent.")
        p.check_carousel_checkout(p.ROOT)
        entry.update(status="publishing",creation_id=cid)
        state.save("Record approved Nursing publish intent "+KEY)
        p.check_carousel_checkout(p.ROOT)
        if authorize(initial=False)!=event:raise RuntimeError("Nursing authorization changed after intent.")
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
