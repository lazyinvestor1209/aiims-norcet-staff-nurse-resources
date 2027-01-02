"""Actual single Kore call and native reviewed final media, no Meta."""
import base64,datetime as dt,hashlib,importlib,json,os,re,subprocess,sys,wave
from pathlib import Path
from social_pipeline import recurring_voice_continuation as c,recurring_source_release as s
from social_pipeline.remote_slot_journal import Journal,STAGES,need,sha,encode
from social_pipeline.git_slot_transport import GitRefTransport
from social_pipeline import generation_preview as g,recurring_generation as r,recurring_runtime_bridge as bridge
from social_voice import narration as voice
from social_voice.expressive_kore import build_review_payload
from urllib import request,error
class ExpressiveClient(voice.VoiceClient):
    """Same reviewed single-use reservation, endpoint, stock voice and WAV
    validation. Optional exact expressive payload; never a second provider.
    """
    def __init__(self,key,payload,**kwargs):
        super().__init__(key,**kwargs);self.payload=payload
    def _generate(self,phase):
        need(phase.transcript==self.payload.canonical_transcript,"EXPRESSIVE_TRANSCRIPT_DRIFT")
        req=request.Request(voice.ENDPOINT,data=self.payload.request_json.encode(),headers={"Content-Type":"application/json","x-goog-api-key":self._api_key},method="POST")
        self._attempted+=1
        try:
            with self._opener.open(req,timeout=100) as response:raw=response.read(voice.MAX_RESPONSE_BYTES+1)
        except error.HTTPError as exc:
            raise voice.VoiceError("VOICE_QUOTA_EXHAUSTED" if exc.code==429 else "VOICE_HTTP_"+str(exc.code)) from None
        except Exception:raise voice.VoiceError("VOICE_CONNECTION_FAILED") from None
        return voice._wav_from_response(raw,phase.transcript)
def one_call(key,a,manifest,reserve,*,opener=None):
    phase=voice.SpeechPhase(manifest["transcript"],(),language="en_hi")
    kwargs={"free_tier_confirmed":True,"reserve_calls":reserve,"call_limit":1}
    if opener is not None:kwargs["opener"]=opener
    if a["style"]=="expressive":
        payload=build_review_payload(phase.transcript,expected_transcript_sha256=a["transcript_sha256"],language="en_hi",mode="concept" if manifest["category"] in ("nursing_concept","exam_concept") else "verified_news")
        need(payload.request_sha256==a["expressive_request_sha256"],"EXPRESSIVE_PAYLOAD_NOT_REVIEWED")
        client=ExpressiveClient(key,payload,**kwargs)
    else:client=voice.VoiceClient(key,**kwargs)
    raw,=client.generate_many((phase,));need(client.attempted==1,"ONE_CALL_RECEIPT")
    return raw
def exact_files(folder,manifest,sha_value,manifest_name,expected):
    p=folder/manifest_name;bundle=c.read_exact(p,sha_value)
    files=bundle["files"]
    need(type(files) is dict and set(files)==expected and {p.name for p in folder.iterdir()}==expected|{manifest_name},"CONTINUATION_MEMBER_SET")
    for name,value in files.items():
        file=folder/name
        need(type(value) is dict and set(value)=={"size","sha256"} and type(value["size"]) is int and 0<value["size"]<=200_000_000 and sha(value["sha256"])
          and file.is_file() and not file.is_symlink() and file.stat().st_size==value["size"] and s.hash_file(file)==value["sha256"],"CONTINUATION_MEMBER_DRIFT")
    return bundle
def make_files(folder,expected):
    return {name:{"size":(folder/name).stat().st_size,"sha256":s.hash_file(folder/name)} for name in sorted(expected)}
VOICE_MEMBERS={"actual-kore.wav","provider-response-receipt.json"}
MEDIA_MEMBERS={"narrated-native-FINAL-REVIEW.mp4","mixed.wav","actual-asr.json","media-receipt.json","quality.json","scene-cue-receipt.json"}
def verified_source(folder,i,slot,a,run,transport):
    b=s.verify_bundle(folder,os.environ["SOURCE_BUNDLE_SHA"],slot,i,run);c.source_scope(b,a,slot,run)
    s.verified_metadata(transport,os.environ["SOURCE_ARTIFACT_ID"],os.environ["SOURCE_ARTIFACT_DIGEST"],run,slot.head)
    return b,c.descriptor(run,os.environ["SOURCE_ARTIFACT_ID"],"bundle.json",(folder/"bundle.json").read_bytes())
