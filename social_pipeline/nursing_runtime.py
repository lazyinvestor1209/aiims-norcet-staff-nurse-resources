"""Held Nursing full runtime adapter; no provider or publication activation.
Real research fetches official public listings and exact PDFs at trigger time.
Local synthetic harness is separate; never advances actual shared ASR/media gates.
"""
from __future__ import annotations
from dataclasses import dataclass,asdict
from hashlib import sha256
import datetime as dt
import hmac,io,json,math,re,subprocess,tempfile,unicodedata,wave
from html.parser import HTMLParser
from pathlib import Path
from urllib import request
from urllib.parse import urljoin,urlparse
from zoneinfo import ZoneInfo
import numpy as np
from social_previews.nursing_crpf_20270102 import candidate as crpf
from social_previews.nursing_crpf_20270102.foley import RATE,mix_voice
UTC=dt.timezone.utc;PT=ZoneInfo("America/Los_Angeles");IST=ZoneInfo("Asia/Kolkata")
PROVIDERS_ENABLED=False
OFFICIAL_LISTINGS={"crpf":"https://rect.crpf.gov.in/","aiims":"https://www.aiimsexams.ac.in/landingpage/key-dates",
 "dsssb":"https://dsssb.delhi.gov.in/notifications","hprca":"https://www.hprca.hp.gov.in/",
 "nhm":"https://nhm.gov.in/"}
ALLOWED_HOSTS={urlparse(x).hostname for x in OFFICIAL_LISTINGS.values()}
MAX_HTML=2*1024*1024;FPS=24
class Held(RuntimeError):pass
def canonical(x):return sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str).encode()).hexdigest()
def issha(x):return isinstance(x,str) and re.fullmatch("[a-f0-9]{64}",x) is not None
def filehash(path):
 h=sha256()
 with open(path,"rb") as f:
  for chunk in iter(lambda:f.read(131072),b""):h.update(chunk)
 return h.hexdigest()
@dataclass(frozen=True)
class Listing:
 vendor:str;url:str;status:str;sha256:str|None;leads:tuple
@dataclass(frozen=True)
class Research:
 observed_at:dt.datetime;listings:tuple;crpf_candidate:dict|None;unresolved:tuple;receipt_sha256:str
@dataclass(frozen=True)
class BroaderReview:
 research_receipt_sha256:str;review_receipt_sha256:str;review_artifact:Path;resolved_unresolved:tuple;reviewed_at:dt.datetime
@dataclass(frozen=True)
class LocalScript:
 identity:str;source_sha256:str;template_sha256:str;transcript:str;transcript_sha256:str;scene_plan_sha256:str;mode:str="local_source_pinned_template"
@dataclass(frozen=True)
class VoiceAdmission:
 account:str;project_sha256:str;key_sha256:str;free_tier:bool;remaining:int;provider_day:str;checked_at:dt.datetime
 owner_review_sha256:str;durable_slot:str;contract_sha256:str;transcript_sha256:str;template_sha256:str;source_sha256:str
@dataclass(frozen=True)
class VoiceReservation:
 account:str;project_sha256:str;key_sha256:str;provider_day:str;durable_slot:str;contract_sha256:str;transcript_sha256:str;source_sha256:str;requests:int;receipt_sha256:str;status:str
@dataclass(frozen=True)
class ASR:
 words:tuple;sections:tuple;model_sha256:str;audio_sha256:str;script_sha256:str;receipt_sha256:str;actual_local_asr:bool
@dataclass(frozen=True)
class Timing:
 scene_starts:tuple;frames:int;seconds:float;actual_local_asr:bool;asr_receipt_sha256:str|None;audio_sha256:str|None;script_sha256:str|None
@dataclass(frozen=True)
class AudioBridge:
 normalized_wav:Path;raw_audio_sha256:str;pcm_sha256:str;wav_sha256:str;sample_count:int;sample_rate:int;channels:int
