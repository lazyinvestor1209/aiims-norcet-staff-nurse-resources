"""Held independent generation preview runner. No Instagram publisher.

Owner-selected source inspection starts live read-only research and renders
fresh native representative frames from reviewed source candidates. Full Kore
preview requires separately admitted exact free-project/receipt/ASR adapters.
Synthetic fixtures are isolated, never production review evidence.
"""
import argparse,datetime as dt,hashlib,hmac,importlib,json,os,re,subprocess,sys,tempfile,wave
from pathlib import Path
from urllib import request
from zoneinfo import ZoneInfo
from PIL import Image,ImageDraw,ImageFont
from social_voice.narration import VoiceClient,SpeechPhase,MODEL,VOICE
from social_pipeline.stage_machine import Source,choose_source,digest,Store,ScriptAdmission,slot,STAGES,SIDE_EFFECTS
UTC=dt.timezone.utc
IST=ZoneInfo("Asia/Kolkata")
ROOT=Path(__file__).resolve().parents[1]
REPO="lazyinvestor1209/aiims-norcet-staff-nurse-resources"
ADAPTERS={
 "exams":"social_previews.exams_ibps_20270102.candidate",
 "nursing":"social_previews.nursing_crpf_20270102.candidate",
}
FALLBACKS={"exams":"social_previews.exams_rain_shadow_20270102.candidate",
           "nursing":"social_previews.nursing_glove_hygiene_evergreen.candidate"}
# Distinguish official-source outage from no news, stale facts, new corrections,
# malformed content, missing review, duplicate identity or unauthorized scope.
def source_availability_error(reason):
    return bool(re.fullmatch(r"(?:IBPS_SOURCE|CRPF_(?:LISTING|PDF|SOURCE))_(?:UNAVAILABLE|NETWORK_UNAVAILABLE|TIMEOUT|DNS_TEMPORARY|TLS_UNVERIFIED|TLS_OR_PROTOCOL_INVALID|HTTP_(?:403|429|500|502|503|504)|DNS|TLS|NETWORK)",reason))
def select_runtime_candidate(account,now,used):
    try:mod=importlib.import_module(ADAPTERS[account])
    except ImportError:raise Held("SOURCE_ADAPTER_NOT_MERGED") from None
    attempts=[]
    try:source=mod.current_eligible(now,tuple(used),correction_review_passed=True)
    except mod.CandidateError as exc:
        reason=str(exc)
        if not source_availability_error(reason):raise
        attempts.append({"adapter":ADAPTERS[account],"result":"source_unavailable","reason":reason})
        try:mod=importlib.import_module(FALLBACKS[account])
        except ImportError:raise Held("EVERGREEN_ADAPTER_NOT_MERGED") from None
        if account=="nursing":
            req(reason in mod.FRESH_UNAVAILABLE,"EVERGREEN_OUTAGE_REASON_NOT_ADMITTED")
            source=mod.current_eligible(now,tuple(used),correction_review_passed=True,fresh_research_failure=reason)
        else:source=mod.current_eligible(now,tuple(used),correction_review_passed=True)
        req(source.get("category")==("exam_concept" if account=="exams" else "nursing_concept"),"EVERGREEN_WRONG_SCOPE")
        attempts.append({"adapter":FALLBACKS[account],"result":"evergreen_due_to_unavailable","no_news_absence_claim":True})
    else:attempts.append({"adapter":ADAPTERS[account],"result":"verified_fresh_candidate"})
    return mod,source,attempts
LEDGER={"exams":"sarkaripe-exams-publisher-state","nursing":"sarkaripe-social-publisher-state"}
LIVE_PREVIEW_ENABLED=False
class Held(RuntimeError):pass
def req(flag,reason):
    if not flag:raise Held(reason)
def sha_bytes(b):return hashlib.sha256(b).hexdigest()
def sha_file(p):
    h=hashlib.sha256()
    with Path(p).open("rb") as r:
        for chunk in iter(lambda:r.read(1048576),b""):h.update(chunk)
    return h.hexdigest()
def json_bytes(x):return (json.dumps(x,sort_keys=True,ensure_ascii=False,default=str)+"\n").encode("utf-8")
def write_json(p,x):
    p.write_bytes(json_bytes(x));return sha_file(p)
