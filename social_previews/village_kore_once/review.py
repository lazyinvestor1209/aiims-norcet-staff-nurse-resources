"""Held, exact-source one-time narration review. No publisher, no retries."""
from __future__ import annotations
import argparse,array,base64,datetime as dt,hashlib,io,json,math,os,re,statistics,subprocess,sys,tarfile,tempfile,urllib.error,urllib.request,wave
from pathlib import Path
from zoneinfo import ZoneInfo

REPO="lazyinvestor1209/aiims-norcet-staff-nurse-resources"
REPO_ID="1471139370"
OWNER_ID="360935507"
WORKFLOW=REPO+"/.github/workflows/village-kore-review-once.yml@refs/heads/main"
SOURCE_HEAD="16d10f2756780f332183fbaf3378d246d8a2eef5"
SOURCE_PATH="social_voice/market_research/VILLAGE_HORROR_60S_PILOT_STORYBOARD.md"
SOURCE_BLOB="48ace8bbc2bcd218e407b7a81020ad6237aa6c85"
SOURCE_ID="village-horror-ghanti-60s-v1"
MODEL="gemini-3.8-flash-lite-tts"
VOICE="Kore"
ENDPOINT="https://generativelanguage.googleapis.com/v1beta/interactions"
STYLE=("Natural Indian female storyteller, simple spoken Hindi, intriguing quiet opening, "
       "gentle suspense, controlled expressive pitch and natural pauses around sentence boundaries, "
       "clear conversational diction and a soft unresolved ending, no lecture, no music, "
       "read only the exact transcript without adding words. Aim for under 60 seconds, without rushing.")
SECTIONS=tuple(["रात का सन्नाटा था। अचानक गाँव की पुरानी घंटी बज उठी।","हरि काम से घर लौट रहा था। उसने सोचा, शायद कोई उसके आगे जा रहा है।","उसने लालटेन ऊपर की। सामने कोई नहीं था। और हवा भी बिल्कुल बंद थी।","तभी गीली मिट्टी पर किसी के पैर का निशान उभर आया। हरि ने ध्यान से देखा।","उसने एक कदम पीछे लिया। सोचा, निशान वहीं रहेगा।","घंटी फिर बजी। इस बार दूसरा निशान उसके और पास बन गया।","हरि ने मुड़कर घर की ओर कदम बढ़ाया। पर उसकी नज़र रास्ते से नहीं हटी।","एक आखिरी निशान ठीक वहाँ बना, जहाँ हरि कुछ पल पहले खड़ा था। फिर घंटी हमेशा की तरह शांत हो गई।"])
CUTS=(0,5,13,21,29,37,45,53,60)
WORD_COUNTS=(11,16,14,16,9,12,15,21)
TRANSCRIPT=" ".join(SECTIONS)
TRANSCRIPT_SHA256="0ff2157da7b4fd17d609dd1a02ab5b22b7765df73248ea1db73867eccc4bf3f0"
RESERVATION="refs/heads/preview-voice-reservations/village-horror-ghanti-60s-v1"
# Only a subsequent owner-reviewed exact-head commit may populate these proof records.
LIVE_ENABLED=True
FREE_PROOF={"project_name":"youtube 3d video token","owner_attestation":"dedicated-youtube-free-no-billing-one-call"}
VISUAL_PROOF={"source_head":"16d10f2756780f332183fbaf3378d246d8a2eef5","video_sha256":"01d1008cdd5e337527996f50f9841fa17fb2f75632ef45f2cf9a4bc573095a05","qa_receipt_sha256":"afb40cd78751084d18458b5880dcca7f99a1901d67da03b9a4b8509c7b95bea2","duration":60,"width":1280,"height":720,"fps":24,"frames":1440,"reviewed":True}
FOLEY_PLAN_SHA256="2bc1313e16b21a08443f5fb0d59e3e5e7255b6aafc7c6cb8de10d61f30ddae45"
FOLEY_WAV_SHA256="027c89879c35e17d8f701c7aba02af6f1a085797aac6c27795e3c39af0dc5712"
BELL_CUES=(1,15,24.6,39,41.25,56.1)
FOOTPRINT_CUES=(24.6,39,41.25,43,56.1)
RECIPIENT_CERT_SHA256="28ab2def7b998683d7fd5610ebd8f4b0d2078b16a8d6d4140deefa4e085d3c65"
ROOT=Path(__file__).resolve().parents[2] if "__file__" in globals() else Path.cwd()
CERT=ROOT/"social_previews/village_kore_once/recipient-cert.pem"
OUT=ROOT/"village-kore-encrypted-review"
MAX_RESPONSE=16_000_000
PACIFIC=ZoneInfo("America/Los_Angeles")
IST=ZoneInfo("Asia/Kolkata")
ISSUE_URL="https://api.github.com/repos/"+REPO+"/issues/1143"