class Links(HTMLParser):
 def __init__(self,url):super().__init__(convert_charrefs=True);self.url=url;self.href=None;self.text=[];self.leads=set()
 def handle_starttag(self,tag,attrs):
  if tag=="a":self.href=dict(attrs).get("href","");self.text=[]
 def handle_data(self,text):
  if self.href:self.text.append(text)
 def handle_endtag(self,tag):
  if tag!="a" or self.href is None:return
  href=urljoin(self.url,self.href);p=urlparse(href);label=" ".join("".join(self.text).split());self.href=None
  if p.scheme=="https" and p.hostname in ALLOWED_HOSTS and not p.username and not p.password and len(href)<500 and re.search(r"norcet|staff.?nurse|nursing.?officer|paramedical|para.?medical|sister.?tutor",label+" "+p.path,re.I):
   self.leads.add((label[:250],href))
class NoRedirect(request.HTTPRedirectHandler):
 def redirect_request(self,*a,**k):raise Held("LISTING_REDIRECT_HELD")
def fetch_html(url):
 if url not in OFFICIAL_LISTINGS.values():raise Held("OFFICIAL_LISTING_NOT_ALLOWLISTED")
 try:
  with request.build_opener(NoRedirect()).open(request.Request(url,headers={"Accept":"text/html","User-Agent":"JustMockAI-source-review/1.0"}),timeout=18) as r:
   if r.status!=200 or r.geturl()!=url or r.headers.get("Content-Type","").split(";")[0].strip().lower()!="text/html":raise Held("LISTING_INVALID")
   data=r.read(MAX_HTML+1)
 except Held:raise
 except Exception:raise Held("LISTING_UNAVAILABLE") from None
 if not data or len(data)>MAX_HTML:raise Held("LISTING_INVALID")
 return data
def research(now,posted_ids,*,fetch_listing=fetch_html,fetch_pdf=crpf.fetch_pdf):
 """Runtime fresh enumeration. Other source leads are not magically verified;
 unresolved findings/JS-only/unavailable sources must be surfaced to selector.
 CRPF listing itself must contain exactly the three reviewed PDFs.
 """
 if now.tzinfo is None or now.utcoffset()!=dt.timedelta(0):raise Held("UTC_CLOCK_REQUIRED")
 listings=[];unresolved=[];raws={};candidate=None
 for vendor,url in OFFICIAL_LISTINGS.items():
  try:
   raw=fetch_listing(url)
   if not isinstance(raw,bytes) or not raw or len(raw)>MAX_HTML:raise Held("LISTING_INVALID")
   p=Links(url);p.feed(raw.decode("utf-8"));p.close();raws[vendor]=raw
   leads=tuple(sorted(p.leads))
   listings.append(Listing(vendor,url,"read",sha256(raw).hexdigest(),leads))
   if vendor!="crpf":
    # Neither bare link text nor missing links proves absence/freshness.
    unresolved.append(vendor+":independent_topic_review_required")
  except Exception:
   listings.append(Listing(vendor,url,"unavailable",None,()))
   unresolved.append(vendor+":listing_unavailable")
 if "crpf" in raws:
  try:candidate=crpf.current_eligible(now,posted_ids,correction_review_passed=True,
                                  fetch=fetch_pdf,listing_fetch=lambda:raws["crpf"])
  except crpf.CandidateError as e:unresolved.append("crpf:"+str(e))
 else:unresolved.append("crpf:source_unavailable")
 receipt=canonical({"observed_at":now.isoformat(),"listings":[asdict(x) for x in listings],"candidate":candidate,"unresolved":unresolved})
 return Research(now,tuple(listings),candidate,tuple(unresolved),receipt)

def research_payload(r):
 return {"observed_at":r.observed_at.isoformat(),"listings":[asdict(x) for x in r.listings],"candidate":r.crpf_candidate,"unresolved":list(r.unresolved)}
def persist_research(r,private_dir):
 if type(r) is not Research or canonical(research_payload(r))!=r.receipt_sha256:raise Held("RESEARCH_RECEIPT_INVALID")
 p=Path(private_dir)/"research.json"
 with p.open("x",encoding="utf-8") as f:json.dump(research_payload(r),f,ensure_ascii=False,sort_keys=True,separators=(",",":"))
 if filehash(p)!=r.receipt_sha256:raise Held("RESEARCH_RECEIPT_READBACK_FAILED")
 return p

