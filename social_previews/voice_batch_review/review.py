"""Four exact owner-requested narration previews only. No Meta, paid upgrade, retries."""
from __future__ import annotations
import array,base64,datetime as dt,hashlib,hmac,io,json,math,os,re,subprocess,sys,tarfile,urllib.error,urllib.request,wave
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[2]
DIR=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from social_voice.expressive_kore import build_review_payload, MODEL,VOICE,ENDPOINT

REPO="lazyinvestor1209/test-ai-platform";OWNER=360935507;REPO_ID=1471139370
FLOW=REPO+"/.github/workflows/voice-batch-review-once.yml@refs/heads/main"
ISSUE=1143;ISSUE_ID=7440758727
MANIFEST_SHA="b3e24ae8fcf0047f8ddf700f8bd8566507bd355559fafdbf0a28e30842ddc10a"
CERT_SHA="1e289c53da648b942ab2fc7cd19e769f04c1cffd431fca33ef991c42cf94fcae"
COMMAND="voice-batch-drafts-b3e24ae8-once"
MAX_BYTES=16_000_000;PACIFIC=ZoneInfo("America/Los_Angeles")
ROUTES={"nursing":("nursing-concept",),"exams":("ssc-geography","ssc-mcq"),"youtube":("youtube-continuation",)}
SECRET_NAMES={"nursing":"GEMINI_API_KEY","exams":"EXAMS_GEMINI_API_KEY","youtube":"YOUTUBE_GEMINI_API_KEY"}
# Prior owner-reviewed specific projects and masked hints; no current quota claim.
# YouTube's prior dedicated free-project proof used the exact named secret, not a masked
# key/project-id binding. Owner explicitly asked a new continuation with that same project.
HISTORY=ROOT/"social_pipeline/actual_generation_admissions.json"
KEY_REASON="CONFIRMED_FREE_PROJECT_HINT_MISMATCH"
HORROR_STYLE=("Natural Indian female storyteller, simple spoken Hindi, intriguing quiet opening, "
 "gentle suspense, controlled expressive pitch and natural pauses around sentence boundaries, "
 "clear conversational diction and a soft unresolved ending, no lecture, no music. "
 "Read only the exact transcript without adding words. Aim for under 60 seconds without rushing.")
MCQ_STYLE=(" Read both official-style English questions exactly, without hinting at the first answer. "
 "Use a brief natural pause after the first challenge, after 'सही जवाब B है।', and before the friendly closing. "
 "Do not actually wait fifteen seconds; production inserts the timer after speech. No extra words.")
class Hold(RuntimeError):pass
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*a,**k):return None

def need(ok,why):
 if not ok:raise Hold(why)
def digest(x):return hashlib.sha256(x if isinstance(x,bytes) else x.encode()).hexdigest()
def strict_json(b):
 def pairs(rows):
  d={}
  for k,v in rows:
   need(k not in d,"JSON_DUPLICATE_KEY");d[k]=v
  return d
 return json.loads(b,object_pairs_hook=pairs)
def load_manifest():
 b=(DIR/"manifest.json").read_bytes();need(digest(b)==MANIFEST_SHA,"MANIFEST_CHANGED")
 m=strict_json(b);need(m["model"]==MODEL=="gemini-3.8-flash-lite-tts" and m["voice"]==VOICE=="Kore" and m["provider_day"]=="2027-01-02","MODEL_OR_DAY_CHANGED")
 need(set(m["scripts"])=={s for scripts in ROUTES.values() for s in scripts},"SCRIPT_SCOPE_CHANGED")
 for project,ids in ROUTES.items():
  for ident in ids:
   r=m["scripts"][ident];need(r["project"]==project and digest(" ".join(r["sections"]))==r["transcript_sha256"],"SCRIPT_CHANGED")
 return m
def payload_for(ident,r):
 text=" ".join(r["sections"])
 p=build_review_payload(text,expected_transcript_sha256=r["transcript_sha256"],language=r["language"],mode=r["mode"]).payload()
 style=p["input"][0]["content"][0]["annotations"][0]
 if ident=="youtube-continuation":style["style"]=HORROR_STYLE
 if ident=="ssc-mcq":style["style"]+=MCQ_STYLE
 need(p["input"][0]["content"][0]["text"]==text,"SPOKEN_WORDS_CHANGED")
 return json.dumps(p,sort_keys=True,ensure_ascii=False,separators=(",",":")).encode()
def normalize_key(key):
 need(isinstance(key,str),"KEY_UNAVAILABLE")
 key=key.strip();need(len(key)>=20 and not any(x.isspace() or ord(x)<32 or ord(x)==127 for x in key),"KEY_UNAVAILABLE")
 return key
