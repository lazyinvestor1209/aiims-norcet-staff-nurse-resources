"""Disabled Facebook mirror proof. No CLI, network transport or workflow activation.

The production adapter and private runner outbox are deliberately not wired.
Tests inject a fake adapter and durable-state callback. Do not invoke against
a real Page until a separately reviewed activation supplies exact identity,
credentials, and confirmation that native cross-posting is disabled.
"""
from dataclasses import dataclass
from datetime import datetime, timedelta
from hashlib import sha256
from pathlib import Path
import re
from zoneinfo import ZoneInfo
from urllib.parse import urlsplit
from typing import Mapping, Protocol

TZ = ZoneInfo("Asia/Kolkata")
IG_USERNAME = "sarkaripe.nursing"
CAROUSEL_HOURS = {"06", "13", "18"}
REEL_HOURS = {"07", "20", "22"}
SHA256 = re.compile(r"[a-f0-9]{64}")
IG_LINK = re.compile(r"https://(?:www\.)?instagram\.com/(p|reel)/[A-Za-z0-9_-]+/?")
NUM = re.compile(r"[1-9][0-9]{0,30}")
SLOT = re.compile(r"(reel-)?([0-9]{4}-[0-9]{2}-[0-9]{2})-([0-9]{2})")
PHOTO_FILES = tuple(f"{i}.jpg" for i in range(1, 7))
REEL_FILES = ("reel.mp4", "cover.jpg")

class MirrorBlocked(RuntimeError):
    pass

@dataclass(frozen=True)
class Config:
    enable: bool = False
    native_crosspost_disabled: bool = False
    page_id: str = ""
    page_name: str = ""
    instagram_id: str = ""
    first_day: str = ""

    def validate(self):
        if self.enable is not True:
            raise MirrorBlocked("Facebook direct mirror disabled.")
        if self.native_crosspost_disabled is not True:
            raise MirrorBlocked("Owner confirmation of disabled native cross-posting required.")
        if not NUM.fullmatch(self.page_id) or not NUM.fullmatch(self.instagram_id) or not self.page_name.strip():
            raise MirrorBlocked("Exact approved Facebook Page and linked Instagram identity required.")
        try:
            datetime.strptime(self.first_day, "%Y-%m-%d")
        except ValueError:
            raise MirrorBlocked("Explicit first eligible date required.") from None

@dataclass(frozen=True)
class Proof:
    slot: str
    kind: str
    media_id: str
    permalink: str
    caption: str
    hashes: Mapping[str,str]
    nominal: datetime

@dataclass(frozen=True)
class PreparedMedia:
    kind: str
    paths: tuple[Path,...]
    input_hashes: Mapping[str,str]
    output_hashes: Mapping[str,str]
    output_video_duration: int | None = None

