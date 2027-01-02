"""Held one-time Jan2 extra generated Reel publisher. No TTS, source generation,
or recurring scheduling; consumes only the exact completed actual-generation artifact.
Empty reviewed pins stop before network or provider. Actual send only on exact fresh
owner issue comment. Existing account state/queue/Meta v27 used, no retry on POST.
"""
from __future__ import annotations
import array,base64,datetime as dt,hashlib,json,math,os,re,subprocess,sys,tempfile,time
from contextlib import contextmanager
from pathlib import Path
from urllib import request,error
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[1]
REPO="lazyinvestor1209/aiims-norcet-staff-nurse-resources";REPO_ID=1471139370
OWNER_ID=360935507;OWNER="lazyinvestor1209";API_VERSION="v27.0"
UTC=dt.timezone.utc;IST=ZoneInfo("Asia/Kolkata");DAY=dt.date(2027,1,2)
WORKFLOW="oneoff-generated-0920-publish.yml";GEN_PATH=".github/workflows/actual-generation-preview.yml"
OLD_COMMAND="publish-generated-reel-2027-01-02-0920"
COMMANDS={"nursing":"publish-generated-reel-2027-01-02-0920-retry1","exams":OLD_COMMAND}
# Nursing only: exact prior attempt failed before any media/account call or
# state write. First command is retired; no provider or artifact regeneration.
PRIOR_NURSING_RUN="53249748775";PRIOR_NURSING_JOB="164904123455";PRIOR_NURSING_HEAD="f113562e872a831d0019f00ad1137ee2557c2214";PRIOR_NURSING_COMMENT=8299082205
GEN_COMMAND="generate-real-preview-2027-01-02-0920"
PINS=ROOT/"social_pipeline/oneoff_generated_publish_pins.json"
ACCOUNTS={"nursing":(800,"17841425951616122","justmockai.nursing","reel-2027-01-02-extra-generated-0920","sarkaripe-social-publisher-state","sarkaripe-social-media"),
 "exams":(886,"17841476010893269","justmockai.exams","2027-01-02-extra-generated-0920","sarkaripe-exams-publisher-state","sarkaripe-exams-social-media")}
FILES=("narrated-native-REVIEW.mp4","media-receipt.json","actual-kore.wav","mixed.wav","provider-response-receipt.json","voice-reservation.json","actual-asr.json","actual-stage-summary.json","source/manifest.json","source/source-receipt.json")
PIN_FIELDS={"enabled","run_id","artifact_id","generation_head","generation_comment_id","video_size","files_sha256","source_identity","source_id","transcript_sha256","manifest_sha256","contract_sha256","reservation_commit","reviewed_source_verified"}
class Held(RuntimeError):pass
def req(ok,reason):
 if not ok:raise Held(reason)
def ishash(x,n=64):return isinstance(x,str) and re.fullmatch("[a-f0-9]{"+str(n)+"}",x) is not None
def numeric(x):return isinstance(x,str) and re.fullmatch("[1-9][0-9]*",x) is not None
def sha(data):return hashlib.sha256(data).hexdigest()
def filehash(p):
 h=hashlib.sha256()
 with p.open("rb") as f:
  for b in iter(lambda:f.read(131072),b""):h.update(b)
 return h.hexdigest()
def strict_json(raw):
 def pairs(items):
  d={}
  for k,v in items:
   req(k not in d,"DUPLICATE_RECEIPT_KEY");d[k]=v
  return d
 return json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda _:(_ for _ in ()).throw(Held("NONFINITE_RECEIPT")))
def canonical(x):return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def generation_manifest_hash(m):
 # Exact original generation_preview.json_bytes representation.
 return sha((json.dumps(m,sort_keys=True,ensure_ascii=False,default=str)+"\n").encode())
