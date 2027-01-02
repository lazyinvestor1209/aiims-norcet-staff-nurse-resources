"""Held local durable stage-machine reference implementation.

SQLite CAS is an actual local reliability test; not live infrastructure and
not a production lease. No provider, GitHub, Cloudflare or Meta network call.
"""
from dataclasses import dataclass
import datetime as dt
import hashlib,json,math,re,sqlite3
from urllib.parse import urlparse
from zoneinfo import ZoneInfo

UTC=dt.timezone.utc
IST=ZoneInfo("Asia/Kolkata")
PACIFIC=ZoneInfo("America/Los_Angeles")
STAGES=("research","source_review","script_reserve","script","scene_plan","visual_preflight","voice_reserve","voice_generate",
        "actual_asr","render_final","sound_mix","actual_media_qa","publish_reserve","publish_send","verify_permalink")
SIDE_EFFECTS={"script","voice_generate","publish_send"}
# A text model request can also be chargeable/ambiguous. Until a real provider
# idempotency contract exists, script generation is never auto-retried.
NO_REPLAY={"script_reserve","script","voice_reserve","voice_generate","publish_reserve","publish_send"}
MAX_ATTEMPTS=3
ACCOUNTS=("nursing","exams")
CATEGORIES={"nursing":("norcet","nursing_recruitment","nursing_result","nursing_concept"),
            "exams":("ssc","railway","banking","police","upsc","exam_concept")}
DOMAINS={"nursing":("aiimsexams.ac.in","dsssb.delhi.gov.in","crpf.gov.in","recruitment.crpf.gov.in","hprca.hp.gov.in",
                   "nhm.gov.in","who.int","cdc.gov","fda.gov","nih.gov","ncert.nic.in"),
         "exams":("ssc.gov.in","rrbcdg.gov.in","indianrailways.gov.in","ibps.in","ibpsreg.ibps.in","upsc.gov.in",
                  "ncert.nic.in","imd.gov.in","mausamjournal.imd.gov.in","maharashtrasadan.maharashtra.gov.in")}
class Held(RuntimeError):pass

def req(ok,reason):
    if not ok:raise Held(reason)
def sha(v):
    return isinstance(v,str) and re.fullmatch("[0-9a-f]{64}",v) is not None
def digest(v):
    return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
def aware(x):
    return isinstance(x,dt.datetime) and x.tzinfo is not None and x.utcoffset()==dt.timedelta(0)
def stamp(x):
    req(aware(x),"CLOCK_REQUIRED");return x.timestamp()
def slot(account,day,hour,minute=0,*,test=False):
    req(account in ACCOUNTS and type(day) is dt.date and type(hour) is int and type(minute) is int and type(test) is bool,"SLOT_INVALID")
    # Preserve nominal identity. Test scope explicit, never aliases a live slot.
    req((test and (hour,minute)==(9,20)) or (not test and minute==0 and hour in (6,16,19)),"SLOT_INVALID")
    return f"{account}:{day.isoformat()}:{hour:02d}{minute:02d}:"+("test" if test else "nominal")

@dataclass(frozen=True)
class Source:
    account:str
    category:str
    identity:str
    official_url:str
    observed_at:dt.datetime
    published_at:dt.datetime|None
    facts:tuple
    normalized_content_sha256:str
    source_reviewed:bool
    # Demand evidence is separate from authority (no fabricated browse result).
    demand_observed:bool=False
    priority:int=0
    published_date_ist:dt.date|None=None
    verified_event_at:dt.datetime|None=None