def git(*args):
    try:return subprocess.check_output(["git",*args],cwd=ROOT,stderr=subprocess.DEVNULL,timeout=60).decode().strip()
    except Exception:raise Held("GIT_STATE_READ_UNAVAILABLE") from None
class NoRedirect(request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):raise Held("ACCOUNT_SOURCE_REDIRECT_HELD")
def gh_get(path,token,raw=False):
    req(isinstance(token,str) and token,"ACCOUNT_READ_TOKEN_REQUIRED")
    req(path.startswith("/repos/"+REPO+"/"),"ACCOUNT_API_PATH_REJECTED")
    try:
        with request.build_opener(NoRedirect()).open(request.Request("https://api.github.com"+path,
            headers={"Authorization":"Bearer "+token,"Accept":"application/vnd.github.raw+json" if raw else "application/vnd.github+json",
            "User-Agent":"JustMockAI-source-preview"}),timeout=30) as r:
            req(r.status==200,"ACCOUNT_STATE_RESPONSE_INVALID");data=r.read(5*1024*1024+1)
        req(len(data)<=5*1024*1024,"ACCOUNT_LEDGER_OVERSIZE")
        return json.loads(data)
    except Held:raise
    except Exception:raise Held("ACCOUNT_LEDGER_READ_HELD") from None
def read_ledger(account,token):
    """Read exact immutable state and verify branch tip unchanged. No writes."""
    branch=LEDGER[account]
    def tip():
        obj=gh_get(f"/repos/{REPO}/git/ref/heads/{branch}",token)
        sha=obj.get("object",{}).get("sha")
        req(obj.get("ref")=="refs/heads/"+branch and isinstance(sha,str) and re.fullmatch("[a-f0-9]{40}",sha),
            "ACCOUNT_LEDGER_REF_UNAVAILABLE")
        return sha
    commit=tip();data=gh_get(f"/repos/{REPO}/contents/ledger.json?ref={commit}",token,raw=True)
    req(tip()==commit and isinstance(data.get("slots"),dict) and isinstance(data.get("used_ids"),list),"ACCOUNT_LEDGER_DRIFT")
    used=set(data["used_ids"])
    for slot,entry in data["slots"].items():
        req(isinstance(entry,dict),"ACCOUNT_LEDGER_SCHEMA")
        for name in ("source_id","content_id","concept_id","concept_reel_id"):
            value=entry.get(name)
            if isinstance(value,str):used.add(value)
    req(all(isinstance(x,str) for x in used),"ACCOUNT_LEDGER_IDS_INVALID")
    return commit,used,data
def require_test_due(now):
    due=dt.datetime(2027,1,2,9,20,tzinfo=IST)
    req(now.tzinfo is not None and due<=now.astimezone(IST) and now.astimezone(IST).date()==due.date(),"SOURCE_PREVIEW_NOT_DUE_OR_EXPIRED")

def require_unchanged_ledger(account,token,commit,used):
    fresh_commit,fresh_used,_=read_ledger(account,token)
    req(fresh_commit==commit and fresh_used==used,"ACCOUNT_LEDGER_DRIFT_AFTER_RENDER")

def _topic_norm(x):
    return " ".join(re.findall(r"[^\W_]+",str(x).casefold(),flags=re.UNICODE))