def voice_bundle(folder,slot,run,source_desc,permit):
    b=exact_files(folder,"",os.environ["VOICE_BUNDLE_SHA"],"voice-bundle.json",VOICE_MEMBERS)
    receipt=json.loads((folder/"provider-response-receipt.json").read_text())
    need(b["slot"]==slot.value and b["run_id"]==run and b["source_descriptor"]==source_desc and b["permit"]==permit and b["actual_one_call"] is True and b["publication_authorized"] is False
      and receipt.get("actual_one_kore_call") is True and receipt.get("provider_response_validated_by_voice_client") is True and receipt.get("account")==slot.account and receipt.get("voice")==c.VOICE and receipt.get("model")==c.MODEL and receipt.get("run_id")==run and receipt.get("reservation_sha256")==b["reservation_descriptor"]["sha256"] and receipt.get("audio_sha256")==b["files"]["actual-kore.wav"]["sha256"],"ACTUAL_VOICE_BUNDLE_DRIFT")
    return b,receipt
def voice_call(source_dir,res_dir,out,i,sa,slot,a,run):
    from social_pipeline.recurring_voice_spend import read_handoff
    b=s.verify_bundle(source_dir,os.environ["SOURCE_BUNDLE_SHA"],slot,i,run);c.source_scope(b,a,slot,run)
    source_desc=c.descriptor(run,os.environ["SOURCE_ARTIFACT_ID"],"bundle.json",(source_dir/"bundle.json").read_bytes())
    res=c.read_exact(res_dir/"reservation.json",os.environ["RESERVATION_SHA"])
    rd=c.descriptor(run,os.environ["RESERVATION_ID"],"reservation.json",(res_dir/"reservation.json").read_bytes())
    _,permit=c.env_data("PERMIT_B64")
    consumption=read_handoff(slot,a,run,permit,rd)
    key,commitment=c.bind_key(os.environ.pop("ACCOUNT_GEMINI_KEY",""),a,slot,run)
    need(hmac_compare(commitment,res["key_commitment"]) and res["source_descriptor"]==source_desc,"KEY_OR_SOURCE_BINDING_DRIFT")
    m=json.loads((source_dir/"manifest.json").read_text())
    need(m["source_id"]==a["source_id"] and g.sha_bytes(m["transcript"].encode())==a["transcript_sha256"],"VOICE_TRANSCRIPT_DRIFT")
    out.mkdir(exist_ok=False) # process-local second invocation guard
    def callback(n):
        _,_,fresh,current=c.load()
        need(fresh==slot and current==a and n==1,"VOICE_ADMISSION_DRIFT")
        return True
    raw=one_call(key,a,m,callback)
    wav=out/"actual-kore.wav"
    with wav.open("xb") as stream:stream.write(raw)
    (out/"provider-response-receipt.json").write_bytes(encode({"actual_one_kore_call":True,"provider_response_validated_by_voice_client":True,"account":slot.account,"run_id":run,"model":c.MODEL,"voice":c.VOICE,"style":a["style"],
      "audio_sha256":s.hash_file(wav),"transcript_sha256":a["transcript_sha256"],"reservation_sha256":rd["sha256"],"publication_authorized":False}))
    v={"slot":slot.value,"run_id":run,"source_descriptor":source_desc,"permit":permit,"reservation_descriptor":rd,"consumption":consumption,"actual_one_call":True,"publication_authorized":False,"files":make_files(out,VOICE_MEMBERS)}
    (out/"voice-bundle.json").write_bytes(encode(v));s.output("bundle_sha",s.hash_file(out/"voice-bundle.json"))
def hmac_compare(a,b):
    import hmac
    return isinstance(a,str) and isinstance(b,str) and hmac.compare_digest(a,b)
def scene_cues(manifest,media,total):
    from social_motion.scene_cue_mix import CUE
    events=[]
    for idx,start in enumerate(media["scene_starts"]):
        title=str(manifest["sections"][idx].get("title","")).casefold()
        if any(x in title for x in ("warning","caution","symptom","private","urgent clinical")):continue
        if idx==0:kind,purpose="pop","hook"
        elif any(x in title for x in ("contrast","reveal","result","key point")):kind,purpose="clap","contrast_reveal"
        elif any(x in title for x in ("document","calendar","checklist")):kind,purpose="tap","document_reveal"
        else:kind,purpose="swish","scene_transition"
        at=start/media["fps"]+.08
        if at+CUE[kind][0]<=total and (not events or events[-1]["at"]+CUE[events[-1]["kind"]][0]<=at):events.append({"kind":kind,"purpose":purpose,"at":at})
    return events
def stream_sha(p):
    return subprocess.check_output(["ffmpeg","-v","error","-i",str(p),"-map","0:v:0","-c","copy","-f","hash","-hash","sha256","-"],timeout=120).strip()