def bind(project,key):
 key=normalize_key(key)
 if project in ("nursing","exams"):
  a=strict_json(HISTORY.read_bytes())[project]
  need(a["free_tier"] is True and a["owner_one_attempt_unknown_quota"] is True,"FREE_PROJECT_PROOF_MISSING")
  need(hmac.compare_digest(digest(key[-4:]),a["mapping_hint_sha256"]),KEY_REASON)
  return key,a["project_sha256"],"owner-reviewed-free-project-masked-hint-match"
 need(project=="youtube","PROJECT_SCOPE")
 # Existing dedicated YOUTUBE_GEMINI_API_KEY; owner-confirmed free project was
 # used in the earlier one-shot voice review. No model/secret rotation.
 return key,digest("dedicated-youtube-project:youtube 3d video token"),"owner-attested-dedicated-free-named-secret-no-independent-key-id"
def git(*args,stdin=None):
 # Provider key is popped from the environment before any child process.
 try:return subprocess.run(["git",*args],cwd=ROOT,input=stdin,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,check=True,timeout=45).stdout.decode().strip()
 except Exception:raise Hold("GIT_OPERATION_HELD") from None
def get_github(url,token,opener=None):
 need(url==f"https://api.github.com/repos/{REPO}/issues/{ISSUE}" or re.fullmatch(rf"https://api.github.com/repos/{re.escape(REPO)}/issues/comments/[1-9][0-9]*",url),"GITHUB_SCOPE")
 try:
  req=urllib.request.Request(url,headers={"Authorization":"Bearer "+token,"Accept":"application/vnd.github+json","User-Agent":"justmockai-held-voice-batch"},method="GET")
  with (opener or urllib.request.build_opener(NoRedirect())).open(req,timeout=15) as res:
   need(res.status==200 and res.geturl()==url,"GITHUB_RESPONSE_SCOPE");b=res.read(1_000_001)
  need(len(b)<=1_000_000,"GITHUB_RESPONSE_SIZE")
  return strict_json(b)
 except Exception:raise Hold("GITHUB_READ_HELD") from None
def authorize(env,event,now,project):
 need(project in ROUTES and env.get("GITHUB_REPOSITORY")==REPO and env.get("GITHUB_REPOSITORY_ID")==str(REPO_ID)
      and env.get("GITHUB_REPOSITORY_OWNER_ID")==str(OWNER) and env.get("GITHUB_REF")=="refs/heads/main" and env.get("GITHUB_EVENT_NAME")=="issue_comment"
      and env.get("GITHUB_WORKFLOW_REF")==FLOW and env.get("GITHUB_ACTOR_ID")==str(OWNER) and env.get("GITHUB_RUN_ATTEMPT")=="1"
      and re.fullmatch(r"[1-9][0-9]*",env.get("GITHUB_RUN_ID","")),"OWNER_WORKFLOW_REQUIRED")
 head=env.get("GITHUB_SHA","");need(re.fullmatch(r"[a-f0-9]{40}",head),"HEAD_REQUIRED")
 i=event["issue"];c=event["comment"];repo=event["repository"]
 need(event["action"]=="created" and repo["id"]==REPO_ID and repo["owner"]["id"]==OWNER and repo["full_name"]==REPO
      and event["sender"]["id"]==OWNER and i["number"]==ISSUE and i["id"]==ISSUE_ID and i["locked"] is True and i["state"]=="open"
      and i["user"]["id"]==OWNER and "pull_request" not in i and c["user"]["id"]==OWNER and c["author_association"]=="OWNER"
      and type(c["id"]) is int and c["id"]>0 and c["created_at"]==c["updated_at"]
      and c["issue_url"]==f"https://api.github.com/repos/{REPO}/issues/{ISSUE}" and c["body"]==f"{COMMAND} {head}","OWNER_COMMENT_REQUIRED")
 created=dt.datetime.fromisoformat(c["created_at"].replace("Z","+00:00"));day=now.astimezone(PACIFIC).date()
 need(dt.timedelta(0)<=now-created<=dt.timedelta(minutes=30) and str(day)=="2027-01-02" and created.astimezone(PACIFIC).date()==day,"OWNER_OR_DAY_STALE")
 reset=dt.datetime.combine(day+dt.timedelta(days=1),dt.time(),PACIFIC).astimezone(dt.timezone.utc)
 need(reset-now>dt.timedelta(minutes=5),"PACIFIC_RESET_NEAR")
 return {"head":head,"run_id":env["GITHUB_RUN_ID"],"comment_id":c["id"],"provider_day":str(day)}