def source_for_shared(r,*,research_artifact,broader_review):
 """Real shared typed Source. Caller must separately review unresolved sources.
 Receipt is not invented by this adapter. No assumption no new notices.
 """
 if type(r) is not Research or not r.crpf_candidate:raise Held("NO_VERIFIED_NURSING_CANDIDATE")
 if not isinstance(research_artifact,Path) or research_artifact.name!="research.json" or research_artifact.is_symlink() or not research_artifact.is_file() or research_artifact.stat().st_size>2*1024*1024 or filehash(research_artifact)!=r.receipt_sha256 or canonical(research_payload(r))!=r.receipt_sha256:raise Held("RESEARCH_PERSISTED_RECEIPT_REQUIRED")
 if r.unresolved:
  if (type(broader_review) is not BroaderReview
      or broader_review.research_receipt_sha256!=r.receipt_sha256 or not issha(broader_review.review_receipt_sha256)
      or set(broader_review.resolved_unresolved)!=set(r.unresolved) or not isinstance(broader_review.reviewed_at,dt.datetime)
      or broader_review.reviewed_at.tzinfo is None or not dt.timedelta(0)<=broader_review.reviewed_at-r.observed_at<=dt.timedelta(hours=1)):
   raise Held("BROADER_SOURCE_REVIEW_REQUIRED")
  # Read the exact independently persisted review artefact, not a naked bool.
  # The common runner must control its private artifact directory and reviewer identity.
  p=broader_review.review_artifact
  if not isinstance(p,Path) or p.name!="broader-review.json" or p.is_symlink() or not p.is_file() or p.stat().st_size>65536 or filehash(p)!=broader_review.review_receipt_sha256:
   raise Held("BROADER_SOURCE_REVIEW_ARTIFACT_REQUIRED")
  data=json.loads(p.read_text(encoding="utf-8"))
  if (data.get("research_receipt_sha256")!=r.receipt_sha256 or data.get("reviewed_at")!=broader_review.reviewed_at.isoformat()
      or data.get("review_mode")!="independent_actual_source_review" or not data.get("reviewer_identity")
      or set(data.get("resolved_unresolved",[]))!=set(r.unresolved)
      or type(data.get("source_evidence_sha256")) is not list or not data["source_evidence_sha256"] or not all(issha(x) for x in data["source_evidence_sha256"])):
   raise Held("BROADER_SOURCE_REVIEW_ARTIFACT_INVALID")
 from social_pipeline.stage_machine import Source,digest
 c=r.crpf_candidate
 facts=tuple(k+"="+json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":")) for k,v in sorted(c["facts"].items()))
 return Source("nursing","nursing_recruitment",c["identity"],c["official_url"],r.observed_at,None,facts,
               digest(list(facts)),True,False,90,dt.date.fromisoformat(c["published_at"]),
               dt.datetime.fromisoformat(c["event_at"]).astimezone(UTC))

def write_script(source):
 """Only exact reviewed local template; no arbitrary model instructions/code."""
 from social_pipeline.stage_machine import Source
 m=crpf.manifest()
 if (type(source) is not Source or getattr(source,"account",None)!="nursing" or getattr(source,"identity",None)!=m["identity"] or getattr(source,"source_reviewed",None) is not True):
  raise Held("SCRIPT_SOURCE_NOT_ADMITTED")
 expected=tuple(k+"="+json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":")) for k,v in sorted(m["facts"].items()))
 if source.facts!=expected or source.normalized_content_sha256!=canonical(list(expected)):raise Held("SCRIPT_FACTS_CHANGED")
 return LocalScript(m["identity"],source.normalized_content_sha256,filehash(crpf.ROOT/"manifest.json"),
                    m["transcript"],m["transcript_sha256"],m["scene_plan_sha256"])

