"""Offline review-only budget and slot admission planner.

Not imported by any publisher. An eligible result is NOT a reservation or
authorization to call Gemini. Live integration must authenticate account/project,
hold the same existing account queue, read immutable ledger/preview receipts,
atomically persist one attempt, re-read heads, then use the one-call client.
"""
from dataclasses import dataclass
import datetime as dt
import re
from zoneinfo import ZoneInfo
from social_voice.creator_style import script_authoring_prompt

PT=ZoneInfo("America/Los_Angeles")
IST=ZoneInfo("Asia/Kolkata")
UTC=dt.timezone.utc
MODEL="gemini-3.8-flash-lite-tts"
VOICE="Kore"
ACCOUNTS={"nursing","exams"}
REEL_HOURS={6,16,19}
CAP=3
FRESHNESS=dt.timedelta(minutes=2)
GUARD=dt.timedelta(minutes=3)
class Held(RuntimeError):pass

def _aware_utc(value):
    if not isinstance(value,dt.datetime) or value.tzinfo is None or value.utcoffset()!=dt.timedelta(0):
        raise Held("RECURRING_CLOCK_INVALID")
    return value

def provider_day(now):
    return _aware_utc(now).astimezone(PT).date()

def _sha(value):
    return isinstance(value,str) and bool(re.fullmatch(r"[0-9a-f]{64}",value))

def _commit(value):
    return isinstance(value,str) and bool(re.fullmatch(r"[0-9a-f]{40}",value))

def slot_key(value):
    if not isinstance(value,str):raise Held("RECURRING_SLOT_INVALID")
    match=re.fullmatch(r"(?:reel-)?(\d{4}-\d{2}-\d{2})-(06|16|19)(?:00|30)?",value)
    if not match:raise Held("RECURRING_SLOT_INVALID")
    try:day=dt.date.fromisoformat(match[1])
    except ValueError:raise Held("RECURRING_SLOT_INVALID") from None
    return day,int(match[2])

def canonical(slot):
    day,hour=slot_key(slot)
    return f"{day.isoformat()}-{hour:02d}"

@dataclass(frozen=True)
class ProjectEvidence:
    account:str
    project_sha256:str
    key_hint_sha256:str
    model:str
    verified_free:bool
    dedicated_tts_project:bool
    daily_limit:int
    checked_at:dt.datetime
    expires_at:dt.datetime
    owner_proof_ref:str

@dataclass(frozen=True)
class Reservation:
    # Normalized only after live exact source schema/ref/commit readback.
    account:str
    identity:str
    reserved_at:dt.datetime
    provider_day:dt.date
    model:str
    voice:str
    calls:int
    nominal:str|None
    source_id:str|None
    proof_commit:str

@dataclass(frozen=True)
class Snapshot:
    account:str
    checked_at:dt.datetime
    main_commit:str
    ledger_commit:str
    # Only true if all current ledger attempts + actual account one-off refs
    # enumerated and immutable bytes re-read under same account lock.
    complete_receipts:bool
    same_account_queue:bool
    reservations:tuple[Reservation,...]
    occupied_slots:tuple[str,...]
    used_sources:tuple[str,...]
    # A provider 429/unknown last result must hold further automatic calls
    # until that provider day is reconciled. It must not invite retries.
    unresolved_provider_days:tuple[dt.date,...]=()

@dataclass(frozen=True)
class SourceAdmission:
    account:str
    source_id:str
    transcript_sha256:str
    renderer_sha256:str
    mode:str # concept, verified_news, mcq
    source_reviewed:bool
    visuals_reviewed:bool
    # MCQ segmentation method must be independently validated before trying
    # the one-call preview. Actual rendered countdown and voice QA are separate.
    one_call_alignment_method_reviewed:bool
    meta_v27_disclosure_verified:bool

@dataclass(frozen=True)
class Decision:
    slot:str
    provider_day:dt.date
    prior_calls:int
    cap:int
    next_calls:int=1
    reservation_required:bool=True
    publish_authorized:bool=False

def _project_pair(proofs,account,now,key_hint_sha):
    if type(proofs) is not tuple or len(proofs)!=2 or any(type(p) is not ProjectEvidence for p in proofs):
        raise Held("RECURRING_DISTINCT_FREE_PROJECTS_REQUIRED")
    if {p.account for p in proofs}!=ACCOUNTS:raise Held("RECURRING_DISTINCT_FREE_PROJECTS_REQUIRED")
    for p in proofs:
        if (not _sha(p.project_sha256) or not _sha(p.key_hint_sha256) or p.model!=MODEL or p.verified_free is not True
            or p.dedicated_tts_project is not True or type(p.daily_limit) is not int or not 1<=p.daily_limit<=10
            or not isinstance(p.owner_proof_ref,str) or not p.owner_proof_ref
            or _aware_utc(p.checked_at)>now or not now<_aware_utc(p.expires_at)<=p.checked_at+dt.timedelta(days=30)):
            raise Held("RECURRING_FREE_PROJECT_PROOF_UNVERIFIED")
    if len({p.project_sha256 for p in proofs})!=2 or len({p.key_hint_sha256 for p in proofs})!=2:
        raise Held("RECURRING_DISTINCT_FREE_PROJECTS_REQUIRED")
    p=next(p for p in proofs if p.account==account)
    if key_hint_sha!=p.key_hint_sha256:raise Held("RECURRING_CURRENT_ACCOUNT_KEY_UNVERIFIED")
    return p