def assert_topic_unused(m,ledger,used):
    # Exact canonical content, topic and source aliases are different from
    # broad subject labels. Unknown historical aliases for this topic hold.
    aliases=tuple(m.get("topic_aliases",()))
    identifiers=(m["identity"],m["source_id"],m.get("canonical_topic"),m.get("normalized_content_sha256"),m.get("transcript_sha256"))
    target={_topic_norm(x) for x in identifiers+aliases if x}
    req(not set(identifiers).intersection(used),"SOURCE_ALREADY_USED")
    for k,row in ledger.get("slots",{}).items():
        fields=("identity","source_id","content_id","concept_id","concept_reel_id","topic","title","canonical_topic","normalized_content_sha256","transcript_sha256","source","topics","questions")
        observed=[]
        for fld in fields:
            v=row.get(fld)
            if isinstance(v,str):observed.append(v)
            elif isinstance(v,list):observed.extend(x for x in v if isinstance(x,str))
        normalized={_topic_norm(x) for x in observed}
        req(not any(a==b or (len(a.split())>=2 and (" "+a+" ") in (" "+b+" ")) for a in target for b in normalized),"TOPIC_ALREADY_USED")
        if m.get("canonical_topic")=="western-ghats-rain-shadow" and "indian geography" in normalized:
            # Exact historical Dec29 carousel questions independently read:
            # Khasi Hills, Peninsular Plateau, Shipki La; none teaches the
            # rain-shadow mechanism. Any other broad historical geography
            # alias with unresolved objective requires separate review.
            req(k=="2026-12-29-0001" and set(row.get("questions",()))=={"gk-geography-7","gk-geography-8","gk-geography-9"},
                "HISTORICAL_TOPIC_ALIAS_REVIEW_REQUIRED")
def source_preview(account,now,out,token,*,correction_review_passed=False):
    req(account in ADAPTERS and out.is_dir(),"ACCOUNT_SCOPE")
    req(correction_review_passed is True,"CORRECTION_REVIEW_REQUIRED")
    require_test_due(now)
    commit,used,ledger=read_ledger(account,token)
    mod,source,attempts=select_runtime_candidate(account,now,used)
    m,frame,renderer=mod.frame_source(720)
    assert_topic_unused(m,ledger,used)
    req(m["identity"] not in used and m["source_id"] not in used and source["identity"]==m["identity"],
        "SOURCE_ALREADY_USED")
    facts=m["facts"];facts=tuple(facts if isinstance(facts,list) else [k+": "+json.dumps(v,ensure_ascii=False,sort_keys=True) for k,v in sorted(facts.items())])
    raw_pub=source.get("published_date_ist") or source.get("published_at")
    pub=dt.date.fromisoformat(str(raw_pub)[:10]) if raw_pub else None
    event=dt.datetime.fromisoformat(source["event_at"]).astimezone(UTC) if source.get("event_at") else None
    category=source["category"] if source["category"] in ("exam_concept","nursing_concept") else "banking" if account=="exams" else "nursing_recruitment"
    s=Source(account,category,m["identity"],m["official_url"],
      now.astimezone(UTC),None,facts,digest(list(facts)),True,False,90,pub,event)
    selected=choose_source(account,now.astimezone(UTC),(s,),used_ids=tuple(used))
    # Current candidate registry is bounded; broad discovery adapter and
    # competition/corrigendum review must be completed for production.
    rec={"scope":"repeatable current-source review, not final video or publication admission","account":account,"source":source,
         "stage_source":selected.__dict__,"source_attempts":attempts,"manifest_sha256":sha_bytes(json_bytes(m)),"ledger_commit":commit,
         "transcript_sha256":sha_bytes(m["transcript"].encode()),"source_identity":m["identity"],"publish_authorized":False}
    source_sha=write_json(out/"source-receipt.json",rec)
    manifest_raw=(mod.ROOT/"manifest.json").read_bytes();req(json.loads(manifest_raw)==m,"TEMPLATE_MANIFEST_BYTES_MISMATCH")
    (out/"manifest.json").write_bytes(manifest_raw);template_sha=sha_file(out/"manifest.json")
    # An actual runner-local reference chain, never shared production ledger.
    contract=digest([sha_file(Path(__file__)),sha_file(ROOT/"social_pipeline/stage_machine.py"),template_sha])
    key=slot(account,now.astimezone(IST).date(),9,20,test=True)
    state=Store(out/"preview-state.sqlite")
    def claim(**kw):
        return state.claim(key,"source-preview",dt.datetime.now(UTC),expected_contract_sha256=contract,**kw)
    state.start(key,now,contract_sha256=contract,owner_authorized_test=True)
    state.complete(claim(),dt.datetime.now(UTC),source_sha)
    state.complete(claim(),dt.datetime.now(UTC),source_sha,source=selected)
    admission=ScriptAdmission(key,contract,selected.identity,selected.normalized_content_sha256,source_sha,
        "local_template",template_sha,rec["transcript_sha256"],None,None,None)
    sr=claim(script_admission=admission)
    state.complete(sr,dt.datetime.now(UTC),state.summary(key)["script_admission_sha256"])
    state.complete(claim(script_admission=admission),dt.datetime.now(UTC),rec["transcript_sha256"])
    state.complete(claim(),dt.datetime.now(UTC),m["scene_plan_sha256"])
    render_claim=claim()
    for i in range(len(m["sections"])):
        im=frame(i,.50);req(im.size==(720,1280),"NATIVE_VISUAL_FRAME_REQUIRED")
        im.save(out/f"scene-{i+1}.png")
    vs=write_json(out/"visual-preflight.json",{"native_px":[720,1280],"frame_hashes":[sha_file(out/f"scene-{i+1}.png") for i in range(len(m["sections"]))],
        "visual_review_required":True,"voice":False,"asr":False,"provider_called":False,"publish_authorized":False})
    state.complete(render_claim,dt.datetime.now(UTC),vs)
    # Successful artifact is not eligible if state advanced while frames rendered.
    require_unchanged_ledger(account,token,commit,used)
    summary=state.summary(key);state.close()
    write_json(out/"stage-summary.json",summary)
    return m,frame,rec