def check_source(s,account,now):
    req(type(s) is Source and s.account==account and s.category in CATEGORIES[account] and s.source_reviewed is True
        and isinstance(s.identity,str) and 1<=len(s.identity)<=180 and type(s.facts) is tuple and s.facts
        and all(isinstance(x,str) and x.strip() for x in s.facts) and sha(s.normalized_content_sha256)
        and s.normalized_content_sha256==digest(list(s.facts)) and aware(s.observed_at)
        and 0<=stamp(now)-stamp(s.observed_at)<=6*3600 and type(s.priority) is int and 0<=s.priority<=100,"SOURCE_REVIEW_REQUIRED")
    u=urlparse(s.official_url)
    host=u.hostname or ""
    req(u.scheme=="https" and not u.username and not u.password and
        any(host==x or host=="www."+x or host.endswith("."+x) for x in DOMAINS[account]),"PRIMARY_SOURCE_REQUIRED")
    # Date-only notice is not an invented timestamp. At most 2 IST calendar
    # days old; the precise 48-hour claim is only for a verified exact clock.
    if s.published_date_ist is not None:
        req(type(s.published_date_ist) is dt.date and 0<=(now.astimezone(IST).date()-s.published_date_ist).days<=2
            and s.published_date_ist<=s.observed_at.astimezone(IST).date(),"FRESH_NEWS_DATE_REQUIRED")
    if s.published_at is not None:
        req(aware(s.published_at) and stamp(s.published_at)<=stamp(s.observed_at)
            and 0<=stamp(now)-stamp(s.published_at)<=48*3600,"FRESH_NEWS_REQUIRED")
        if s.published_date_ist is not None:
            req(s.published_at.astimezone(IST).date()==s.published_date_ist,"SOURCE_DATE_MISMATCH")
    if s.verified_event_at is not None:
        req(aware(s.verified_event_at) and stamp(s.verified_event_at)<=stamp(s.observed_at)
            and 0<=stamp(now)-stamp(s.verified_event_at)<=48*3600,"FRESH_EVENT_REQUIRED")
    if s.published_at is None and s.published_date_ist is None and s.verified_event_at is None:
        req(s.category.endswith("_concept"),"NEWS_DATE_REQUIRED")
    return s

def choose_source(account,now,candidates,*,used_ids=(),used_content=()):
    req(account in ACCOUNTS and aware(now),"SOURCE_SCOPE")
    eligible=[]
    for c in candidates:
        try: check_source(c,account,now)
        except Held:continue
        if c.identity not in used_ids and c.normalized_content_sha256 not in used_content:eligible.append(c)
    req(bool(eligible),"NO_VERIFIED_NEW_TOPIC")
    # Fresh official news first, then observed demand and reviewed priority.
    return max(eligible,key=lambda c:((c.published_at is not None or c.published_date_ist is not None or c.verified_event_at is not None),c.demand_observed is True,c.priority,c.observed_at,c.identity))

@dataclass(frozen=True)
class Claim:
    key:str
    contract_sha256:str
    stage:str
    revision:int
    attempt:int
    owner:str
    inputs_sha256:str
    content_id:str|None

@dataclass(frozen=True)
class ScriptAdmission:
    key:str
    contract_sha256:str
    source_id:str
    facts_sha256:str
    source_review_sha256:str
    mode:str # local_template or provider
    template_sha256:str|None
    transcript_sha256:str|None
    provider_project_sha256:str|None
    provider_free_proof_sha256:str|None
    provider_reservation_sha256:str|None

@dataclass(frozen=True)
class TestPublishAdmission:
    key:str
    contract_sha256:str
    quality_receipt_sha256:str
    owner_approval_sha256:str
    approved_at:dt.datetime
    expires_at:dt.datetime

@dataclass(frozen=True)
class EffectReconciliation:
    key:str
    contract_sha256:str
    stage:str
    expected_revision:int
    expected_input_sha256:str
    artifact_sha256:str
    effect_receipt_sha256:str
    read_only_confirmed:bool
    outcome:str

