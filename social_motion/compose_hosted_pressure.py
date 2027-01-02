"""Private offline finishing stage for exact actual Nursing Kore voice + hosted visual clips.
No credentials or provider code. Never uploads or publishes. All speech samples are preserved;
only measured beat boundaries get short question/reveal/recall holds. Captions use measured
verified phrases, shifted by the exact inserted sample offsets.
"""
from __future__ import annotations
import argparse,hashlib,json,math,subprocess,wave
from pathlib import Path
SOURCE="nursing-pressure-injury-evergreen-v1"
SCRIPT="d463a726599f3bfb11361801f1715dd3aa09e73c513eedf66f05601a801d34a1"
SOURCE_ID="nursing.pressure-injury.evergreen.v1"
MIXER_SHA256="d4972713a05672f962afff256964ba4826cda70a918d453982291fed350a0486"
RATE=48000
FPS=24
WIDTH=720
HEIGHT=1280
def sha(p):
    h=hashlib.sha256()
    with Path(p).open("rb") as f:
        for b in iter(lambda:f.read(131072),b""):h.update(b)
    return h.hexdigest()
def run(cmd,timeout=180):
    return subprocess.check_output(cmd,timeout=timeout)
def verify_voice(audio,asr,timing):
    h=sha(audio)
    if asr.get("audio_sha256")!=h or asr.get("script_sha256")!=SCRIPT or asr.get("actual_asr_executed") is not True or asr.get("speech_presence_verified") is not True or asr.get("critical_fact_mismatch") is not False or asr.get("word_timestamps_measured") is not True:
        raise ValueError("actual matching voice+ASR, no critical fact mismatch required")
    if timing.get("source_identity")!=SOURCE or timing.get("audio_sha256")!=h or timing.get("transcript_sha256")!=SCRIPT or timing.get("timing_reviewed") is not True:
        raise ValueError("measured reviewed exact voice timing required")
    ts=timing.get("section_starts")
    if not isinstance(ts,list) or len(ts)!=5 or not all(type(t) in (float,int) and math.isfinite(t) for t in ts):raise ValueError("five measured section starts required")
    if not 0<=ts[0]<=1.2 or any(b-a<2 for a,b in zip(ts,ts[1:])):raise ValueError("unordered or too-short beats")
    return h,ts
def verify_provider_receipt(receipt,audio_sha,duration):
    if receipt.get("source")!=SOURCE_ID or receipt.get("voice")!="Kore" or receipt.get("transcript_sha256")!=SCRIPT or receipt.get("audio_sha256")!=audio_sha or receipt.get("requests")!=1:
        raise ValueError("exact source-specific Kore provider receipt required")
    seconds=receipt.get("seconds")
    if type(seconds) not in (int,float) or not math.isfinite(seconds) or abs(seconds-duration)>.06:
        raise ValueError("provider audio duration mismatch")
def last_measured_speech(asr,samples,cuts):
    ends=[x["end"] for x in asr.get("words",[]) if type(x.get("end")) in (int,float) and math.isfinite(x["end"])]
    if not ends:raise ValueError("measured speech end required")
    end=round(max(ends)*RATE)
    # Map the original final speech word into the final edited timeline.
    for i,(lo,hi) in enumerate(zip(samples,samples[1:])):
        if lo<end<=hi:return (end+cuts[i]-lo)/RATE
    raise ValueError("measured speech end exceeds audio")