from dataclasses import dataclass
@dataclass(frozen=True)
class VoiceProof:
    account:str
    project_sha256:str
    key_sha256:str
    free_tier:bool
    remaining:int
    provider_day:str
    checked_at:dt.datetime
    owner_review_sha256:str
    contract_sha256:str
    transcript_sha256:str
    durable_slot:str
    model_lock_sha256:str
    owner_one_attempt_unknown_quota:bool=False

def validate_voice_proof(proof,account,key,m,now):
    from zoneinfo import ZoneInfo
    pt=ZoneInfo("America/Los_Angeles")
    req(type(proof) is VoiceProof and proof.account==account and proof.free_tier is True
        and ((type(proof.remaining) is int and 1<=proof.remaining<=10) or (proof.remaining=='unknown' and proof.owner_one_attempt_unknown_quota is True)) and proof.checked_at.tzinfo is not None
        and dt.timedelta(0)<=now-proof.checked_at<=dt.timedelta(hours=6)
        and proof.provider_day==now.astimezone(pt).date().isoformat()
        and all(isinstance(x,str) and re.fullmatch("[a-f0-9]{64}",x) for x in
          (proof.project_sha256,proof.key_sha256,proof.owner_review_sha256,proof.contract_sha256,
           proof.transcript_sha256,proof.model_lock_sha256))
        and proof.transcript_sha256==sha_bytes(m["transcript"].encode()) and proof.durable_slot.startswith(account+":")
        and isinstance(key,str) and bool(key) and key.strip()==key and not any(ord(c)<32 or ord(c)==127 for c in key) and hmac.compare_digest(sha_bytes(key.encode()),proof.key_sha256),
        "VOICE_PROJECT_OR_QUOTA_PROOF_REQUIRED")
    reset=dt.datetime.combine(now.astimezone(pt).date()+dt.timedelta(days=1),dt.time(),pt).astimezone(UTC)
    req(reset-now>dt.timedelta(minutes=3),"VOICE_PROVIDER_RESET_BOUNDARY")
    return True