def digest(path: Path):
    if path.is_symlink() or not path.is_file():
        raise MirrorBlocked("Missing or unsafe private media artifact.")
    h=sha256()
    with path.open("rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""):
            h.update(block)
    return h.hexdigest()

def prove_instagram_slot(cfg: Config, ledger, slot: str, now: datetime) -> Proof:
    cfg.validate()
    if now.tzinfo is None:
        raise MirrorBlocked("Timezone-aware current clock required.")
    match=SLOT.fullmatch(slot)
    if not match:
        raise MirrorBlocked("Unknown Instagram nominal slot.")
    prefix, day, hour=match.groups()
    kind="reel" if prefix else "carousel"
    required=REEL_HOURS if prefix else CAROUSEL_HOURS
    if hour not in required or day<cfg.first_day:
        raise MirrorBlocked("Historical or unapproved slot.")
    nominal=datetime.fromisoformat(day+"T"+hour+":00").replace(tzinfo=TZ)
    now=now.astimezone(TZ)
    if now.date()!=nominal.date() or not timedelta(0)<=now-nominal<=timedelta(minutes=45 if hour in ("06","07") else 90):
        raise MirrorBlocked("No backfill or missed-window Facebook repair.")
    entry=ledger.get("slots",{}).get(slot,{})
    mid=entry.get("media_id",""); link=entry.get("permalink",""); caption=entry.get("caption","")
    if entry.get("status")!="published" or entry.get("permalink_verified") is not True or not NUM.fullmatch(str(mid)):
        raise MirrorBlocked("Instagram must already be verified published.")
    if not isinstance(link,str) or not IG_LINK.fullmatch(link) or (("/reel/" in link)!=(kind=="reel")):
        raise MirrorBlocked("Wrong Instagram media link.")
    if not isinstance(caption,str) or not caption.strip() or len(caption)>2200:
        raise MirrorBlocked("Caption not proven from original Instagram slot.")
    hashes=entry.get("asset_sha256")
    expected=REEL_FILES if kind=="reel" else PHOTO_FILES
    if not isinstance(hashes,dict) or set(hashes)!=set(expected) or any(not isinstance(v,str) or not SHA256.fullmatch(v) for v in hashes.values()):
        raise MirrorBlocked("Exact original Instagram media hashes not recorded.")
    return Proof(slot,kind,str(mid),link,caption,dict(hashes),nominal)

def private_media_paths(proof: Proof, outbox: Path):
    # Outbox is same GitHub job's private RUNNER_TEMP, not public repo or API.
    if outbox.is_symlink() or not outbox.is_dir():
        raise MirrorBlocked("Private outbox missing or unsafe.")
    expected=PHOTO_FILES if proof.kind=="carousel" else REEL_FILES
    paths=tuple(outbox/name for name in expected)
    for p in paths:
        if digest(p)!=proof.hashes[p.name]:
            raise MirrorBlocked("Artifact does not match verified Instagram bytes.")
    return paths

def validate_page_identity(cfg: Config, me: Mapping, page: Mapping):
    linked=page.get("instagram_business_account")
    if (str(me.get("id"))!=cfg.page_id or me.get("name")!=cfg.page_name
            or str(page.get("id"))!=cfg.page_id or page.get("name")!=cfg.page_name
            or not isinstance(linked,Mapping) or str(linked.get("id"))!=cfg.instagram_id
            or linked.get("username")!=IG_USERNAME):
        raise MirrorBlocked("Facebook Page token, Page name, or linked nursing account mismatch.")

def state_key(cfg,proof):
    return f"{cfg.page_id}:{proof.slot}"

def _norm(s):
    return " ".join(str(s).casefold().split())

def check_recent_content(proof, feed, reels):
    # Caller must inspect ALL pages over the complete look-back, never fall back
    # to a partial first page when Graph pagination/capabilities fail.
    if not feed.get("complete") or not reels.get("complete"):
        raise MirrorBlocked("Facebook recent-content review incomplete.")
    expected=_norm(proof.caption); link=proof.permalink.rstrip("/")
    for item in (*feed.get("items",[]),*reels.get("items",[])):
        # An unknown/missing caption in the current slot window is a review
        # blocker, not proof of absence. Native/manual share may change copy.
        text=str(item.get("message") or item.get("description") or "")
        candidate=_norm(text)
        if link in text or candidate==expected or (len(candidate)>=40 and (candidate in expected or expected in candidate)):
            raise MirrorBlocked("Potential existing Facebook copy; reconciliation required.")
        if item.get("within_nominal_window") is True:
            raise MirrorBlocked("Recent Facebook content in this slot needs manual reconciliation.")

def validate_prepared(proof, media):
    if media.kind!=proof.kind or dict(media.input_hashes)!=dict(proof.hashes):
        raise MirrorBlocked("Prepared assets not derived from verified Instagram bytes.")
    paths=media.paths
    if proof.kind=="carousel":
        if tuple(p.name for p in paths)!=PHOTO_FILES or dict(media.output_hashes)!=dict(proof.hashes):
            raise MirrorBlocked("Six original ordered photo artifacts required.")
    else:
        duration=50 if proof.slot.endswith("-22") else 27
        if len(paths)!=1 or paths[0].name!="facebook-reel.mp4" or media.output_video_duration!=duration:
            raise MirrorBlocked("Original timing preserved for stereo Facebook adaptation.")
    if set(media.output_hashes)!=set(p.name for p in paths):
        raise MirrorBlocked("Prepared asset hashes incomplete.")
    for p in paths:
        if digest(p)!=media.output_hashes[p.name]:
            raise MirrorBlocked("Prepared media hash mismatch.")

class FakeableAdapter(Protocol):
    def me(self) -> Mapping: ...
    def page(self, page_id) -> Mapping: ...
    def recent(self,page_id,kind,nominal) -> Mapping: ...
    def upload_photo_unpublished(self,page_id,path) -> str: ...
    def create_reel_session(self,page_id) -> Mapping: ...
    def upload_reel_bytes(self,video_id,upload_url,path) -> None: ...
    def wait_reel_ready(self,video_id) -> None: ...
    def publish_photo_post(self,page_id,photo_ids,caption) -> str: ...
    def publish_reel_once(self,page_id,video_id,caption) -> None: ...
    def verify_publication(self,page_id,kind,object_id,ordered_photo_ids) -> Mapping: ...

def verify_fb_publication(cfg,kind,mid,info,photo_ids):
    link=info.get("permalink","")
    url=urlsplit(link) if isinstance(link,str) else urlsplit("")
    if (str(info.get("id"))!=str(mid) or str(info.get("page_id"))!=cfg.page_id
            or info.get("published") is not True or info.get("kind")!=kind
            or url.scheme!="https" or url.hostname not in ("facebook.com","www.facebook.com","m.facebook.com")
            or url.username is not None or url.password is not None or url.port is not None
            or not url.path or url.path=="/"
            or (kind=="carousel" and list(info.get("photo_ids",[]))!=list(photo_ids))):
        raise MirrorBlocked("Facebook result not proven as exact Page-owned post and ordered attachments.")
    return link

def mirror_candidate_only(cfg, proof, media, state, save, adapter: FakeableAdapter, now, revalidate):
    """Offline state-machine proof. Production transport is intentionally absent.

    save(state) must durably persist to a platform-isolated, non-force CAS state
    branch before returning. revalidate() must read fresh approved IG slot,
    identity/enable gate, exact current runner source, and same nominal clock.
    Never use a non-durable stub outside tests. Caller catches FB errors so the
    Instagram publication stays successful.
    """
    cfg.validate()
    if not isinstance(state,dict) or state.get("version")!=1 or not isinstance(state.get("slots"),dict):
        raise MirrorBlocked("Unknown Facebook mirror state.")
    key=state_key(cfg,proof)
    if key in state["slots"]:
        raise MirrorBlocked("Facebook slot occupied; no retry.")
    if any(item.get("status") in ("publishing","published_unverified","reserved")
           and str(item.get("page_id"))==cfg.page_id for item in state["slots"].values()):
        raise MirrorBlocked("Prior Facebook uncertainty; reconcile before any new writes.")
    validate_prepared(proof,media)
    if revalidate()!=proof:
        raise MirrorBlocked("Instagram publication authorization changed.")
    validate_page_identity(cfg,adapter.me(),adapter.page(cfg.page_id))
    feed=adapter.recent(cfg.page_id,"carousel",proof.nominal)
    reels=adapter.recent(cfg.page_id,"reel",proof.nominal)
    check_recent_content(proof,feed,reels)
    if proof.kind=="reel":
        count=reels.get("count_24h")
        if type(count) is not int or count<0 or count>=30:
            raise MirrorBlocked("Facebook 24h Reel quota cannot be proven.")
    entry={"status":"reserved","page_id":cfg.page_id,"slot":proof.slot,"kind":proof.kind,
           "ig_media_id":proof.media_id,"ig_permalink":proof.permalink,
           "caption_sha256":sha256(proof.caption.encode()).hexdigest(),
           "ig_assets":dict(proof.hashes),"fb_assets":dict(media.output_hashes)}
    state["slots"][key]=entry
    save(state)  # durable BEFORE any Facebook write
    intent=False
    try:
        photo_ids=[]
        if proof.kind=="carousel":
            for path in media.paths:
                pid=adapter.upload_photo_unpublished(cfg.page_id,path)
                if not NUM.fullmatch(str(pid)) or str(pid) in photo_ids:
                    raise MirrorBlocked("Invalid or repeated unpublished photo ID.")
                photo_ids.append(str(pid))
                entry["photo_ids"]=list(photo_ids);save(state)
        else:
            session=adapter.create_reel_session(cfg.page_id)
            vid=str(session.get("video_id",""));up=session.get("upload_url","")
            url=urlsplit(up)
            if (not NUM.fullmatch(vid) or url.scheme!="https" or url.netloc!="rupload.facebook.com"
                    or not re.fullmatch(r"/video-upload/(?:v[0-9]+\.[0-9]+/)?"+vid,url.path)
                    or url.query or url.fragment):
                raise MirrorBlocked("Untrusted Reel upload URL.")
            entry["video_id"]=vid;save(state)
            adapter.upload_reel_bytes(vid,up,media.paths[0])
            adapter.wait_reel_ready(vid)
        if revalidate()!=proof:
            raise MirrorBlocked("Instagram slot or authorization changed before Facebook intent.")
        validate_page_identity(cfg,adapter.me(),adapter.page(cfg.page_id))
        # Recheck external native/manual copies immediately before irreversible write.
        check_recent_content(proof,adapter.recent(cfg.page_id,"carousel",proof.nominal),
                             adapter.recent(cfg.page_id,"reel",proof.nominal))
        entry["status"]="publishing";intent=True;save(state)
        # Exactly ONE public publish call, never retry even if response lost.
        if proof.kind=="carousel":
            mid=str(adapter.publish_photo_post(cfg.page_id,tuple(photo_ids),proof.caption))
            if not re.fullmatch(re.escape(cfg.page_id)+r"_[1-9][0-9]{0,30}",mid):
                raise MirrorBlocked("Facebook Page post ID not proven.")
        else:
            adapter.publish_reel_once(cfg.page_id,entry["video_id"],proof.caption)
            mid=entry["video_id"]
        entry.update(status="published_unverified",object_id=mid);save(state)
        info=adapter.verify_publication(cfg.page_id,proof.kind,mid,tuple(photo_ids))
        link=verify_fb_publication(cfg,proof.kind,mid,info,photo_ids)
        entry.update(status="published",permalink=link,permalink_verified=True);save(state)
        return link
    except Exception:
        if not intent:
            entry.update(status="failed_before_publish")
            save(state)  # known no final publish intent; occupied remains non-retryable
        raise

"""Offline verified-media preparation; no Meta API access."""
import json
import subprocess
from fractions import Fraction
from pathlib import Path
from PIL import Image

def _probe(path):
    return json.loads(subprocess.run(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(path)],
        check=True,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,timeout=30).stdout)