def final_profile(probe_data,expected_frames,last_speech_end,decode_passed):
    """Accept exact media, or only a 1–3 frame video tail if all audio/speech remains.
    The final audio stream must retain exact target duration; file decode is separate.
    Never waive missing audio, wrong native resolution or clipped measured speech.
    """
    if decode_passed is not True or type(expected_frames) is not int or expected_frames<=0:
        raise ValueError("full decode and expected frame count required")
    streams=probe_data.get("streams",[])
    if len(streams)!=2 or {s.get("codec_type") for s in streams}!={"video","audio"}:
        raise ValueError("a single video and narration audio stream required")
    v=next(s for s in streams if s["codec_type"]=="video")
    a=next(s for s in streams if s["codec_type"]=="audio")
    if (v.get("codec_name"),v.get("width"),v.get("height"),v.get("r_frame_rate"))!=("h264",WIDTH,HEIGHT,"24/1"):
        raise ValueError("native source output profile mismatch")
    if a.get("codec_name")!="aac" or str(a.get("sample_rate"))!="48000" or int(a.get("channels",0))!=1:
        raise ValueError("AAC 48k mono narration required")
    n=int(v.get("nb_frames",0));missing=expected_frames-n
    if not 0<=missing<=3:raise ValueError("video frame gap exceeds bounded tail tolerance")
    target=expected_frames/FPS
    video_seconds=n/FPS
    audio_seconds=float(a.get("duration",0))
    video_stream_seconds=float(v.get("duration",video_seconds))
    container_seconds=float(probe_data.get("format",{}).get("duration",0))
    if not all(math.isfinite(x) for x in (audio_seconds,video_stream_seconds,container_seconds,last_speech_end)):
        raise ValueError("invalid duration")
    if abs(audio_seconds-target)>.045 or abs(container_seconds-target)>.06 or abs(video_stream_seconds-video_seconds)>.045:
        raise ValueError("unexpected media duration or audio truncation")
    if not 0<last_speech_end<=min(audio_seconds,video_seconds)+.001:
        raise ValueError("measured last word would be clipped")
    return {"expected_video_frames":expected_frames,"actual_video_frames":n,"video_tail_frames_short":missing,"video_seconds":video_seconds,"audio_seconds":audio_seconds,"container_seconds":container_seconds,"last_measured_speech_seconds":last_speech_end,"full_decode_passed":True,"tail_tolerance_applied":missing>0}