def _render_aligned(frame,m,asr,out,wav,*,width=1080):
    """Actual final native rendered frame timing from strict local ASR sections.
    Technical encode verification is NOT independent human listening/admission.
    """
    import math,numpy as np
    from PIL import ImageFont,ImageDraw,features
    from social_motion.cinematic_mix import Cue,synth,RATE
    req(asr.get("actual_asr_executed") is True and asr.get("speech_presence_verified") is True and asr.get("audio_sha256")==sha_file(wav) and
        asr.get("critical_fact_mismatch") is not True and asr.get("critical_mismatch") is not True,"ACTUAL_AUDIO_OR_FACT_HOLD")
    warnings=[];full=asr.get("alignment_passed") is True
    sections=asr.get("sections",()) if full else ()
    # Only the local ASR adapter's exact measured high-confidence phrases may become captions.
    phrases=asr.get("verified_phrases",())
    if not full:warnings.append("ASR_PARTIAL_OR_UNMATCHED_CAPTIONS_OMITTED")
    fps=24
    pcm=out/"voice-48k.wav"
    subprocess.run(["ffmpeg","-v","error","-n","-i",str(wav),"-ar","48000","-ac","1","-c:a","pcm_s16le",str(pcm)],check=True,timeout=90)
    with wave.open(str(pcm),"rb") as r:
        req(r.getframerate()==RATE and r.getnchannels()==1 and r.getsampwidth()==2,"VOICE_PCM_FORMAT")
        voice=np.frombuffer(r.readframes(r.getnframes()),dtype="<i2").astype(np.float32)/32768
    duration=len(voice)/RATE;count=math.ceil(duration*fps)
    req(10<=duration<=120 and float(np.sqrt(np.mean(voice**2)))>=.003 and np.count_nonzero(np.abs(voice)>.01)>=RATE//2,"AUDIO_EMPTY_BROKEN_OR_INAUDIBLE")
    if not 45<=duration<=65:warnings.append("DURATION_OUTSIDE_CREATOR_TARGET")
    starts=[0]+[round(float(s["start"])*fps) for s in sections[1:]] if len(sections)==len(m["sections"]) else []
    mode="measured_asr_sections"
    if not starts or starts!=sorted(set(starts)) or starts[-1]>=count or not all(b-a>=fps for a,b in zip(starts,starts[1:]+[count])):
        # Honest visual pacing estimate, not an invented word/phrase timestamp.
        weights=[len(s["script"].split()) for s in m["sections"]];total_weight=sum(weights)
        req(total_weight>0 and min(weights)>0,"REVIEWED_SCENE_SCRIPT_REQUIRED")
        starts=[0]+[round(count*sum(weights[:i])/total_weight) for i in range(1,len(weights))]
        mode="approximate_script_weighted_visual_pacing";warnings.append("SCENE_PACING_APPROXIMATE_NOT_CAPTION_TIMINGS")
    req(starts==sorted(set(starts)) and starts[-1]<count,"VISUAL_SCENE_TIMING_INVALID")
    # Original nonmusic cue underlay, low and speech-aware, never overwrite voice.
    # Protect privacy and clinical warning narration; cue follows visual beat.
    total=count*(RATE//fps);v=np.pad(voice,(0,total-len(voice)))
    peak=float(np.max(np.abs(v)))
    if peak>.92:
        v*=.92/peak;warnings.append("VOICE_PEAK_NORMALIZED_FOR_HEADROOM")
    fx=np.zeros_like(v);cues=[]
    for i,start in enumerate(starts):
        label=str(m["sections"][i].get("title","")).casefold()
        if any(word in label for word in ("private","warning","dirty to clean","symptoms","caution")):continue
        kind="whoosh" if i==1 else "metal_clink" if any(x in label for x in ("calendar","checkmark","notice")) else "pop"
        cue=Cue(kind,start/fps+.08,.18,-27,0,67+i,
                "visual beat: "+str(m["sections"][i].get("title","scene reveal"))[:90])
        y=np.asarray(synth(cue),dtype=np.float32);at=round(cue.start*RATE)
        if at+len(y)>len(v):continue
        rms=float(np.sqrt(np.mean(v[at:at+len(y)]**2)));gain=.20 if rms>.025 else .55
        fx[at:at+len(y)]+=y*gain;cues.append({"at":cue.start,"kind":cue.kind,"gain":gain,"scene":i})
    if not cues:warnings.append("CUES_OMITTED_FOR_REVIEWED_SPEECH_PROTECTION")
    headroom=.98;gain=1.
    positive=fx>0;negative=fx<0
    if np.any(positive):gain=min(gain,float(np.min((headroom-v[positive])/fx[positive])))
    if np.any(negative):gain=min(gain,float(np.min((-headroom-v[negative])/fx[negative])))
    mixed=v+fx*max(0,min(1,gain));mix=out/"mixed.wav"
    with wave.open(str(mix),"wb") as w:
        w.setnchannels(1);w.setsampwidth(2);w.setframerate(RATE);w.writeframes(np.round(mixed*32767).astype("<i2").tobytes())
    h=width*16//9
    font_path="/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf"
    if not features.check("raqm") or not Path(font_path).is_file():
        phrases=();warnings.append("CAPTIONS_UNAVAILABLE_SHAPING_FONT")
    from functools import lru_cache
    @lru_cache(None)
    def font(px):return ImageFont.truetype(font_path,px,layout_engine=ImageFont.Layout.RAQM)
    def caption(im,t):
        active=next((x for x in phrases if float(x["start"])<=t<float(x["end"])+.08),None)
        if not active:return im
        text=active["text"];d=ImageDraw.Draw(im,"RGBA");size=round(width*.047)
        while size>=round(width*.030) and d.textlength(text,font=font(size))>width*.9:size-=1
        if d.textlength(text,font=font(size))>width*.90:
            if "LONG_CAPTION_OMITTED" not in warnings:warnings.append("LONG_CAPTION_OMITTED")
            return im
        ww=d.textlength(text,font=font(size));y=round(h*.855);x=(width-ww)/2
        d.rounded_rectangle((round(x-12),y-size-9,round(x+ww+12),y+12),radius=12,fill=(9,19,28,210))
        # Highlight actual first spoken token (short purposeful color accent).
        first=text.split()[0];rest=text[len(first):]
        d.text((x,y),first,font=font(size),anchor="ls",fill=(119,239,206,255))
        d.text((x+d.textlength(first,font=font(size)),y),rest,font=font(size),anchor="ls",fill=(242,247,250,255))
        return im
    video=out/"narrated-native-REVIEW.mp4"
    proc=subprocess.Popen(["ffmpeg","-v","error","-n","-f","rawvideo","-pix_fmt","rgb24","-s",f"{width}x{h}","-r",str(fps),"-i","pipe:0",
        "-i",str(mix),"-map","0:v:0","-map","1:a:0","-c:v","libx264","-threads","2","-preset","veryfast","-crf","20",
        "-pix_fmt","yuv420p","-c:a","aac","-b:a","128k","-movflags","+faststart",str(video)],
        stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        for i,(a,b) in enumerate(zip(starts,starts[1:]+[count])):
            for j in range(a,b):
                im=frame(i,(j-a)/max(1,b-a-1));req(im.size==(width,h),"NATIVE_FRAME_MISMATCH")
                proc.stdin.write(caption(im,j/fps).convert("RGB").tobytes())
        proc.stdin.close();req(proc.wait(timeout=180)==0,"NATIVE_ENCODE_FAILED")
    except BaseException:
        if proc.poll() is None:proc.kill();proc.wait()
        raise
    subprocess.run(["ffmpeg","-v","error","-xerror","-i",str(video),"-f","null","-"],check=True,timeout=180)
    p=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(video)],timeout=30))
    vs=[s for s in p["streams"] if s["codec_type"]=="video"];aus=[s for s in p["streams"] if s["codec_type"]=="audio"]
    req(len(vs)==len(aus)==1 and vs[0]["codec_name"]=="h264" and aus[0]["codec_name"]=="aac"
        and (vs[0]["width"],vs[0]["height"],int(vs[0]["nb_frames"]))==(width,h,count),"FINAL_MEDIA_CONTRACT")
    receipt={"video_sha256":sha_file(video),"source_audio_sha256":sha_file(wav),"mixed_audio_sha256":sha_file(mix),
        "native_dimensions":[width,h],"frames":count,"fps":fps,"seconds":count/fps,"scene_starts":starts,"sound_cues":cues,
        "actual_asr_aligned":full,"scene_timing_mode":mode,"quality_warnings":warnings,"actual_captions_from_measured_phrases":bool(phrases),"decoded_full":True,"actual_audio_listened":False,"actual_visual_reviewed":False,
        "source_and_disclosure_review_required":True,"publish_authorized":False}
    write_json(out/"media-receipt.json",receipt);return receipt