def spec(account,pins=None):
 req(account in ACCOUNTS,"ACCOUNT_SCOPE")
 pins=strict_json(PINS.read_bytes()) if pins is None else pins
 req(type(pins) is dict and set(pins)==set(ACCOUNTS),"PUBLISH_PIN_SCHEMA")
 x=pins[account]
 req(type(x) is dict and set(x)==PIN_FIELDS and x.get("enabled") is True and x.get("reviewed_source_verified") is True,
     "EXACT_GENERATED_OUTPUT_PINS_HELD")
 req(numeric(x.get("run_id")) and numeric(x.get("artifact_id")) and type(x.get("generation_comment_id")) is int and x["generation_comment_id"]>0
     and all(ishash(x.get(k),40) for k in ("generation_head","reservation_commit"))
     and all(ishash(x.get(k)) for k in ("transcript_sha256","manifest_sha256","contract_sha256"))
     and all(isinstance(x.get(k),str) and re.fullmatch("[A-Za-z0-9._-]{1,180}",x[k]) for k in ("source_identity","source_id"))
     and type(x.get("video_size")) is int and 1<=x["video_size"]<=95_000_000
     and type(x.get("files_sha256")) is dict and set(x["files_sha256"])==set(FILES)
     and all(ishash(y) for y in x["files_sha256"].values()),"EXACT_GENERATED_OUTPUT_PIN_INVALID")
 return x