def visual_preflight(script,width=1080):
 m,frame,r=crpf.frame_source(width)
 if script.transcript_sha256!=m["transcript_sha256"] or script.scene_plan_sha256!=m["scene_plan_sha256"]:raise Held("SCENE_PLAN_CHANGED")
 hashes=[]
 for i in range(5):
  a,b=frame(i,.16),frame(i,.84);h1=sha256(a.tobytes()).hexdigest();h2=sha256(b.tobytes()).hexdigest()
  if a.size!=(width,width*16//9) or b.size!=a.size or h1==h2:raise Held("NATIVE_MOTION_PREFLIGHT_FAILED")
  hashes.append([h1,h2])
 return {"source_id":m["source_id"],"transcript_sha256":script.transcript_sha256,"scene_plan_sha256":script.scene_plan_sha256,
         "native_dimensions":[width,width*16//9],"native_sample_sha256":canonical(hashes),"renderer":r.get_render,
         "rights_reviewed":True,"actual_visual_reviewed":False,"preflight_only":True},frame

def validate_voice_admission(ad,key,now,script):
 if type(ad) is not VoiceAdmission or ad.account!="nursing" or ad.free_tier is not True or type(ad.remaining) is not int or not 1<=ad.remaining<=10:
  raise Held("VOICE_FREE_PROJECT_PROOF_REQUIRED")
 if now.tzinfo is None or ad.checked_at.tzinfo is None or not dt.timedelta(0)<=now-ad.checked_at<=dt.timedelta(hours=6):
  raise Held("VOICE_QUOTA_PROOF_STALE")
 if ad.provider_day!=now.astimezone(PT).date().isoformat():
  raise Held("VOICE_PROVIDER_DAY_CHANGED")
 reset=dt.datetime.combine(now.astimezone(PT).date()+dt.timedelta(days=1),dt.time(),PT)
 if reset-now<=dt.timedelta(minutes=3):raise Held("VOICE_RESET_BOUNDARY")
 if not all(issha(x) for x in (ad.project_sha256,ad.key_sha256,ad.owner_review_sha256,ad.contract_sha256,ad.transcript_sha256)) or ad.transcript_sha256!=script.transcript_sha256 or ad.template_sha256!=script.template_sha256 or ad.source_sha256!=script.source_sha256:
  raise Held("VOICE_REVIEW_PIN_MISMATCH")
 if not isinstance(key,str) or len(key)<20 or key.strip()!=key or any(c.isspace() for c in key) or not hmac.compare_digest(sha256(key.encode()).hexdigest(),ad.key_sha256):
  raise Held("VOICE_KEY_MAPPING_MISMATCH")
 if not ad.durable_slot.startswith("nursing:"):raise Held("VOICE_SLOT_SCOPE")
 m=crpf.manifest()
 expected_facts=tuple(k+"="+json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":")) for k,v in sorted(m["facts"].items()))
 if script.identity!=m["identity"] or script.source_sha256!=canonical(list(expected_facts)) or script.template_sha256!=filehash(crpf.ROOT/"manifest.json") or script.transcript_sha256!=m["transcript_sha256"] or script.scene_plan_sha256!=m["scene_plan_sha256"] or sha256(script.transcript.encode()).hexdigest()!=m["transcript_sha256"]:raise Held("VOICE_SCRIPT_TEMPLATE_MISMATCH")
 return True
def generate_voice(script,ad,key,now,*,durable_reserve):
 """No provider call possible in held code. Reviewed later activation must
 supply actual CAS/durable per-project reservation that returns True once before
 VoiceClient HTTP POST, not a local boolean or synthetic fixture."""
 if PROVIDERS_ENABLED is not True:raise Held("VOICE_ADAPTER_HELD")
 validate_voice_admission(ad,key,now,script)
 from social_voice.narration import VoiceClient,SpeechPhase
 if not callable(durable_reserve):raise Held("VOICE_DURABLE_RESERVATION_REQUIRED")
 def reserve(n):
  validate_voice_admission(ad,key,dt.datetime.now(UTC),script)
  if n!=1:return False
  receipt=durable_reserve(ad,n)
  return (type(receipt) is VoiceReservation and receipt.account==ad.account and receipt.project_sha256==ad.project_sha256 and receipt.key_sha256==ad.key_sha256 and receipt.provider_day==ad.provider_day and receipt.durable_slot==ad.durable_slot and receipt.contract_sha256==ad.contract_sha256 and receipt.transcript_sha256==ad.transcript_sha256 and receipt.source_sha256==ad.source_sha256 and receipt.requests==1 and receipt.status=="reserved-do-not-replay" and issha(receipt.receipt_sha256))
 client=VoiceClient(key,free_tier_confirmed=True,call_limit=1,reserve_calls=reserve)
 # One whole concept/news TTS request; no retry/fallback.
 audio,=client.generate_many((SpeechPhase(script.transcript,(),"en_hi"),))
 return audio