def _source(a,account,hour):
    if (type(a) is not SourceAdmission or a.account!=account or not isinstance(a.source_id,str) or not a.source_id
        or not _sha(a.transcript_sha256) or not _sha(a.renderer_sha256)
        or a.source_reviewed is not True or a.visuals_reviewed is not True
        or a.meta_v27_disclosure_verified is not True):
        raise Held("RECURRING_SOURCE_OR_MEDIA_REVIEW_REQUIRED")
    if a.mode not in ("concept","verified_news","mcq"):raise Held("RECURRING_SOURCE_MODE_INVALID")
    if hour==19 and a.mode not in ("mcq","verified_news"):raise Held("RECURRING_EVENING_MCQ_REQUIRED")
    if a.mode=="mcq" and a.one_call_alignment_method_reviewed is not True:
        raise Held("RECURRING_ONE_CALL_MCQ_ALIGNMENT_REQUIRED")
    return a

def prepare_script_review(*,account,mode,source_id,source_facts,english_question="",english_options=(),clinical_qualifiers=()):
    """Pre-admission authoring stage for both accounts: only a pure prompt.
    No automatic author call: existing plans use reviewed static source scripts.
    A draft requires independent source/meaning review before SourceAdmission.
    """
    return script_authoring_prompt(account=account,mode=mode,source_id=source_id,
        source_facts=source_facts,english_question=english_question,
        english_options=english_options,clinical_qualifiers=clinical_qualifiers)

def plan(*,account,slot,now,proofs,key_hint_sha,snapshot,admission):
    now=_aware_utc(now);day,hour=slot_key(slot);key=canonical(slot);pd=provider_day(now)
    if account not in ACCOUNTS or hour not in REEL_HOURS:raise Held("RECURRING_ACCOUNT_OR_SLOT_INVALID")
    due=dt.datetime.combine(day,dt.time(hour),IST).astimezone(UTC)
    if now<due:raise Held("RECURRING_SLOT_NOT_DUE")
    reset=dt.datetime.combine(pd+dt.timedelta(days=1),dt.time(),PT).astimezone(UTC)
    if reset-now<=GUARD:raise Held("RECURRING_PROVIDER_RESET_BOUNDARY")
    project=_project_pair(proofs,account,now,key_hint_sha)
    a=_source(admission,account,hour)
    if (type(snapshot) is not Snapshot or snapshot.account!=account or not _commit(snapshot.main_commit)
        or not _commit(snapshot.ledger_commit) or snapshot.complete_receipts is not True or snapshot.same_account_queue is not True
        or not dt.timedelta(0)<=now-_aware_utc(snapshot.checked_at)<=FRESHNESS):
        raise Held("RECURRING_LIVE_SNAPSHOT_REQUIRED")
    if pd in snapshot.unresolved_provider_days:raise Held("RECURRING_PROVIDER_DAY_UNRESOLVED")
    # Occupied slots include published, reserved, publishing, uncertain,
    # provider-rejected, and preview-reserved nominal identities.
    if key in {canonical(s) for s in snapshot.occupied_slots}:raise Held("RECURRING_NOMINAL_OCCUPIED")
    if a.source_id in snapshot.used_sources:raise Held("RECURRING_SOURCE_ALREADY_USED")
    identities=set();nominals=set();calls=0
    for r in snapshot.reservations:
        if (type(r) is not Reservation or r.account!=account or not _commit(r.proof_commit)
            or not isinstance(r.identity,str) or not r.identity or r.identity in identities
            or r.model!=MODEL or r.voice!=VOICE or type(r.calls) is not int or r.calls not in (1,2,3)
            or _aware_utc(r.reserved_at)>now or r.provider_day!=provider_day(r.reserved_at)):
            raise Held("RECURRING_RECEIPT_INVALID_OR_DUPLICATE")
        identities.add(r.identity)
        if r.nominal is not None:
            rk=canonical(r.nominal)
            if rk in nominals:raise Held("RECURRING_DUPLICATE_NOMINAL_RECEIPT")
            nominals.add(rk)
            if rk==key:raise Held("RECURRING_NOMINAL_ALREADY_RESERVED")
        if r.source_id==a.source_id:raise Held("RECURRING_SOURCE_ALREADY_RESERVED")
        if r.provider_day==pd:
            calls+=r.calls
            if now-r.reserved_at<GUARD:raise Held("RECURRING_REQUEST_SPACING_REQUIRED")
    cap=min(CAP,project.daily_limit)
    if calls+1>cap:raise Held("RECURRING_FREE_PROJECT_CAP")
    return Decision(key,pd,calls,cap)

@dataclass(frozen=True)
class OutputReview:
    account:str
    source_id:str
    slot:str
    transcript_sha256:str
    video_sha256:str
    audio_sha256:str
    review_receipt_sha256:str
    voice:str
    model:str
    actual_voice_listened:bool
    actual_visual_decoded:bool
    source_and_alignment_reviewed:bool
    countdown_15s_verified:bool
    disclosure_verified:bool

def require_output_review(*,decision,admission,review):
    """Validation only: even passing this does not publish or authorize API."""
    if (type(decision) is not Decision or type(admission) is not SourceAdmission or type(review) is not OutputReview
        or review.account!=admission.account or review.source_id!=admission.source_id
        or canonical(review.slot)!=decision.slot or review.transcript_sha256!=admission.transcript_sha256
        or not _sha(review.video_sha256) or not _sha(review.audio_sha256) or not _sha(review.review_receipt_sha256)
        or review.voice!=VOICE or review.model!=MODEL or review.actual_voice_listened is not True
        or review.actual_visual_decoded is not True or review.source_and_alignment_reviewed is not True
        or review.disclosure_verified is not True):
        raise Held("RECURRING_FINAL_ACTUAL_MEDIA_REVIEW_REQUIRED")
    if admission.mode=="mcq" and review.countdown_15s_verified is not True:
        raise Held("RECURRING_FINAL_COUNTDOWN_REVIEW_REQUIRED")
    return True