def obj(x):return x if isinstance(x,dict) else {}
def auth_event(account,event,env,now,*,initial=True):
 issue_num=ACCOUNTS[account][0];repo=obj(event.get("repository"));issue=obj(event.get("issue"));comment=obj(event.get("comment"));user=obj(comment.get("user"));sender=obj(event.get("sender"))
 req(env.get("GITHUB_EVENT_NAME")=="issue_comment" and env.get("GITHUB_REF")=="refs/heads/main"
   and env.get("GITHUB_REPOSITORY")==REPO and env.get("GITHUB_REPOSITORY_ID")==str(REPO_ID)
   and env.get("GITHUB_RUN_ATTEMPT")=="1" and env.get("GITHUB_ACTOR_ID")==str(OWNER_ID)
   and env.get("GITHUB_WORKFLOW_REF")==f"{REPO}/.github/workflows/{WORKFLOW}@refs/heads/main"
   and numeric(env.get("GITHUB_RUN_ID")) and ishash(env.get("GITHUB_SHA"),40),"OWNER_WORKFLOW_SCOPE")
 req(event.get("action")=="created" and repo.get("id")==REPO_ID and repo.get("full_name")==REPO and repo.get("default_branch")=="main"
   and obj(repo.get("owner")).get("id")==OWNER_ID and issue.get("number")==issue_num and issue.get("locked") is True and issue.get("state")=="open" and "pull_request" not in issue
   and sender.get("id")==OWNER_ID and user.get("id")==OWNER_ID and sender.get("login")==OWNER and user.get("login")==OWNER
   and comment.get("author_association")=="OWNER" and comment.get("body")==COMMANDS[account] and type(comment.get("id")) is int and comment["id"]>0,
   "OWNER_COMMAND_SCOPE")
 stamp=comment.get("created_at");req(isinstance(stamp,str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z",stamp) and stamp==comment.get("updated_at"),"OWNER_COMMAND_CHANGED")
 created=dt.datetime.fromisoformat(stamp.replace("Z","+00:00"));due=dt.datetime(2027,1,2,9,20,tzinfo=IST)
 req(now.tzinfo is not None and due<=created<=now and now.astimezone(IST).date()==DAY and created.astimezone(IST).date()==DAY
     and now-created<=dt.timedelta(minutes=30 if initial else 60),"OWNER_COMMAND_EXPIRED")
 return (comment["id"],env["GITHUB_RUN_ID"],stamp)
class NoRedirect(request.HTTPRedirectHandler):
 def redirect_request(self,*a,**k):raise Held("REDIRECT_HELD")
def gh(path,token):
 req(isinstance(token,str) and token and token.strip()==token and not any(c.isspace() for c in token) and path.startswith("/repos/"+REPO+"/"),"GITHUB_READ_SCOPE")
 try:
  with request.build_opener(NoRedirect()).open(request.Request("https://api.github.com"+path,headers={"Authorization":"Bearer "+token,"Accept":"application/vnd.github+json","User-Agent":"JustMockAI-generated-publish"}),timeout=20) as r:
   req(r.status==200,"GITHUB_READ_FAILED");raw=r.read(2_000_001)
  req(len(raw)<=2_000_000,"GITHUB_READ_FAILED");return strict_json(raw)
 except Held:raise
 except Exception:raise Held("GITHUB_READ_FAILED") from None
def verify_live_owner(account,event,token):
 cid,_,stamp=event;issue=ACCOUNTS[account][0]
 c=gh(f"/repos/{REPO}/issues/comments/{cid}",token);i=gh(f"/repos/{REPO}/issues/{issue}",token)
 req(c.get("id")==cid and c.get("body")==COMMANDS[account] and c.get("author_association")=="OWNER" and c.get("created_at")==c.get("updated_at")==stamp
   and obj(c.get("user")).get("id")==OWNER_ID and obj(c.get("user")).get("login")==OWNER and c.get("issue_url")==f"https://api.github.com/repos/{REPO}/issues/{issue}"
   and i.get("number")==issue and i.get("locked") is True and i.get("state")=="open" and "pull_request" not in i,"OWNER_COMMAND_CHANGED")
def provenance(account,x,token):
 run=gh(f"/repos/{REPO}/actions/runs/{x['run_id']}",token)
 req(str(run.get("id"))==x["run_id"] and run.get("status")=="completed" and run.get("conclusion")=="success"
   and run.get("path")==GEN_PATH and run.get("head_branch")=="main" and run.get("head_sha")==x["generation_head"]
   and run.get("event")=="issue_comment" and run.get("run_attempt")==1 and obj(run.get("actor")).get("id")==OWNER_ID
   and obj(run.get("repository")).get("id")==REPO_ID,"GENERATION_RUN_NOT_COMPLETED_EXACT")
 artifact=gh(f"/repos/{REPO}/actions/artifacts/{x['artifact_id']}",token)
 req(str(artifact.get("id"))==x["artifact_id"] and artifact.get("name")=="actual-kore-generation-REVIEW-"+x["run_id"]
    and artifact.get("expired") is False and str(obj(artifact.get("workflow_run")).get("id"))==x["run_id"]
    and obj(artifact.get("workflow_run")).get("head_sha")==x["generation_head"],"GENERATION_ARTIFACT_NOT_EXACT")
 cid=x["generation_comment_id"];c=gh(f"/repos/{REPO}/issues/comments/{cid}",token)
 req(c.get("id")==cid and c.get("body")==GEN_COMMAND and c.get("author_association")=="OWNER" and c.get("created_at")==c.get("updated_at")
    and obj(c.get("user")).get("id")==OWNER_ID and c.get("issue_url")==f"https://api.github.com/repos/{REPO}/issues/{ACCOUNTS[account][0]}",
    "GENERATION_OWNER_COMMENT_CHANGED")
 ref=f"refs/heads/preview-voice-reservations/2027-01-02-0920/{account}"
 current=gh(f"/repos/{REPO}/git/ref/"+ref.removeprefix("refs/"),token)
 req(current.get("ref")==ref and obj(current.get("object")).get("sha")==x["reservation_commit"],"GENERATION_RESERVATION_CHANGED")
def prior_pre_effect_proof(account,token):
 if account!="nursing":return
 run=gh(f"/repos/{REPO}/actions/runs/{PRIOR_NURSING_RUN}",token)
 req(str(run.get("id"))==PRIOR_NURSING_RUN and run.get("head_sha")==PRIOR_NURSING_HEAD and run.get("status")=="completed" and run.get("conclusion")=="failure" and run.get("run_attempt")==1 and run.get("event")=="issue_comment" and run.get("path")==".github/workflows/"+WORKFLOW,"PRIOR_UPLOAD_ATTEMPT_NOT_EXACT")
 comment=gh(f"/repos/{REPO}/issues/comments/{PRIOR_NURSING_COMMENT}",token)
 req(comment.get("id")==PRIOR_NURSING_COMMENT and comment.get("body")==OLD_COMMAND and comment.get("created_at")==comment.get("updated_at") and obj(comment.get("user")).get("id")==OWNER_ID and comment.get("issue_url")==f"https://api.github.com/repos/{REPO}/issues/800","PRIOR_UPLOAD_COMMENT_NOT_EXACT")
 job=gh(f"/repos/{REPO}/actions/jobs/{PRIOR_NURSING_JOB}",token)
 steps={s.get("name"):s.get("conclusion") for s in job.get("steps",[]) if isinstance(s,dict)}
 req(str(job.get("id"))==PRIOR_NURSING_JOB and str(job.get("run_id"))==PRIOR_NURSING_RUN and job.get("status")=="completed" and job.get("conclusion")=="failure" and steps.get("Download only the exact pinned completed generation artifact")=="success" and steps.get("Nursing exact generated audio/video and one non-replay send")=="failure","PRIOR_UPLOAD_JOB_NOT_EXACT")
 # Independently reviewed prior job log ended GENERATION_ARTIFACT_FILE_MISMATCH
 # before account/Meta access; fresh ledger+create-only public ref checks below
 # remain mandatory. Never retry a container or publish intent.
def authorize(account,*,initial=True):
 x=spec(account);env=os.environ
 if account=="nursing":
  req(all(env.get(k,"") in ("","true") for k in ("IG_PUBLISH_ENABLED","IG_REEL_PUBLISH_ENABLED")),"NURSING_PUBLISH_PAUSED")
 else:req(env.get("EXAMS_IG_PUBLISH_ENABLED")=="true" and env.get("EXAMS_IG_TOKEN_SOURCE")=="dedicated","EXAMS_PUBLISH_PAUSED")
 event=auth_event(account,strict_json(Path(env["GITHUB_EVENT_PATH"]).read_bytes()),env,dt.datetime.now(UTC),initial=initial)
 token=env.get("GENERATED_PUBLISH_READ_TOKEN","");verify_live_owner(account,event,token);provenance(account,x,token);prior_pre_effect_proof(account,token)
 return event,x

def verify_bundle(account,x,folder):
 folder=Path(folder).resolve();paths={}
 for name in FILES:
  path=folder/name
  req(path.is_file() and not path.is_symlink() and path.resolve().is_relative_to(folder) and path.stat().st_size>0 and path.stat().st_size<=95_000_000 and filehash(path)==x["files_sha256"][name],"GENERATION_ARTIFACT_FILE_MISMATCH")
  paths[name]=path
 req(paths[FILES[0]].stat().st_size==x["video_size"],"GENERATION_VIDEO_SIZE_MISMATCH")
 def read(name):
  req(paths[name].stat().st_size<=2_000_000,"GENERATION_RECEIPT_OVERSIZED")
  return strict_json(paths[name].read_bytes())
 m=read("source/manifest.json");s=read("source/source-receipt.json");r=read("media-receipt.json")
 v=read("provider-response-receipt.json");res=read("voice-reservation.json");a=read("actual-asr.json");st=read("actual-stage-summary.json")
 h=x["files_sha256"];slot=account+":2027-01-02:0920:test"
 req(m.get("account")==account and m.get("identity")==x["source_identity"] and m.get("source_id")==x["source_id"] and m.get("source_reviewed") is True and m.get("transcript_sha256")==x["transcript_sha256"]
    and sha(m["transcript"].encode())==x["transcript_sha256"] and generation_manifest_hash(m)==x["manifest_sha256"]
    and s.get("account")==account and s.get("source_identity")==x["source_identity"] and s.get("manifest_sha256")==x["manifest_sha256"]
    and s.get("transcript_sha256")==x["transcript_sha256"] and obj(s.get("source")).get("source_reviewed") is True and obj(s.get("source")).get("identity")==x["source_identity"],"SOURCE_FACTS_OR_TRANSCRIPT_MISMATCH")
 req(isinstance(m.get("caption"),str) and len(m["caption"])<=2200 and "https://" in m["caption"] and "ai" in m["caption"].casefold() and ("narration" in m["caption"].casefold() or "voice" in m["caption"].casefold()),"SOURCE_CAPTION_DISCLOSURE_REQUIRED")
 req(v.get("account")==account and v.get("run_id")==x["run_id"] and v.get("actual_one_kore_call") is True and v.get("provider_response_validated_by_voice_client") is True and v.get("model")=="gemini-3.8-flash-lite-tts" and v.get("voice")=="Kore" and v.get("audio_sha256")==h["actual-kore.wav"]
    and v.get("transcript_sha256")==x["transcript_sha256"] and v.get("reservation_sha256")==h["voice-reservation.json"],"ACTUAL_KORE_EFFECT_REQUIRED")
 req(res.get("account")==account and res.get("slot")==slot and res.get("status")=="reserved-do-not-replay" and res.get("preview_only") is True and res.get("calls")==1 and type(res.get("calls")) is int
    and res.get("run_id")==x["run_id"] and res.get("owner_comment_id")==x["generation_comment_id"] and res.get("reservation_commit")==x["reservation_commit"] and res.get("contract_sha256")==x["contract_sha256"]
    and res.get("transcript_sha256")==x["transcript_sha256"],"ACTUAL_RESERVATION_MISMATCH")
 req(a.get("actual_asr_executed") is True and a.get("speech_presence_verified") is True and a.get("critical_fact_mismatch") is False
    and a.get("audio_sha256")==h["actual-kore.wav"] and a.get("script_sha256")==x["transcript_sha256"],"ACTUAL_SPEECH_OR_FACT_HOLD")
 req(r.get("video_sha256")==h[FILES[0]] and r.get("source_audio_sha256")==h["actual-kore.wav"] and r.get("mixed_audio_sha256")==h["mixed.wav"] and r.get("native_dimensions")==[720,1280] and r.get("fps")==24 and type(r.get("frames")) is int
    and 240<=r["frames"]<=2880 and type(r.get("seconds")) in (int,float) and math.isfinite(r["seconds"]) and abs(r["seconds"]-r["frames"]/24)<.05 and r.get("decoded_full") is True,"ACTUAL_MEDIA_RECEIPT_MISMATCH")
 outputs=obj(st.get("outputs"))
 req(st.get("key")==slot and st.get("stage")=="actual_media_qa" and st.get("status")=="pending" and st.get("content_id")==x["source_identity"] and st.get("contract_sha256")==x["contract_sha256"] and obj(outputs.get("voice_generate")).get("effect_receipt_sha256")==h["provider-response-receipt.json"] and obj(outputs.get("voice_reserve")).get("artifact_sha256")==h["voice-reservation.json"] and all(obj(outputs.get(k)).get("artifact_sha256")==digest for k,digest in (("research",h["source/source-receipt.json"]),("voice_generate",h["actual-kore.wav"]),("actual_asr",h["actual-asr.json"]),("render_final",h[FILES[0]]),("sound_mix",h["mixed.wav"]))) and "publish_send" not in outputs and "verify_permalink" not in outputs,"ACTUAL_GENERATION_STAGE_MISMATCH")
 for k in ("actual-kore.wav","mixed.wav"):
  audio_check(paths[k],r["seconds"])
 probe_video(paths[FILES[0]],r)
 return m,paths[FILES[0]]
def command(args,timeout=120):
 try:return subprocess.check_output(args,stderr=subprocess.DEVNULL,timeout=timeout)
 except Exception:raise Held("LOCAL_MEDIA_OR_GIT_CHECK_FAILED") from None
def audio_check(path,seconds):
 raw=command(["ffmpeg","-v","error","-xerror","-i",str(path),"-map","0:a:0","-ac","1","-ar","16000","-f","s16le","pipe:1"])
 a=array.array("h");a.frombytes(raw)
 if sys.byteorder!="little":a.byteswap()
 req(len(a)>0 and abs(len(a)/16000-seconds)<.20,"AUDIO_DURATION_INVALID")
 rms=math.sqrt(sum(x*x for x in a)/len(a))/32768
 req(rms>=.0025 and sum(abs(x)>327 for x in a)>=8000 and max(abs(x) for x in a)<=32768,"ACTUAL_AUDIO_INAUDIBLE")
def probe_video(path,r):
 info=strict_json(command(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(path)]))
 v=[x for x in info["streams"] if x.get("codec_type")=="video"];a=[x for x in info["streams"] if x.get("codec_type")=="audio"]
 req(len(v)==len(a)==1 and len(info["streams"])==2 and v[0].get("codec_name")=="h264" and a[0].get("codec_name")=="aac" and a[0].get("sample_rate")=="48000" and a[0].get("channels")==1
   and (v[0].get("width"),v[0].get("height"),v[0].get("pix_fmt"),v[0].get("r_frame_rate"))==(720,1280,"yuv420p","24/1")
   and int(v[0].get("nb_frames",0))==r["frames"] and abs(float(info["format"]["duration"])-r["seconds"])<.20,"ACTUAL_VIDEO_INVALID")
 command(["ffmpeg","-v","error","-xerror","-i",str(path),"-f","null","-"])
 audio_check(path,r["seconds"])
def duplicate(account,ledger,x,m):
 req(type(ledger) is dict and ledger.get("version")==1 and isinstance(ledger.get("slots"),dict) and isinstance(ledger.get("used_ids"),list),"ACCOUNT_LEDGER_UNAVAILABLE")
 key=ACCOUNTS[account][3]
 if key in ledger["slots"]:return True
 norm=lambda s:" ".join(s.casefold().split())
 known={norm(x["source_identity"]),norm(x["source_id"])}
 for field in ("canonical_topic","topic"):
  if isinstance(m.get(field),str):known.add(norm(m[field]))
 for alias in m.get("topic_aliases",[]):
  if isinstance(alias,str):known.add(norm(alias))
 if any(isinstance(v,str) and norm(v) in known for v in ledger["used_ids"]):return True
 for entry in ledger["slots"].values():
  req(type(entry) is dict,"ACCOUNT_LEDGER_INVALID")
  hashes=entry.get("asset_sha256");video=x["files_sha256"][FILES[0]]
  if entry.get("approved_asset_sha256")==video or hashes==video or isinstance(hashes,dict) and video in hashes.values() or entry.get("transcript_sha256")==x["transcript_sha256"] or str(entry.get("preview_run_id",""))==x["run_id"]:return True
  for field in ("source_id","source_identity","concept_id","concept_reel_id","content_id","topic","canonical_topic"):
   if isinstance(entry.get(field),str) and norm(entry[field]) in known:return True
 return False
def git(*args,data=None):
 try:return subprocess.check_output(["git",*args],cwd=ROOT,input=data,stderr=subprocess.DEVNULL,timeout=90).decode().strip()
 except Exception:raise Held("GIT_MEDIA_STATE_FAILED") from None
def create_public_media(account,video,x):
 # The sole public artifact is the exact generated MP4 (no voice/model/receipt files).
 ref=f"refs/heads/{ACCOUNTS[account][5]}/2027-01-02-extra-generated-0920"
 req(not git("ls-remote","--heads","origin",ref),"GENERATED_MEDIA_REF_EXISTS_NO_REPLAY")
 blob=git("hash-object","-w",str(video));tree=git("mktree",data=f"100644 blob {blob}\treel.mp4\n".encode())
 commit=git("-c","user.name=JustMockAI publisher","-c","user.email=actions@users.noreply.github.com","commit-tree",tree,"-m","[CF-Pages-Skip] Exact generated extra Reel",data=b"")
 req(ishash(commit,40),"GENERATED_MEDIA_COMMIT_INVALID")
 git("push","--force-with-lease="+ref+":","origin",commit+":"+ref)
 req(git("ls-remote","--heads","origin",ref).split()[:1]==[commit],"GENERATED_MEDIA_REF_UNCERTAIN")
 url=f"https://raw.githubusercontent.com/{REPO}/{commit}/reel.mp4"
 for n in range(4):
  try:
   with request.build_opener(NoRedirect()).open(request.Request(url,method="GET"),timeout=25) as response:
    req(response.status==200 and response.geturl()==url and response.headers.get("Content-Type","").split(";")[0].lower() in ("video/mp4","application/octet-stream"),"GENERATED_PUBLIC_MEDIA_INVALID")
    out=hashlib.sha256();size=0
    for b in iter(lambda:response.read(131072),b""):
     size+=len(b);req(size<=x["video_size"],"GENERATED_PUBLIC_MEDIA_MISMATCH");out.update(b)
    req(size==x["video_size"] and out.hexdigest()==x["files_sha256"][FILES[0]],"GENERATED_PUBLIC_MEDIA_MISMATCH")
   return ref,commit,url
  except error.HTTPError as e:
   if e.code!=404 or n==3:raise Held("GENERATED_PUBLIC_MEDIA_UNAVAILABLE") from None
   time.sleep(3)
 raise Held("GENERATED_PUBLIC_MEDIA_UNAVAILABLE")
@contextmanager
def ephemeral_git_auth(token):
 """Only final publish step receives a Git write token. Git config stays in
 the current process environment, never in repository config or command logs."""
 req(isinstance(token,str) and token and token.strip()==token and not any(c.isspace() for c in token),"GIT_WRITE_TOKEN_REQUIRED")
 req(git("remote","get-url","origin") in ("https://github.com/"+REPO,"https://github.com/"+REPO+".git"),"GIT_ORIGIN_SCOPE")
 names=("GIT_CONFIG_COUNT","GIT_CONFIG_KEY_0","GIT_CONFIG_VALUE_0")
 snapshot={k:os.environ.get(k) for k in names}
 req(snapshot["GIT_CONFIG_COUNT"] in (None,"","0"),"GIT_CONFIG_ALREADY_PRESENT")
 try:
  os.environ.update({"GIT_CONFIG_COUNT":"1","GIT_CONFIG_KEY_0":"http.https://github.com/.extraheader",
    "GIT_CONFIG_VALUE_0":"AUTHORIZATION: basic "+base64.b64encode(("x-access-token:"+token).encode()).decode()})
  yield
 finally:
  for k,v in snapshot.items():
   if v is None:os.environ.pop(k,None)
   else:os.environ[k]=v

def verify_account_and_quota(api,user,actual_username,expected_username):
 req(api.verify()==user and actual_username()==expected_username,"ACCOUNT_ID_MISMATCH")
 # Direct explicit current quota read, before any public media ref/reserve and
 # again before the durable send intent; never infer quota from identity.
 api.verify_quota(user)

def add_used_source(ledger,x):
 for identity in (x["source_id"],x["source_identity"]):
  if identity not in ledger["used_ids"]:ledger["used_ids"].append(identity)

def publish(account,folder):
 event,x=authorize(account);m,video=verify_bundle(account,x,folder)
 token=os.environ.pop("GENERATED_PUBLISH_WRITE_TOKEN","")
 with ephemeral_git_auth(token):return _publish_validated(account,event,x,m,video)

def _publish_validated(account,event,x,m,video):
 issue,user_expected,username,key,branch,_=ACCOUNTS[account]
 if account=="nursing":
  sys.path.insert(0,str(ROOT/"social_carousel"))
  import publisher as p, nursing_brand as brand
  from daily_reel_publisher import reel_bootstrap_confirmed
  from reel_test_publisher import verified_reel_permalink
  user=p.required_nursing_user_id(os.environ.get("IG_USER_ID",""));req(user==user_expected,"ACCOUNT_ID_MISMATCH")
  api=p.Meta(os.environ.get("IG_ACCESS_TOKEN",""),API_VERSION,user)
  def check():verify_account_and_quota(api,user,brand.current_username,username)
  def checkout():p.check_carousel_checkout(p.ROOT)
 else:
  sys.path.insert(0,str(ROOT/"social_exams"));sys.path.insert(1,str(ROOT/"social_carousel"))
  import publish as p
  user=p.configured_exams_user_id();req(user==user_expected,"ACCOUNT_ID_MISMATCH")
  api=p.ExamsMeta(os.environ.get("EXAMS_META_TOKEN",""),API_VERSION,user)
  def check():verify_account_and_quota(api,user,lambda:api.verified_username,username)
  def checkout():p.current_main(p.ROOT)
  verified_reel_permalink=p.verified_reel_permalink
 checkout();req(git("ls-remote","--heads","origin","refs/heads/"+branch).split()[:1],"ACCOUNT_LEDGER_MISSING")
 state=p.State(p.ROOT)
 try:
  if duplicate(account,state.data,x,m):print("Generated extra slot or content already used; no resend.");return
  if account=="nursing":
   req(not p.unresolved_publication(state.data) and all(e.get("status")=="published" for e in state.data["slots"].values()) and reel_bootstrap_confirmed(state.data),"NURSING_LEDGER_RECONCILIATION_REQUIRED")
  check()
  req(authorize(account,initial=False)==(event,x),"OWNER_OR_PIN_CHANGED");checkout()
  ref,commit,url=create_public_media(account,video,x)
  entry={"status":"reserved","content_mode":"concept_reel","kind":"concept_reel","trigger":"owner_approved_actual_generation_extra",
    "owner_comment_id":event[0],"github_run_id":event[1],"workflow_run":event[1],"approved_asset_sha256":x["files_sha256"][FILES[0]],
    "asset_sha256":{"reel.mp4":x["files_sha256"][FILES[0]]},"asset_commit":commit,"asset_ref":ref,
    "preview_run_id":x["run_id"],"generation_artifact_id":x["artifact_id"],"generation_head":x["generation_head"],
    "generation_receipts_sha256":x["files_sha256"],"source_id":x["source_id"],"source_identity":x["source_identity"],"content_id":x["source_identity"],
    "concept_id":x["source_identity"],"concept_reel_id":x["source_identity"],"transcript_sha256":x["transcript_sha256"],
    "canonical_topic":m.get("canonical_topic",m.get("topic",x["source_identity"])),"caption":m["caption"],"source":m["official_url"],
    "model":"gemini-3.8-flash-lite-tts","voice":"Kore","ai_disclosure_requested":True,"nominal_slot":False,"local_date":DAY.isoformat(),
    "generation_slot":account+":2027-01-02:0920:test","permalink_verified":False}
  state.data["slots"][key]=entry;state.save("Reserve exact generated extra Reel "+key)
  checkout();req(authorize(account,initial=False)==(event,x),"OWNER_OR_PIN_CHANGED")
  result=api.call(user+"/media",{"media_type":"REELS","video_url":url,"caption":m["caption"],"share_to_feed":"true","is_ai_generated":"true"},True)
  cid=str(result.get("id",""));req(numeric(cid),"META_CONTAINER_INVALID");api.wait_ready(cid)
  check();checkout();req(authorize(account,initial=False)==(event,x),"OWNER_OR_PIN_CHANGED")
  entry.update(status="publishing",creation_id=cid);state.save("Record exact generated Reel publish intent "+key)
  checkout();req(authorize(account,initial=False)==(event,x),"OWNER_OR_PIN_CHANGED")
  mid=api.publish(user,cid)
  req(numeric(str(mid)),"META_MEDIA_ID_INVALID")
  entry.update(status="published",media_id=mid);add_used_source(state.data,x);state.save("Record confirmed exact generated Reel "+key)
  link=verified_reel_permalink(api,user,mid)
  entry.update(permalink=link,permalink_verified=True,verified_at=dt.datetime.now(UTC).isoformat());state.save("Verify exact generated Reel permalink "+key)
  print("Verified generated Reel:",link,flush=True)
 finally:state.close()
def main():
 try:
  account,mode=sys.argv[1:3];req(account in ACCOUNTS,"ACCOUNT_SCOPE")
  if mode=="--gate":
   _,x=authorize(account)
   with Path(os.environ["GITHUB_OUTPUT"]).open("a") as f:
    f.write("authorized=true\nrun_id="+x["run_id"]+"\nartifact_id="+x["artifact_id"]+"\n")
  elif mode=="--publish":publish(account,Path(sys.argv[3]))
  else:raise Held("EXPLICIT_MODE_REQUIRED")
 except Exception as e:
  s=str(e);print(s if re.fullmatch("[A-Z0-9_]{1,100}",s) else "GENERATED_PUBLISH_HELD",file=sys.stderr);sys.exit(1)
if __name__=="__main__":main()