def verify_live(env,event,project,token):
 a=authorize(env,event,dt.datetime.now(dt.timezone.utc),project);c=event["comment"]
 issue=get_github(c["issue_url"],token)
 live=get_github(f"https://api.github.com/repos/{REPO}/issues/comments/{c['id']}",token)
 need(issue["id"]==ISSUE_ID and issue["number"]==ISSUE and issue["locked"] is True and issue["state"]=="open" and issue["user"]["id"]==OWNER and "pull_request" not in issue
      and live["user"]["id"]==OWNER and all(live[k]==c[k] for k in ("id","issue_url","body","author_association","created_at","updated_at")),"OWNER_LIVE_COMMENT_CHANGED")
 need(git("rev-parse","HEAD")==a["head"] and git("ls-remote","--heads","origin","refs/heads/main").split()[:1]==[a["head"]],"MAIN_DRIFT")
 return a
def reservation_ref(row):
 # Permanent per-transcript ref; a retry/day change cannot silently replay.
 return "refs/heads/preview-voice-reservations/voice-batch-"+row["transcript_sha256"]
def reserve(ident,row,a,project_pin,proof,request_sha,verify):
 ref=reservation_ref(row);need(verify()==a and not git("ls-remote","--heads","origin",ref),"EXISTING_VOICE_RESERVATION_NO_REPLAY")
 record={**a,"script_id":ident,"project":row["project"],"project_sha256":project_pin,"proof":proof,"status":"reserved-do-not-replay","calls":1,"request_sha256":request_sha,"transcript_sha256":row["transcript_sha256"],"model":MODEL,"voice":VOICE}
 blob=git("hash-object","-w","--stdin",stdin=(json.dumps(record,sort_keys=True)+"\n").encode())
 tree=git("mktree",stdin=f"100644 blob {blob}\treceipt.json\n".encode())
 commit=git("-c","user.name=JustMockAI voice draft","-c","user.email=actions@users.noreply.github.com","commit-tree",tree,"-m","Reserve one exact voice draft; no replay")
 need(verify()==a,"OWNER_CONTEXT_CHANGED")
 git("push",f"--force-with-lease={ref}:","origin",f"{commit}:{ref}")
 need(git("ls-remote","--heads","origin",ref).split()[:1]==[commit] and verify()==a,"VOICE_RESERVATION_UNCONFIRMED")
 return commit
def wav_result(raw,transcript):
 try:
  need(len(raw)<=MAX_BYTES,"PROVIDER_RESPONSE_LIMIT")
  r=strict_json(raw);need(not r.get("error") and r.get("status") in (None,"completed","COMPLETED"),"PROVIDER_STATUS_HELD")
  blocks=[b for s in r.get("steps",[]) if s.get("type")=="model_output" for b in s.get("content",[]) if b.get("type")=="audio"]
  need(len(blocks)==1 and isinstance(blocks[0].get("data"),str),"PROVIDER_AUDIO_HELD")
  data=base64.b64decode(blocks[0]["data"],validate=True)
  need(data[:4]==b"RIFF" and data[8:12]==b"WAVE","WAV_FORMAT")
  with wave.open(io.BytesIO(data),"rb") as w:
   n=w.getnframes();rate=w.getframerate();ch=w.getnchannels();pcm=w.readframes(n)
   need(w.getsampwidth()==2 and w.getcomptype()=="NONE" and ch in (1,2) and 16000<=rate<=48000 and len(pcm)==n*ch*2
        and len(transcript.split())/7<=n/rate<=90,"WAV_DUR_OR_FORMAT")
  samples=array.array("h");samples.frombytes(pcm)
  if sys.byteorder!="little":samples.byteswap()
  s=samples[::8];need(s and max(s)-min(s)>250 and math.sqrt(sum(x*x for x in s)/len(s))>35,"WAV_SILENT")
  return data,{"seconds":n/rate,"sample_rate":rate,"channels":ch,"sample_width":2,"audio_sha256":digest(data),"provider_response_sha256":digest(raw),"timing":"actual decoded duration; phrase timing requires local ASR/listening before edit"}
 except Hold:raise
 except Exception:raise Hold("PROVIDER_AUDIO_INVALID") from None
def request_once(key,body,transcript,opener=None):
 req=urllib.request.Request(ENDPOINT,data=body,headers={"Content-Type":"application/json","x-goog-api-key":key},method="POST")
 try:
  with (opener or urllib.request.build_opener(NoRedirect())).open(req,timeout=100) as res:raw=res.read(MAX_BYTES+1)
 except urllib.error.HTTPError as e:raise Hold("FREE_QUOTA_HELD_NO_RETRY" if e.code==429 else "PROVIDER_HTTP_HELD_NO_RETRY") from None
 except Exception:raise Hold("PROVIDER_UNCERTAIN_NO_RETRY") from None
 return wav_result(raw,transcript)