def preview_one_call(account,m,frame,out,*,api_key,proof,reserve_calls,asr_model_dir,aliases=(),aliases_sha=None):
    """Future real generation adapter; source and preflight run before voice.
    Strict actual ASR→native final render→review. Never publishes.
    """
    req(LIVE_PREVIEW_ENABLED is True,"LIVE_PREVIEW_NOT_ADMITTED")
    from social_pipeline import actual_asr
    validate_voice_proof(proof,account,api_key,m,dt.datetime.now(UTC))
    actual_asr.preflight_model(asr_model_dir,proof.model_lock_sha256)
    req(callable(reserve_calls),"DURABLE_FREE_TIER_RESERVATION_REQUIRED")
    def reserve(n):
        validate_voice_proof(proof,account,api_key,m,dt.datetime.now(UTC))
        return n==1 and reserve_calls(proof,n) is True
    client=VoiceClient(api_key,free_tier_confirmed=True,reserve_calls=reserve,call_limit=1)
    raw,=client.generate_many((SpeechPhase(m["transcript"],(),language="en_hi"),))
    wav=out/"actual-kore.wav"
    with wav.open("xb") as f:f.write(raw)
    receipt=actual_asr.align_audio(wav,sha_file(wav),m["transcript"],proof.transcript_sha256,asr_model_dir,
         expected_model_lock_sha256=proof.model_lock_sha256,section_texts=tuple(s["script"] for s in m["sections"]),
         aliases=aliases,expected_aliases_sha256=aliases_sha)
    write_json(out/"actual-asr.json",receipt)
    return _render_aligned(frame,m,receipt,out,wav,width=720)