def _video_hash(path):
    # Hash copied encoded video packets, not container metadata/audio.
    out=subprocess.run(["ffmpeg","-nostdin","-v","error","-i",str(path),"-map","0:v:0","-c:v","copy",
        "-f","hash","-hash","sha256","-"],check=True,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,timeout=60).stdout.strip()
    if not re.fullmatch(r"SHA256=[a-f0-9]{64}",out):
        raise MirrorBlocked("Could not verify exact video stream.")
    return out

def verify_video(path,seconds,stereo):
    try:
        p=_probe(path);streams=p["streams"]
        v=[x for x in streams if x["codec_type"]=="video"];a=[x for x in streams if x["codec_type"]=="audio"]
        if (len(streams)!=2 or len(v)!=1 or len(a)!=1 or not seconds-.1<=float(p["format"]["duration"])<=seconds+.2
                or v[0]["codec_name"]!="h264" or v[0]["width"]!=1080 or v[0]["height"]!=1920
                or v[0]["pix_fmt"]!="yuv420p" or v[0].get("field_order")!="progressive"
                or Fraction(v[0]["avg_frame_rate"])!=30 or int(v[0]["nb_frames"])!=seconds*30
                or a[0]["codec_name"]!="aac" or int(a[0]["sample_rate"])!=48000
                or a[0].get("profile")!="LC"):
            raise ValueError("Unexpected asset format")
        if stereo and (a[0]["channels"]!=2 or int(a[0]["bit_rate"])<128000):
            raise ValueError("Facebook stereo AAC bitrate or channels not compliant")
    except (KeyError,TypeError,ValueError,ZeroDivisionError,subprocess.SubprocessError):
        raise MirrorBlocked("Verified video format failed Facebook preparation.") from None

