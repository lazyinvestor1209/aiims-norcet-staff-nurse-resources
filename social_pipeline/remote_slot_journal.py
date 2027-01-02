"""Held Git-ref journal, transport injected. No credentials/network by default."""
from dataclasses import dataclass
import hashlib,json,re,secrets
from datetime import date
LIVE_REMOTE=False
STAGES=("research","source_review","script_reserve","script","scene_plan","visual_preflight","voice_reserve","voice_generate","actual_asr","render_final","sound_mix","actual_media_qa","publish_reserve","publish_send","verify_permalink")
EFFECTS={"voice_reserve","voice_generate","publish_reserve","publish_send"}
class Held(RuntimeError):pass
def need(ok,reason):
    if not ok:raise Held(reason)
def sha(v,n=64):return isinstance(v,str) and re.fullmatch("[a-f0-9]{%d}"%n,v) is not None
def encode(v):return json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode()
def digest(v):return hashlib.sha256(encode(v)).hexdigest()
@dataclass(frozen=True)
class Slot:
    account:str
    day:str
    hour:int
    contract:str
    route_map:str
    schedule:str
    head:str
    def validate(self):
        need(self.account in ("nursing","exams") and type(self.hour) is int and self.hour in (6,16,19),"SLOT_SCOPE")
        need(date.fromisoformat(self.day).isoformat()==self.day and all(sha(x) for x in (self.contract,self.route_map,self.schedule)) and sha(self.head,40),"SLOT_CONTRACT")
        return self
    @property
    def ref(self):
        # Contract omitted from ref: upgrading an executable cannot create a
        # second nominal slot. Contract remains pinned inside journal.
        self.validate();return f"heads/social-slots-v1/{self.account}/{self.day}/{self.hour:02d}00"
    @property
    def value(self):
        self.validate();return dict(vars(self))
def artifact(v):
    need(type(v) is dict and set(v)=={"sha256","size","uri"} and sha(v["sha256"]) and type(v["size"]) is int and v["size"]>0 and isinstance(v["uri"],str)
         and re.fullmatch(r"artifact:[0-9]+:[0-9]+:[a-zA-Z0-9_.-]{1,100}",v["uri"]) is not None,"ARTIFACT_DESCRIPTOR")
    return v
class Journal:
    """Git transport must implement read(ref)->(tip,document) or None,
    create(ref,document)->tip, append(ref,parent,document)->tip.
    append creates a commit with *only* parent and uses nonforce update.
    On uncertain mutation, raise; never grant an external effect permit.
    """
    def __init__(self,git):self.git=git
    def load(self,s):
        x=self.git.read(s.ref)
        if x is None:return None
        tip,row=x
        need(sha(tip,40) and type(row) is dict and row.get("slot")==s.value,"JOURNAL_CONTRACT_DRIFT")
        need(type(row.get("next")) is int and 0<=row["next"]<=len(STAGES) and type(row.get("history")) is list and len(row["history"])==row["next"] and row.get("status") in ("ready","working","effect_reserved","complete"),"JOURNAL_RECORD_INVALID")
        for i,entry in enumerate(row["history"]):
            need(entry["claim"]["stage"]==STAGES[i] and entry["claim"]["input_sha256"]==digest(row["history"][:i]),"JOURNAL_CHAIN_DRIFT");artifact(entry["result"])
        return tip,row
    def start(self,s):
        if self.load(s) is not None:return self.load(s)
        row={"slot":s.value,"next":0,"status":"ready","claim":None,"history":[]}
        try:self.git.create(s.ref,row)
        except Exception:pass
        got=self.load(s);need(got is not None,"JOURNAL_CREATE_UNCONFIRMED")
        return got
    def write(self,s,tip,row):
        try:new=self.git.append(s.ref,tip,row)
        except Exception as e:raise Held("JOURNAL_MUTATION_UNCONFIRMED") from e
        got=self.load(s)
        need(got is not None and got==(new,row),"JOURNAL_CAS_READBACK")
        return got
    def claim(self,s,run,stage,expected_tip,attempt=1,script_admission=None):
        need(sha(run,32) and type(attempt) is int and 1<=attempt<=3,"CLAIM_ID")
        tip,row=self.load(s);need(tip==expected_tip and row["status"]=="ready" and row["next"]<len(STAGES) and STAGES[row["next"]]==stage,"STAGE_NOT_READY")
        # No retry after effect reservation, even if no outcome has arrived.
        need(attempt==row.get("retry_attempt",1) and (stage not in EFFECTS or attempt==1),"EFFECT_NO_REPLAY")
        if stage in ("script_reserve","script"):
            a=script_admission
            need(type(a) is dict and set(a)=={"mode","source_review_sha256","template_sha256","transcript_sha256"} and a["mode"]=="local_template" and all(sha(a[k]) for k in ("source_review_sha256","template_sha256","transcript_sha256")) and a["source_review_sha256"]==row["history"][1]["result"]["sha256"],"LOCAL_SCRIPT_ADMISSION_REQUIRED")
            need(row.get("script_admission") in (None,a) and (stage=="script_reserve" or row.get("script_admission")==a),"LOCAL_SCRIPT_ADMISSION_DRIFT")
            row={**row,"script_admission":a}
        else:need(script_admission is None,"UNEXPECTED_SCRIPT_ADMISSION")
        # Git non-force accepts update to the same existing commit. A unique
        # claim per invocation prevents identical bytes/commit IDs in a race.
        claim={"run":run,"stage":stage,"attempt":attempt,"nonce":secrets.token_hex(16),"input_sha256":digest(row["history"])}
        row={**{k:v for k,v in row.items() if k!="retry_attempt"},"status":"effect_reserved" if stage in EFFECTS else "working","claim":claim}
        new,_=self.write(s,tip,row)
        return new,claim
    def finish(self,s,tip,claim,result):
        old,row=self.load(s);need(old==tip and row["claim"]==claim and row["status"] in ("working","effect_reserved"),"CLAIM_MISMATCH")
        artifact(result)
        nxt=row["next"]+1
        row={**row,"next":nxt,"status":"complete" if nxt==len(STAGES) else "ready","claim":None,
             "history":row["history"]+[{"claim":claim,"result":result}]}
        return self.write(s,old,row)
    def resume_read(self,s,tip,claim,proof):
        # Only abandoned pure CPU/read stage may be reclaimed, after verified
        # finished runner evidence; production caller must obtain auth proof.
        old,row=self.load(s)
        need(old==tip and row["claim"]==claim and row["status"]=="working" and claim["stage"] not in EFFECTS
             and type(proof) is dict and proof=={"run":claim["run"],"terminal":True,"effect":"none"},"NO_SAFE_RESUME")
        need(claim["attempt"]<3,"RETRY_CAP")
        return self.write(s,old,{**row,"status":"ready","claim":None,"retry_attempt":claim["attempt"]+1})
    def reconcile(self,s,tip,claim,proof,result):
        old,row=self.load(s)
        need(old==tip and row["claim"]==claim and row["status"]=="effect_reserved" and claim["stage"] in EFFECTS
             and type(proof) is dict and proof=={"run":claim["run"],"stage":claim["stage"],"outcome":"confirmed_success","receipt_sha256":result.get("sha256")},"EFFECT_UNCERTAIN_HOLD")
        return self.finish(s,tip,claim,result)