class Held(RuntimeError): pass
def sha(data): return hashlib.sha256(data).hexdigest()
def digest(v):return isinstance(v,str) and re.fullmatch(r"[0-9a-f]{64}",v) is not None
def run(args,*,stdin=None,timeout=45):
    try:return subprocess.run(args,cwd=ROOT,input=stdin,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,check=True,timeout=timeout).stdout
    except (OSError,subprocess.SubprocessError):raise Held("VILLAGE_LOCAL_COMMAND_HELD") from None
def git(*args,stdin=None):return run(["git",*args],stdin=stdin).decode().strip()

def exact_script():
    assert len(SECTIONS)==8 and tuple(len(s.split()) for s in SECTIONS)==WORD_COUNTS
    if sha(TRANSCRIPT.encode())!=TRANSCRIPT_SHA256:raise Held("VILLAGE_TRANSCRIPT_CHANGED")
    return TRANSCRIPT
def verify_storyboard_text(text):
    rows=tuple(l.split("|")[3].strip() for l in text.splitlines() if re.match(r"^\| 0[1-8] /",l))
    if rows!=SECTIONS:raise Held("VILLAGE_SOURCE_SECTIONS_CHANGED")
def verify_storyboard():
    git("fetch","--no-tags","origin",SOURCE_HEAD)
    if git("rev-parse",f"{SOURCE_HEAD}:{SOURCE_PATH}")!=SOURCE_BLOB:
        raise Held("VILLAGE_SOURCE_BLOB_CHANGED")
    verify_storyboard_text(run(["git","show",f"{SOURCE_HEAD}:{SOURCE_PATH}"]).decode("utf-8"))
    exact_script()