def stronger_mix(work,final,manifest,media):
    import numpy as np
    from social_motion.scene_cue_mix import mix_scene_cues,RATE
    with wave.open(str(work/"voice-48k.wav"),"rb") as w:
        need(w.getframerate()==RATE and w.getnchannels()==1 and w.getsampwidth()==2,"VOICE_PCM_FORMAT")
        v=np.frombuffer(w.readframes(w.getnframes()),dtype="<i2").astype(np.float32)/32768
    frames=media["frames"];fps=media["fps"];total=frames*(RATE//fps)
    need(fps==24 and len(v)<=total and len(v)>0,"SCENE_AUDIO_TIMING")
    v=np.pad(v,(0,total-len(v)));events=scene_cues(manifest,media,total/RATE)
    mixed,receipt=mix_scene_cues(v,events)
    wav=final/"mixed.wav"
    with wave.open(str(wav),"wb") as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(RATE);w.writeframes(np.round(mixed*32767).astype("<i2").tobytes())
    old=work/"narrated-native-REVIEW.mp4";new=final/"narrated-native-FINAL-REVIEW.mp4"
    subprocess.run(["ffmpeg","-v","error","-n","-i",str(old),"-i",str(wav),"-map","0:v:0","-map","1:a:0","-c:v","copy","-c:a","aac","-b:a","128k","-movflags","+faststart",str(new)],check=True,timeout=180)
    need(stream_sha(old)==stream_sha(new),"NATIVE_VIDEO_STREAM_CHANGED")
    probe=json.loads(subprocess.check_output(["ffprobe","-v","error","-count_frames","-show_streams","-of","json",str(new)],timeout=120))
    videos=[x for x in probe["streams"] if x["codec_type"]=="video"];audio=[x for x in probe["streams"] if x["codec_type"]=="audio"]
    need(len(videos)==len(audio)==1 and int(videos[0]["nb_read_frames"])==frames and [videos[0]["width"],videos[0]["height"]]==media["native_dimensions"] and abs(float(audio[0]["duration"])-media["seconds"])<.1,"REMUX_MEDIA_PROBE")
    subprocess.run(["ffmpeg","-v","error","-xerror","-i",str(new),"-f","null","-"],check=True,timeout=180)
    (final/"scene-cue-receipt.json").write_bytes(encode(receipt))
    return {**media,"video_sha256":s.hash_file(new),"mixed_audio_sha256":s.hash_file(wav),"sound_cues":receipt["cues"],"quality_warnings":[*media["quality_warnings"],*["CUE_MAY_BE_MASKED_REVIEW" for x in receipt["warnings"]]],"decoded_full":True,"native_video_stream_unchanged":True,"publication_authorized":False}
def render(source_dir,voice_dir,out,model_dir,i,sa,slot,a,run,transport):
    b,source_desc=verified_source(source_dir,i,slot,a,run,transport);_,permit=c.env_data("PERMIT_B64")
    c.artifact_meta(transport,os.environ["VOICE_ARTIFACT_ID"],os.environ["VOICE_ARTIFACT_DIGEST"],run,slot.head,"nominal-actual-voice")
    v,receipt=voice_bundle(voice_dir,slot,run,source_desc,permit);need(receipt["transcript_sha256"]==a["transcript_sha256"],"VOICE_TRANSCRIPT_DRIFT")
    vd=c.descriptor(run,os.environ["VOICE_ARTIFACT_ID"],"voice-bundle.json",(voice_dir/"voice-bundle.json").read_bytes())
    j=Journal(GitRefTransport(transport));_,row=j.load(slot);need(row["status"]=="ready" and STAGES[row["next"]]=="actual_asr" and row["history"][-1]["result"]==vd and row["history"][-2]["result"]==v["reservation_descriptor"],"VOICE_ARTIFACT_NOT_DURABLE")
    source=json.loads((source_dir/"source.json").read_text());sr=source["source"];mod=sr["catalog"]
    need(mod in sa["candidate_modules"],"SOURCE_MODULE_NOT_ADMITTED")
    candidate=r.catalog_entry(slot.account,mod,c.now(),sr["actual_source_result"],sr["source_status"])
    need(candidate.manifest==source["manifest"] and candidate.receipt["transcript_sha256"]==a["transcript_sha256"],"RENDER_MANIFEST_DRIFT")
    out.mkdir(exist_ok=False);work=out/"work";work.mkdir();final=out/"bundle";final.mkdir()
    media,_=bridge.render_existing_actual_voice(candidate,voice_dir/"actual-kore.wav",voice_dir/"provider-response-receipt.json",model_dir,work,a["model_lock_sha256"])
    import shutil
    shutil.copyfile(work/"actual-asr.json",final/"actual-asr.json")
    media=stronger_mix(work,final,candidate.manifest,media);g.write_json(final/"media-receipt.json",media)
    asr=json.loads((final/"actual-asr.json").read_text());quality=r.reviewed_quality(slot.account,candidate.receipt,receipt,s.hash_file(voice_dir/"provider-response-receipt.json"),asr,media);g.write_json(final/"quality.json",quality)
    result={"slot":slot.value,"run_id":run,"source_descriptor":source_desc,"voice_descriptor":vd,"speech_presence_verified":asr["speech_presence_verified"],"critical_fact_mismatch":asr.get("critical_fact_mismatch",False),"decoded_full":media["decoded_full"],"publication_authorized":False,"files":make_files(final,MEDIA_MEMBERS)}
    (final/"media-bundle.json").write_bytes(encode(result));s.output("bundle_sha",s.hash_file(final/"media-bundle.json"))
def verify_media(folder,slot,run,source_desc):
    v=exact_files(folder,"",os.environ["MEDIA_BUNDLE_SHA"],"media-bundle.json",MEDIA_MEMBERS)
    media=json.loads((folder/"media-receipt.json").read_text());a=json.loads((folder/"actual-asr.json").read_text());q=json.loads((folder/"quality.json").read_text())
    need(v["slot"]==slot.value and v["run_id"]==run and v["source_descriptor"]==source_desc and v["speech_presence_verified"] is True and v["critical_fact_mismatch"] is False and v["decoded_full"] is True and v["publication_authorized"] is False
      and a.get("speech_presence_verified") is True and a.get("critical_fact_mismatch") is not True and q.get("technical_review_passed") is True and media.get("decoded_full") is True and media.get("native_video_stream_unchanged") is True
      and media["video_sha256"]==v["files"]["narrated-native-FINAL-REVIEW.mp4"]["sha256"] and media["mixed_audio_sha256"]==v["files"]["mixed.wav"]["sha256"],"FINAL_MEDIA_BUNDLE_SCOPE")
    return v
def main():
    i,sa,slot,a=c.load();run=os.environ["GITHUB_RUN_ID"];mode=sys.argv[1]
    if mode=="call":voice_call(Path(sys.argv[2]),Path(sys.argv[3]),Path(sys.argv[4]),i,sa,slot,a,run);return
    transport=s.api_transport(os.environ.pop("CONTINUATION_READ_TOKEN",""))
    if mode=="render":render(Path(sys.argv[2]),Path(sys.argv[3]),Path(sys.argv[4]),Path(sys.argv[5]),i,sa,slot,a,run,transport);return
    b,source_desc=verified_source(Path(sys.argv[2]),i,slot,a,run,transport)
    if mode=="verify-voice":
        c.artifact_meta(transport,os.environ["VOICE_ARTIFACT_ID"],os.environ["VOICE_ARTIFACT_DIGEST"],run,slot.head,"nominal-actual-voice")
        _,permit=c.env_data("PERMIT_B64");v,receipt=voice_bundle(Path(sys.argv[3]),slot,run,source_desc,permit)
        need(receipt["transcript_sha256"]==a["transcript_sha256"],"VOICE_TRANSCRIPT_DRIFT")
        tip,row=Journal(GitRefTransport(transport)).load(slot)
        need(tip==permit["tip"] and row["claim"]==permit["claim"] and row["status"]=="effect_reserved" and row["history"][-1]["result"]==v["reservation_descriptor"],"VOICE_RECEIPT_RESERVATION_DRIFT")
        from social_pipeline.recurring_voice_spend import verify_consumed_receipt
        verify_consumed_receipt(GitRefTransport(transport),slot,a,run,permit,v["reservation_descriptor"],v["consumption"])
        c.emit_obj("bundle_b64",v);return
    if mode=="verify-media":
        c.artifact_meta(transport,os.environ["MEDIA_ARTIFACT_ID"],os.environ["MEDIA_ARTIFACT_DIGEST"],run,slot.head,"nominal-actual-review")
        v=verify_media(Path(sys.argv[3]),slot,run,source_desc);c.emit_obj("bundle_b64",v);return
    raise ValueError("EXPLICIT_MEDIA_MODE_REQUIRED")
if __name__=="__main__":
    try:main()
    except Exception as e:
        message=str(e);print(message if re.fullmatch("[A-Z0-9_]{1,100}",message) else "VOICE_MEDIA_HELD",file=sys.stderr);sys.exit(1)
