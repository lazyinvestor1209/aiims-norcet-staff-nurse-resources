"""One authorized, dated Reel test; separate from daily carousel scheduler.

Source and renderer are pinned/reviewed. Only the owner issue event can reach
the live code. Shared ledger reserves identity and intent before one publish
call. Uncertain outcomes retain evidence; never automatically retry.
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
import struct
import subprocess
import tempfile
import time
from urllib import request,parse,error

from PIL import Image
from publisher import (ROOT,ACCOUNT,State,run_git,connected_meta,test_confirmed,
                       historical_stems,near_duplicate,remember_questions,NoRedirect,verify_nursing_account)
from question_bank import Question,fingerprint,normalized_stem,load_bank
from reel_test_event import REPOSITORY,SLOT,TZ,event_id

SOURCE="Chapters/Infection-Control-and-Microbiology/MCQs/18S-Essential-Fungal-Infection-Basics-Easy-20-MCQs.md"
SOURCE_BLOB="415c91b9b60df53c9651361271da2b22e584b469"
REFERENCE="https://www.cdc.gov/candidiasis/risk-factors/"
MAX_VIDEO=30_000_000
MAX_COVER=8_000_000
FILES=("reel.mp4","cover.jpg")

def checked_question(root):
    path=(root/SOURCE).resolve()
    if not path.is_relative_to(root.resolve()): raise RuntimeError("Unapproved Reel source path.")
    data=path.read_bytes()
    if sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()!=SOURCE_BLOB:
        raise RuntimeError("Reel source changed; new review required.")
    body=data.decode("utf-8")
    m=re.search(r"^### Q011\. (.+)\n([\s\S]+?)(?=^### Q012\.)",body,re.M)
    if not m: raise RuntimeError("Reviewed Reel source item missing.")
    stem,block=m.groups()
    before=block.split("<details>",1)[0]
    options=tuple(re.findall(r"^- \*\*[ABCD]\.\*\* (.+)$",before,re.M))
    correct=re.search(r"^\*\*Correct: ([ABCD])\. (.+?)\*\*$",block,re.M)
    rationale=re.search(r"^- \*\*D\.\*\* Correct\. (.+)$",block,re.M)
    if (len(options)!=4 or not correct or correct[1]!="D" or correct[2]!=options[3]
            or not rationale or REFERENCE not in block or "**Difficulty:** Easy" not in block
            or "**Priority:** High yield" not in block):
        raise RuntimeError("Reviewed Reel question structure changed.")
    return Question(fingerprint(SOURCE+" "+stem),stem,options,"D",rationale[1],
                    "Antibacterial antibiotics may disturb normal flora.","NORCET-style practice",
                    "Original nursing practice","Infection Control and Microbiology",(REFERENCE,),SOURCE,"Easy")

def guard_unused(q,ledger,bank):
    if q.id in ledger["used_ids"] or q.stem_hash in ledger["used_stems"] or any(
            near_duplicate(normalized_stem(q.stem),past) for past in historical_stems(ledger,bank)):
        raise RuntimeError("Reel question already used or too similar; no publication.")

def _boxes(f,start,end):
    pos=start
    while pos+8<=end:
        f.seek(pos)
        head=f.read(8)
        size,kind=struct.unpack(">I4s",head)
        hdr=8
        if size==1:
            ext=f.read(8)
            if len(ext)!=8: raise RuntimeError("Truncated MP4 box.")
            size=struct.unpack(">Q",ext)[0]; hdr=16
        elif size==0: size=end-pos
        if size<hdr or pos+size>end: raise RuntimeError("Invalid MP4 box.")
        yield kind,pos+hdr,pos+size
        pos+=size
    if pos!=end: raise RuntimeError("Incomplete MP4 box structure.")

def check_mp4_layout(path):
    with path.open("rb") as f:
        top=list(_boxes(f,0,path.stat().st_size))
        kinds=[x[0] for x in top]
        if kinds.count(b"moov")!=1 or b"mdat" not in kinds or kinds.index(b"moov")>kinds.index(b"mdat"):
            raise RuntimeError("Reel MP4 needs fast-start media layout.")
        moov=top[kinds.index(b"moov")]
        for kind,start,end in _boxes(f,moov[1],moov[2]):
            if kind==b"trak" and any(box[0]==b"edts" for box in _boxes(f,start,end)):
                raise RuntimeError("Reel MP4 contains an unsupported edit list.")

def verify_assets(folder):
    video,cover=(folder/name for name in FILES)
    if any(p.is_symlink() or not p.is_file() for p in (video,cover)):
        raise RuntimeError("Reel output files missing or unsafe.")
    if not 0<video.stat().st_size<=MAX_VIDEO or not 0<cover.stat().st_size<=MAX_COVER:
        raise RuntimeError("Reel video or cover size outside test limits.")
    check_mp4_layout(video)
    with Image.open(cover) as im:
        if im.format!="JPEG" or im.mode!="RGB" or im.size!=(1080,1920):
            raise RuntimeError("Reel cover must be a 1080x1920 RGB JPEG.")
        im.verify()
    try:
        probe=json.loads(subprocess.run(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(video)],
            check=True,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,timeout=30).stdout)
        streams=probe["streams"]
        v=[x for x in streams if x["codec_type"]=="video"]
        a=[x for x in streams if x["codec_type"]=="audio"]
        duration=float(probe["format"]["duration"])
        if (len(streams)!=2 or len(v)!=1 or len(a)!=1 or not 23.9<=duration<=24.2
                or v[0]["codec_name"]!="h264" or v[0]["width"]!=1080 or v[0]["height"]!=1920
                or v[0]["pix_fmt"]!="yuv420p" or v[0].get("field_order") not in ("progressive","unknown")
                or not 23<=float(Fraction(v[0]["avg_frame_rate"]))<=60
                or int(v[0].get("bit_rate",probe["format"]["bit_rate"]))>25_000_000
                or a[0]["codec_name"]!="aac" or not 0<int(a[0]["sample_rate"])<=48000
                or a[0]["channels"] not in (1,2)
                or not 0<int(a[0]["bit_rate"])<=160000):
            raise ValueError("Unexpected stream format.")
    except (KeyError,ValueError,TypeError,ZeroDivisionError,subprocess.SubprocessError):
        raise RuntimeError("Reel MP4 failed metadata/codec verification.") from None
    return {name:sha256((folder/name).read_bytes()).hexdigest() for name in FILES}

def verify_preview(root,folder):
    q=checked_question(root)
    e=json.loads((folder/"evidence.json").read_text(encoding="utf-8"))
    if (e.get("id")!=q.id or e.get("stem")!=q.stem or e.get("stem_hash")!=q.stem_hash
            or e.get("source")!=SOURCE or e.get("source_blob")!=SOURCE_BLOB
            or e.get("source_locator")!="Q011" or tuple(e.get("options",[]))!=q.options
            or e.get("letter")!=q.letter or e.get("difficulty")!="Easy"
            or e.get("reference")!=REFERENCE or e.get("answer_reveal_seconds")!=12 or e.get("question_seconds")!=12 or e.get("duration_seconds")!=24 or e.get("answer_seconds")!=7
            or e.get("audio")!="Original programmed soft tonal mallet/piano harmony, crisp accelerating ticks, short bright reveal/outro; no sampled music, noise or rain"
            or e.get("explanation")!="Antibiotics can disturb the body's normal bacterial balance, allowing Candida yeast to grow excessively. Do not stop prescribed antibiotics without clinical advice."):
        raise RuntimeError("Rendered Reel evidence does not match reviewed source item.")
    cap=(folder/"caption.txt").read_text(encoding="utf-8").strip()
    if (not cap or len(cap)>2200 or nursing.handle() not in cap or nursing.URL not in cap
            or "Original exam-pattern practice, not an official PYQ." not in cap or "Source: CDC candidiasis risk factors." not in cap):
        raise RuntimeError("Reel caption failed verification.")
    hashes=verify_assets(folder)
    return q,cap,hashes

class TemporaryReelMedia:
    """Host only the reviewed MP4 and JPEG on a short-lived orphan ref."""
    def __init__(self,root,folder):
        self.repo=root
        self.ref="refs/heads/sarkaripe-social-media/"+SLOT
        if run_git(root,"ls-remote","--heads","origin",self.ref):
            raise RuntimeError("Reel temporary ref already exists; never overwrite.")
        with tempfile.TemporaryDirectory() as td:
            work=Path(td)/"media"
            run_git(root,"worktree","add","--detach","--no-checkout",str(work),"HEAD")
            try:
                run_git(work,"switch","--orphan",self.ref.removeprefix("refs/heads/"))
                for name in FILES: shutil.copyfile(folder/name,work/name)
                run_git(work,"add","--",*FILES)
                run_git(work,"-c","user.name=SarkariPe Publisher","-c","user.email=actions@users.noreply.github.com",
                        "commit","-m","[CF-Pages-Skip] Temporary one-time Reel test")
                self.commit=run_git(work,"rev-parse","HEAD")
                if not re.fullmatch("[a-f0-9]{40}",self.commit): raise RuntimeError("Unexpected Reel media commit.")
                run_git(work,"push","origin",f"HEAD:{self.ref}")
            finally:
                run_git(root,"worktree","remove","--force",str(work))
    def urls(self):
        return {name:f"https://raw.githubusercontent.com/{REPOSITORY}/{self.commit}/{name}" for name in FILES}
    def remove_confirmed(self):
        current=run_git(self.repo,"ls-remote","--heads","origin",self.ref).split()
        if current and current[0]==self.commit:
            run_git(self.repo,"push",f"--force-with-lease={self.ref}:{self.commit}","origin",":"+self.ref)
        elif current: print("Reel temporary ref changed; retained for manual reconciliation.")

def verify_public_media(urls,hashes,folder):
    opener=request.build_opener(NoRedirect())
    for name in FILES:
        size=(folder/name).stat().st_size
        for attempt in range(6):
            try:
                req=request.Request(urls[name],method="GET")
                with opener.open(req,timeout=25) as resp:
                    if resp.status!=200 or resp.geturl()!=urls[name]: raise RuntimeError("Public asset response mismatch.")
                    ct=resp.headers.get("Content-Type","").split(";")[0].lower()
                    allowed=("video/mp4","application/octet-stream") if name.endswith(".mp4") else ("image/jpeg","application/octet-stream")
                    if ct not in allowed: raise RuntimeError("Public asset type mismatch.")
                    digest=sha256(); received=0
                    while True:
                        part=resp.read(128*1024)
                        if not part: break
                        received+=len(part)
                        if received>size: raise RuntimeError("Public asset length mismatch.")
                        digest.update(part)
                    if received!=size or digest.hexdigest()!=hashes[name]:
                        raise RuntimeError("Public asset bytes mismatch.")
                    break
            except (error.HTTPError,error.URLError,TimeoutError,RuntimeError):
                if attempt==5: raise RuntimeError("Exact public Reel asset could not be verified; no publish.") from None
                time.sleep(5)
        else: raise RuntimeError("Public Reel asset unavailable.")

def build_reel(meta,user,urls,caption,*,ai_generated=False):
    # Official IG User Media v27 documents is_ai_generated for synthetic audio.
    # Preserve the historical request bytes for non-narrated callers.
    fields={"media_type":"REELS","video_url":urls["reel.mp4"],
            "cover_url":urls["cover.jpg"],"caption":caption,"share_to_feed":"true"}
    if ai_generated:
        from nursing_voice import META_AI_BASE,DISCLOSURE
        if getattr(meta,"base",None)!=META_AI_BASE or DISCLOSURE not in caption:
            raise RuntimeError("Narrated Reel requires reviewed v27 AI disclosure and clear caption.")
        fields["is_ai_generated"]="true"
    result=meta.call(user+"/media",fields,True)
    container=str(result.get("id",""))
    if not container.isdigit(): raise RuntimeError("Invalid Reel container ID.")
    for _ in range(60):
        status=meta.call(container,{"fields":"status_code"}).get("status_code")
        if status=="FINISHED": return container
        if status in ("ERROR","EXPIRED","PUBLISHED"): raise RuntimeError("Unexpected Reel container status.")
        time.sleep(5)
    raise RuntimeError("Reel container processing exceeded five minutes.")

def verified_reel_permalink(meta,user,media_id):
    # On unified login, media_product_type may be unsupported. A /reel/
    # permalink + VIDEO + exact owner is independently sufficient; reject any
    # explicitly conflicting product type. Retrying reads never publishes.
    try:
        result=meta.call(media_id,{"fields":"id,media_type,media_product_type,permalink,owner,username"})
    except RuntimeError:
        result=meta.call(media_id,{"fields":"id,media_type,permalink,owner,username"})
    link=result.get("permalink","")
    url=parse.urlsplit(link)
    owner=result.get("owner",{}).get("id")
    username=result.get("username")
    owner_ok=(str(owner)==user or isinstance(username,str) and username.lower()==nursing.current_username())
    if owner is not None and str(owner)!=user: owner_ok=False
    if username is not None and (not isinstance(username,str) or username.lower()!=nursing.current_username()): owner_ok=False
    if (str(result.get("id",""))!=media_id or result.get("media_type")!="VIDEO"
            or result.get("media_product_type","REELS")!="REELS" or not owner_ok
            or url.scheme!="https" or url.netloc not in ("www.instagram.com","instagram.com")
            or not re.fullmatch(r"/reel/[A-Za-z0-9_-]+/?",url.path) or url.query or url.fragment):
        raise RuntimeError("Exact published Reel permalink/account could not be verified.")
    return link

def require_event():
    return event_id(dt.datetime.now(TZ))

def check_checkout(root):
    sha=os.environ.get("GITHUB_SHA","")
    if (not re.fullmatch("[a-f0-9]{40}",sha) or run_git(root,"rev-parse","HEAD")!=sha
            or run_git(root,"ls-remote","--heads","origin","refs/heads/main").split()[:1]!=[sha]):
        raise RuntimeError("Reel event did not check out the exact current main commit.")

def publish_once(root):
    from nursing_voice import voice_required
    if voice_required():
        raise RuntimeError("Legacy Reel bootstrap not allowed after same-voice cutover.")
    comment_id=require_event()
    if os.environ.get("IG_PUBLISH_ENABLED","") not in ("","true"):
        print("Publishing paused; Reel test made no changes."); return
    check_checkout(root)
    state=State(root)
    entry=None
    reservation_saved=False
    intent_started=False
    try:
        if not test_confirmed(state.data): raise RuntimeError("Verified carousel bootstrap required before Reel test.")
        existing=state.data["slots"].get(SLOT)
        if existing is not None:
            if existing.get("status")=="published" and existing.get("permalink_verified") is True:
                print("One-time Reel already published; no duplicate. Post:",existing["permalink"]); return
            raise RuntimeError("One-time Reel slot already reserved or outcome uncertain; reconcile manually.")
        if any(entry.get("status")=="publishing" for entry in state.data["slots"].values()):
            raise RuntimeError("Prior ambiguous Instagram publication must be reconciled.")
        q=checked_question(root)
        bank=load_bank(root); guard_unused(q,state.data,bank)
        # Bind the currently verified username before producing any artwork.
        meta=connected_meta(); user=verify_nursing_account(meta)
        # Import render code only after the owner, ledger and identity gates.
        from reel_preview import render_reel
        with tempfile.TemporaryDirectory() as td:
            folder=Path(td)
            render_reel(folder,root=root,ledger=state.data)
            q,cap,hashes=verify_preview(root,folder)
            guard_unused(q,state.data,bank)
            if require_event()!=comment_id: raise RuntimeError("Reel command changed.")
            verify_nursing_account(meta,user)
            entry={"status":"reserved","content_mode":"reel_test","nominal_slot":False,
                   "owner_comment_id":comment_id,"questions":[q.id],"stems":[q.stem_hash],
                   "evidence":[{"path":SOURCE,"source_blob":SOURCE_BLOB,"source_locator":"Q011",
                                "links":[REFERENCE],"difficulty":q.difficulty}],
                   "caption":cap,"asset_sha256":hashes,"permalink_verified":False}
            state.data["slots"][SLOT]=entry
            remember_questions(state.data,[q],bank)
            state.save("Reserve one-time Reel test before hosting")
            reservation_saved=True
            hosted=TemporaryReelMedia(root,folder)
            entry.update(media_ref=hosted.ref,media_commit=hosted.commit)
            state.save("Record exact temporary Reel media ref")
            urls=hosted.urls()
            verify_public_media(urls,hashes,folder)
            container=build_reel(meta,user,urls,cap)
            if require_event()!=comment_id: raise RuntimeError("Reel command expired before publish.")
            verify_nursing_account(meta,user)
            # This exact durable write precedes the ONLY media_publish call.
            entry.update(status="publishing",creation_id=container,media_ref=hosted.ref,media_commit=hosted.commit)
            intent_started=True  # Never mark failed-before-publish after attempting this durable write.
            state.save("Record one-time Reel publish intent")
            media_id=meta.publish(user,container)
            entry.update(status="published",media_id=media_id)
            state.save("Record confirmed one-time Reel media ID")
            try: permalink=verified_reel_permalink(meta,user,media_id)
            except RuntimeError:
                print("Reel media ID confirmed; permalink not verified. Retaining media ref for reconciliation.")
                raise
            entry.update(permalink=permalink,permalink_verified=True)
            state.save("Verify one-time Reel permalink")
            try: hosted.remove_confirmed()
            except RuntimeError: print("Verified Reel published; temporary media cleanup failed.")
            print("Verified one-time Reel:",permalink)
    except Exception:
        # Known failure after a successful reservation but before even trying
        # the durable publish-intent write. No media_publish call was possible.
        # The slot remains occupied and the question stays reserved forever.
        # An uncertain state write or any failure after intent is never relabeled.
        if reservation_saved and not intent_started and entry is not None:
            entry.update(status="failed_before_publish",failure_stage="before_publish_intent")
            try: state.save("Record known pre-intent Reel failure; no publish attempted")
            except RuntimeError: print("Could not persist known failure; keep original reservation for manual reconciliation.")
        raise
    finally: state.close()

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--verify-preview",type=Path)
    opts=ap.parse_args()
    if opts.verify_preview:
        verify_preview(ROOT,opts.verify_preview)
        print("Verified source, video and custom cover; no account mutation.")
        return
    publish_once(ROOT)

if __name__=="__main__": main()