def dry_run(out):
    # Distinct offline fixture path, no actual source, Kore, ASR, or publish.
    im=Image.new("RGB",(720,1280),(14,30,49));d=ImageDraw.Draw(im)
    d.rectangle((90,230,630,920),outline=(90,210,180),width=6)
    im.save(out/"fixture-frame.png")
    # Exercise whole state chain with fictional local test artifacts only in
    # isolated local database; no real source/provider token or review evidence.
    now=dt.datetime(2027,1,2,4,tzinfo=UTC);key=slot("exams",dt.date(2027,1,2),6)
    contract="c"*64;state=Store(out/"synthetic-only.sqlite");state.start(key,now,contract_sha256=contract)
    facts=("fixture fact only",);source=Source("exams","exam_concept","synthetic-fixture","https://ncert.nic.in",now,None,facts,digest(list(facts)),True)
    for stage in STAGES:
        summary=state.summary(key);kw={}
        if stage in ("script_reserve","script"):
            kw["script_admission"]=ScriptAdmission(key,contract,source.identity,source.normalized_content_sha256,
                summary["outputs"]["source_review"]["artifact_sha256"],"local_template","f"*64,"e"*64,None,None,None)
        claim=state.claim(key,"synthetic-only",now,expected_contract_sha256=contract,side_effect_authorized=True,**kw)
        art=state.summary(key)["script_admission_sha256"] if stage=="script_reserve" else "e"*64 if stage=="script" else "a"*64
        state.complete(claim,now,art,source=source if stage=="source_review" else None,
            actual_review=True,effect_receipt="b"*64 if stage in SIDE_EFFECTS and stage!="script" else None)
    summary=state.summary(key);state.close()
    write_json(out/"fixture.json",{"synthetic_fixture_only":True,"actual_source":False,"actual_voice":False,
        "actual_asr":False,"publish_authorized":False,"simulated_stage_count":len(summary["outputs"]),"frame_sha256":sha_file(out/"fixture-frame.png")})
def main():
    p=argparse.ArgumentParser();p.add_argument("--mode",choices=("dry-run","source-preview"),required=True)
    p.add_argument("--account",choices=tuple(ADAPTERS),required=True);p.add_argument("--out",type=Path,required=True)
    p.add_argument("--correction-review",action="store_true")
    a=p.parse_args()
    try:
        if a.mode=="source-preview":require_test_due(dt.datetime.now(UTC))
        a.out.mkdir(exist_ok=False)
        if a.mode=="dry-run":dry_run(a.out)
        else:source_preview(a.account,dt.datetime.now(UTC),a.out,os.environ.get("PIPELINE_READ_TOKEN",""),correction_review_passed=a.correction_review)
        print("Held generation preview complete; no publication.")
    except (Held,ValueError,RuntimeError) as exc:
        # Safe category only: no provider response or credentials in errors.
        reason=str(exc);print(reason if re.fullmatch("[A-Z0-9_]{1,100}",reason) else "PREVIEW_HELD",file=sys.stderr);sys.exit(1)
if __name__=="__main__":main()