def normalize_voice(raw,expected_raw_sha,private_dir):
 """Exact provider WAV bytes -> verified mono 48k PCM without speech retiming."""
 if not isinstance(raw,bytes) or not issha(expected_raw_sha) or sha256(raw).hexdigest()!=expected_raw_sha:raise Held("VOICE_RAW_HASH_MISMATCH")
 try:
  with wave.open(io.BytesIO(raw),"rb") as w:
   if w.getnchannels()!=1 or w.getsampwidth()!=2 or w.getframerate()<=0:raise Held("VOICE_WAV_FORMAT_INVALID")
   original_duration=w.getnframes()/w.getframerate()
 except (wave.Error,EOFError):raise Held("VOICE_WAV_FORMAT_INVALID") from None
 if not 50<=original_duration<=60:raise Held("NARRATION_DURATION_REVIEW_REQUIRED")
 out=Path(private_dir)/"normalized.wav"
 if out.exists():raise Held("VOICE_NORMALIZATION_ALREADY_EXISTS")
 try:subprocess.run(["ffmpeg","-v","error","-n","-f","wav","-i","pipe:0","-ac","1","-ar",str(RATE),"-c:a","pcm_s16le",str(out)],input=raw,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=60)
 except Exception:raise Held("VOICE_NORMALIZATION_FAILED") from None
 with wave.open(str(out),"rb") as w:
  if w.getnchannels()!=1 or w.getsampwidth()!=2 or w.getframerate()!=RATE:raise Held("VOICE_PCM_FORMAT_INVALID")
  count=w.getnframes();pcm=w.readframes(count)
 if len(pcm)!=count*2 or abs(count/RATE-original_duration)>.03 or not 50<=count/RATE<=60:raise Held("VOICE_PCM_TIMING_MISMATCH")
 return AudioBridge(out,expected_raw_sha,sha256(pcm).hexdigest(),filehash(out),count,RATE,1)

def read_voice(bridge):
 if type(bridge) is not AudioBridge or bridge.sample_rate!=RATE or bridge.channels!=1 or bridge.normalized_wav.is_symlink() or filehash(bridge.normalized_wav)!=bridge.wav_sha256:raise Held("VOICE_BRIDGE_HASH_MISMATCH")
 with wave.open(str(bridge.normalized_wav),"rb") as w:
  if (w.getnchannels(),w.getsampwidth(),w.getframerate(),w.getnframes())!=(1,2,RATE,bridge.sample_count):raise Held("VOICE_PCM_FORMAT_INVALID")
  pcm=w.readframes(w.getnframes())
 if sha256(pcm).hexdigest()!=bridge.pcm_sha256:raise Held("VOICE_PCM_HASH_MISMATCH")
 v=np.frombuffer(pcm,dtype="<i2").astype(np.float32)/32768
 if len(v)!=bridge.sample_count or float(np.max(np.abs(v)))<.01:raise Held("VOICE_PCM_SILENT")
 return v