def auth(now,env,payload,*,enabled=LIVE_ENABLED,free=FREE_PROOF,visual=VISUAL_PROOF,cert_pin=RECIPIENT_CERT_SHA256,cert_bytes=None,key=None):
    if enabled is not True:raise Held("VILLAGE_RELEASE_HELD")
    if (env.get("GITHUB_REPOSITORY")!=REPO or env.get("GITHUB_REPOSITORY_ID")!=REPO_ID
        or env.get("GITHUB_REF")!="refs/heads/main" or env.get("GITHUB_WORKFLOW_REF")!=WORKFLOW
        or env.get("GITHUB_EVENT_NAME")!="issue_comment" or env.get("GITHUB_RUN_ATTEMPT")!="1"
        or env.get("GITHUB_ACTOR_ID")!=OWNER_ID or str(payload.get("sender",{}).get("id"))!=OWNER_ID
        or not re.fullmatch(r"[1-9][0-9]*",env.get("GITHUB_RUN_ID",""))):
        raise Held("VILLAGE_OWNER_EVENT_REQUIRED")
    head=env.get("GITHUB_SHA","")
    c=payload.get("comment",{})
    issue=payload.get("issue",{})
    expected=f"village-ghanti-60s-kore-review {head} dedicated-youtube-free-no-billing-one-call"
    if (not re.fullmatch(r"[0-9a-f]{40}",head) or payload.get("action")!="created"
        or issue.get("number")!=1143 or issue.get("id")!=7440758727 or issue.get("locked") is not True
        or issue.get("state")!="open" or "pull_request" in issue
        or str(issue.get("user",{}).get("id"))!=OWNER_ID
        or str(c.get("user",{}).get("id"))!=OWNER_ID or c.get("body")!=expected
        or type(c.get("id")) is not int or c["id"]<=0 or c.get("issue_url")!=ISSUE_URL
        or c.get("author_association")!="OWNER"
        or c.get("created_at")!=c.get("updated_at")):
        raise Held("VILLAGE_EXACT_OWNER_COMMENT_REQUIRED")
    if free!={"project_name":"youtube 3d video token","owner_attestation":"dedicated-youtube-free-no-billing-one-call"}:
        raise Held("VILLAGE_FREE_PROJECT_EVIDENCE_REQUIRED")
    try:confirmed=dt.datetime.fromisoformat(c["created_at"].replace("Z","+00:00"))
    except (ValueError,TypeError,AttributeError,KeyError):raise Held("VILLAGE_OWNER_COMMENT_TIME_REQUIRED") from None
    provider_day=now.astimezone(PACIFIC).date()
    reset=dt.datetime.combine(provider_day+dt.timedelta(days=1),dt.time(),tzinfo=PACIFIC).astimezone(dt.timezone.utc)
    if (confirmed.tzinfo is None or not dt.timedelta(0)<=now-confirmed<=dt.timedelta(minutes=30) or reset-now<=dt.timedelta(minutes=5)
        or provider_day.isoformat()!="2027-01-01" or now.astimezone(IST).date().isoformat()!="2027-01-02"
        or confirmed.astimezone(PACIFIC).date()!=provider_day or confirmed.astimezone(IST).date()!=now.astimezone(IST).date()):
        raise Held("VILLAGE_QUOTA_DAY_OR_PROOF_STALE")
    if not isinstance(key,str) or len(key)<20 or any(c.isspace() for c in key):
        raise Held("VILLAGE_DEDICATED_KEY_PROOF_MISMATCH")
    # Explicit owner attestation of no billing and dedicated project; actual project ID
    # not supplied. Unknown remaining quota; never try a paid or alternative model.
    if (visual!=VISUAL_PROOF or type(visual) is not dict or set(visual)!={"source_head","video_sha256","qa_receipt_sha256","duration","width","height","fps","frames","reviewed"}
        or visual["source_head"]!=SOURCE_HEAD or visual["duration"]!=60 or (visual["width"],visual["height"])!=(1280,720)
        or visual["fps"]!=24 or visual["frames"]!=1440 or visual["reviewed"] is not True
        or not digest(visual["video_sha256"]) or not digest(visual["qa_receipt_sha256"])):
        raise Held("VILLAGE_EXACT_SILENT_VISUAL_REVIEW_REQUIRED")
    if not digest(cert_pin) or not isinstance(cert_bytes,bytes) or sha(cert_bytes)!=cert_pin or b"PRIVATE KEY" in cert_bytes or not cert_bytes.startswith(b"-----BEGIN CERTIFICATE-----"):
        raise Held("VILLAGE_RECIPIENT_PUBLIC_CERT_REQUIRED")
    exact_script()
    return {"head":head,"run":env["GITHUB_RUN_ID"],"comment_id":c["id"],"owner_confirmed_free_project":free["project_name"],"project_id_verified":False,"provider_day":provider_day.isoformat(),"visual_sha256":visual["video_sha256"],"recipient_cert_sha256":cert_pin}