def beat_layout(ts,duration,target=50.):
    if not 20<duration<=60 or not 45<=target<=60:raise ValueError("bounded concept duration")
    if duration>target:target=duration
    # Speech begins in first beat, then exact measured speech boundaries.
    src=[0,*ts[1:],duration]
    if any(b<=a for a,b in zip(src,src[1:])):raise ValueError("bad section bounds")
    speech=[b-a for a,b in zip(src,src[1:])]
    extra=target-duration
    # Intentional recall/question/mechanism holds, not a slow voice or repeated speech.
    w=[1.20,.90,1.20,.90,.80]
    frames=[round(FPS*(d+extra*weight/sum(w))) for d,weight in zip(speech,w)]
    frames[-1]+=round(FPS*target)-sum(frames)
    samples=[round(t*RATE) for t in src]
    cuts=[0]
    for n,a,b in zip(frames,samples,samples[1:]):
        if n*RATE//FPS<b-a:raise ValueError("voice would be truncated")
        cuts.append(cuts[-1]+n*RATE//FPS)
    return samples,cuts,frames
def caption_input(asr,timing):
    manual=timing.get("manual_aligned_phrases")
    if manual is None:return asr,"strict_verified_ASR_phrases_only"
    # Reviewer corrected phonetic ASR spellings against the exact approved source
    # while retaining measured word onsets. Do not rewrite or claim strict ASR.
    if timing.get("manual_caption_map_reviewed") is not True or not isinstance(manual,list):
        raise ValueError("reviewed manual map required")
    if hashlib.sha256(" ".join(str(x.get("text","")) for x in manual).encode()).hexdigest()!=SCRIPT:
        raise ValueError("manual caption text does not match exact source transcript")
    markers=[w[k] for w in asr.get("words",[]) for k in ("start","end") if type(w.get(k)) in (float,int)]
    if not markers:raise ValueError("actual measured word markers required")
    last=0.
    for p in manual:
        a,b=p.get("start"),p.get("end")
        if type(a) not in (float,int) or type(b) not in (float,int) or not 0<=last<=a<b or min(abs(a-x) for x in markers)>.06 or min(abs(b-x) for x in markers)>.06:
            raise ValueError("manual caption anchor not in measured word markers")
        last=b
    return {**asr,"verified_phrases":manual},"manually_reviewed_exact_script_with_measured_word_anchors_not_strict_ASR"
def shift_phrases(asr,samples,cuts,duration):
    out=[];last=0.
    for p in asr.get("verified_phrases",[]):
        a,b=p.get("start"),p.get("end");txt=str(p.get("text","")).strip()
        if type(a) not in (int,float) or type(b) not in (int,float) or not 0<=a<b<=duration+.035 or not txt or len(txt)>95 or any(c in txt for c in "{}\\\n\r"):continue
        ai,bi=round(a*RATE),round(b*RATE)
        for j,(lo,hi) in enumerate(zip(samples,samples[1:])):
            # Do not guess a fractional word or stretch a phrase across a pause.
            if lo<=ai<bi<=hi:
                aa=(ai+cuts[j]-lo)/RATE;bb=(bi+cuts[j]-lo)/RATE
                if aa>=last:
                    out.append({"start":aa,"end":bb,"text":txt});last=bb
                break
    return out
def timestamp(t):
    c=round(100*t);return f"{c//360000}:{c//6000%60:02d}:{c//100%60:02d}.{c%100:02d}"
def ass_text(phrases):
    head="""[Script Info]
ScriptType: v4.00+
PlayResX: 720
PlayResY: 1280
WrapStyle: 0
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Caption,Noto Sans Devanagari,39,&H00E6FFFF,&H00FFFFFF,&H000D2027,&H500D2027,-1,0,0,0,100,100,0,0,1,3,1,2,58,72,230,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    return head+"\n".join(f"Dialogue: 0,{timestamp(p['start'])},{timestamp(p['end'])},Caption,,0,0,0,,{p['text']}" for p in phrases)+"\n"
def probe(path):
    return json.loads(run(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(path)]))
def concat_filter(expected_frames,caption_file="measured.ass"):
    if type(expected_frames) is not int or expected_frames<=0:raise ValueError("positive expected frames required")
    if caption_file not in (None,"measured.ass"):raise ValueError("fixed private caption filename required")
    parts=[f"[{j}:v]settb=AVTB,setpts=N/(24*TB)[v{j}]" for j in range(5)]
    tail=f"concat=n=5:v=1:a=0,fps=24,tpad=stop_mode=clone:stop_duration=0.5,trim=end_frame={expected_frames},setpts=N/(24*TB)"
    if caption_file:tail+=",ass=measured.ass"
    parts+=["".join(f"[v{j}]" for j in range(5))+tail+"[outv]"]
    return ";".join(parts)
def get_clips(root,head):
    out=[];records=[]
    for i in range(5):
        ds=[p.parent for p in root.rglob("receipt.json") if json.loads(p.read_text()).get("shot")==i]
        if len(ds)!=1:raise ValueError(f"missing unique shot {i}")
        d=ds[0];r=json.loads((d/"receipt.json").read_text());v=d/"shot.mp4"
        if r.get("head_sha")!=head or r.get("source_identity")!=SOURCE or r.get("mp4_sha256")!=sha(v) or r.get("visual_stage_only") is not True or r.get("native")!=[WIDTH,HEIGHT] or r.get("fps")!=24 or r.get("frames")!=240 or r.get("actual_tts") is not False or r.get("publication_allowed") is not False or not r.get("full_decode_passed"):raise ValueError("shot receipt mismatch")
        out.append(v);records.append(r)
    if len({r["glb_sha256"] for r in records})!=1:raise ValueError("different baked GLB")
    return out,records
def main():
    import numpy as np
    from . import scene_cue_mix
    if sha(Path(scene_cue_mix.__file__))!=MIXER_SHA256:raise ValueError("original cue mixer pin mismatch")
    mix_scene_cues=scene_cue_mix.mix_scene_cues
    a=argparse.ArgumentParser()
    a.add_argument("--clips",type=Path,required=True);a.add_argument("--head",required=True)
    a.add_argument("--audio",type=Path,required=True);a.add_argument("--voice-receipt",type=Path,required=True);a.add_argument("--asr",type=Path,required=True);a.add_argument("--timing",type=Path,required=True)
    a.add_argument("--out",type=Path,required=True);a.add_argument("--target",type=float,default=50.);v=a.parse_args()
    if len(v.head)!=40 or any(c not in "0123456789abcdef" for c in v.head):raise ValueError("exact hosted head")
    asr=json.loads(v.asr.read_text());timing=json.loads(v.timing.read_text())
    h,ts=verify_voice(v.audio,asr,timing);clips,shot_receipts=get_clips(v.clips,v.head)
    raw=run(["ffmpeg","-v","error","-i",str(v.audio),"-ac","1","-ar",str(RATE),"-f","s16le","-"],timeout=30)
    voice=np.frombuffer(raw,dtype="<i2").astype(np.float32)/32768
    duration=len(voice)/RATE
    verify_provider_receipt(json.loads(v.voice_receipt.read_text()),h,duration)
    samples,cuts,frames=beat_layout(ts,duration,v.target)
    speech_end=last_measured_speech(asr,samples,cuts)
    pieces=[];holds=[]
    for j,(lo,hi) in enumerate(zip(samples,samples[1:])):
        gap=cuts[j+1]-cuts[j]-(hi-lo);pieces.append(voice[lo:hi]);pieces.append(np.zeros(gap,np.float32));holds.append(gap/RATE)
    expanded=np.concatenate(pieces)
    # Sound events have a semantic reason and follow actual scene/hold boundaries.
    bounds=[n/RATE for n in cuts]
    hook_end=(len(voice[samples[0]:samples[1]])+cuts[0])/RATE
    cue=[{"kind":"pop","at":.08,"purpose":"hook"}]
    if holds[0]>.6:cue.append({"kind":"tick","at":hook_end+.25,"purpose":"cognitive_pause"})
    cue += [{"kind":"swish","at":bounds[1]-.28,"purpose":"scene_transition"},{"kind":"clap","at":bounds[2]+.02,"purpose":"key_point"},{"kind":"list_click","at":bounds[3]+.06,"purpose":"list_item"},{"kind":"list_click","at":bounds[3]+.49,"purpose":"list_item"},{"kind":"tap","at":bounds[4]+.04,"purpose":"document_reveal"}]
    cue.sort(key=lambda x:x["at"])
    mixed,mix_receipt=mix_scene_cues(expanded,cue,ambient_context="clinical_non_alarm")
    caption_source,caption_policy=caption_input(asr,timing)
    phrases=shift_phrases(caption_source,samples,cuts,duration)
    if not phrases:raise ValueError("no trustworthy measured speech caption phrases; review actual words first")
    v.out.mkdir(exist_ok=False,parents=True)
    with wave.open(str(v.out/"mixed.wav"),"wb") as f:
        f.setnchannels(1);f.setsampwidth(2);f.setframerate(RATE);f.writeframes(np.round(mixed*32767).astype("<i2").tobytes())
    (v.out/"measured.ass").write_text(ass_text(phrases),encoding="utf8")
    (v.out/"measured-phrases.json").write_text(json.dumps(phrases,ensure_ascii=False,indent=2)+"\n")
    # Temporal editing only of independently native rendered shots; no new native render.
    retimed=[]
    for j,(clip,n) in enumerate(zip(clips,frames)):
        out=v.out/f"beat-{j}.mp4"
        vf=f"setpts=({n}/240)*PTS,fps=24,tpad=stop_mode=clone:stop_duration=0.5,trim=end_frame={n},setpts=PTS-STARTPTS"
        run(["ffmpeg","-hide_banner","-v","error","-i",str(clip),"-an","-vf",vf,"-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p","-threads","2","-frames:v",str(n),str(out)],timeout=120)
        if int(probe(out)["streams"][0]["nb_frames"])!=n:raise RuntimeError("beat frame mismatch")
        retimed.append(out.resolve())
    # Use explicit independent clip PTS before concat. The concat demuxer can
    # accumulate duration rounding across retimed MP4 clips and shorten video.
    # Normalize each video stream, concatenate with the filter, then enforce
    # exactly target native-output frames and explicit audio-clock duration.
    final=v.out/"pressure-injury-voiced-draft.mp4"
    expected_frames=sum(frames);target_seconds=expected_frames/FPS
    cmd=["ffmpeg","-hide_banner","-v","error","-filter_complex_threads","1"]
    for path in retimed:cmd+=["-i",str(path)]
    cmd+=["-i","mixed.wav"]
    cmd+=["-filter_complex",concat_filter(expected_frames),"-map","[outv]","-map","5:a:0","-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p","-threads:v","2","-c:a","aac","-b:a","160k","-t",f"{target_seconds:.6f}","-movflags","+faststart",str(final.resolve())]
    subprocess.run(cmd,cwd=v.out,check=True,timeout=300)
    p=probe(final)
    subprocess.run(["ffmpeg","-v","error","-xerror","-i",str(final),"-f","null","-"],check=True,timeout=180)
    profile=final_profile(p,expected_frames,speech_end,True)
    (v.out/"ffprobe.json").write_text(json.dumps(p,indent=2)+"\n")
    (v.out/"final-receipt.json").write_text(json.dumps({"source_identity":SOURCE,"script_sha256":SCRIPT,"actual_audio_sha256":h,"voice_receipt_sha256":sha(v.voice_receipt),"cue_mixer_sha256":MIXER_SHA256,"asr_sha256":sha(v.asr),"timing_sha256":sha(v.timing),"native_source_head":v.head,"glb_sha256":shot_receipts[0]["glb_sha256"],"native_source_shots_sha256":[q["mp4_sha256"] for q in shot_receipts],"output_sha256":sha(final),"native_source":[WIDTH,HEIGHT],"output_fps":FPS,"output_seconds":cuts[-1]/RATE,"original_voice_seconds":duration,"speech_retained_without_speed_change":True,"beat_hold_seconds":holds,"measured_caption_count":len(phrases),"caption_policy":caption_policy,"mixed_audio":mix_receipt,"decoded":True,"media_profile":profile,"publication_allowed":False,"manual_listening_and_clinical_visual_review_required":True},indent=2)+"\n")
if __name__=="__main__":main()