def transcribe_local(bridge,script,model_dir,expected_model_lock_sha256,*,aliases=(),expected_aliases_sha256=None):
 """Only shared actual ASR engine, pinned normalized WAV and exact script."""
 read_voice(bridge);m=crpf.manifest()
 if script.transcript_sha256!=m["transcript_sha256"] or sha256(script.transcript.encode()).hexdigest()!=m["transcript_sha256"]:raise Held("ASR_SCRIPT_PIN_MISMATCH")
 try:from social_pipeline.actual_asr import align_audio
 except ImportError:raise Held("SHARED_LOCAL_ASR_UNAVAILABLE") from None
 raw=align_audio(bridge.normalized_wav,bridge.wav_sha256,script.transcript,script.transcript_sha256,model_dir,
                 expected_model_lock_sha256=expected_model_lock_sha256,section_texts=tuple(x["script"] for x in m["sections"]),aliases=aliases,expected_aliases_sha256=expected_aliases_sha256)
 return shared_asr_receipt(raw,bridge,script,expected_model_lock_sha256)

def shared_asr_receipt(raw,bridge,script,expected_model_lock_sha256):
 # The common ASR module supplies exact actual word/section timestamps and
 # source/model/audio/script lock pins; independent human listening follows.
 if type(raw) is not dict or raw.get("audio_sha256")!=bridge.wav_sha256 or raw.get("script_sha256")!=script.transcript_sha256 or type(raw.get("model")) is not dict or raw["model"].get("model_lock_sha256")!=expected_model_lock_sha256 or raw.get("actual_asr_executed") is not True or raw.get("word_timestamps_measured") is not True or raw.get("alignment_passed") is not True or raw.get("human_listening_reviewed") is not False or raw.get("publication_allowed") is not False or not isinstance(raw.get("duration_seconds"),(int,float)) or abs(raw["duration_seconds"]-bridge.sample_count/RATE)>.05:
  raise Held("SHARED_ASR_HASH_MISMATCH")
 words=tuple((str(x["text"]),float(x["start"]),float(x["end"])) for x in raw.get("words",[]))
 sections=tuple((str(x["text"]),float(x["start"]),float(x["end"])) for x in raw.get("sections",[]))
 if not words or len(sections)!=5 or tuple(x[0] for x in sections)!=tuple(x["script"] for x in crpf.manifest()["sections"]):raise Held("SHARED_ASR_SECTIONS_MISMATCH")
 return ASR(words,sections,expected_model_lock_sha256,bridge.wav_sha256,script.transcript_sha256,canonical(raw),True)

def measured_timing(asr,bridge,script,*,audio_review_artifact,audio_review_sha256):
 """Exact shared local ASR sections plus independently persisted listen
 receipt; no approximate or fuzzy word alignment."""
 if type(asr) is not ASR or asr.actual_local_asr is not True or type(bridge) is not AudioBridge or asr.audio_sha256!=bridge.wav_sha256 or asr.script_sha256!=script.transcript_sha256:raise Held("ACTUAL_ASR_REVIEW_REQUIRED")
 read_voice(bridge)
 if not isinstance(audio_review_artifact,Path) or audio_review_artifact.name!="audio-review.json" or audio_review_artifact.is_symlink() or not audio_review_artifact.is_file() or audio_review_artifact.stat().st_size>65536 or filehash(audio_review_artifact)!=audio_review_sha256:raise Held("ACTUAL_AUDIO_REVIEW_ARTIFACT_REQUIRED")
 review=json.loads(audio_review_artifact.read_text())
 if (review.get("review_mode")!="independent_actual_listening" or not review.get("reviewer_identity") or review.get("approved") is not True
     or review.get("audio_sha256")!=bridge.wav_sha256 or review.get("asr_receipt_sha256")!=asr.receipt_sha256 or review.get("script_sha256")!=script.transcript_sha256):raise Held("ACTUAL_AUDIO_REVIEW_PIN_MISMATCH")
 seconds=bridge.sample_count/RATE
 if not 50<=seconds<=60 or len(asr.sections)!=5:raise Held("NARRATION_DURATION_REVIEW_REQUIRED")
 last=0.
 for word,a,b in asr.words:
  if not word or not 0<=a<=b<=seconds+.12 or a<last-.04:raise Held("ACTUAL_ASR_TIMING_INVALID")
  last=b
 expected=tuple(x["script"] for x in crpf.manifest()["sections"]);starts=[0];last=0.
 for j,(text,a,b) in enumerate(asr.sections):
  if text!=expected[j] or not 0<=a<=b<=seconds+.12 or a<last-.04:raise Held("ACTUAL_ASR_SECTION_INVALID")
  if j:starts.append(round(a*FPS))
  last=b
 frames=math.ceil(seconds*FPS)
 if starts!=sorted(set(starts)) or any(b-a<FPS for a,b in zip(starts,starts[1:]+[frames])):raise Held("ASR_SCENE_TIMING_INVALID")
 return Timing(tuple(starts),frames,seconds,True,asr.receipt_sha256,bridge.wav_sha256,script.transcript_sha256)