def verify_live_comment(payload,token,opener=None):
    if not isinstance(token,str) or not token or any(c.isspace() for c in token):
        raise Held("VILLAGE_LIVE_ISSUE_READ_REQUIRED")
    c=payload["comment"]
    client=opener or urllib.request.build_opener(NoRedirect())
    def get(url):
        req=urllib.request.Request(url,headers={"Authorization":"Bearer "+token,"Accept":"application/vnd.github+json","User-Agent":"village-held-review"},method="GET")
        try:
            with client.open(req,timeout=15) as res:raw=res.read(1000001)
            if len(raw)>1000000:raise ValueError
            result=json.loads(raw)
            if type(result) is not dict:raise ValueError
            return result
        except Exception:raise Held("VILLAGE_LIVE_ISSUE_READ_REQUIRED") from None
    issue=get(ISSUE_URL)
    live=get("https://api.github.com/repos/"+REPO+"/issues/comments/"+str(c["id"]))
    if (issue.get("id")!=7440758727 or issue.get("number")!=1143 or issue.get("locked") is not True
        or issue.get("state")!="open" or "pull_request" in issue
        or str(issue.get("user",{}).get("id"))!=OWNER_ID or issue.get("url")!=ISSUE_URL
        or any(live.get(k)!=c.get(k) for k in ("id","body","created_at","updated_at","issue_url","author_association"))
        or live.get("author_association")!="OWNER" or live.get("issue_url")!=ISSUE_URL
        or str(live.get("user",{}).get("id"))!=OWNER_ID or live.get("created_at")!=live.get("updated_at")):
        raise Held("VILLAGE_LIVE_OWNER_COMMENT_CHANGED")
    return True

def live_auth(now=None):
    now=now or dt.datetime.now(dt.timezone.utc)
    if LIVE_ENABLED is not True:raise Held("VILLAGE_RELEASE_HELD")
    payload=json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())
    a=auth(now,os.environ,payload,cert_bytes=CERT.read_bytes(),key=os.environ.get("YOUTUBE_GEMINI_API_KEY",""))
    verify_live_comment(payload,os.environ.get("VILLAGE_GITHUB_READ_TOKEN",""))
    if git("rev-parse","HEAD")!=a["head"] or git("ls-remote","--heads","origin","refs/heads/main").split()[:1]!=[a["head"]]:
        raise Held("VILLAGE_CURRENT_MAIN_CHANGED")
    return a

def reserve(a):
    if live_auth()!=a or git("ls-remote","--heads","origin",RESERVATION):
        raise Held("VILLAGE_CALL_ALREADY_RESERVED_OR_CONTEXT_CHANGED")
    receipt={**a,"one_call":True,"status":"reserved-do-not-replay","source_id":SOURCE_ID,
             "transcript_sha256":TRANSCRIPT_SHA256,"model":MODEL,"voice":VOICE}
    # Public branch contains only nonsecret hashes and reservation status.
    blob=git("hash-object","-w","--stdin",stdin=(json.dumps(receipt,sort_keys=True)+"\n").encode())
    tree=git("mktree",stdin=f"100644 blob {blob}\treceipt.json\n".encode())
    commit=git("-c","user.name=JustMockAI held village review","-c","user.email=actions@users.noreply.github.com",
               "commit-tree",tree,"-m","Reserve exactly one held village TTS request")
    git("push",f"--force-with-lease={RESERVATION}:","origin",f"{commit}:{RESERVATION}")
    if git("ls-remote","--heads","origin",RESERVATION).split()[:1]!=[commit] or live_auth()!=a:
        raise Held("VILLAGE_RESERVATION_READBACK_FAILED")
    return True

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None
class OneCall:
    def __init__(self):self.attempted=False
    def generate(self,key,reserve_once,opener=None):
        if self.attempted:raise Held("VILLAGE_NO_REPLAY")
        if not callable(reserve_once) or reserve_once() is not True:raise Held("VILLAGE_ATOMIC_RESERVATION_REQUIRED")
        self.attempted=True
        payload={"model":MODEL,"input":[{"type":"user_input","content":[{"type":"text","text":exact_script(),"annotations":[{"type":"speech_metadata","style":STYLE}]}]}],
                 "response_format":{"type":"audio"},"generation_config":{"speech_config":[{"voice":VOICE}]}}
        req=urllib.request.Request(ENDPOINT,data=json.dumps(payload,ensure_ascii=False).encode(),headers={"Content-Type":"application/json","x-goog-api-key":key},method="POST")
        try:
            with (opener or urllib.request.build_opener(NoRedirect())).open(req,timeout=100) as res:raw=res.read(MAX_RESPONSE+1)
        except urllib.error.HTTPError as e:raise Held("VILLAGE_PROVIDER_QUOTA_HELD" if e.code==429 else "VILLAGE_PROVIDER_HTTP_HELD") from None
        except Exception:raise Held("VILLAGE_PROVIDER_CONNECTION_HELD") from None
        try:
            if len(raw)>MAX_RESPONSE:raise ValueError
            j=json.loads(raw)
            if j.get("error") or j.get("status") not in (None,"completed","COMPLETED"):raise ValueError
            b=[b for s in j.get("steps",[]) if s.get("type")=="model_output" for b in s.get("content",[]) if b.get("type")=="audio"]
            if len(b)!=1:raise ValueError
            wav=base64.b64decode(b[0]["data"],validate=True)
            inspect_wav(wav)
            return wav
        except Exception:raise Held("VILLAGE_PROVIDER_AUDIO_HELD") from None