def prepare_media(proof,outbox,private_output):
    paths=private_media_paths(proof,outbox)
    if proof.kind=="carousel":
        for p in paths:
            if not 0<p.stat().st_size<=10_000_000:
                raise MirrorBlocked("Facebook photo exceeds size limit.")
            with Image.open(p) as im:
                if im.format!="JPEG" or im.mode!="RGB" or im.size!=(1080,1350):
                    raise MirrorBlocked("Unexpected verified carousel image format.")
                im.verify()
        return PreparedMedia("carousel",paths,proof.hashes,proof.hashes)
    duration=50 if proof.slot.endswith("-22") else 27
    video,cover=paths
    verify_video(video,duration,False)
    with Image.open(cover) as im:
        if im.format!="JPEG" or im.size!=(1080,1920):raise MirrorBlocked("Original cover verification failed.")
        im.verify()
    if private_output.is_symlink() or not private_output.is_dir():raise MirrorBlocked("Unsafe derived media output.")
    target=private_output/"facebook-reel.mp4"
    if target.exists() or target.is_symlink():raise MirrorBlocked("Derived media already exists.")
    # Preserve encoded video packet bytes; adapt mono source to true stereo
    # transport with dual-channel original audio, not replace or generate music.
    try:
        subprocess.run(["ffmpeg","-nostdin","-v","error","-n","-i",str(video),"-map","0:v:0","-map","0:a:0",
            "-c:v","copy","-c:a","aac","-profile:a","aac_low","-ar","48000","-ac","2","-b:a","192k",
            "-movflags","+faststart",str(target)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=120)
    except subprocess.SubprocessError:
        raise MirrorBlocked("Facebook audio adaptation failed; no publication.") from None
    verify_video(target,duration,True)
    if _video_hash(video)!=_video_hash(target):
        raise MirrorBlocked("Reel picture stream changed unexpectedly.")
    return PreparedMedia("reel",(target,),proof.hashes,{target.name:digest(target)},duration)