class Store:
    def __init__(self,path):
        self.db=sqlite3.connect(path,isolation_level=None,timeout=3)
        self.db.row_factory=sqlite3.Row
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.execute("CREATE TABLE IF NOT EXISTS stages (key TEXT PRIMARY KEY,stage INTEGER,rev INTEGER,status TEXT,"
                        "owner TEXT,lease REAL,attempt INTEGER,next_at REAL,outputs TEXT,content_id TEXT,reason TEXT,created REAL,contract TEXT,test_admission TEXT,script_admission TEXT,script_mode TEXT,script_transcript TEXT,script_reservation TEXT)")
        self.db.execute("CREATE TABLE IF NOT EXISTS source_claims (account TEXT,identity TEXT,content_hash TEXT,key TEXT UNIQUE,"
                        "PRIMARY KEY(account,identity),UNIQUE(account,content_hash))")
    def close(self):self.db.close()
    def _row(self,key):
        r=self.db.execute("SELECT * FROM stages WHERE key=?",(key,)).fetchone();req(r is not None,"SLOT_UNKNOWN");return r
    def start(self,key,now,*,contract_sha256,owner_authorized_test=False):
        m=re.fullmatch(r"(nursing|exams):(\d{4}-\d{2}-\d{2}):(0600|1600|1900|0920):(nominal|test)",key)
        req(m is not None,"SLOT_INVALID")
        day=dt.date.fromisoformat(m[2]);h=int(m[3][:2]);mi=int(m[3][2:])
        req(key==slot(m[1],day,h,mi,test=m[4]=="test"),"SLOT_INVALID")
        req(m[4]!="test" or owner_authorized_test is True,"TEST_AUTHORIZATION_REQUIRED")
        due=dt.datetime.combine(day,dt.time(h,mi),IST).astimezone(UTC)
        req(stamp(now)>=stamp(due),"SLOT_NOT_DUE")
        req(sha(contract_sha256),"CONTRACT_SHA_REQUIRED")
        self.db.execute("INSERT OR IGNORE INTO stages VALUES (?,0,0,'pending',NULL,NULL,0,0,'{}',NULL,NULL,?,?,NULL,NULL,NULL,NULL,NULL)",(key,stamp(now),contract_sha256))
        req(self._row(key)["contract"]==contract_sha256,"CONTRACT_DRIFT")
        return self.summary(key)
    def _inputs(self,row):
        return digest({"key":row["key"],"stage":STAGES[row["stage"]],"outputs":json.loads(row["outputs"]),"content_id":row["content_id"],"contract":row["contract"],"test_admission":row["test_admission"],"script_admission":row["script_admission"],"script_mode":row["script_mode"]})
    def _txn(self): self.db.execute("BEGIN IMMEDIATE")
    def _commit(self):self.db.execute("COMMIT")
    def _rollback(self):self.db.execute("ROLLBACK")
    def claim(self,key,owner,now,*,expected_contract_sha256,lease_seconds=120,side_effect_authorized=False,test_publish_admission=None,script_admission=None):
        req(sha(expected_contract_sha256),"CONTRACT_SHA_REQUIRED")
        req(isinstance(owner,str) and 1<=len(owner)<=100 and type(lease_seconds) is int and 1<=lease_seconds<=1800,"LEASE_INVALID")
        t=stamp(now);self._txn()
        try:
            r=self._row(key);req(r["contract"]==expected_contract_sha256,"CONTRACT_DRIFT");idx=r["stage"]
            req(idx<len(STAGES) and r["status"] not in ("held","complete"),"SLOT_HELD_OR_COMPLETE")
            stage=STAGES[idx]
            if r["status"]=="running":
                req(r["lease"]<=t,"LEASE_BUSY")
                if stage in NO_REPLAY and not (stage in ("script_reserve","script") and r["script_mode"]=="local_template"):
                    self.db.execute("UPDATE stages SET status='held',reason='UNKNOWN_PREVIOUS_EFFECT',owner=NULL,lease=NULL,rev=rev+1 WHERE key=? AND rev=?",(key,r["rev"]))
                    self._commit();return None
            req(t>=r["next_at"],"RETRY_NOT_DUE")
            if r["attempt"]>=MAX_ATTEMPTS:
                self.db.execute("UPDATE stages SET status='held',reason='RETRY_EXHAUSTED',owner=NULL,lease=NULL,rev=rev+1 WHERE key=? AND rev=?",(key,r["rev"]))
                self._commit();return None
            # Reference local state never actually integrates external effects.
            # A future adapter must verify project/queue/ledger and owner gates
            # before passing true; stage reservation alone is not authority.
            if stage in ("script_reserve","script"):
                a=script_admission
                row=self.db.execute("SELECT identity,content_hash FROM source_claims WHERE key=?",(key,)).fetchone()
                qa=json.loads(r["outputs"]).get("source_review",{}).get("artifact_sha256")
                req(type(a) is ScriptAdmission and a.key==key and a.contract_sha256==r["contract"] and row is not None
                    and a.source_id==r["content_id"]==row["identity"] and a.facts_sha256==row["content_hash"]
                    and a.source_review_sha256==qa and sha(qa) and a.mode in ("local_template","provider"),
                    "EXACT_SCRIPT_ROUTE_ADMISSION_REQUIRED")
                if a.mode=="local_template":
                    req(sha(a.template_sha256) and sha(a.transcript_sha256) and all(x is None for x in
                        (a.provider_project_sha256,a.provider_free_proof_sha256,a.provider_reservation_sha256)),
                        "LOCAL_SCRIPT_ROUTE_INVALID")
                else:
                    req(a.template_sha256 is None and a.transcript_sha256 is None and all(sha(x) for x in
                        (a.provider_project_sha256,a.provider_free_proof_sha256,a.provider_reservation_sha256))
                        and side_effect_authorized is True,"PROVIDER_SCRIPT_ROUTE_UNVERIFIED")
                ad=digest([a.key,a.contract_sha256,a.source_id,a.facts_sha256,a.source_review_sha256,a.mode,
                    a.template_sha256,a.transcript_sha256,a.provider_project_sha256,a.provider_free_proof_sha256,a.provider_reservation_sha256])
                req(r["script_admission"] in (None,ad),"SCRIPT_ROUTE_DRIFT")
                if r["script_admission"] is None:
                    req(stage=="script_reserve","SCRIPT_RESERVATION_REQUIRED")
                    self.db.execute("UPDATE stages SET script_admission=?,script_mode=?,script_transcript=?,script_reservation=? WHERE key=? AND rev=?",
                        (ad,a.mode,a.transcript_sha256,a.provider_reservation_sha256,key,r["rev"]))
                    r=self._row(key)
            elif stage in SIDE_EFFECTS or stage in ("voice_reserve","publish_reserve"):
                req(side_effect_authorized is True,"EXTERNAL_EFFECT_ADAPTER_NOT_ADMITTED")
            if key.endswith(":test") and stage in ("publish_reserve","publish_send"):
                a=test_publish_admission
                quality=json.loads(r["outputs"]).get("actual_media_qa",{}).get("artifact_sha256")
                req(type(a) is TestPublishAdmission and a.key==key and a.contract_sha256==r["contract"]
                    and sha(a.quality_receipt_sha256) and a.quality_receipt_sha256==quality and sha(a.owner_approval_sha256)
                    and aware(a.approved_at) and aware(a.expires_at) and stamp(a.approved_at)<=t<stamp(a.expires_at)
                    and 0<stamp(a.expires_at)-stamp(a.approved_at)<=3600,"EXACT_TEST_PUBLISH_ADMISSION_REQUIRED")
                ad=digest([a.key,a.contract_sha256,a.quality_receipt_sha256,a.owner_approval_sha256,
                           a.approved_at.isoformat(),a.expires_at.isoformat()])
                req(r["test_admission"] in (None,ad),"TEST_PUBLISH_ADMISSION_DRIFT")
                if r["test_admission"] is None:
                    req(stage=="publish_reserve","TEST_PUBLISH_RESERVATION_REQUIRED")
                    self.db.execute("UPDATE stages SET test_admission=? WHERE key=? AND rev=?",(ad,key,r["rev"]))
                    r=self._row(key)
            rev=r["rev"]+1;attempt=r["attempt"]+1
            result=self.db.execute("UPDATE stages SET rev=?,status='running',owner=?,lease=?,attempt=? WHERE key=? AND rev=?",
                                  (rev,owner,t+lease_seconds,attempt,key,r["rev"]))
            req(result.rowcount==1,"CAS_CONFLICT");inp=self._inputs(r)
            self._commit();return Claim(key,r["contract"],stage,rev,attempt,owner,inp,r["content_id"])
        except BaseException:
            if self.db.in_transaction:self._rollback()
            raise
    def _exact(self,c,now):
        req(type(c) is Claim and aware(now),"CLAIM_INVALID")
        r=self._row(c.key)
        req(r["status"]=="running" and r["rev"]==c.revision and r["owner"]==c.owner and r["lease"]>=stamp(now)
            and STAGES[r["stage"]]==c.stage and c.contract_sha256==r["contract"]
            and c.attempt==r["attempt"] and c.content_id==r["content_id"] and c.inputs_sha256==self._inputs(r),"STALE_OR_TAMPERED_CLAIM")
        return r
    def complete(self,c,now,artifact_sha256,*,source=None,actual_review=False,effect_receipt=None):
        req(sha(artifact_sha256),"EXACT_ARTIFACT_SHA_REQUIRED");self._txn()
        try:
            r=self._exact(c,now);outputs=json.loads(r["outputs"]);identity=r["content_id"]
            if c.stage=="source_review":
                account=c.key.split(":")[0];source=check_source(source,account,now);identity=source.identity
                try:self.db.execute("INSERT INTO source_claims VALUES (?,?,?,?)",(account,identity,source.normalized_content_sha256,c.key))
                except sqlite3.IntegrityError:
                    self.db.execute("UPDATE stages SET status='held',reason='SOURCE_DUPLICATE',owner=NULL,lease=NULL,rev=rev+1 WHERE key=? AND rev=?",(c.key,r["rev"]))
                    self._commit();return None
            if c.stage in ("actual_asr","render_final","actual_media_qa","verify_permalink"):req(actual_review is True,"ACTUAL_REVIEW_REQUIRED")
            if c.stage=="script_reserve":
                expected=r["script_admission"] if r["script_mode"]=="local_template" else r["script_reservation"]
                req(artifact_sha256==expected and effect_receipt is None,"EXACT_SCRIPT_RESERVATION_REQUIRED")
            if c.stage=="script" and r["script_mode"]=="local_template":
                req(artifact_sha256==r["script_transcript"] and effect_receipt is None,"EXACT_LOCAL_SCRIPT_REQUIRED")
            elif c.stage in SIDE_EFFECTS:
                req(isinstance(effect_receipt,str) and sha(effect_receipt),"EXACT_EFFECT_RECEIPT_REQUIRED")
            outputs[c.stage]={"artifact_sha256":artifact_sha256,"input_sha256":c.inputs_sha256,
                              "attempt":c.attempt,"effect_receipt_sha256":effect_receipt}
            idx=r["stage"]+1;status="complete" if idx==len(STAGES) else "review_ready" if c.key.endswith(":test") and c.stage=="actual_media_qa" else "pending"
            result=self.db.execute("UPDATE stages SET stage=?,rev=rev+1,status=?,owner=NULL,lease=NULL,attempt=0,next_at=0,"
                "outputs=?,content_id=?,reason=NULL WHERE key=? AND rev=?",(idx,status,json.dumps(outputs,sort_keys=True),identity,c.key,r["rev"]))
            req(result.rowcount==1,"CAS_CONFLICT");self._commit();return self.summary(c.key)
        except BaseException:
            if self.db.in_transaction:self._rollback()
            raise
    def fail(self,c,now,reason,*,transient=False,retry_after=None,quota_available=False):
        req(isinstance(reason,str) and re.fullmatch("[A-Z0-9_]{1,80}",reason) is not None,"SANITIZED_REASON_REQUIRED")
        req(type(transient) is bool and type(quota_available) is bool,"FAILURE_INVALID")
        self._txn()
        try:
            r=self._exact(c,now);retry=(transient and (c.stage not in NO_REPLAY or (c.stage in ("script_reserve","script") and r["script_mode"]=="local_template")) and c.attempt<MAX_ATTEMPTS and quota_available)
            delay=0
            if retry:
                # Stable deterministic jitter seeded by nominal/stage/attempt.
                seed=int(digest([c.key,c.stage,c.attempt])[:8],16)
                delay=min(120,2**c.attempt*5+seed%5)
                if retry_after is not None:
                    req(type(retry_after) in (int,float) and math.isfinite(retry_after) and 0<=retry_after<=900,"RETRY_AFTER_INVALID")
                    delay=max(delay,retry_after)
            status="retry" if retry else "held"
            result=self.db.execute("UPDATE stages SET rev=rev+1,status=?,owner=NULL,lease=NULL,reason=?,next_at=? WHERE key=? AND rev=?",
                (status,reason,stamp(now)+delay,c.key,r["rev"]))
            req(result.rowcount==1,"CAS_CONFLICT");self._commit();return self.summary(c.key)
        except BaseException:
            if self.db.in_transaction:self._rollback()
            raise
    def reconcile_effect(self,e,now):
        """Adopt verified success using typed read-only exact evidence; no resend."""
        req(type(e) is EffectReconciliation and aware(now) and type(e.expected_revision) is int and all(sha(x) for x in
            (e.contract_sha256,e.expected_input_sha256,e.artifact_sha256,e.effect_receipt_sha256)) and
            e.read_only_confirmed is True and e.outcome=="confirmed_success","RECONCILIATION_PROOF_REQUIRED")
        self._txn()
        try:
            r=self._row(e.key);stage=STAGES[r["stage"]] if r["stage"]<len(STAGES) else None
            uncertain=r["reason"]=="UNKNOWN_PREVIOUS_EFFECT" or (
                r["reason"]=="UNKNOWN_PROVIDER_OUTCOME" and stage in ("script","voice_generate")) or (
                r["reason"]=="UNKNOWN_META_POST" and stage=="publish_send")
            req(r["status"]=="held" and uncertain and r["rev"]==e.expected_revision and r["contract"]==e.contract_sha256
                and stage==e.stage and stage in SIDE_EFFECTS and (stage!="script" or r["script_mode"]=="provider") and self._inputs(r)==e.expected_input_sha256,
                "RECONCILIATION_STATE_MISMATCH")
            outputs=json.loads(r["outputs"])
            outputs[stage]={"artifact_sha256":e.artifact_sha256,"input_sha256":e.expected_input_sha256,
                            "attempt":r["attempt"],"effect_receipt_sha256":e.effect_receipt_sha256,"reconciled_read_only":True}
            result=self.db.execute("UPDATE stages SET stage=stage+1,rev=rev+1,status='pending',owner=NULL,lease=NULL,attempt=0,next_at=0,"
                "outputs=?,reason=NULL WHERE key=? AND rev=?",(json.dumps(outputs,sort_keys=True),e.key,e.expected_revision))
            req(result.rowcount==1,"CAS_CONFLICT");self._commit();return self.summary(e.key)
        except BaseException:
            if self.db.in_transaction:self._rollback()
            raise
    def summary(self,key):
        r=self._row(key);return {"key":key,"stage":STAGES[r["stage"]] if r["stage"]<len(STAGES) else None,
            "status":r["status"],"attempt":r["attempt"],"reason":r["reason"],"content_id":r["content_id"],
            "revision":r["rev"],"contract_sha256":r["contract"],"test_admission_sha256":r["test_admission"],"script_admission_sha256":r["script_admission"],"script_mode":r["script_mode"],"next_at":r["next_at"],"outputs":json.loads(r["outputs"]),
            "publish_authorized":False,"notify":r["status"]=="held"}