def inspect_wav(raw):
    try:
        if not raw.startswith(b"RIFF") or raw[8:12]!=b"WAVE":raise ValueError
        with wave.open(io.BytesIO(raw),"rb") as w:
            n=w.getnframes();rate=w.getframerate();ch=w.getnchannels()
            if w.getsampwidth()!=2 or w.getcomptype()!="NONE" or ch not in (1,2) or not 16000<=rate<=48000 or not 30<=n/rate<=60:raise ValueError
            data=w.readframes(n)
            if len(data)!=n*ch*2:raise ValueError
        a=array.array("h");a.frombytes(data)
        if sys.byteorder!="little":a.byteswap()
        stride=max(1,rate//8000);m=[sum(a[i:i+ch])/ch for i in range(0,len(a),ch*stride)]
        rr=rate/stride
        if max(m)-min(m)<250 or math.sqrt(sum(x*x for x in m)/len(m))<35:raise ValueError
        pitches=[]
        for i in range(0,len(m)-int(rr*.06),int(rr*.30)):
            seg=m[i:i+int(rr*.045)];mean=sum(seg)/len(seg);seg=[x-mean for x in seg]
            if math.sqrt(sum(x*x for x in seg)/len(seg))<120:continue
            scores=[]
            for lag in range(round(rr/400),round(rr/90)+1):
                p,q=seg[:-lag],seg[lag:];den=math.sqrt(sum(x*x for x in p)*sum(x*x for x in q))
                scores.append((sum(x*y for x,y in zip(p,q))/den if den else 0,lag))
            best=max(scores)[0]
            if best>.62:
                lag=min(l for s,l in scores if s>=best*.96);pitches.append(rr/lag)
        if not pitches:raise ValueError
        return {"seconds":n/rate,"sample_rate":rate,"channels":ch,"estimated_median_voiced_pitch_hz":round(statistics.median(pitches),2),
                "pitch_samples":len(pitches),"speech_content_and_voice_identity":"unverified; human listen and transcript check mandatory",
                "timing":"no guessed word/shot alignment; manually listen and mark utterance boundaries, adjust/edit only after approval",
                "target_scene_cuts_seconds":CUTS,"bell_events_seconds":BELL_CUES,"footprint_reveals_seconds":FOOTPRINT_CUES,
                "foley_plan_sha256":FOLEY_PLAN_SHA256,"foley_wav_sha256":FOLEY_WAV_SHA256,"needs_final_60s_mix_review":True}
    except Exception:raise Held("VILLAGE_PCM_DURATION_OR_PITCH_HELD") from None

def encrypt(wav,receipt,cert,out):
    if out.exists():raise Held("VILLAGE_OUTPUT_NOT_FRESH")
    certbytes=cert.read_bytes()
    if b"PRIVATE KEY" in certbytes or not certbytes.startswith(b"-----BEGIN CERTIFICATE-----"):raise Held("VILLAGE_PUBLIC_CERT_INVALID")
    # Check certificate validity and RSA public key; no private key on runner.
    run(["openssl","x509","-in",str(cert),"-noout","-checkend","3600"])
    buf=io.BytesIO()
    with tarfile.open(fileobj=buf,mode="w") as tar:
        for name,data in (("narration.wav",wav),("receipt.json",(json.dumps(receipt,ensure_ascii=False,indent=2)+"\n").encode())):
            info=tarfile.TarInfo(name);info.size=len(data);info.mode=0o600;tar.addfile(info,io.BytesIO(data))
    encrypted=run(["openssl","cms","-encrypt","-binary","-aes-256-gcm","-outform","DER",str(cert)],stdin=buf.getvalue())
    if not encrypted or encrypted.startswith(b"RIFF") or b"narration.wav" in encrypted:raise Held("VILLAGE_CIPHERTEXT_REQUIRED")
    out.mkdir(mode=0o700)
    (out/"review.cms").write_bytes(encrypted)
    (out/"ciphertext.sha256").write_text(sha(encrypted)+"  review.cms\n")
    if set(p.name for p in out.iterdir())!={"review.cms","ciphertext.sha256"}:raise Held("VILLAGE_ARTIFACT_SCOPE_INVALID")

def preflight_encryption(cert):
    # Encrypt a harmless probe before spending the TTS request, no artifact.
    run(["openssl","x509","-in",str(cert),"-noout","-checkend","3600"])
    pub=run(["openssl","x509","-in",str(cert),"-pubkey","-noout"])
    detail=run(["openssl","pkey","-pubin","-text","-noout"],stdin=pub)
    if not re.search(rb"Public-Key: \((?:2048|3072|4096) bit\)",detail):raise Held("VILLAGE_RSA_RECIPIENT_REQUIRED")
    probe=run(["openssl","cms","-encrypt","-binary","-aes-256-gcm","-outform","DER",str(cert)],stdin=b"offline encryption proof only")
    if not probe:raise Held("VILLAGE_ENCRYPTION_PREFLIGHT_HELD")

def main():
    p=argparse.ArgumentParser();p.add_argument("mode",choices=("offline","render"));args=p.parse_args()
    exact_script()
    if args.mode=="offline":
        print("Exact 8-section original script hash verified; no live provider.");return
    a=live_auth()
    verify_storyboard()
    if OUT.exists():raise Held("VILLAGE_OUTPUT_NOT_FRESH")
    preflight_encryption(CERT)
    if live_auth()!=a:raise Held("VILLAGE_CONTEXT_CHANGED")
    client=OneCall()
    raw=client.generate(os.environ["YOUTUBE_GEMINI_API_KEY"],lambda:reserve(a))
    r={**a,**inspect_wav(raw),"source_id":SOURCE_ID,"source_head":SOURCE_HEAD,"transcript_sha256":TRANSCRIPT_SHA256,"audio_sha256":sha(raw),"model":MODEL,"voice":VOICE,"requests":1,"status":"HELD ENCRYPTED REVIEW ONLY"}
    encrypt(raw,r,CERT,OUT)
    print("One encrypted review artifact prepared. No publication, no plaintext artifact or retry.")
if __name__=="__main__":
    try:main()
    except Held as e:print(str(e),file=sys.stderr);sys.exit(1)
    except BaseException:print("VILLAGE_REVIEW_STOPPED",file=sys.stderr);sys.exit(1)