def openssl(*args,stdin=None):
 try:return subprocess.run(["openssl",*args],input=stdin,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,check=True,timeout=30).stdout
 except Exception:raise Hold("ENCRYPTION_HELD") from None
def cert_preflight():
 cert=DIR/"recipient-cert.pem";b=cert.read_bytes()
 need(digest(b)==CERT_SHA and b.startswith(b"-----BEGIN CERTIFICATE-----") and b"PRIVATE KEY" not in b,"CERT_PIN_REQUIRED")
 openssl("x509","-in",str(cert),"-noout","-checkend","3600")
 # Check actual encryption before any provider effect.
 need(bool(openssl("cms","-encrypt","-binary","-aes-256-gcm","-outform","DER",str(cert),stdin=b"preflight")),"CERT_ENCRYPTION_HELD")
 return cert
def encrypt(cert,out,ident,data,receipt):
 buf=io.BytesIO()
 with tarfile.open(fileobj=buf,mode="w") as tar:
  for name,body in (("narration.wav",data),("receipt.json",(json.dumps(receipt,sort_keys=True,ensure_ascii=False)+"\n").encode())):
   i=tarfile.TarInfo(name);i.size=len(body);i.mode=0o600;tar.addfile(i,io.BytesIO(body))
 encrypted=openssl("cms","-encrypt","-binary","-aes-256-gcm","-outform","DER",str(cert),stdin=buf.getvalue())
 need(encrypted and not encrypted.startswith(b"RIFF") and b"narration.wav" not in encrypted,"CIPHERTEXT_REQUIRED")
 out.mkdir(mode=0o700,exist_ok=True)
 p=out/(ident+".cms");need(not p.exists(),"OUTPUT_EXISTS")
 p.write_bytes(encrypted);(out/(ident+".sha256")).write_text(digest(encrypted)+"  "+p.name+"\n")

def run_project(project):
 m=load_manifest();env=dict(os.environ);event=strict_json(Path(env["GITHUB_EVENT_PATH"]).read_bytes())
 # Only the exact branch-specific workflow job receives its own secret.
 raw=os.environ.pop("ACCOUNT_GEMINI_KEY","");env.pop("ACCOUNT_GEMINI_KEY",None)
 need(not any(os.environ.get(s) for s in SECRET_NAMES.values()),"UNEXPECTED_PROVIDER_KEYS")
 token=os.environ.pop("VOICE_GITHUB_READ_TOKEN","");env.pop("VOICE_GITHUB_READ_TOKEN",None)
 need(token and not any(c.isspace() for c in token),"GITHUB_TOKEN_REQUIRED")
 verify=lambda:verify_live(env,event,project,token)
 a=verify();key,project_pin,proof=bind(project,raw);cert=cert_preflight()
 out=Path(os.environ["RUNNER_TEMP"])/"voice-review";need(not out.exists(),"OUTPUT_NOT_FRESH")
 attempts=0
 for ident in ROUTES[project]:
  row=m["scripts"][ident];body=payload_for(ident,row);request_sha=digest(body);transcript=" ".join(row["sections"])
  ref=reserve(ident,row,a,project_pin,proof,request_sha,verify)
  need(verify()==a,"BEFORE_EFFECT_CONTEXT_CHANGED");attempts+=1
  data,qa=request_once(key,body,transcript)
  receipt={**a,**qa,"script_id":ident,"model":MODEL,"voice":VOICE,"source":row["source"],"project":project,"project_proof":proof,"request_sha256":request_sha,"transcript_sha256":row["transcript_sha256"],"reservation_commit":ref,"requests":1,"status":"ENCRYPTED VOICE DRAFT ONLY; NOT ASR VERIFIED"}
  encrypt(cert,out,ident,data,receipt)
  print(f"VOICE_DRAFT_READY {ident} seconds={qa['seconds']:.3f} sha256={qa['audio_sha256']}",flush=True)
 print(f"VOICE_BATCH_COMPLETE project={project} requests={attempts}",flush=True)
def main():
 try:
  if sys.argv[1:]==["offline"]:
   m=load_manifest();cert_preflight()
   for ident,row in m["scripts"].items():payload_for(ident,row)
   print("Exact scripts, expressive payload, recipient encryption preflight passed. No provider call.");return 0
  need(len(sys.argv)==2 and sys.argv[1] in ROUTES,"COMMAND_SCOPE")
  run_project(sys.argv[1]);return 0
 except Hold as e:print("VOICE REVIEW HELD:",str(e),file=sys.stderr);return 1
 except Exception:print("VOICE REVIEW HELD: unexpected/uncertain; no replay",file=sys.stderr);return 1
if __name__=="__main__":raise SystemExit(main())