def _media_run(cmd,timeout=240):
 try:return subprocess.run(cmd,check=True,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,timeout=timeout).stdout
 except Exception:raise Held("MEDIA_PROCESSING_FAILED") from None
def _render(frame,timing,voice,out,width,*,synthetic):
 """Private render; synthetic fixture allowed only in explicit QA harness."""
 if not synthetic and timing.actual_local_asr is not True:raise Held("ACTUAL_ASR_REQUIRED")
 if synthetic and timing.actual_local_asr is True:raise Held("SYNTHETIC_MISLABELED")
 h=width*16//9;out=Path(out);out.mkdir(exist_ok=False);video=out/"native.mp4";wav=out/"mixed.wav"
 total=timing.frames*(RATE//FPS);v=np.asarray(voice,dtype=np.float32)
 if len(v)>total or total-len(v)>RATE//FPS:raise Held("VOICE_TIMELINE_MISMATCH")
 v=np.pad(v,(0,total-len(v)));mixed=mix_voice(v,timing.scene_starts,FPS,crpf.FOLEY_CUE_PLAN)
 with wave.open(str(wav),"wb") as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(RATE);w.writeframes(np.round(mixed*32767).astype("<i2").tobytes())
 proc=subprocess.Popen(["ffmpeg","-v","error","-n","-f","rawvideo","-pix_fmt","rgb24","-s",f"{width}x{h}","-r",str(FPS),"-i","pipe:0","-i",str(wav),"-map","0:v:0","-map","1:a:0","-c:v","libx264","-threads","2","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-b:a","128k","-movflags","+faststart",str(video)],stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 try:
  for i,(a,b) in enumerate(zip(timing.scene_starts,timing.scene_starts[1:]+(timing.frames,))):
   for j in range(a,b):proc.stdin.write(frame(i,(j-a)/max(1,b-a-1)).convert("RGB").tobytes())
  proc.stdin.close()
  if proc.wait(timeout=180):raise Held("NATIVE_ENCODE_FAILED")
 except BaseException:
  if proc.poll() is None:proc.kill();proc.wait()
  raise Held("NATIVE_ENCODE_FAILED") from None
 _media_run(["ffmpeg","-v","error","-xerror","-i",str(video),"-f","null","-"])
 info=json.loads(_media_run(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(video)]))
 vs=[s for s in info["streams"] if s["codec_type"]=="video"];aas=[s for s in info["streams"] if s["codec_type"]=="audio"]
 if len(vs)!=1 or len(aas)!=1 or vs[0]["codec_name"]!="h264" or aas[0]["codec_name"]!="aac" or (vs[0]["width"],vs[0]["height"])!=(width,h) or int(vs[0]["nb_frames"])!=timing.frames or vs[0].get("r_frame_rate")!=f"{FPS}/1" or vs[0].get("pix_fmt")!="yuv420p" or aas[0].get("sample_rate")!=str(RATE) or aas[0].get("channels")!=1 or "mp4" not in info["format"].get("format_name","") or abs(float(info["format"]["duration"])-timing.frames/FPS)>.15 or not 0<video.stat().st_size<=300_000_000:
  raise Held("DECODE_CONTRACT_FAILED")
 decoded_raw=_media_run(["ffmpeg","-v","error","-i",str(video),"-map","0:a:0","-f","s16le","-ac","1","-ar",str(RATE),"pipe:1"])
 decoded=np.frombuffer(decoded_raw,dtype="<i2").astype(np.float32)/32768
 if not len(decoded) or abs(len(decoded)/RATE-timing.frames/FPS)>.15 or float(np.max(np.abs(decoded)))>=.999:raise Held("DECODED_AUDIO_CLIP_OR_TIMING_INVALID")
 receipt={"video_sha256":filehash(video),"mixed_audio_sha256":filehash(wav),"decoded_audio_sha256":sha256(decoded_raw).hexdigest(),"decoded_audio_peak":float(np.max(np.abs(decoded))),"actual_asr_receipt_sha256":timing.asr_receipt_sha256,"actual_voice_wav_sha256":timing.audio_sha256,"script_sha256":timing.script_sha256,"native_dimensions":[width,h],"native_frames":timing.frames,
          "native_fps":FPS,"seconds":timing.frames/FPS,"scene_starts":timing.scene_starts,"peak":float(np.max(np.abs(mixed))),
          "full_decode":True,"synthetic_fixture":synthetic,"actual_visual_reviewed":False,"actual_audio_reviewed":False,
          "publication_admitted":False}
 (out/"receipt.json").write_text(json.dumps(receipt,indent=2)+"\n")
 return receipt

def caption_for_frame(im,asr,seconds):
 """Display only words from actual local timestamps; no guessed script text."""
 from PIL import ImageDraw,ImageFont,features
 if not features.check("raqm"):raise Held("HINDI_CAPTION_SHAPING_UNAVAILABLE")
 active=[(j,x) for j,x in enumerate(asr.words) if x[1]<=seconds<x[2]+.10]
 if not active:return im
 j,_=active[-1];k=j
 while k>0 and j-k<4 and asr.words[j][1]-asr.words[k-1][1]<=1.8:k-=1
 text=" ".join(x[0] for x in asr.words[k:j+1]);d=ImageDraw.Draw(im,"RGBA")
 w,h=im.size;size=43
 from functools import lru_cache
 @lru_cache(None)
 def font(px,dev):
  path="/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf" if dev else "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
  return ImageFont.truetype(path,px,layout_engine=ImageFont.Layout.RAQM)
 runs=[(m.group(),bool(re.search("[\\u0900-\\u097f]",m.group()))) for m in re.finditer("[\\u0900-\\u097f]+|[^\\u0900-\\u097f]+",text)]
 def width(px):return sum(d.textlength(t,font=font(px,v)) for t,v in runs)
 while size>26 and width(size)>w-160:size-=1
 if width(size)>w-160:raise Held("CAPTION_OVERFLOW_REVIEW_REQUIRED")
 x=(w-width(size))/2;y=round(h*.865)
 d.rounded_rectangle((round(x-22),y-size-14,round(x+width(size)+22),y+14),radius=16,fill=(8,20,28,195))
 for t,v in runs:d.text((x,y),t,font=font(size,v),anchor="ls",fill=(245,250,250,255));x+=d.textlength(t,font=font(size,v))
 return im

def render_actual(frame,timing,bridge,out,asr):
 if not timing.actual_local_asr or type(asr) is not ASR or asr.actual_local_asr is not True or timing.asr_receipt_sha256!=asr.receipt_sha256 or timing.audio_sha256!=bridge.wav_sha256 or timing.script_sha256!=asr.script_sha256:raise Held("ACTUAL_ASR_REQUIRED")
 voice=read_voice(bridge)
 def captioned(i,p):
  start=timing.scene_starts[i];end=(timing.scene_starts[1:]+(timing.frames,))[i]
  j=start+round(p*max(1,end-start-1))
  return caption_for_frame(frame(i,p),asr,j/FPS)
 return _render(captioned,timing,voice,out,1080,synthetic=False)
def synthetic_render_fixture(frame,out,width=360):
 """Short deterministic non-musical lab tone/fixture; not speech, not ASR,
 not a completed shared stage, not a deliverable Reel."""
 starts=(0,12,24,36,48);frames=60;seconds=frames/FPS
 t=np.arange(round(seconds*RATE))/RATE;voice=(.015*np.sin(2*np.pi*220*t)).astype(np.float32)
 return _render(frame,Timing(starts,frames,seconds,False,None,None,None),voice,out,width,synthetic=True)
